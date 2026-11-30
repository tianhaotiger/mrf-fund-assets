import collections
import datetime
import json
import math
from pathlib import Path

import numpy as np
from fit_binary import solve_fixed_binary, temporal_validation

ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / name).read_text())


meta = json.loads((ROOT.parent / 'mrf_rebuild/export_data.json').read_text())
shares = [r for r in meta['records'] if r['status_raw'] == 'Active']
history = read('morningstar_share_history.json')
observations = {(r['sec_id'], r['month']): r for r in history}
safe = [r for r in read('safe_monthly.json') if r['month'] >= '2024-01']
months = [r['month'] for r in safe]
month_ends = {r['month']: r['month_end'] for r in safe}
targets = {r['month']: r['target_cny_100m'] for r in safe}
source_fx = read('fx_monthly.json')
model_fx = []
for r in source_fx:
    r = dict(r)
    if r['currency'] == 'CNH' and r['cny_per_unit'] is None:
        r.update({
            'cny_per_unit': 1.0,
            'method': '建模假设，离岸人民币按人民币名义金额1:1列示，未作为实际兑换汇率',
            'is_assumption': True,
        })
    else:
        r['is_assumption'] = False
    model_fx.append(r)
fx = {(r['month'], r['currency']): r for r in model_fx}
assert len(months) == 33 and len(shares) == 180

funds = collections.defaultdict(list)
for r in shares:
    funds[r['fund_id']].append(r)
all_fund_ids = sorted(funds)

panel = []
by_share = {}
for r in shares:
    values = []
    for month in months:
        obs = observations.get((r['sec_id'], month))
        rate = fx[(month, r['currency'])]['cny_per_unit']
        if obs:
            amount = obs['amount_native_100m']
            availability = 'observed'
        elif r['inception_date'] and month_ends[month] < r['inception_date'][:10]:
            amount = 0.0
            availability = 'pre_inception'
        else:
            amount = None
            availability = 'missing_after_inception'
        value = None if amount is None else amount * rate
        cell = {
            'sec_id': r['sec_id'], 'fund_id': r['fund_id'], 'month': month,
            'currency': r['currency'], 'amount_native_100m': amount,
            'cny_per_unit': rate, 'amount_cny_100m': value,
            'availability': availability,
            'fx_date': fx[(month, r['currency'])]['fx_date'],
        }
        panel.append(cell)
        values.append(cell)
    by_share[r['sec_id']] = values


def window(start, key, holdout):
    selected_months = [m for m in months if m >= start]
    indices = [months.index(m) for m in selected_months]
    eligible = []
    for r in shares:
        cells = [by_share[r['sec_id']][i] for i in indices]
        if all(c['amount_cny_100m'] is not None for c in cells) and any(c['availability'] == 'observed' for c in cells):
            eligible.append(r)
    assets = np.asarray([[by_share[r['sec_id']][i]['amount_cny_100m'] for r in eligible] for i in indices])
    target = np.asarray([targets[m] for m in selected_months])
    expected = sorted({r['fund_id'] for r in eligible})
    full_coverage_rejected = False
    try:
        solve_fixed_binary(assets, target, [r['fund_id'] for r in eligible], expected_funds=all_fund_ids)
    except ValueError as exc:
        full_coverage_rejected = 'no fully observed eligible class' in str(exc)
    assert full_coverage_rejected
    result = solve_fixed_binary(assets, target, [r['fund_id'] for r in eligible], expected_funds=expected)
    total_all = assets.sum(axis=1)
    assert np.all(total_all < target)
    all_selection = np.ones(len(eligible), dtype=int)
    all_mape = float(np.mean(np.abs(total_all - target) / target))
    assert math.isclose(result['mape'], all_mape, rel_tol=1e-7, abs_tol=1e-8)
    # All nonnegative classes can be included because every all-class total is below its target.
    # Keeping all eligible classes also retains any zero-contribution ties transparently.
    result['selection'] = all_selection.tolist()
    result['selected_count'] = len(eligible)
    result['fitted'] = total_all.tolist()
    result['mape'] = all_mape
    result['relative_error'] = ((total_all - target) / target).tolist()
    if holdout:
        validation = temporal_validation(assets, target, [r['fund_id'] for r in eligible], holdout, expected_funds=expected)
        # A class first issued in the holdout can tie at zero during training.
        # The all-class tie-break is fixed before reading held-out target errors.
        validation.update({
            'selection': all_selection.tolist(),
            'selected_count': len(eligible),
            'all_months_fitted': total_all.tolist(),
            'all_months_relative_error': ((total_all - target) / target).tolist(),
            'training_mape': float(np.mean((target[:-holdout] - total_all[:-holdout]) / target[:-holdout])),
            'holdout_mape': float(np.mean((target[-holdout:] - total_all[-holdout:]) / target[-holdout:])),
            'tie_break': '在训练期零贡献的可用类别同样全部纳入，规则独立于留出期目标误差',
        })
    else:
        validation = None
    monthly = []
    for j, month in enumerate(selected_months):
        cnh = sum(assets[j, k] for k, r in enumerate(eligible) if r['currency'] == 'CNH')
        monthly.append({
            'month': month, 'target': float(target[j]), 'total': float(total_all[j]),
            'difference': float(total_all[j] - target[j]),
            'relative_error': float((total_all[j] - target[j]) / target[j]),
            'cnh_minus_2pct_total': float(total_all[j] - 0.02 * cnh),
            'cnh_plus_2pct_total': float(total_all[j] + 0.02 * cnh),
            'holdout': bool(holdout and j >= len(selected_months) - holdout),
        })
    return {
        'key': key, 'start': start, 'end': selected_months[-1],
        'months': len(selected_months), 'fund_count': len(expected), 'share_count': len(eligible),
        'fund_ids': expected, 'eligible_ids': [r['sec_id'] for r in eligible],
        'missing_fund_ids': sorted(set(all_fund_ids) - set(expected)),
        'full_49_coverage': False, 'all_class_total_below_target_every_month': True,
        'result': result, 'validation': validation, 'monthly': monthly,
        'minimum_coverage_ratio': float(np.min(total_all / target)),
        'maximum_coverage_ratio': float(np.max(total_all / target)),
        'rmse': float(np.sqrt(np.mean((total_all - target) ** 2))),
    }


windows = [window('2025-03', 'main', 6), window('2024-01', 'long', 6), window('2026-04', 'recent', 0)]
window_map = {r['key']: r for r in windows}
assert [(r['share_count'], r['fund_count']) for r in windows] == [(98, 22), (84, 17), (100, 23)]
monthly = []
for month in months:
    observed = [r for r in panel if r['month'] == month and r['availability'] == 'observed']
    selected = {w['key']: next((r for r in w['monthly'] if r['month'] == month), None) for w in windows}
    monthly.append({
        'month': month, 'target': targets[month],
        'observed_share_count': len(observed), 'observed_fund_count': len({r['fund_id'] for r in observed}),
        'observed_subtotal': sum(r['amount_cny_100m'] for r in observed),
        'main': selected['main'], 'long': selected['long'], 'recent': selected['recent'],
        'source_url': next(r['source_url'] for r in safe if r['month'] == month),
    })

for r in shares:
    cells = by_share[r['sec_id']]
    r['observed_months'] = sum(c['availability'] == 'observed' for c in cells)
    r['pre_inception_months'] = sum(c['availability'] == 'pre_inception' for c in cells)
    r['unknown_months'] = sum(c['availability'] == 'missing_after_inception' for c in cells)
    r['first_history_date'] = min((o['date'] for o in history if o['sec_id'] == r['sec_id']), default=None)
    r['last_history_date'] = max((o['date'] for o in history if o['sec_id'] == r['sec_id']), default=None)
    r['selection_main'] = int(r['sec_id'] in window_map['main']['eligible_ids'])
    r['selection_long'] = int(r['sec_id'] in window_map['long']['eligible_ids'])
    r['selection_recent'] = int(r['sec_id'] in window_map['recent']['eligible_ids'])
    r['window_reason'] = '窗口内完整披露，纳入可计算部分' if r['selection_main'] else (
        '2026年9月后成立，拟合期间未发行' if r['inception_date'] > '2026-09-30' else
        '窗口内存在发行后缺失月份' if r['observed_months'] else '2024年以来份额规模未披露')
shares.sort(key=lambda r: (r['fund_name'], r['name'], r['sec_id']))
fund_records = []
for fid, rows in sorted(funds.items(), key=lambda item: item[1][0]['fund_name']):
    main_count = sum(r['selection_main'] for r in rows)
    future = all(r['inception_date'] > '2026-09-30' for r in rows)
    fund_records.append({
        'fund_id': fid, 'name': rows[0]['fund_name'], 'class_count': len(rows),
        'main_selected': main_count, 'long_selected': sum(r['selection_long'] for r in rows),
        'recent_selected': sum(r['selection_recent'] for r in rows),
        'coverage': '有完整份额历史' if main_count else '拟合期间未发行' if future else '缺完整份额历史',
        'sec_ids': [r['sec_id'] for r in rows],
    })

output = {
    'query_date': '2026-11-09', 'months': months,
    'universe_funds': 49, 'universe_shares': 180,
    'primary_window_rule': '至少18个完整月份，先最大化连续披露基金数，再取最长窗口。未按拟合误差选窗口。',
    'full_49_problem_computable': False,
    'windows': windows, 'monthly': monthly, 'shares': shares, 'funds': fund_records,
    'panel': panel, 'fx': model_fx,
    'limitations': [
        '每产品至少1份额的全49只问题缺少完整历史规模，当前无法计算满足该约束的完整组合。',
        '主组合仅覆盖22只产品的98个份额。所有这些份额纳入后，各月仍低于参考序列，删减正规模份额会扩大差额。',
        'SAFE为累计跨境净汇出，份额净资产包含收益、分红及汇率等影响，不能据拟合确认实际内地保有资产或份额归属。',
        'CNH采用人民币名义金额1:1假设，另列±2%折算敏感性。其他外币采用SAFE月末最后公布日中间价。',
        '缺失保持n.a.，发行前为结构性零。未用基金整体规模代入份额规模。',
        '候选池为2026-11-09当前晨星MRF存续份额回溯，历史注册和注销范围可能不同。',
        'SAFE原表2025年1月大幅增加已核对原文并原样保留，未取得专门调整说明。',
    ],
}
(ROOT / 'fit_results.json').write_text(json.dumps(output, ensure_ascii=False, indent=2))
(ROOT / 'fx_model.json').write_text(json.dumps(model_fx, ensure_ascii=False, indent=2))
summary = {
    'windows': [{
        'key': w['key'], 'start': w['start'], 'months': w['months'], 'funds': w['fund_count'],
        'shares': w['share_count'], 'mape': w['result']['mape'], 'latest': w['monthly'][-1],
        'training_mape': w['validation']['training_mape'] if w['validation'] else None,
        'holdout_mape': w['validation']['holdout_mape'] if w['validation'] else None,
        'solver_gap': w['result']['mip_gap'],
    } for w in windows],
    'primary_missing_funds': [r for r in fund_records if not r['main_selected']],
}
(ROOT / 'fit_summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2))
print(json.dumps(summary['windows'], ensure_ascii=False, indent=2))
