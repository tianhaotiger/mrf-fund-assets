import json
from collections import Counter
from pathlib import Path

root = Path('/Users/tianhaotiger/Documents/Codex/2026-11-09/zai/work')
read = lambda name: json.loads((root / name).read_text())
inputs = read('normalized_results.json')['records']
input_by_code = {item['code']: item for item in inputs}
groups = read('portfolio_groups.json')
group_by_code = {code: group['group_id'] for group in groups for code in group['codes']}
group_by_id = {group['group_id']: group for group in groups}
fund_names = [
    '摩根亚洲总收益债券基金','恒生中国企业指数基金','建银国际国策主导基金','摩根太平洋证券基金',
    '中银香港全天候中国高息债券基金','施罗德亚洲高息股债基金','东方汇理香港亚太新动力股息基金',
    '东亚联丰亚洲债券及货币基金','中银香港环球股票基金','东亚联丰亚太区多元收益基金',
    '恒生指数基金','中银香港香港股票基金','中银香港全天候香港股票基金','东方汇理香港灵活配置增长基金',
    '汇丰亚太股票（日本除外）波幅基金','惠理价值基金','摩根亚洲股息基金','摩根国际债券基金',
    '海通亚洲总收益债券基金','博时精选新兴市场债券基金','摩根太平洋科技基金','惠理高息股票基金',
    '摩根亚洲增长基金','百达策略收益基金','东方汇理香港创新动力股票基金','汇丰亚洲高入息债券基金',
    '汇丰亚洲高收益债券基金','汇丰亚洲债券基金','华夏精选固定收益配置基金','易方达（香港）精选债券基金',
    '弘收高收益波幅管理债券基金','高腾亚洲收益基金','东亚联丰亚洲策略债券基金','东亚联丰中国债券精选基金',
    '兴证国际中国核心资产基金','瑞银（香港）中国机会股票基金（美元）','中银香港全天候亚洲债券基金',
    '南方东英精选美元债券基金','东亚联丰环球股票基金','摩根宜安香港基金','汇丰亚洲多元资产高入息基金',
    '东方汇理香港灵活配置平稳基金','东方汇理香港灵活配置均衡基金','华夏精选人民币投资级别收益基金',
    '富达环球投资基金香港债券基金','摩根亚洲股票高息基金','太平大中华新动力股票基金',
    '易方达（香港）中国股票股息基金','惠理亚洲股债收益基金',
]


def first(record, *keys):
    return next((record[key] for key in keys if record.get(key) is not None and record[key] != ''), None)


def as_text(value):
    return '。'.join(str(item) for item in value) if isinstance(value, list) else str(value or '')


def normalized(record, group_id):
    code = first(record, 'wind_code', 'original_wind_code', 'code')
    if code and '.OF' not in code:
        code += '.OF'
    source_date = first(record, 'assets_date')
    amount = first(record, 'assets_original', 'share_assets_native', 'assets_native')
    if amount is not None and source_date != '2026-06-30':
        raise ValueError(f'Non-uniform selected date {group_id} {code} {source_date}')
    notes = as_text(first(record, 'notes', 'target_date_gap', 'reason'))
    reason = as_text(first(record, 'reason', 'target_date_gap'))
    if reason and reason not in notes:
        notes += '。' + reason
    method = first(record, 'assets_method', 'asset_method', 'method')
    asset_currency = first(record, 'asset_currency')
    if asset_currency == 'RMB':
        asset_currency = 'CNY'
    share_currency = first(record, 'share_currency') or (input_by_code[code]['currency'] if code in input_by_code else None)
    if share_currency == 'RMB':
        share_currency = 'CNY'
    issued = first(record, 'issue_status_at_target', 'issued_status', 'status', 'reference_date_status')
    quality = as_text(record.get('quality_status'))
    if amount is not None and '待核' in quality:
        state = '测算待核，选定值缺失'
    elif amount == 0:
        state = '报告期零流通'
    elif amount is not None:
        state = '同日测算' if method and ('×' in method or '估算' in method or '近似' in method) else '直接披露'
    elif '原表日期' in as_text(issued) or record.get('input_inception_date'):
        state = '原表期后登记，待核'
    elif any(word in as_text(issued) + reason for word in ['期后', '尚未发行', '不适用', '尚未成立']):
        state = '参考日不适用'
    else:
        state = '6月30日规模缺失'
    return {
        'group_id': group_id,
        'fund_name': group_by_id[group_id]['names'][0].split('基金')[0] + '基金',
        'class_name': first(record, 'share_class_name', 'share_class', 'class_name', 'original_name', 'name') or (input_by_code[code]['name'] if code in input_by_code else '未确认类别'),
        'code': code, 'share_currency': share_currency,
        'mrf_status': first(record, 'mainland_mrf_status', 'mrf_status', 'mutual_recognition_status') or ('原表内地互认份额' if code in input_by_code else '待确认'),
        'mrf_source_url': first(record, 'mrf_source_url', 'mutual_recognition_evidence_url'),
        'issued_status': as_text(issued) or '6月30日发行状态待核',
        'issued_date': first(record, 'issued_evidence_date', 'issuance_evidence_date', 'issued_date'),
        'issued_source_url': first(record, 'issued_evidence_url', 'issuance_evidence_url', 'issued_source_url', 'evidence_url'),
        'issued_source_page': first(record, 'issued_evidence_pdf_page', 'issuance_evidence_pdf_page', 'issued_source_page'),
        'asset_currency': asset_currency,
        'assets_native': amount, 'assets_date': source_date,
        'method': method, 'state': state,
        'units': first(record, 'units_outstanding', 'units'),
        'nav': first(record, 'nav_used', 'nav_per_unit', 'unit_nav'),
        'nav_currency': first(record, 'unit_nav_currency', 'nav_presentation_currency') or asset_currency,
        'assets_source_url': first(record, 'assets_source_url', 'asset_evidence_url', 'source_url', 'evidence_url'),
        'assets_source_page': first(record, 'assets_source_pdf_page', 'asset_evidence_pdf_page', 'assets_source_page', 'pdf_page'),
        'notes': notes, 'quality_status': quality,
        'selected': amount is not None and state != '测算待核，选定值缺失',
    }


sources = ['official_jpm_hsbc.json', 'official_other.json', 'official_amundi_bea_boc.json', 'official_root.json', 'official_schroder.json']
funds = []
records = []
updates = []
for filename in sources:
    data = read(filename)
    for fund in data['funds']:
        group_id = fund['group_id']
        funds.append({**fund, 'data_file': filename})
        records.extend(normalized(item, group_id) for item in fund['share_classes'])
        updates.extend((group_id, item) for item in fund.get('original_updates', []))
    updates.extend((group_by_code[first(item, 'wind_code', 'code')], item) for item in data.get('original_updates', []))

if sorted(fund['group_id'] for fund in funds) != list(range(1, 50)):
    raise ValueError('49-fund coverage mismatch')
fund_by_id = {fund['group_id']: fund for fund in funds}
for fund in funds:
    fund['source_fund_name'] = fund['fund_name']
    fund['fund_name'] = fund_names[fund['group_id'] - 1]
for record in records:
    record['fund_name'] = fund_by_id[record['group_id']]['fund_name']
code_rows = {}
for record in records:
    if record['code']:
        if record['code'] in code_rows:
            raise ValueError('Repeated code ' + record['code'])
        code_rows[record['code']] = record

for group_id, update in updates:
    code = first(update, 'wind_code', 'original_wind_code', 'code')
    existing = code_rows.get(code)
    candidate = normalized(update, group_id)
    candidate['fund_name'] = fund_by_id[group_id]['fund_name']
    if existing:
        if candidate['assets_native'] is not None:
            for key in ['assets_native', 'asset_currency', 'assets_date', 'method', 'state', 'selected', 'assets_source_url', 'assets_source_page']:
                if candidate.get(key) is not None:
                    existing[key] = candidate[key]
        existing['notes'] = '。'.join(filter(None, [existing['notes'], candidate['notes']]))
    else:
        records.append(candidate)
        code_rows[code] = candidate

for item in inputs:
    if item['code'] in code_rows:
        continue
    group_id = group_by_code[item['code']]
    fund = fund_by_id[group_id]
    inception = item['values'][5][:10]
    later = inception > '2026-06-30'
    record = normalized({
        'code': item['code'], 'name': item['name'], 'share_currency': item['currency'],
        'status': '原表日期晚于参考日，发行日待核' if later else '6月30日类别及流通状态待核',
        'input_inception_date': inception if later else None,
        'notes': f'原表登记日期{inception}。' + as_text(fund.get('notes')),
        'evidence_url': first(fund, 'report_url', 'financial_report_url', 'latest_share_assets_url', 'latest_monthly_url'),
    }, group_id)
    record['fund_name'] = fund['fund_name']
    records.append(record)
    code_rows[item['code']] = record

for record in records:
    if record['group_id'] == 45 and record['assets_native'] is not None:
        record['notes'] += '。三类测算加总比母基金少HKD921,606.84，位于按两位小数截位计算的界限HKD1,221,279.06以内。合同价格采用截位，财报NAV精度一致，测算按截位可解释差额，仍属近似值。'

records.sort(key=lambda item: (item['group_id'], item['code'] is None, item['code'] or '', item['class_name']))
for index, record in enumerate(records, 9):
    record['sheet_row'] = index
    if record['selected']:
        assert record['assets_date'] == '2026-06-30'

fx = next(item for item in read('official_fx.json') if item['date'] == '2026-06-30')
rates = {'CNY': 1, 'CNH': 1, **fx['rates']}
for record in records:
    record['fx_rate'] = rates.get(record['asset_currency']) if record['assets_native'] is not None else None
    if record['assets_native'] is not None and record['fx_rate'] is None:
        raise ValueError('Missing currency conversion ' + str(record))
    record['candidate_cny'] = record['assets_native'] * record['fx_rate'] if record['fx_rate'] is not None else None
    record['selected_cny'] = record['candidate_cny'] if record['selected'] else None

by_code = {item['code']: item for item in records if item['code'] in input_by_code}
original_results = [{'input': item, 'record': by_code[item['code']]} for item in inputs]
stats = {
    'original_count': len(inputs), 'fund_count': len(funds), 'inventory_rows': len(records),
    'original_states': dict(Counter(item['record']['state'] for item in original_results)),
    'inventory_states': dict(Counter(item['state'] for item in records)),
    'original_selected_count': sum(item['record']['selected'] for item in original_results),
    'inventory_selected_count': sum(item['selected'] for item in records),
    'added_rows': sum(item['code'] not in input_by_code for item in records),
}
output = {'target_date': '2026-06-30', 'query_date': '2026-11-09', 'stats': stats, 'rates': rates,
          'fx_source': fx['source_url'], 'records': records, 'original_results': original_results, 'funds': funds}
(root / 'official_unified.json').write_text(json.dumps(output, ensure_ascii=False, indent=2))
print(json.dumps(stats, ensure_ascii=False, indent=2))
