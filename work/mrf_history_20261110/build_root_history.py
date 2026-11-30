import copy
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
OLD = json.loads((BASE.parent / 'mrf_reports_20261110/root_results.json').read_text())
MANIFEST = {x['name']: x for x in json.loads((BASE / 'root_fetch_manifest.json').read_text())}
FUNDS = {f['fund_id']: {'fund_id': f['fund_id'], 'fund_name': f['fund_name'], 'reports': []} for f in OLD['funds']}
TEMPLATES = {f['fund_id']: copy.deepcopy(f['reports'][0]) for f in OLD['funds']}


def report(fid, year, total, source, total_page, values, pages, *, currency='USD', notes='', comparative=False):
    template = TEMPLATES[fid]
    r = {
        'target_year': year, 'target_period': str(year), 'period_key': f'{year}年度',
        'period_end': f'{year}-12-31', 'total_net_assets_native': total, 'currency': currency,
        'total_source_page': total_page, 'basis': '会计净资产口径',
        'report_url': source['url'], 'report_file': source.get('file'),
        'report_title': source.get('title', Path(source.get('file', '')).stem),
        'status': 'comparative_column_only' if comparative else '已完成提取',
        'original_report_obtained': True, 'notes': notes,
        'selection_reason': '当年实际财报期末最晚，按实际日期归年', 'mrf_classes': [],
    }
    source_years = re.findall(r'20\d{2}', Path(source.get('file', '')).stem)
    source_end = source.get('period_end') or (f'{source_years[-1]}-12-31' if source_years else None)
    r['actual_source_report_period_end'] = source_end or f'{year}-12-31'
    for old in template['mrf_classes']:
        sid = old['sec_id']
        c = {k: old.get(k) for k in ['sec_id', 'morningstar_name', 'isin', 'share_currency', 'report_class_name']}
        c.update({'asset_currency': currency, 'net_assets_native': values.get(sid),
                  'method': '后续报告比较列直接披露' if comparative else '财报直接披露',
                  'source_page': pages.get(sid, total_page), 'source_url': source['url'],
                  'notes': ''})
        if c['net_assets_native'] is None:
            c['method'] = '报告未单独列示该类别金额'
        r['mrf_classes'].append(c)
    FUNDS[fid]['reports'].append(r)
    return r


def residual(r, names, values, pages):
    non_mrf = sum(values)
    known_mrf = sum(c['net_assets_native'] or 0 for c in r['mrf_classes'])
    assert r['total_net_assets_native'] - non_mrf == known_mrf
    r['all_classes'] = [{'name': name, 'assets_native': value, 'asset_currency': r['currency'], 'source_page': pages} for name, value in zip(names, values)]
    r['mrf_aggregate_complete'] = True
    r['mrf_aggregate_override_native'] = r['total_net_assets_native'] - non_mrf
    r['mrf_aggregate_override_currency'] = r['currency']
    r['mrf_aggregate_override_method'] = '总净资产减完整非MRF类别净资产，全部类别同一估值口径和币种。未列单类继续保留缺失。'
    r['all_classes_reconciliation'] = {'status': '全部非MRF类别已覆盖，非MRF加已披露MRF精确勾稽总额', 'non_mrf_sum': non_mrf, 'sum': non_mrf + known_mrf, 'difference': 0, 'source_pages': pages}


# E Fund Select Bond. All class assets in the statement of changes are USD.
fid = 'FS0000D17Z'
sid_rmb, sid_hedged, sid_usd = 'F0000186X9', 'F0000186XA', 'F0000186XB'
non_names = ['RMB I Hedged distribution', 'USD I accumulation', 'USD I distribution', 'USD A accumulation', 'USD A distribution', 'HKD A accumulation', 'HKD A distribution', 'RMB A accumulation', 'RMB A distribution']
r = report(fid, 2021, 1437874966, MANIFEST['efund_bond_2021'], 11,
           {sid_hedged: 139249019, sid_usd: 81538231}, {sid_hedged: 14, sid_usd: 14},
           notes='M人民币未在报告单类表中列示，单类金额保留缺失。全部非MRF类别已覆盖，MRF合计可用差额法核实。')
residual(r, non_names, [297110247, 891454660, 23048526, 4565206, 184070, 722120, 1318, 31, 1538], '13–14')
report(fid, 2022, 1194757928, MANIFEST['efund_bond_2023'], 15,
       {sid_rmb: 0, sid_hedged: 152202025, sid_usd: 0}, {sid_rmb: 14, sid_hedged: 15, sid_usd: 14},
       comparative=True, notes='2023年报2022年末比较列。M美元与M人民币期末资产及单位数明确为零，保留明确零余额。')
report(fid, 2023, 1639979110, MANIFEST['efund_bond_2023'], 15,
       {sid_rmb: 81270140, sid_hedged: 335781355, sid_usd: 0}, {sid_rmb: 14, sid_hedged: 15, sid_usd: 14})
report(fid, 2024, 2014572572, MANIFEST['efund_bond_2024'], 8,
       {sid_rmb: 642809950, sid_hedged: 312219652, sid_usd: 42711138}, {sid_rmb: 12, sid_hedged: 13, sid_usd: 12})

# Gaoteng. Unlisted distribution classes are not assigned a fabricated zero.
fid = 'FS0000E1M6'
non_names = ['HKD A Hedged accumulation', 'HKD A Hedged distribution', 'USD A accumulation', 'USD A distribution', 'USD B accumulation', 'CNH I Hedged accumulation', 'USD I accumulation', 'USD I distribution']
data = {
    2021: (251828779, [1454098,17662608,14469318,0], [14258735,12325965,17199449,16008228,67509784,37832,68204295,22698467], 'gaoteng_2022', 10, 33),
    2022: (77081313, [1212424,1780044,0,0], [6173679,7187352,6870179,8698394,21037159,280196,23841886,0], 'gaoteng_2022', 10, 33),
    2023: (39506264, [1244052,0,0,0], [5667004,5713038,5346454,6915681,5109460,272809,9237766,0], 'gaoteng_2023', 9, 29),
    2024: (51462845, [20871362,1100350,0,None], [3504826,4898836,5561867,3718786,4514619,275264,7016935,0], None, 13, 11),
}
for year, (total, vals, nonvals, key, total_page, page) in data.items():
    source = MANIFEST[key] if key else {'url': TEMPLATES[fid]['report_url'], 'file': 'work/mrf_reports_20261110/sources/gaoteng_annual_2025.pdf', 'title': 'GaoTeng Asian Income Fund Annual Report 2025'}
    values = dict(zip(['F00001CNMJ','F00001CNMM','F00001CNMN','F00001CNMK'], vals))
    pages = {sid: page for sid in values}
    if year == 2024:
        pages.update({'F00001CNMJ':11,'F00001CNMM':12,'F00001CNMN':13})
    r = report(fid, year, total, source, total_page, values, pages, comparative=year in [2021,2024], notes='部分派息类未单列金额，单类保留缺失。报告完整非MRF类别可与总额勾稽，MRF合计采用差额法。')
    residual(r, non_names, nonvals, '10–13' if year == 2024 else str(page))

# Haitong. Performance record contains direct USD assets for each class.
fid = 'FS0000CK75'
source22 = {'url':'https://e.ccb.com/chn/attachDir/2023/04/2023042716123432051.pdf', 'file':'work/mrf_history_20261110/sources/root/haitong_2022.pdf', 'title':'海通亚洲高收益债券基金2022年度报告'}
source25 = {'url': TEMPLATES[fid]['report_url'], 'file':'work/mrf_reports_20261110/sources/haitong_annual_2025.pdf', 'title':'海通亚洲总收益债券基金2025年度报告','period_end':'2025-12-31'}
for year,total,vals,source,page in [
    (2021,254489178,[10036473,25298911,76],source22,53),
    (2022,36460705,[1936200,3022886,60],source22,53),
    (2023,15952103,[1663417,8873,55],source25,62),
    (2024,14051170,[1755485,7971,60],source25,62),
]:
    r = report(fid,year,total,source,9 if year<2023 else (10 if year==2024 else 12),dict(zip(['F00001CQ0V','F00001CQ10','F00001CQ0Z'],vals)),{sid:page for sid in ['F00001CQ0V','F00001CQ10','F00001CQ0Z']},comparative=year!=2022,notes='旧名海通亚洲高收益债券基金。类别资产来自报告业绩记录的历史直接披露，统一美元。'+('2023母总额对应2025年报变动表2024-01-01期初结转，并与PDF62各类2023-12-31资产合计精确勾稽。' if year==2023 else ''))
    r['basis'] = '原版招募说明书交易净资产口径'
    r['trading_total_net_assets_native'] = total
    r['trading_asset_currency'] = 'USD'

# UBS. Accounting and trading NAV differ in 2021, use accounting for both numerator and denominator.
fid = 'FS0000D4JG'
for year,total,value,key,total_page,class_page in [
    (2021,61911402,99781,'ubs_2022_candidate',11,34),
    (2022,46909652,79544,'ubs_2022_candidate',11,33),
    (2023,42439651,55856,'ubs_2023',13,37),
    (2024,45284459,83966,'ubs_2024',13,38),
]:
    report(fid,year,total,MANIFEST[key],total_page,{'F00001CIBO':value},{'F00001CIBO':class_page},comparative=year==2021,notes='采用会计净资产。2021年M人民币类交易资产为99,786美元，会计资产为99,781美元，本表采用后者。' if year==2021 else '')

# China Equity Dividend. The current MRF class launched 20 October2026.
fid = 'FS0000D6WK'
source25 = {'url':TEMPLATES[fid]['report_url'], 'file':'work/official_sources/root/efund11_annual.pdf', 'title':'E Fund (HK) China Equity Dividend Fund Annual Report 2025','period_end':'2025-12-31'}
for year,total,source,page in [
    (2021,1089783567,MANIFEST['efund_equity_2022'],13),
    (2022,628275060,MANIFEST['efund_equity_2022'],13),
    (2023,388971531,source25,12),
    (2024,285652233,source25,8),
]:
    r = report(fid,year,total,source,page,{}, {},currency='HKD',comparative=year!=2022,
               notes='当前MRF清单仅M人民币累积类，2026-10-20首发，历史单类规模不适用，汇总贡献为0。' + ('2023期末母基金净资产采用2025年报变动表所列2024-01-01期初结转余额388,971,531港元，期初余额对应上年度结转，已明确标记取数方式。' if year==2023 else ''))
    for c in r['mrf_classes']:
        c.update({'net_assets_native':None,'applicable':False,'not_issued':True,'status':'报告期未发行','method':'截至报告期尚未发行','notes':'M人民币累积类2026-10-20发行，历史不适用。','status_evidence_url':c.get('source_url'),'status_evidence_pdf_page':page})
    if year==2023:
        r['source_notes']='后续报告期初结转余额。2025年报PDF53明确列2023-12-31历史类别记录，使用交易估值口径，与会计结转金额差71,493港元，本表保持会计基准。'
        r['actual_source_report_period_end']='2025-12-31'

# Preserve already validated 2025 observations.
for fid,r in TEMPLATES.items():
    r.update({'target_year':2025,'target_period':'2025','selection_reason':'当年实际财报期末最晚，按实际日期归年'})
    if fid == 'FS0000D6WK':
        for c in r['mrf_classes']:
            c.update({'net_assets_native':None,'applicable':False,'not_issued':True,'status':'报告期未发行','method':'截至报告期尚未发行'})
    FUNDS[fid]['reports'].append(r)

out={'query_date':'2026-11-10','status':'已完成提取','funds':list(FUNDS.values())}
assert sum(len(f['reports']) for f in out['funds'])==25
assert sum(len(r['mrf_classes']) for f in out['funds'] for r in f['reports'])==70
(BASE/'root_history.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('Saved5funds25reports70class observations')
