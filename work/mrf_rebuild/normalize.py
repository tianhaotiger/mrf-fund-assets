import collections
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / name).read_text())


def point(record, code):
    return next((item.get('value') for item in record.get('values', []) if item['datapointId'] == code), None)


def number(value):
    return float(value) if value not in (None, '', 'N/A', 'n.a.') else None


website = read('cn_mrf_response.json')['data']
native = read('data_native.json')['result']
cny = read('data_cny.json')['result']
supplement = {r['secId']: r for r in read('cn_four_hsbc_supplement.json')['records']}
baseline = read('previous_baseline.json')
old_funds = json.loads((ROOT.parent / 'official_unified.json').read_text())['funds']
names_by_group = {r['group_id']: r['fund_name'] for r in old_funds}
fund_names = {}
codes = {}
for fund in baseline['funds']:
    for fund_id in fund['fund_ids']:
        fund_names[fund_id] = names_by_group[fund['group_id']]
    for share in fund['shares']:
        if share.get('morningstar_id'):
            codes[share['morningstar_id']] = share['code'].replace('.OF', '')
fund_names['FSUSA0B1PF'] = '行健宏扬中国基金'

records = []
for web in website:
    sec_id = web['secId']
    n = native.get(sec_id, {})
    c = cny.get(sec_id, {})
    s = supplement.get(sec_id, {})
    fund_id = point(n, 'OF00N') or s.get('fund_id')
    status = point(n, 'OS999')
    label = {'Active': '存续', 'Obsolete(Merged or Liquidated)': '已失效（合并或清盘）'}.get(status, '当前存续待核')
    notes = []
    share_date = point(n, 'OF00S')
    if share_date and share_date < '2026-01-01':
        notes.append('份额规模早于2026年，保留晨星最新可得历史值')
    if s:
        notes.append(s['status_reason'])
    if status == 'Obsolete(Merged or Liquidated)':
        notes.append('官网MRF标签仍保留，插件已标失效，未纳入存续基金列表')
    if point(n, 'OS013') is None:
        notes.append('独立份额净资产未提供')
    currency = next((v.get('code') for v in n.get('values', []) if v['datapointId'] == 'LS05M'), None) or web.get('baseCurrencyId')
    records.append({
        'sec_id': sec_id,
        'fund_id': fund_id,
        'fund_name': fund_names.get(fund_id, point(n, 'UB462') or web['name']),
        'fund_legal_name': point(n, 'UB462'),
        'name': web['name'],
        'english_name': point(n, 'OS01W'),
        'status': label,
        'status_raw': status,
        'code': s.get('csdcc') or codes.get(sec_id),
        'currency': currency,
        'isin': web.get('isin') or None,
        'firm': web.get('firmName') or point(n, 'OF006'),
        'share_native': number(point(n, 'OS013')),
        'share_usd': number(point(n, 'OS99B')),
        'share_cny': number(point(c, 'OS013')),
        'share_date': share_date,
        'fund_native': number(point(n, 'OF009')),
        'fund_usd': number(point(n, 'OF99A')),
        'fund_cny': number(point(c, 'OF009')),
        'fund_date': point(n, 'OF010'),
        'inception_date': point(n, 'OS00F') or web.get('inceptionDate'),
        'virtual': point(n, 'OS66Z'),
        'units': number(point(n, 'UC042')),
        'units_date': point(n, 'UC044'),
        'website_fund_size': web.get('fundSize'),
        'website_dated_fund_size_native': s.get('website_latest_dated_fund_size_native'),
        'website_dated_fund_size_date': s.get('website_latest_dated_fund_size_native_date'),
        'source': 'https://www.morningstar.cn/fund/' + sec_id + '.html',
        'plugin_source': n.get('url'),
        'notes': '。'.join(notes),
    })

grouped = collections.defaultdict(list)
for r in records:
    if r['status_raw'] == 'Active':
        grouped[r['fund_id']].append(r)

funds = []
for fund_id, shares in grouped.items():
    latest = max(r['fund_date'] for r in shares if r['fund_cny'] is not None and r['fund_date'])
    eligible = [r for r in shares if r['fund_date'] == latest and r['fund_cny'] is not None]
    lo = min(eligible, key=lambda r: r['fund_cny'])
    hi = max(eligible, key=lambda r: r['fund_cny'])
    usd_values = [r['fund_usd'] for r in eligible if r['fund_usd'] is not None]
    conflict = max(usd_values) / min(usd_values) - 1 > 0.001 if usd_values else False
    all_shares = [r for r in records if r['fund_id'] == fund_id]
    funds.append({
        'fund_id': fund_id,
        'name': shares[0]['fund_name'],
        'english_name': shares[0]['fund_legal_name'],
        'firm': shares[0]['firm'],
        'mrf_count': len(all_shares),
        'active_count': len(shares),
        'pending_count': sum(r['status'] == '当前存续待核' for r in all_shares),
        'share_size_count': sum(r['share_cny'] is not None for r in all_shares),
        'date': latest,
        'min_cny': lo['fund_cny'],
        'max_cny': hi['fund_cny'],
        'min_sec_id': lo['sec_id'],
        'max_sec_id': hi['sec_id'],
        'conflict': conflict,
        'notes': '同日不同份额返回的基金整体规模存在差异，全部原值见份额明细' if conflict else '',
    })
funds.sort(key=lambda r: -r['max_cny'])
fund_rank = {r['fund_id']: i for i, r in enumerate(funds)}
records.sort(key=lambda r: (fund_rank.get(r['fund_id'], 999), r['name'], r['sec_id']))
for i, r in enumerate(records, start=8):
    r['sheet_row'] = i

output = {
    'query_date': '2026-11-09',
    'filter_url': 'https://www.morningstar.cn/page.html#/wmc',
    'filter': '北上互认基金（categoryTypes=mrf）',
    'stats': {
        'website_rows': len(records),
        'website_funds': len({r['fund_id'] for r in records}),
        'active_rows': sum(r['status_raw'] == 'Active' for r in records),
        'active_funds': len(funds),
        'pending_rows': sum(r['status'] == '当前存续待核' for r in records),
        'obsolete_rows': sum(r['status_raw'] == 'Obsolete(Merged or Liquidated)' for r in records),
        'share_size_count': sum(r['share_cny'] is not None for r in records),
        'fund_size_count': sum(r['fund_cny'] is not None for r in records),
        'old_share_size_count': sum(bool(r['share_date'] and r['share_date'] < '2026-01-01') for r in records),
        'fund_conflicts': sum(r['conflict'] for r in funds),
    },
    'funds': funds,
    'records': records,
}
(ROOT / 'export_data.json').write_text(json.dumps(output, ensure_ascii=False, indent=2))
print(json.dumps(output['stats'], ensure_ascii=False))
