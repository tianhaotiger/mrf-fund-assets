import json
from pathlib import Path

root = Path('/Users/tianhaotiger/Documents/Codex/2026-11-09/zai/work')
rows = json.loads((root / 'input_rows.json').read_text())
rows = [r for r in rows if not any(x in r['name'] for x in ['摩根', '汇丰', '东方汇理', '东亚联丰', '中银'])]

def read_result(name):
    return json.loads((root / name).read_text())['structuredContent']['result']

lookup = json.loads((root / 'other_raw_lookup_codes.json').read_text())['structuredContent']['investments']
cny = read_result('other_raw_data_cny.json')
base = read_result('other_raw_data_base.json')
usd = read_result('other_raw_data_usd.json')
cny.update(read_result('other_raw_csop_data_0.json'))
base.update(read_result('other_raw_csop_data_1.json'))
lookup['968153'] = [{'morningstar_id': 'F00001LWDH', 'investment_name': 'CSOP Select US Dollar Bd M CNY', 'investment_type': 'FO'}]

def fields(d):
    return {p['datapointId']: p for p in d.get('values', [])}

def val(points, key, numeric=False):
    v = points.get(key, {}).get('value')
    return float(v) if v is not None and numeric else v

result = []
for row in rows:
    code = row['code'][:6]
    match = next((m for m in lookup.get(code, []) if m.get('investment_type') == 'FO'), None)
    item = {key: row[key] for key in ['row', 'code', 'name', 'currency']}
    item.update(dict(morningstar_id=None, matched_name=None, match_status='未匹配精确份额', match_note='代码、中文名及英文份额名重试未返回精确份额，FundId筛选同基金全部份额后仍未找到。', isin=None, net_assets_cny=None, net_assets_date=None, fund_size_cny=None, fund_size_date=None, net_assets_original=None, fund_size_original=None, morningstar_currency=None, virtual_class=None, fund_id=None, source_url=None, data_note=None))
    if match:
        sid = match['morningstar_id']
        cp = fields(cny.get(sid, {}))
        bp = fields(base.get(sid, {}))
        up = fields(usd.get(sid, {}))
        net = val(cp, 'OS013', True)
        date = val(cp, 'OF00S')
        original = val(bp, 'OS013', True)
        conversion = net / original if net is not None and original not in (None, 0) else None
        status = '已匹配且有份额净资产' if net is not None else '已匹配但份额净资产空缺'
        note = '按6位内地销售代码匹配并核对基金、份额类别、币种、对冲及派息特征。'
        if code == '968153':
            note = '代码查询无正确结果，按CSOP基金名称及FundId筛选发现M CNY，再经精确英文份额名id_lookup确认。'
        data_note = None
        if net is None:
            data_note = 'OS013未返回值，OS99B重试亦无新增覆盖。ISIN字段OS05J在本接口不支持。'
            if code == '968153':
                data_note = 'OS013及OF00S未返回值。'
        elif date and date < '2026-09-01':
            data_note = '份额净资产日期较早，请按日期使用。ISIN字段OS05J在本接口不支持。'
        else:
            data_note = 'ISIN字段OS05J在本接口不支持。'
        item.update(dict(morningstar_id=sid, matched_name=match['investment_name'], match_status=status, match_note=note, net_assets_cny=net, net_assets_date=date, fund_size_cny=val(cp, 'OF009', True), fund_size_date=val(cp, 'OF010'), net_assets_original=original, fund_size_original=val(bp, 'OF009', True), morningstar_currency=bp.get('LS05M', {}).get('code'), morningstar_currency_name=val(bp, 'LS05M'), virtual_class=val(bp, 'OS66Z'), fund_id=val(bp, 'OF00N'), implied_asset_cny_rate=conversion, net_assets_usd=val(up, 'OS99B', True), source_url=cny.get(sid, {}).get('url'), data_note=data_note))
    result.append(item)
(root / 'other_results.json').write_text(json.dumps(result, ensure_ascii=False, indent=2))
print(json.dumps({'rows':len(result), 'matched':sum(r['morningstar_id'] is not None for r in result), 'net_assets':sum(r['net_assets_cny'] is not None for r in result), 'missing_codes':[r['code'] for r in result if r['morningstar_id'] is None]}, ensure_ascii=False))
