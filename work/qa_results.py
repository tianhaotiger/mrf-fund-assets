import collections
import datetime
import json
import math
import pathlib
import re

ROOT = pathlib.Path('/Users/tianhaotiger/Documents/Codex/2026-11-09/zai/work')
FILES = ['jpm_hsbc_results.json', 'amundi_bea_boc_results.json', 'other_results.json']
original = json.loads((ROOT / 'input_rows.json').read_text())
by_code = {r['code']: r for r in original}
all_rows = []
for filename in FILES:
    for row in json.loads((ROOT / filename).read_text()):
        all_rows.append({**row, 'result_file': filename})

def response(filename):
    data = json.loads((ROOT / filename).read_text())
    if data.get('structuredContent'):
        return data['structuredContent']
    for content in data.get('content', []):
        if content.get('type') == 'text':
            try:
                return json.loads(content['text'])
            except json.JSONDecodeError:
                continue
    return data

def index_files(filenames):
    index = {}
    for filename in filenames:
        for investment_id, investment in response(filename).get('result', {}).items():
            index[investment_id] = {
                point['datapointId']: point for point in investment.get('values', [])
            }
    return index

indexes = {
    'jpm_hsbc_results.json': (
        index_files([f'jpm_hsbc_raw_data{i}.json' for i in range(3)]),
        index_files([f'jpm_hsbc_raw_original{i}.json' for i in range(3)]),
    ),
    'amundi_bea_boc_results.json': (
        index_files(['amundi_bea_boc_raw_data_cny.json']),
        index_files(['amundi_bea_boc_raw_data_native.json']),
    ),
    'other_results.json': (
        index_files(['other_raw_data_cny.json', 'other_raw_csop_data_0.json']),
        index_files(['other_raw_data_base.json', 'other_raw_csop_data_1.json']),
    ),
}

errors = []
warnings = []
counts = collections.Counter(r['code'] for r in all_rows)
missing = sorted(set(by_code) - set(counts))
extra = sorted(set(counts) - set(by_code))
duplicates = {code: count for code, count in counts.items() if count != 1}
ids = [r['morningstar_id'] for r in all_rows if r.get('morningstar_id')]
duplicate_ids = {key: value for key, value in collections.Counter(ids).items() if value > 1}
if missing or extra or duplicates or duplicate_ids:
    errors.append({'coverage': {'missing': missing, 'extra': extra, 'duplicate_codes': duplicates, 'duplicate_ids': duplicate_ids}})

lookup_ids = set()
for path in ROOT.glob('*raw*lookup*.json'):
    for matches in response(path.name).get('investments', {}).values():
        lookup_ids.update(m.get('morningstar_id') for m in matches if m.get('morningstar_id'))
unverified_lookup_ids = sorted(set(ids) - lookup_ids)
if unverified_lookup_ids:
    errors.append({'ids_without_lookup_provenance': unverified_lookup_ids})

net_date_counts = collections.Counter()
currency_rates = collections.defaultdict(list)
currency_date_rates = collections.defaultdict(list)
historical = []
all_date_matches = 0
native_value_matches = 0
cny_value_matches = 0
same_date_exceeds = []
same_date_count = 0
name_conflicts = []

for row in sorted(all_rows, key=lambda r: r['row']):
    code = row['code']
    source = by_code[code]
    if row['row'] != source['row'] or row['name'] != source['name']:
        errors.append({'code': code, 'issue': 'Input row or name mismatch'})
    investment_id = row.get('morningstar_id')
    if not investment_id:
        if row.get('net_assets_cny') is not None:
            errors.append({'code': code, 'issue': 'Value without matched investment ID'})
        continue
    cny_index, native_index = indexes[row['result_file']]
    cny = cny_index.get(investment_id, {})
    native = native_index.get(investment_id, {})
    currency = row.get('base_currency') or row.get('morningstar_currency')
    expected_currency = source['currency']
    if expected_currency == 'CNY':
        currency_ok = currency in ('CNY', 'CNH')
    else:
        currency_ok = expected_currency == currency
    if not currency_ok:
        errors.append({'code': code, 'issue': 'Currency mismatch', 'expected': expected_currency, 'actual': currency})
    matched = row.get('matched_name') or ''
    explicit_acc = bool(re.search(r'\bacc\b|acc(?=rmb|usd|hkd|cny|cnh)', matched, re.I))
    explicit_dis = bool(re.search(r'\bdis\b|\binc\b|mth|mdis|\bdm\b|\bicn\b', matched, re.I))
    original_acc = '累积' in row['name'] or '累计' in row['name']
    original_dis = '派息' in row['name'] or '月派' in row['name']
    if (original_acc and explicit_dis and not explicit_acc) or (original_dis and explicit_acc and not explicit_dis):
        name_conflicts.append({'code': code, 'original': row['name'], 'matched': matched})
    net = row.get('net_assets_cny')
    if net is None:
        if cny.get('OS013', {}).get('value') is not None:
            errors.append({'code': code, 'issue': 'Raw CNY net assets omitted from results'})
        continue
    if not math.isfinite(net) or net < 0:
        errors.append({'code': code, 'issue': 'Non-finite or negative net assets'})
    date = row.get('net_assets_date')
    raw_cny = cny.get('OS013', {}).get('value')
    raw_native = native.get('OS013', {}).get('value')
    reported_native = row.get('net_assets_original', row.get('net_assets_native'))
    if raw_cny is None or not math.isclose(net, float(raw_cny), rel_tol=1e-12, abs_tol=0.00001):
        errors.append({'code': code, 'issue': 'CNY value differs from raw OS013', 'value': net, 'raw': raw_cny})
    else:
        cny_value_matches += 1
    if raw_native is None or reported_native is None or not math.isclose(reported_native, float(raw_native), rel_tol=1e-12, abs_tol=0.00001):
        errors.append({'code': code, 'issue': 'Original currency value differs from raw OS013', 'value': reported_native, 'raw': raw_native})
    else:
        native_value_matches += 1
    cny_date = cny.get('OF00S', {}).get('value')
    native_date = native.get('OF00S', {}).get('value')
    if date != cny_date or date != native_date:
        errors.append({'code': code, 'issue': 'Date mismatch', 'output': date, 'cny': cny_date, 'native': native_date})
    else:
        all_date_matches += 1
    if not date:
        errors.append({'code': code, 'issue': 'Net assets without date'})
        continue
    net_date_counts[date] += 1
    days = (datetime.date(2026, 11, 9) - datetime.date.fromisoformat(date)).days
    if days < 0:
        errors.append({'code': code, 'issue': 'Future net assets date', 'date': date})
    if date < '2026-09-30':
        historical.append({'code': code, 'name': row['name'], 'morningstar_id': investment_id, 'date': date, 'age_days': days, 'native_value': reported_native, 'currency': currency, 'cny_value': net, 'raw_dates_confirmed': cny_date == native_date == date})
    if reported_native:
        rate = net / reported_native
        currency_rates[currency].append(rate)
        currency_date_rates[(currency, date)].append(rate)
        if currency == 'CNY' and not math.isclose(rate, 1, abs_tol=1e-10):
            errors.append({'code': code, 'issue': 'CNY to CNY rate not one', 'rate': rate})
        if currency == 'CNH' and not (0.95 < rate < 1.05):
            errors.append({'code': code, 'issue': 'CNH conversion rate outside plausibility check', 'rate': rate})
        if currency in ['USD', 'HKD', 'AUD'] and rate <= 0:
            errors.append({'code': code, 'issue': 'Non-positive conversion rate', 'rate': rate})
    if 'net_assets_cny_yi' in row and not math.isclose(row['net_assets_cny_yi'], net / 1e8, rel_tol=1e-12):
        errors.append({'code': code, 'issue': 'RMB 100 million conversion mismatch'})
    fund = row.get('fund_size_cny')
    if fund is not None and date == row.get('fund_size_date'):
        same_date_count += 1
        if net > fund + max(10, abs(fund) * 1e-8):
            same_date_exceeds.append({'code': code, 'net_assets_cny': net, 'fund_size_cny': fund, 'date': date})

resolved_name_flags = []
for flagged in name_conflicts:
    if flagged['code'] in ['968024.OF', '968177.OF', '968179.OF', '968180.OF']:
        resolved_name_flags.append({**flagged, 'resolution': 'Inc belongs to the fund name. 968024 ends in HAcc. HSBC BC and BCO are the matching accumulation share-class labels returned by the exact sales-code lookup.'})
    else:
        warnings.append({'possible_name_conflict_for_manual_review': flagged})
if same_date_exceeds:
    errors.append({'same_date_share_assets_exceed_fund': same_date_exceeds})

summary = {
    'query_date': '2026-11-09',
    'input_rows': len(original),
    'result_rows': len(all_rows),
    'matched_rows': len(ids),
    'unique_morningstar_ids': len(set(ids)),
    'unmatched_rows': len(all_rows) - len(ids),
    'share_class_net_assets_present': sum(r.get('net_assets_cny') is not None for r in all_rows),
    'matched_without_share_assets': sum(bool(r.get('morningstar_id')) and r.get('net_assets_cny') is None for r in all_rows),
    'share_class_assets_dated_2026q3_or_later': sum(value for date, value in net_date_counts.items() if date >= '2026-09-30'),
    'share_class_assets_before_2026q3': len(historical),
    'dates': dict(sorted(net_date_counts.items())),
    'cny_values_compared_to_raw': cny_value_matches,
    'native_values_compared_to_raw': native_value_matches,
    'native_and_cny_dates_agree': all_date_matches,
    'same_date_share_and_fund_comparisons': same_date_count,
    'same_date_exceeds_count': len(same_date_exceeds),
    'currency_conversion_ratios': {currency: {'count': len(values), 'minimum': min(values), 'maximum': max(values)} for currency, values in currency_rates.items()},
    'same_currency_date_rate_groups': {currency + ' ' + date: {'count': len(values), 'minimum': min(values), 'maximum': max(values), 'relative_spread': max(values) / min(values) - 1} for (currency, date), values in currency_date_rates.items()},
    'manually_resolved_name_flags': resolved_name_flags,
    'historical_rows': historical,
    'errors': errors,
    'warnings': warnings,
    'scope_notes': ['All result rows compared to original input identifiers and row positions.', 'CNY and native OS013 values and OF00S dates compared to saved raw Morningstar responses.', 'No external exchange rates were substituted.', 'Different share-asset and total-fund dates were excluded from the same-date magnitude comparison.'],
}
(ROOT / 'qa_summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2))
print(json.dumps({key: value for key, value in summary.items() if key != 'historical_rows'}, ensure_ascii=False, indent=2))
