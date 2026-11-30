import json
from pathlib import Path

root = Path('/Users/tianhaotiger/Documents/Codex/2026-11-09/zai/work')
inputs = json.loads((root / 'input_rows.json').read_text())
matches = {x['code']: x for x in json.loads((root / 'jpm_hsbc_matches.json').read_text())}
data = {}
for i in range(3):
    data.update(json.loads((root / f'jpm_hsbc_raw_data{i}.json').read_text())['structuredContent']['result'])
raw = {}
for i in range(3):
    raw.update(json.loads((root / f'jpm_hsbc_raw_original{i}.json').read_text())['structuredContent']['result'])
output = []
for item in inputs:
    if '摩根' not in item['name'] and '汇丰' not in item['name']:
        continue
    match = matches[item['code'].split('.')[0]]
    record = data[match['morningstar_id']]
    values = {v['datapointId']: v for v in record['values']}
    def value(dp):
        return values.get(dp, {}).get('value')
    def number(dp):
        v = value(dp)
        return float(v) if v is not None else None
    result = {
        'row': item['row'], 'code': item['code'], 'name': item['name'],
        'morningstar_id': match['morningstar_id'], 'matched_name': match['investment_name'],
        'match_status': '已匹配',
        'match_note': '使用6位内地销售代码在Morningstar检索，并核对基金名、份额类别、币种和累积/派息属性。',
        'isin': None,
        'isin_note': 'Morningstar data_tool当前不支持OS05J字段。',
        'net_assets_cny': number('OS013'), 'net_assets_date': value('OF00S'),
        'fund_size_cny': number('OF009'), 'fund_size_date': value('OF010'),
        'base_currency': values.get('LS05M', {}).get('code'),
        'base_currency_name': value('LS05M'), 'fund_id': value('OF00N'),
        'virtual_class': value('OS66Z'), 'source_url': record['url'],
        'data_status': '已取得份额净资产' if number('OS013') is not None else '已匹配份额，净资产字段缺失',
        'data_note': '' if number('OS013') is not None else 'Morningstar返回全基金规模，但未返回OS013份额净资产及OF00S日期。另重试OS99B美元份额净资产仍未返回。',
        'currency_conversion': 'Morningstar data_tool currency=CNY；人民币元除以1亿得到人民币亿元。',
    }
    if match['morningstar_id'] in raw:
        rv = {v['datapointId']: v.get('value') for v in raw[match['morningstar_id']]['values']}
        result['net_assets_original'] = float(rv['OS013']) if rv.get('OS013') is not None else None
        result['fund_size_original'] = float(rv['OF009']) if rv.get('OF009') is not None else None
        result['net_assets_original_date'] = rv.get('OF00S')
        result['fund_size_original_date'] = rv.get('OF010')
        if result['net_assets_original'] and result['net_assets_cny'] is not None:
            result['implicit_original_to_cny'] = result['net_assets_cny'] / result['net_assets_original']
    output.append(result)
(root / 'jpm_hsbc_results.json').write_text(json.dumps(output, ensure_ascii=False, indent=2))
print('records', len(output))
print('net_assets_count', sum(r['net_assets_cny'] is not None for r in output))
print('missing', [(r['code'], r['matched_name']) for r in output if r['net_assets_cny'] is None])
print('currency_samples', [(r['code'], r['base_currency'], r.get('implicit_original_to_cny')) for r in output[:6]])
