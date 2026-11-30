"""Fixed binary share-class selection using observed, date-aligned asset values."""

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp


def solve_fixed_binary(
    assets,
    target,
    fund_ids,
    expected_funds=None,
    time_limit=120,
    relative_gap=1e-7,
    error_budget=None,
    objective=None,
):
    """Minimize mean absolute relative error, with at least one class per fund.

    assets is a month-by-class matrix in the same units as target. It must contain
    observed values or separately justified structural pre-inception zeros.
    Missing values are rejected. For a near-optimal alternative, supply an
    error_budget on MAPE and an objective vector on binary class selections.
    """
    assets = np.asarray(assets, dtype=float)
    target = np.asarray(target, dtype=float)
    fund_ids = list(fund_ids)
    if assets.ndim != 2 or target.shape != (assets.shape[0],):
        raise ValueError('assets must have one row per target month')
    months, classes = assets.shape
    if len(fund_ids) != classes or not months or not classes:
        raise ValueError('fund_ids must match nonempty asset columns')
    if not np.isfinite(assets).all() or not np.isfinite(target).all():
        raise ValueError('missing or nonfinite values must not become zeros')
    if (assets < 0).any() or (target <= 0).any():
        raise ValueError('asset values must be nonnegative and targets positive')
    funds = sorted(set(fund_ids))
    if expected_funds is not None:
        missing = sorted(set(expected_funds) - set(funds))
        if missing:
            raise ValueError('no fully observed eligible class for funds ' + ', '.join(missing))

    normalized_assets = assets / target[:, None]
    residual_identity = np.eye(months)
    fund_matrix = np.asarray([[int(fid == fund) for fid in fund_ids] for fund in funds])
    matrix = np.vstack([
        np.column_stack([normalized_assets, -residual_identity]),
        np.column_stack([-normalized_assets, -residual_identity]),
        np.column_stack([fund_matrix, np.zeros((len(funds), months))]),
    ])
    lower = np.concatenate([
        np.full(2 * months, -np.inf),
        np.ones(len(funds)),
    ])
    upper = np.concatenate([
        np.ones(months),
        -np.ones(months),
        np.full(len(funds), np.inf),
    ])
    if error_budget is not None:
        if error_budget < 0:
            raise ValueError('error_budget must be nonnegative')
        budget_row = np.concatenate([np.zeros(classes), np.full(months, 1 / months)])
        matrix = np.vstack([matrix, budget_row])
        lower = np.append(lower, -np.inf)
        upper = np.append(upper, error_budget)

    cost = np.concatenate([np.zeros(classes), np.full(months, 1 / months)])
    if objective is not None:
        objective = np.asarray(objective, dtype=float)
        if objective.shape != (classes,) or not np.isfinite(objective).all():
            raise ValueError('objective must contain one finite cost per class')
        cost = np.concatenate([objective, np.zeros(months)])
    result = milp(
        c=cost,
        integrality=np.concatenate([np.ones(classes), np.zeros(months)]),
        bounds=Bounds(
            np.zeros(classes + months),
            np.concatenate([np.ones(classes), np.full(months, np.inf)]),
        ),
        constraints=LinearConstraint(matrix, lower, upper),
        options={'time_limit': time_limit, 'mip_rel_gap': relative_gap},
    )
    if result.x is None:
        return {'status': int(result.status), 'message': result.message, 'selection': None}
    selection = np.rint(result.x[:classes]).astype(int)
    if np.max(np.abs(selection - result.x[:classes])) > 1e-5:
        raise RuntimeError('solver did not return an integer incumbent')
    if (fund_matrix @ selection < 1).any():
        raise RuntimeError('returned selection violates fund coverage')
    fitted = np.sum(assets * selection[None, :], axis=1)
    relative_error = (fitted - target) / target
    return {
        'status': int(result.status),
        'message': result.message,
        'selection': selection.tolist(),
        'fitted': fitted.tolist(),
        'relative_error': relative_error.tolist(),
        'mape': float(np.mean(np.abs(relative_error))),
        'max_absolute_relative_error': float(np.max(np.abs(relative_error))),
        'selected_count': int(selection.sum()),
        'mip_gap': float(result.mip_gap) if result.mip_gap is not None else None,
        'mip_dual_bound': float(result.mip_dual_bound) if result.mip_dual_bound is not None else None,
    }


def temporal_validation(assets, target, fund_ids, holdout_months, expected_funds=None, **options):
    """Choose classes on earlier months and evaluate the unchanged vector later."""
    assets = np.asarray(assets, dtype=float)
    target = np.asarray(target, dtype=float)
    if not 1 <= holdout_months < len(target):
        raise ValueError('holdout must leave nonempty training and validation periods')
    split = len(target) - holdout_months
    result = solve_fixed_binary(assets[:split], target[:split], fund_ids, expected_funds, **options)
    if result['selection'] is None:
        return result
    selection = np.asarray(result['selection'])
    fitted = np.sum(assets * selection[None, :], axis=1)
    relative_error = (fitted - target) / target
    result.update({
        'training_months': split,
        'holdout_months': holdout_months,
        'training_mape': float(np.mean(np.abs(relative_error[:split]))),
        'holdout_mape': float(np.mean(np.abs(relative_error[split:]))),
        'all_months_fitted': fitted.tolist(),
        'all_months_relative_error': relative_error.tolist(),
    })
    return result
