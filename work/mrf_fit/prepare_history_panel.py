import calendar
import collections
import csv
import datetime as dt
import json
from pathlib import Path

ROOT = Path('/Users/tianhaotiger/Documents/Codex/2026-11-09/zai')
OUT = ROOT / 'work/mrf_fit'
records = json.loads((ROOT / 'work/mrf_rebuild/export_data.json').read_text())['records']
long = json.loads((OUT / 'morningstar_history_long.json').read_text())
coverage = json.loads((OUT / 'morningstar_history_coverage.json').read_text())
share_long = [r for r in long if r['metric'] == 'share_class_net_assets']
(OUT / 'morningstar_share_history.json').write_text(json.dumps(share_long, ensure_ascii=False, indent=2))
observed = {(r['sec_id'], r['month']): r for r in share_long}
assert len(observed) == len(share_long)
assert all(r['is_calendar_month_end'] for r in long)

months = []
year, month = 2024, 1
while (year, month) <= (2026, 10):
    months.append(dt.date(year, month, calendar.monthrange(year, month)[1]).isoformat())
    year, month = (year + 1, 1) if month == 12 else (year, month + 1)

panel = []
for record in records:
    for date in months:
        point = observed.get((record['sec_id'], date[:7]))
        pre_inception = bool(record.get('inception_date') and date < record['inception_date'])
        state = 'observed' if point else 'pre_inception' if pre_inception else 'missing_after_inception'
        panel.append({
            'sec_id': record['sec_id'],
            'fund_id': record['fund_id'],
            'fund_name': record['fund_name'],
            'share_name': record['name'],
            'status_raw': record['status_raw'],
            'currency': record['currency'],
            'month': date[:7],
            'date': date,
            'inception_date': record['inception_date'],
            'availability': state,
            'amount_native_100m': point['amount_native_100m'] if point else None,
            'amount_native': point['amount_native'] if point else None,
            'structural_zero_before_inception': pre_inception and not point,
            'source_url': f"https://www.morningstar.cn/cn-api/v2/funds/{record['sec_id']}/sizes",
        })

by_month = []
active_ids = {r['sec_id'] for r in records if r['status_raw'] == 'Active'}
all_fund_ids = {r['fund_id'] for r in records if r['status_raw'] == 'Active'}
for date in months:
    rows = [r for r in panel if r['date'] == date and r['sec_id'] in active_ids]
    obs = [r for r in rows if r['availability'] == 'observed']
    covered_funds = {r['fund_id'] for r in obs}
    all_preinception_funds = [fid for fid in all_fund_ids if all(r['availability'] == 'pre_inception' for r in rows if r['fund_id'] == fid)]
    by_month.append({
        'month': date[:7],
        'date': date,
        'active_shares': len(rows),
        'observed_shares': len(obs),
        'observed_funds': len(covered_funds),
        'all_classes_pre_inception_fund_count': len(all_preinception_funds),
        'funds_without_observation_or_all_pre_inception': sorted(all_fund_ids - covered_funds - set(all_preinception_funds)),
        'missing_after_inception_shares': sum(r['availability'] == 'missing_after_inception' for r in rows),
        'pre_inception_shares': sum(r['availability'] == 'pre_inception' for r in rows),
    })

by_fund = collections.defaultdict(list)
for r in coverage:
    if r['status_raw'] == 'Active':
        by_fund[r['fund_id']].append(r)
missing_funds = []
for fid, rows in by_fund.items():
    if not any(r['share_observations_since_2024'] for r in rows):
        missing_funds.append({
            'fund_id': fid,
            'fund_name': rows[0]['fund_name'],
            'share_count': len(rows),
            'share_ids': [r['sec_id'] for r in rows],
            'last_share_dates': {r['sec_id']: r['last_share_date'] for r in rows},
            'first_inception_date': min(r['inception_date'] for r in rows),
            'reason': 'All active MRF share classes have no share-class assets observations dated 2024 or later',
        })

summary = {
    'query_date': '2026-11-09',
    'raw_response_count': 185,
    'raw_response_errors': 0,
    'all_history_share_observations': len(share_long),
    'all_history_whole_fund_observations': sum(r['metric'] == 'whole_fund_assets' for r in long),
    'active_share_count': len(active_ids),
    'active_fund_count': len(all_fund_ids),
    'active_shares_with_any_history': sum(r['share_observations'] > 0 for r in coverage if r['status_raw'] == 'Active'),
    'active_shares_with_history_since_2024': sum(r['share_observations_since_2024'] > 0 for r in coverage if r['status_raw'] == 'Active'),
    'active_funds_with_any_history_since_2024': len({r['fund_id'] for r in coverage if r['status_raw'] == 'Active' and r['share_observations_since_2024']}),
    'all_49_funds_simultaneously_observed_months_since_2024': [r['month'] for r in by_month if r['observed_funds'] == len(all_fund_ids)],
    'missing_funds_since_2024': missing_funds,
    'month_coverage': by_month,
    'unit': 'The source v values are in 100 million units of the share-class denomination currency. amount_native=v*100000000. No currency conversion applied.',
    'missing_data_policy': 'Missing-after-inception values remain null. Before-inception months are tagged separately and remain null, with structural-zero eligibility exposed. No fund-size replacement, interpolation or last-value carry-forward applied.',
    'historic_eligibility_limit': 'The universe is the current Morningstar MRF-tagged share classes. Historical MRF registration/sale eligibility dates were not provided by the sizes endpoint.',
}
(OUT / 'morningstar_history_panel.json').write_text(json.dumps(panel, ensure_ascii=False, indent=2))
(OUT / 'morningstar_history_summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2))
for name, data in [('morningstar_history_panel', panel), ('morningstar_history_month_coverage', by_month), ('morningstar_missing_funds', missing_funds)]:
    with (OUT / f'{name}.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(data[0]))
        writer.writeheader()
        writer.writerows(data)
print(json.dumps({k: v for k, v in summary.items() if k not in ('missing_funds_since_2024', 'month_coverage')}, ensure_ascii=False))
