import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
tasks = json.loads((ROOT / 'root_task.json').read_text())
task = {r['fund_id']: r for r in tasks}
prior = json.loads((ROOT.parent / 'official_root.json').read_text())['funds']
reports = {fid: [] for fid in task}


def report(fid, period, end, url, title, total, currency, page, classes, **extra):
    item = {
        'period_key': period, 'period_end': end, 'report_title': title, 'report_url': url,
        'total_net_assets_native': total, 'currency': currency, 'total_source_page': page,
        'basis': '会计净资产口径', 'original_report_obtained': True,
        'status': '原报告已取得', 'mrf_classes': [],
    }
    for meta in task[fid]['mrf_classes']:
        entry = classes[meta['sec_id']]
        item['mrf_classes'].append({
            'sec_id': meta['sec_id'], 'morningstar_name': meta['name'],
            'isin': meta['isin'], 'share_currency': meta['currency'],
            'report_class_name': entry.get('class_name'), 'asset_currency': currency,
            'net_assets_native': entry.get('assets'), 'method': entry.get('method', '财报直接披露'),
            'source_page': entry.get('page'), 'units': entry.get('units'), 'nav': entry.get('nav'),
            'candidate_assets_native': entry.get('candidate_assets'), 'notes': entry.get('notes', ''),
        })
    item.update(extra)
    reports[fid].append(item)


fid = 'FS0000D17Z'
annual_values = {
    'HKD Class A accumulation': 12073411, 'HKD Class A distribution': 2622738,
    'USD Class A accumulation': 11898352, 'USD Class A distribution': 6798583,
    'RMB Class A accumulation': 12822170, 'RMB Class A distribution': 5941583,
    'USD Class I accumulation': 359224322, 'USD Class I2 distribution': 697399530,
    'USD Class MRF M': 51957432, 'RMB Class MRF M': 1698274286,
    'RMB Class MRF M Hedged': 1040579253,
}
assert sum(annual_values.values()) == 3899591660
report(fid, '2025年报', '2025-12-31',
       'https://www.efunds.com.hk/uploadfiles/files/2026_04_29/sPf0qb7Yeb8.pdf',
       'E Fund (HK) Select Bond Fund Annual Report, year ended 31 December 2025',
       3899591660, 'USD', 8, {
           'F0000186X9': {'class_name': 'RMB Class MRF M', 'assets': 1698274286, 'page': 12},
           'F0000186XA': {'class_name': 'RMB Class MRF M - Hedged', 'assets': 1040579253, 'page': 13},
           'F0000186XB': {'class_name': 'USD Class MRF M', 'assets': 51957432, 'page': 12},
       }, all_classes=[{'name': k, 'assets_native': v, 'asset_currency': 'USD'} for k, v in annual_values.items()],
       all_classes_reconciliation={'sum': sum(annual_values.values()), 'reported_total': 3899591660, 'difference': 0, 'currency': 'USD', 'status': '全部类别会计净资产精确勾稽'})
old = next(r for r in prior if r['group_id'] == 30)
report(fid, '2026中报', '2026-06-30', old['latest_share_assets_url'],
       'E Fund (HK) Select Bond Fund Semi-Annual Report, six months ended 30 June 2026',
       2340377930, 'USD', 4, {
           'F0000186X9': {'class_name': 'RMB Class MRF M', 'assets': 814507143, 'page': 8},
           'F0000186XA': {'class_name': 'RMB Class MRF M - Hedged', 'assets': 1075337603, 'page': 8},
           'F0000186XB': {'class_name': 'USD Class MRF M', 'assets': 42357218, 'page': 8},
       }, all_classes=old['share_classes'],
       all_classes_reconciliation={'sum': 2340377930, 'reported_total': 2340377930, 'difference': 0, 'currency': 'USD', 'status': '全部12个正余额类别会计净资产精确勾稽'})

fid = 'FS0000D6WK'
for period, end, url, total in [
    ('2025年报', '2025-12-31', 'https://www.efunds.com.hk/uploadfiles/files/2026_04_30/cr2Cyp9T18o.pdf', 415301791),
    ('2026中报', '2026-06-30', 'https://www.efunds.com.hk/uploadfiles/files/2026_09_11/JPgvFeAm6gU.pdf', 418991223),
]:
    report(fid, period, end, url, 'E Fund (HK) China Equity Dividend Fund ' + period,
           total, 'HKD', 8 if period == '2025年报' else 4, {
               'F00002KKYJ': {
                   'class_name': 'Class M RMB Accumulation', 'assets': 0,
                   'method': '报告期尚未发行', 'page': '全份额表；晨星份额成立日',
                   'notes': '晨星当前MRF类别成立日为2026-10-20。两份报告列出的期末类别不含M；按报告期尚未发行列示0。',
               },
           }, notes='以当前MRF清单回溯，M份额在两个报告期后成立。')

fid = 'FS0000CK75'
classes_annual = [2401231, 799, 954, 830, 14720, 292599, 0, 299001723, 141831574, 139236428, 25456798]
classes_interim = [110407, 593873, 988, 867, 6066202, 300956, 0, 224322744, 205604513, 27021493, 146575624]
assert sum(classes_annual) == 608237656
assert sum(classes_interim) == 610597667
for period, end, url, total, amounts, source_page in [
    ('2025年报', '2025-12-31', 'https://ccb.com/chn/attachDir/2026/04/2026043017393043120.pdf', 608237656, classes_annual, 62),
    ('2026中报', '2026-06-30', 'https://fund2.ccb.com/chn/attachDir/2026/08/2026082816252233480.pdf', 610597667, classes_interim, 27),
]:
    report(fid, period, end, url, '海通亚洲总收益债券基金报告及财务报表 ' + end,
           total, 'USD', 10 if period == '2025年报' else 5, {
               'F00001CQ0V': {'class_name': 'H类（人民币）收益分配份额', 'assets': amounts[7], 'page': source_page},
               'F00001CQ10': {'class_name': 'H类（人民币对冲）收益分配份额', 'assets': amounts[8], 'page': source_page},
               'F00001CQ0Z': {'class_name': 'H类（美元）收益分配份额', 'assets': 0, 'method': '财报明确零余额', 'page': source_page},
           }, all_classes_reconciliation={'sum': sum(amounts), 'reported_total': total, 'difference': 0, 'currency': 'USD', 'status': '业绩表现记录全部类别精确勾稽'},
           notes='财报统一USD列示各类别净资产，份额计价币种另列。2025年度原文在部分公告平台误标2026年年度报告，采用封面真实截止日。')

fid = 'FS0000E1M6'
other_annual = [4762785, 5841884, 12247911, 5278361, 80214610, 308072, 40282893, 132065, 30105128]
other_interim = [3167743, 4752105, 8431578, 4675260, 81609540, 317466, 69515734, 0, 29747113]
for period, end, url, total, mrf_amounts, other, pages in [
    ('2025年报', '2025-12-31', 'https://cdn.gaotengtech.com/website/841778275368828928.pdf', 872289868, [444748696, 248367463, 0], other_annual, [11, 12, 13]),
    ('2026中报', '2026-06-30', 'https://cdn.gaotengtech.com/website/885259754119626752.pdf', 995753920, [310869332, 482165685, 502364], other_interim, [13, 13, 13]),
]:
    assert sum(mrf_amounts) + sum(other) == total
    mapping = {}
    for sid, name, amount, page in zip(
            ['F00001CNMJ', 'F00001CNMM', 'F00001CNMN'],
            ['RMB Class M (accumulation)', 'RMB Class M - Hedged (accumulation)', 'USD Class M (accumulation)'],
            mrf_amounts, pages):
        mapping[sid] = {'class_name': name, 'assets': amount, 'page': page, 'method': '财报明确零余额' if amount == 0 else '财报直接披露'}
    for sid in ['F00001CNML', 'F00001CNMO', 'F00001CNMK']:
        mapping[sid] = {'class_name': None, 'assets': None, 'page': '全部类别会计余额表', 'method': '未单列',
                        'notes': 'MRF清单中的M派息类别未在报告逐类余额表列示。个别金额保持未知，MRF合计由基金总净资产减全部非MRF已披露类别校验。'}
    report(fid, period, end, url, 'GaoTeng Asian Income Fund ' + period, total, 'USD', 9 if period == '2025年报' else 4, mapping,
           mrf_aggregate_override_native=total - sum(other), mrf_aggregate_override_currency='USD',
           mrf_aggregate_override_method='全部非MRF正余额类别覆盖，基金总净资产减非MRF类别；与3个已披露M类别之和一致',
           mrf_aggregate_complete=True,
           all_classes_reconciliation={'sum': sum(other) + sum(mrf_amounts), 'reported_total': total, 'difference': 0, 'currency': 'USD', 'non_mrf_sum': sum(other), 'status': '全类别会计净资产精确勾稽，MRF合计可由差额法确认'},
           notes='全部非MRF类别均为A/B/I类，报告所列净资产统一USD。3个未列M派息类别不硬填零，MRF合计使用全部非MRF类别已覆盖的差额法。')

fid = 'FS0000D4JG'
report(fid, '2025年报', '2025-12-31',
       'https://cdn-thweb.tianhongjijin.com.cn/fundnotice/瑞银（香港）中国机会股票基金（美元）2025年年度报告.pdf',
       '瑞银（香港）基金系列中国机会股票基金（美元）2025年度报告及经审计财务报表',
       56310798, 'USD', 11, {
           'F00001CIBO': {'class_name': 'M类人民币-acc', 'assets': 193906, 'units': 15014.460, 'nav': 12.915, 'page': 36},
       }, all_classes_reconciliation={'sum': 3488928 + 12275997 + 40351967 + 193906, 'reported_total': 56310798, 'difference': 0, 'currency': 'USD', 'status': '年报附注9全部4类别精确勾稽'})
units = [192463.496, 57982.329, 2807086.649, 9327.100]
navs = [14.540, 136.943, 12.167, 11.338]
candidate = sum(u * n for u, n in zip(units, navs))
report(fid, '2026中报', '2026-06-30',
       'https://cdn-thweb.tianhongjijin.com.cn/fundnotice/瑞银（香港）中国机会股票基金（美元）2026年半年度报告.pdf',
       '瑞银（香港）基金系列中国机会股票基金（美元）2026半年度报告及未经审计财务报表',
       45035732, 'USD', 7, {
           'F00001CIBO': {'class_name': 'M类人民币-acc', 'assets': None, 'candidate_assets': 9327.1 * 11.338,
                          'units': 9327.1, 'nav': 11.338, 'method': '单位数乘NAV候选测算，勾稽待核', 'page': 'PDF7-9',
                          'notes': '4类别单位数乘USD NAV合计比总净资产少37,464.77USD，超过三位小数显示舍入上限1,533.43USD，原因未明。选定MRF规模留空，候选值保留。'},
       }, all_classes_reconciliation={'sum': candidate, 'reported_total': 45035732, 'difference': candidate - 45035732, 'currency': 'USD', 'rounding_bound': sum(units) * 0.0005, 'status': '差额超舍入范围，MRF估算待核'})

out = {'query_date': '2026-11-10', 'funds': [
    {'fund_id': fid, 'fund_name': task[fid]['fund_name'], 'reports': rs} for fid, rs in reports.items()
]}
(ROOT / 'root_results.json').write_text(json.dumps(out, ensure_ascii=False, indent=2))
for fid, rs in reports.items():
    for r in rs:
        amounts = [x['net_assets_native'] for x in r['mrf_classes']]
        print(fid, r['period_key'], r['period_end'], r['total_net_assets_native'], r.get('mrf_aggregate_override_native', sum(amounts) if all(x is not None for x in amounts) else None))
