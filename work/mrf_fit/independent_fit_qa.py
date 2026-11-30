import calendar
import collections
import datetime as dt
import json
import math
import re
from decimal import Decimal
from pathlib import Path

import openpyxl
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
result = json.loads((ROOT / 'fit_results.json').read_text())
meta = json.loads((ROOT.parent / 'mrf_rebuild/export_data.json').read_text())
active = [r for r in meta['records'] if r['status_raw'] == 'Active']
monthly = {}
for line in (ROOT / 'safe_202609.txt').read_text().splitlines():
    match = re.match(r'^\s*(\d{4})\.(\d{2})\.(\d{2})\s+([\d,]+\.\d+)\s+([\d,]+\.\d+)\s+([\d,]+\.\d+)', line)
    if match:
        month = match[1] + '-' + match[2]
        monthly[month] = Decimal(match[6].replace(',', '')) / Decimal(10000)
assert len(monthly) == 129

currency_columns = {'USD': 1, 'EUR': 2, 'HKD': 4, 'AUD': 6, 'CAD': 10}
daily = {}
book = openpyxl.load_workbook(ROOT / 'fx_safe_history_1994_2025.xlsx', read_only=True, data_only=True)
for row in book.worksheets[0].iter_rows(min_row=2, values_only=True):
    if row[0] and re.fullmatch(r'20(?:24|25)-\d{2}-\d{2}', str(row[0])):
        daily[str(row[0])] = {cur: Decimal(str(row[col])) / 100 for cur, col in currency_columns.items()}
soup = BeautifulSoup((ROOT / 'fx_safe_2026_query.html').read_text(), 'html.parser')
for tr in soup.select('tr'):
    cells = [c.get_text(' ', strip=True) for c in tr.find_all(['td', 'th'], recursive=False)]
    if len(cells) >= 11 and re.fullmatch(r'2026-\d{2}-\d{2}', cells[0]):
        daily[cells[0]] = {cur: Decimal(cells[col]) / 100 for cur, col in currency_columns.items()}
rates = {}
for month in result['months']:
    dates = [date for date in daily if date.startswith(month)]
    last = max(dates)
    rates[month] = {**daily[last], 'CNY': Decimal(1), 'CNH': Decimal(1)}
    for cur, rate in rates[month].items():
        match = next(r for r in result['fx'] if r['month'] == month and r['currency'] == cur)
        assert math.isclose(float(rate), match['cny_per_unit'], abs_tol=1e-12)
        if cur not in ('CNY', 'CNH'):
            assert match['fx_date'] == last

raw_by_share = {}
for share in active:
    response = json.loads((ROOT / 'morningstar_sizes' / (share['sec_id'] + '.json')).read_text(), parse_float=Decimal)
    observations = {}
    for point in response['data'].get('fundClassSizes', []):
        if point.get('v') is None:
            continue
        date = point['k']
        parsed = dt.date.fromisoformat(date)
        assert parsed.day == calendar.monthrange(parsed.year, parsed.month)[1]
        assert date[:7] not in observations
        observations[date[:7]] = Decimal(str(point['v']))
    raw_by_share[share['sec_id']] = observations

raw_panel = {}
missing_after_inception = 0
structural_zeros = 0
for share in active:
    for month in result['months']:
        observation = raw_by_share[share['sec_id']].get(month)
        date = month + '-' + str(calendar.monthrange(int(month[:4]), int(month[5:]))[1])
        if observation is not None:
            state = 'observed'
            amount = observation * rates[month][share['currency']]
        elif share['inception_date'] and date < share['inception_date'][:10]:
            state = 'pre_inception'
            amount = Decimal(0)
            structural_zeros += 1
        else:
            state = 'missing_after_inception'
            amount = None
            missing_after_inception += 1
        raw_panel[(share['sec_id'], month)] = {'state': state, 'amount': amount}
for cell in result['panel']:
    independent = raw_panel[(cell['sec_id'], cell['month'])]
    assert cell['availability'] == independent['state']
    if independent['amount'] is None:
        assert cell['amount_cny_100m'] is None
    else:
        assert math.isclose(float(independent['amount']), cell['amount_cny_100m'], rel_tol=1e-12, abs_tol=1e-10)

qa_windows = []
for window in result['windows']:
    months = [m for m in result['months'] if window['start'] <= m <= window['end']]
    eligible = []
    for share in active:
        cells = [raw_panel[(share['sec_id'], month)] for month in months]
        if all(c['amount'] is not None for c in cells) and any(c['state'] == 'observed' for c in cells):
            eligible.append(share)
    assert {r['sec_id'] for r in eligible} == set(window['eligible_ids'])
    assert len(window['result']['selection']) == len(eligible)
    assert set(window['result']['selection']) == {1}
    groups = collections.Counter(r['fund_id'] for r in eligible)
    assert len(groups) == window['fund_count']
    assert min(groups.values()) >= 1
    assert len(groups) < 49 and not window['full_49_coverage']
    rows = []
    for month in months:
        subtotal = sum((raw_panel[(share['sec_id'], month)]['amount'] for share in eligible), Decimal(0))
        cnh = sum((raw_panel[(share['sec_id'], month)]['amount'] for share in eligible if share['currency'] == 'CNH'), Decimal(0))
        assert subtotal < monthly[month]
        row = next(row for row in window['monthly'] if row['month'] == month)
        assert math.isclose(float(subtotal), row['total'], rel_tol=1e-12, abs_tol=1e-9)
        assert math.isclose(float(monthly[month]), row['target'], rel_tol=1e-12, abs_tol=1e-9)
        assert math.isclose(float(subtotal + Decimal('.02') * cnh), row['cnh_plus_2pct_total'], abs_tol=1e-9)
        assert subtotal + Decimal('.02') * cnh < monthly[month]
        rows.append({'month': month, 'total': float(subtotal), 'target': float(monthly[month]), 'relative_error': float(subtotal / monthly[month] - 1)})
    mape = sum(abs(r['relative_error']) for r in rows) / len(rows)
    assert math.isclose(mape, window['result']['mape'], abs_tol=1e-12)
    qa_windows.append({'key': window['key'], 'funds': len(groups), 'shares': len(eligible), 'months': len(months), 'all_months_below_target': True, 'cnh_plus_2pct_all_months_below_target': True, 'independent_mape': mape, 'latest': rows[-1]})

validation_inconsistencies = []
for window in result['windows']:
    validation = window.get('validation')
    if validation:
        for row, value in zip(window['monthly'], validation['all_months_fitted']):
            if not math.isclose(row['total'], value, abs_tol=1e-9):
                validation_inconsistencies.append({'window': window['key'], 'month': row['month'], 'fixed_all_selected_total': row['total'], 'validation_array_total': value})

report = {
    'source_checks': {'safe_months_parsed_directly_from_official_pdf_text': len(monthly), 'rates_rebuilt_from_original_excel_and_2026_html': True, 'raw_share_series_files_recomputed': len(active), 'panel_cells_verified': len(raw_panel), 'missing_after_inception_preserved': missing_after_inception, 'documented_pre_inception_zeros': structural_zeros},
    'windows': qa_windows,
    'all_49_constraint_satisfied': False,
    'primary_uncovered_funds': 49 - qa_windows[0]['funds'],
    'mathematical_optimality': 'Every class asset value is nonnegative and the all-class total remains below SAFE in every included month. Consequently each positive-contribution class reduces both absolute and relative L1 error when added. All-inclusion is globally optimal within each observed subset. It does not repair missing funds.',
    'inappropriate_missing_to_zero_found': False,
    'cnh_assumption': 'CNH/CNY is set to nominal 1:1, not an observed exchange rate. The disclosed +/-2% sensitivity does not alter the below-target conclusion.',
    'validation_array_inconsistencies': validation_inconsistencies,
}
(ROOT / 'independent_fit_qa.json').write_text(json.dumps(report, ensure_ascii=False, indent=2))
print(json.dumps(report, ensure_ascii=False, indent=2))
