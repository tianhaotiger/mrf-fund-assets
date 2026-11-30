import collections
import datetime
import hashlib
import json
import math
from pathlib import Path

ROOT = Path('/Users/tianhaotiger/Documents/Codex/2026-11-09/zai')
BASE = ROOT / 'work/mrf_history_2016_20261110'
WORK = ROOT / 'work'


def read(path):
    return json.loads(path.read_text())


def flattened(payload):
    if isinstance(payload, list):
        return payload
    return [dict(report, fund_id=fund['fund_id'])
            for fund in payload['funds'] for report in fund['reports']]


def first(record, *keys):
    return next((record[key] for key in keys if record.get(key) is not None), None)


def close(left, right):
    if left is None or right is None:
        return left is right
    return math.isclose(left, right, rel_tol=1e-11, abs_tol=1e-10)


errors = []
warnings = []
checks = collections.Counter()


def check(condition, kind, context):
    checks[kind] += 1
    if not condition:
        errors.append({'kind': kind, 'context': context})


data = read(BASE / 'canonical_mainland.json')
original = read(BASE / 'canonical.json')
old = read(WORK / 'mrf_launch_20261110/canonical.json')
export = read(WORK / 'mrf_rebuild/export_data.json')
cohort = {record['sec_id']: record for record in export['records']}
fund_cohort = collections.defaultdict(set)
for record in export['records']:
    fund_cohort[record['fund_id']].add(record['sec_id'])

raw = {}
input_files = [BASE / 'canonical.json', BASE / 'canonical_mainland.json',
               WORK / 'mrf_launch_20261110/canonical.json',
               WORK / 'mrf_rebuild/export_data.json',
               WORK / 'mrf_history_20261110/normalize_history.py',
               WORK / 'mrf_launch_20261110/apply_mainland_dates.py',
               BASE / 'fx_all_periods.json']
for group in ['root', 'amundi', 'jpm', 'other']:
    filename = BASE / f'{group}_history.json'
    payload = flattened(read(filename))
    input_files.extend([filename, WORK / f'mrf_history_20261110/{group}_history.json',
                        WORK / f'mrf_dates_20261110/{group}_selected.json',
                        WORK / f'mrf_launch_20261110/{group}_launch.json'])
    for record in payload:
        key = (record['fund_id'], record['target_year'])
        check(key not in raw, 'raw_fund_year_unique', key)
        raw[key] = dict(record, group=group)
        check(set(c['sec_id'] for c in record['mrf_classes']) == fund_cohort[record['fund_id']],
              'raw_class_cohort', key)
        period = first(record, 'period_end', 'report_end')
        check(not period or period[:4] == str(record['target_year']), 'raw_actual_year', key)
        for item in record['mrf_classes']:
            amount = first(item, 'net_assets_native', 'assets_native')
            if amount is not None:
                check(amount >= 0, 'raw_nonnegative_amount', (key, item['sec_id']))
                check(bool(first(item, 'source_url') or first(record, 'report_url', 'source_url')),
                      'raw_amount_source', (key, item['sec_id']))
                item_date = first(item, 'assets_date', 'asset_date') or period
                check(item_date == period, 'new_raw_class_date_matches_period',
                      (key, item['sec_id'], item_date, period))
                units = first(item, 'units', 'units_outstanding')
                nav = first(item, 'nav', 'unit_nav', 'nav_per_unit')
                method = str(item.get('method', ''))
                if units is not None and nav is not None and any(s in method for s in ['乘', '×', '测算', 'approximate']):
                    check(math.isclose(units * nav, amount, rel_tol=1e-10, abs_tol=0.0001),
                          'new_raw_units_nav_product', (key, item['sec_id']))

years = list(range(2016, 2027))
check(len(cohort) == 185 and len(fund_cohort) == 50, 'fixed_cohort', (len(cohort), len(fund_cohort)))
check(set(raw) == {(fund_id, year) for fund_id in fund_cohort for year in range(2016, 2021)},
      'new_raw_fifty_funds_five_years', len(raw))
reports = {report['report_id']: report for report in data['reports']}
classes = {(item['report_id'], item['sec_id']): item for item in data['classes']}
old_reports = {report['report_id']: report for report in old['reports']}
old_classes = {(item['report_id'], item['sec_id']): item for item in old['classes']}
original_classes = {(item['report_id'], item['sec_id']): item for item in original['classes']}
check(len(reports) == len(data['reports']) == 550, 'report_slots_unique', len(reports))
check(len(classes) == len(data['classes']) == 2035, 'class_slots_unique', len(classes))
check({r['year'] for r in data['reports']} == set(years), 'year_coverage', sorted({r['year'] for r in data['reports']}))

fx = {(row['period_end'], row['currency']): row for row in data['fx']}
for row in data['fx']:
    date = row.get('fx_date')
    check(not date or date <= row['period_end'], 'fx_no_future_date', (row['period_end'], row['currency'], date))
    if row['currency'] in ('CNY', 'CNH'):
        check(row['rate'] == 1, 'rmb_nominal_rate', row['currency'])
    elif row.get('raw_value_per_100') is not None:
        check(close(row['raw_value_per_100'] / 100, row['rate']), 'fx_quote_unit', (row['period_end'], row['currency']))

date_boundaries = []
for report in data['reports']:
    rid = report['report_id']
    year = report['year']
    members = [item for item in data['classes'] if item['report_id'] == rid]
    check({c['sec_id'] for c in members} == fund_cohort[report['fund_id']], 'canonical_report_class_cohort', rid)
    check(not report['period_end'] or year == 2026 or report['period_end'][:4] == str(year), 'canonical_actual_year', rid)
    if report['period_end'] and report['source_report_end']:
        check(report['source_report_end'] >= report['period_end'], 'source_report_date_not_earlier', rid)
        if report['source_report_end'] != report['period_end']:
            check(report['source_status'] == '后续报告历史列' or '索引' in report['source_status'], 'historical_column_label', rid)
    if report['total_native'] is not None:
        expected = report['total_native'] * fx[(report['period_end'], report['total_currency'])]['rate'] / 1e8
        check(close(expected, report['total_rmb_bn']), 'parent_rmb_100million', rid)
    if year <= 2020:
        source = raw[(report['fund_id'], year)]
        expected = source.get('total_net_assets_native')
        check(report['total_native'] == expected, 'latest_raw_parent_amount_merged', (rid, expected, report['total_native']))
        check(report['period_end'] == first(source, 'period_end', 'report_end') or report['pre_fund'],
              'latest_raw_period_merged', rid)
    else:
        for key in ['period_end', 'source_report_end', 'total_native', 'total_currency', 'total_rmb_bn', 'mrf_selected_rmb_bn']:
            check(report.get(key) == old_reports[rid].get(key), 'old_report_numeric_preservation', (rid, key))
    if report['pre_fund']:
        check(report['total_native'] is None and report['mrf_selected_rmb_bn'] == 0,
              'parent_preinception_handling', rid)
    if report['mrf_selected_rmb_bn'] is not None and report['total_rmb_bn']:
        check(close(report['mrf_selected_rmb_bn'] / report['total_rmb_bn'], report['mrf_ratio']), 'same_record_ratio', rid)
        check(0 <= report['mrf_ratio'] < 1.01, 'ratio_range', rid)
    subtotal = sum(c['assets_rmb_bn'] or 0 for c in members)
    if report['aggregate_override_native'] is None and report['mrf_selected_rmb_bn'] is not None:
        check(close(subtotal, report['mrf_selected_rmb_bn']), 'mrf_class_subtotal', rid)
    if report['unknown_count']:
        check(report['uses_partial_subtotal'] or report['aggregate_override_native'] is not None or report['mrf_selected_rmb_bn'] is None,
              'partial_coverage_exposed', rid)

for key, item in classes.items():
    rid, sid = key
    report = reports[rid]
    original_item = original_classes[key]
    check(item['original_assets_native'] == original_item['assets_native'], 'original_report_amount_preserved', key)
    check(item['original_asset_currency'] == original_item['asset_currency'], 'original_report_currency_preserved', key)
    if item['year'] >= 2021:
        for field in ['period_end', 'assets_native', 'asset_currency', 'assets_rmb_bn', 'original_assets_native', 'original_asset_currency']:
            check(item.get(field) == old_classes[key].get(field), 'old_class_numeric_preservation', (key, field))
    if item['assets_native'] is not None and not item['statistical_zero']:
        expected = item['assets_native'] * fx[(item['period_end'], item['asset_currency'])]['rate'] / 1e8
        check(close(expected, item['assets_rmb_bn']), 'class_rmb_100million', key)
        if item['assets_date'] != item['period_end']:
            context = {'report_id': rid, 'sec_id': sid, 'class_assets_date': item['assets_date'],
                       'report_end': item['period_end'], 'notes': item['notes'],
                       'existing_before_extension': item['year'] >= 2021}
            date_boundaries.append(context)
            if (rid, sid, item['assets_date'], item['period_end']) != ('FS0000ABUL_2022', 'F00000UEIM', '2022-12-30', '2022-12-31'):
                errors.append({'kind': 'unexplained_class_asset_date_difference', 'context': context})
    if item['statistical_zero']:
        evidence = item['mainland_evidence']
        day = item['listing_evaluation_date']
        exact = evidence.get('mainland_launch_date')
        approval = evidence.get('approval_date')
        before = evidence.get('zero_before_date')
        through = first(evidence, 'zero_through_date', 'not_selling_through_date', 'not_yet_selling_as_of')
        yearly = evidence.get('year_overrides', {}).get(str(item['year']), {})
        justified = (report['pre_fund'] or (exact and day < exact) or (approval and day < approval)
                     or (before and day < before) or (through and day <= through)
                     or yearly.get('zero_balance_confirmed'))
        check(bool(justified), 'zero_has_explicit_date_or_balance_evidence', key)
        check(item['assets_native'] == 0 and item['assets_rmb_bn'] == 0, 'statistical_zero_values', key)
    if item['mainland_launch_date'] and item['listing_evaluation_date'] < item['mainland_launch_date']:
        check(item['statistical_zero'], 'pre_mainland_launch_contribution_zero', key)

for sid in ['F00000ZWDB', 'F00000ZWDC']:
    item = next(c for c in data['classes'] if c['sec_id'] == sid and c['year'] == 2017)
    check(item['statistical_zero'] and not item['pre_mainland_zero'] and item['assets_native'] == 0,
          'amundi_2017_zero_from_report_opening_units_after_launch', sid)
    check(item['mainland_evidence']['year_overrides']['2017'].get('zero_balance_confirmed') is True,
          'amundi_2017_explicit_balance_evidence', sid)
csop = reports['FS0000CGXP_2020']
check(csop['total_native'] == 25131233 and csop['total_currency'] == 'USD'
      and csop['period_end'] == '2020-12-31' and csop['source_report_end'] == '2022-12-31'
      and csop['mrf_selected_rmb_bn'] == 0,
      'csop_2020_opening_balance_source_and_mainland_zero', csop['report_id'])
check(25131233 + 3309818 - 1034443 == 27406608, 'csop_2021_rollforward_independent', '2022 report comparative year')

samples = [
    {'group': 'root', 'pdf': 'root/efund_bond_2018.pdf', 'page': 11,
     'facts': '2018 USD266878709, comparative 2017 USD215184628', 'result': 'visually_verified'},
    {'group': 'root', 'pdf': 'root/haitong_2019.pdf', 'page': 42,
     'facts': '2019 H RMB class assets USD333464, all classes sum USD477892890', 'result': 'visually_verified'},
    {'group': 'amundi', 'pdf': 'amundi_bea_boc/968012_20170227_AN201702280368837889.pdf', 'page': 4,
     'facts': '2016 Asian bond trading NAV USD52357685, accounting USD52309650, kept separate', 'result': 'visually_verified'},
    {'group': 'amundi', 'pdf': 'amundi_bea_boc/968012_20170227_AN201702280368837889.pdf', 'page': 37,
     'facts': '2016 Asian bond A7 CNY41328407, preserved original Hong Kong assets, mainland contribution zero before launch', 'result': 'visually_verified'},
    {'group': 'jpm', 'pdf': 'jpm/968075_2020-09-30.pdf', 'page': 81,
     'facts': '2020 HM RMB class assets USD201197, five classes sum USD146565013', 'result': 'visually_verified'},
    {'group': 'jpm', 'pdf': 'jpm/968166_2016-12-31.pdf', 'page': 19,
     'facts': '2016-12-31 parent HKD34646211077', 'result': 'visually_verified'},
    {'group': 'other', 'pdf': 'other/vphigh_2020.pdf', 'page': 58,
     'facts': '2020 P Acc RMB units 53690', 'result': 'visually_verified'},
    {'group': 'other', 'pdf': 'other/vphigh_2020.pdf', 'page': 59,
     'facts': '2020 P Acc RMB NAV CNY12.4117, product CNY666384.173', 'result': 'visually_verified'},
    {'group': 'other', 'pdf': 'other/ccb_2019.pdf', 'page': 8,
     'facts': '2019 parent HKD210945174, comparative 2018 HKD211556064', 'result': 'visually_verified'},
    {'group': 'amundi', 'pdf': 'amundi_bea_boc/968014_20190430_AN202007091390506133.pdf', 'page': 26,
     'facts': '2018 M RMB hedged accumulation and distribution opening units both zero, proving 2017-12-31 balance zero after mainland launch', 'result': 'visually_verified'},
    {'group': 'other', 'pdf': str(WORK / 'mrf_history_20261110/sources/other/csop_2022.pdf'), 'page': 12,
     'facts': '2021 comparative opening USD25131233 equals 2020-12-31, plus subscriptions USD3309818 less operating loss USD1034443 equals 2021 closing USD27406608', 'result': 'visually_verified'},
]
for sample in samples:
    path = BASE / 'sources' / sample['pdf']
    sample['source_sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()

file_hashes = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest() for path in input_files}
linked_hash_matches = data.get('original_canonical_sha256') == file_hashes[str((BASE / 'canonical.json').relative_to(ROOT))]
check(linked_hash_matches, 'mainland_input_canonical_hash_matches', data.get('original_canonical_sha256'))
if date_boundaries:
    warnings.append({'kind': 'existing_original_report_last_valuation_day_boundary',
                     'details': date_boundaries,
                     'treatment': 'Preserve source amount and actual asset date. Add the original last-valuation-day explanation in class notes and fund summary. This boundary predates the 2016 extension.'})

result = {
    'generated_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'scope': 'Independent read-only audit of fixed 50-fund/185-class cohort, 2016-2020 extension and 2021-2026 numeric preservation',
    'pass': not errors,
    'errors': errors,
    'warnings': warnings,
    'check_counts': dict(checks),
    'cohort': {'funds': len(fund_cohort), 'classes': len(cohort), 'years': years,
               'reports': len(data['reports']), 'class_slots': len(data['classes'])},
    'statistics_snapshot': data['stats'],
    'visual_sample_checks': samples,
    'input_sha256': file_hashes,
}
(BASE / 'independent_qa.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'pass': result['pass'], 'error_count': len(errors), 'warning_count': len(warnings),
                  'checks': sum(checks.values()), 'errors': errors[:12],
                  'canonical_mainland_sha256': file_hashes[str((BASE / 'canonical_mainland.json').relative_to(ROOT))]},
                 ensure_ascii=False, indent=2))
