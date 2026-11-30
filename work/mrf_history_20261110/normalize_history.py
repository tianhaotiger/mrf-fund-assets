import collections
import json
import math
import os
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
BASE = Path(os.environ.get('MRF_BUILD_DIR', SOURCE))
WORK = SOURCE.parent


def read(path):
    return json.loads(path.read_text())


def first(obj, *keys):
    return next((obj[k] for k in keys if obj.get(k) is not None), None)


def prose(value):
    if value is None:
        return ''
    if isinstance(value, str):
        return ' '.join(value.split())
    if isinstance(value, list):
        return ' '.join(filter(None, (prose(x) for x in value)))
    if isinstance(value, dict):
        return json.dumps(value, ensure_ascii=False, separators=(',', ':'))
    return str(value)


def currency(value):
    return {'RMB': 'CNY', '人民币': 'CNY', 'US$': 'USD', 'HK$': 'HKD'}.get(value, value)


def flatten(data):
    if isinstance(data, list):
        return data
    return [dict(r, fund_id=f['fund_id']) for f in data['funds'] for r in f['reports']]


export = read(WORK / 'mrf_rebuild/export_data.json')
records = {x['sec_id']: x for x in export['records']}
funds = {}
for item in export['records']:
    funds.setdefault(item['fund_id'], {'fund_id': item['fund_id'], 'fund_name': item['fund_name'], 'sec_ids': []})['sec_ids'].append(item['sec_id'])

raw_reports = []
for group in ['root', 'amundi', 'jpm', 'other']:
    raw_reports += [dict(r, group=group) for r in flatten(read(SOURCE / f'{group}_history.json'))]
    if BASE != SOURCE:
        raw_reports += [dict(r, group=group) for r in flatten(read(BASE / f'{group}_history.json'))]
    for r in flatten(read(WORK / f'mrf_dates_20261110/{group}_selected.json')):
        if r.get('target_period') == '2026-06-30':
            raw_reports.append(dict(r, target_year=2026, group=group))
(BASE / 'all_raw_reports.json').write_text(json.dumps(raw_reports, ensure_ascii=False, indent=2))

reports, classes = [], []
for raw in raw_reports:
    year = int(raw['target_year'])
    fid = raw['fund_id']
    rid = f'{fid}_{year}'
    stat = prose(first(raw, 'report_status', 'status'))
    pre_fund = '尚未成立' in stat
    terminated = year == 2026 and '终止' in stat
    period_end = first(raw, 'period_end', 'report_end')
    if terminated or pre_fund:
        period_end = None
    if year < 2026 and period_end:
        assert period_end[:4] == str(year), (rid, period_end)
    missing_report = period_end is None and not pre_fund and not terminated
    total = raw.get('total_net_assets_native') if not (pre_fund or terminated) else None
    r = {
        'report_id': rid, 'group': raw['group'], 'fund_id': fid, 'fund_name': funds[fid]['fund_name'],
        'year': year, 'period': str(year) if year < 2026 else '2026年中',
        'target_period': str(year) if year < 2026 else '2026-06-30',
        'selection_reason': prose(raw.get('selection_reason')) or ('当年实际财报期末最晚，按实际日期归年' if year < 2026 else '6月30日优先，缺同日数据则回退已取得最新可用MRF报告'),
        'period_end': period_end, 'total_native': total,
        'total_currency': currency(first(raw, 'total_net_assets_currency', 'currency', 'asset_currency', 'total_currency', 'report_currency')),
        'basis': prose(first(raw, 'basis', 'total_basis')) or '定期报告净资产口径',
        'total_page': prose(first(raw, 'total_source_page', 'total_source_pdf_page', 'total_pdf_page')),
        'source_url': prose(first(raw, 'report_url', 'source_url')),
        'report_name': prose(first(raw, 'report_title', 'report_name')),
        'source_status': '母基金尚未成立' if pre_fund else '基金已终止，本期不适用' if terminated else '当年报告未取得' if missing_report else '官网报告索引核验，原报未取得' if 'indexed_report_only' in stat else '后续报告历史列' if ('comparative' in stat or 'comparative' in prose(raw.get('basis'))) else '报告已取得',
        'available': bool(period_end), 'terminated': terminated, 'pre_fund': pre_fund, 'missing': missing_report,
        'notes': prose(first(raw, 'notes', 'note')) + ' ' + prose(raw.get('basis_note')),
        'source_notes': prose(raw.get('source_notes')),
        'summary_note': prose(raw.get('summary_note')),
        'latest_within_year_verified': raw.get('latest_within_year_verified'),
        'accounting_total': first(raw, 'accounting_total_net_assets_native', 'hkfrs_total_net_assets_native'),
        'accounting_currency': currency(first(raw, 'accounting_total_currency', 'accounting_asset_currency', 'total_currency')),
        'accounting_source_url': first(raw, 'accounting_report_url', 'accounting_source_url') or first(raw, 'report_url', 'source_url'),
        'accounting_page': first(raw, 'accounting_total_pdf_page', 'accounting_source_pdf_page'),
        'trading_total': raw.get('trading_total_net_assets_native'),
        'trading_currency': currency(raw.get('trading_asset_currency')),
        'trading_source_url': first(raw, 'trading_report_url', 'trading_source_url') or first(raw, 'report_url', 'source_url'),
        'trading_page': first(raw, 'trading_total_pdf_page', 'trading_source_pdf_page'),
        'reconciliation': first(raw, 'all_classes_reconciliation', 'all_class_reconciliation', 'reconciliation') or {},
        'source_report_end': first(raw, 'actual_source_report_period_end', 'source_report_end', 'evidence_report_period_end', 'report_actual_period_end', 'actual_report_end', 'report_period_end') or period_end,
        'reference_date': first(raw, 'period_end', 'report_end', 'latest_available_interim_date') if missing_report else None,
        'reference_url': prose(first(raw, 'source_url', 'latest_available_interim_url')) if missing_report else '',
        'aggregate_override_native': None, 'aggregate_override_currency': None,
        'non_mrf_native': None, 'override_method': '',
        'conditional_interval': raw.get('mrf_residual_candidate_interval'),
    }
    if period_end and r['source_report_end'] != period_end and 'indexed_report_only' not in stat:
        r['source_status'] = '后续报告历史列'
        if raw.get('evidence_report_period_end'):
            r['report_name'] = f"{r['source_report_end']}定期报告，{period_end}历史列"
    if not r['accounting_currency']:
        r['accounting_currency'] = r['total_currency']
    if '会计' in r['basis'] and r['accounting_total'] is None:
        r['accounting_total'] = total
    if any(x in r['basis'] for x in ['trading', '招募说明书', 'Trust Deed']) and r['trading_total'] is None:
        r['trading_total'], r['trading_currency'] = total, r['total_currency']
    if raw.get('mrf_aggregate_complete'):
        r['aggregate_override_native'] = raw['mrf_aggregate_override_native']
        r['aggregate_override_currency'] = currency(raw['mrf_aggregate_override_currency'])
        r['override_method'] = raw['mrf_aggregate_override_method']
        r['non_mrf_native'] = r['reconciliation'].get('non_mrf_sum')
    if '差额法' in prose(raw.get('mrf_subtotal_status')):
        r['aggregate_override_native'] = raw['mrf_total_net_assets_native']
        r['aggregate_override_currency'] = currency(raw['mrf_total_asset_currency'])
        r['non_mrf_native'] = raw.get('mrf_non_mrf_total_native')
        r['override_method'] = raw.get('mrf_total_method', '全部份额总NAV减全部非MRF类别NAV')
        r['notes'] += ' ' + prose(raw.get('mrf_non_mrf_coverage'))
    assert set(c['sec_id'] for c in raw['mrf_classes']) == set(funds[fid]['sec_ids']), rid
    for c in raw['mrf_classes']:
        sid = c['sec_id']
        source = records[sid]
        method = prose(c.get('method'))
        class_status = prose(first(c, 'status', 'issued_status'))
        not_issued = bool(c.get('not_issued')) or c.get('applicable') is False or any(x in class_status + method for x in ['尚未发行','尚未发售','未发行','未发售','not_issued_at_report_date'])
        value = first(c, 'net_assets_native', 'assets_native')
        candidate = c.get('candidate_assets_native')
        approximate = c.get('is_approximate') or any(x in method for x in ['乘','×','测算','近似','approximate'])
        kind = '近似测算' if approximate else '直接披露'
        status = '母基金尚未成立' if pre_fund else '基金终止，不适用' if terminated else '报告期未发行' if not_issued else '当年报告未取得' if missing_report else '测算勾稽待核' if value is None and candidate is not None else '单类规模缺失' if value is None else '明确零余额' if value == 0 else kind
        if pre_fund or terminated or not_issued or missing_report:
            value, candidate = None, None
        item = {
            'report_id': rid, 'fund_id': fid, 'fund_name': r['fund_name'], 'year': year, 'period': r['period'],
            'period_end': period_end, 'sec_id': sid, 'name': source['name'], 'isin': source.get('isin'), 'code': source.get('code'),
            'assets_date': first(c,'assets_date','asset_date') or (period_end if value is not None else None),
            'share_currency': currency(source.get('currency')), 'inception_date': source.get('inception_date'),
            'report_class': prose(first(c, 'report_class_name','matched_report_class','report_class')),
            'assets_native': value, 'asset_currency': currency(c.get('asset_currency')),
            'units': first(c,'units','units_outstanding'), 'nav': first(c,'nav','unit_nav','nav_per_unit'),
            'method': {'direct':'财报直接披露','units_x_nav_approximate':'同日单位数×同日NAV（近似）'}.get(method,method),
            'kind': kind, 'status': status, 'not_issued': not_issued,
            'page': prose(first(c,'source_page','source_pdf_page','pdf_page')),
            'nav_page': prose(c.get('nav_pdf_page')), 'candidate_native': candidate,
            'notes': ' '.join(filter(None,[prose(first(c,'notes','note')),prose(c.get('date_note')),prose(first(c,'match_evidence_note','issuance_note','issuance_evidence')),prose(c.get('issuance_evidence_note')),f"官方发行日{c['launch_date']}" if c.get('launch_date') else '',f"该类别金额来源报告实际期末{c['source_report_end']}" if c.get('source_report_end') else ''])),
            'basis': prose(first(c,'asset_basis','basis')) or r['basis'],
            'source_url': prose(c.get('source_url')) or r['source_url'],
            'evidence_url': prose(first(c,'status_evidence_url','match_evidence_source_url','issuance_evidence_url')),
            'evidence_page': prose(first(c,'status_evidence_pdf_page','match_evidence_pdf_page','issuance_evidence_pdf_page')),
            'official_launch_date': first(c,'launch_date','official_launch_date'),
            'issuance_evidence_note': prose(c.get('issuance_evidence_note')),
            'morningstar_url': source.get('source',''),
        }
        if value is not None:
            assert item['source_url'] and item['asset_currency'] and period_end, item
        if approximate and value is not None and item['units'] is not None and item['nav'] is not None:
            assert math.isclose(item['units']*item['nav'],value,rel_tol=1e-10,abs_tol=0.0001), (rid,sid)
        classes.append(item)
    reports.append(r)

order = {fid:i for i,fid in enumerate(funds)}
reports.sort(key=lambda r:(order[r['fund_id']],r['year']))
report_order = {r['report_id']:i for i,r in enumerate(reports)}
classes.sort(key=lambda c:(report_order[c['report_id']],funds[c['fund_id']]['sec_ids'].index(c['sec_id'])))
years = sorted({r['year'] for r in reports})
assert len(reports)==len(funds)*len(years) and len({r['report_id'] for r in reports})==len(reports)
assert len(classes)==len(records)*len(years) and len({(c['report_id'],c['sec_id']) for c in classes})==len(classes)

# Run the FX builder after assembling the current date inventory.
import subprocess, sys
subprocess.run([sys.executable,str(SOURCE/'build_fx_history.py')],check=True,capture_output=True,text=True)
fx_rows = read(BASE/'fx_all_periods.json')['records']
fx = {(r['period_end'],r['currency']):r for r in fx_rows}


def convert(value,curr,date):
    if value is None:
        return None
    assert (date,curr) in fx and fx[(date,curr)]['rate'] is not None, (date,curr)
    return value*fx[(date,curr)]['rate']/100000000


for r in reports:
    cc = [c for c in classes if c['report_id']==r['report_id']]
    r['expected_count']=len(cc)
    r['amount_count']=sum(c['assets_native'] is not None for c in cc)
    r['not_issued_count']=sum(c['status']=='报告期未发行' for c in cc)
    r['not_applicable_count']=sum(c['status'] in ['母基金尚未成立','基金终止，不适用'] for c in cc)
    r['unknown_count']=len(cc)-r['amount_count']-r['not_issued_count']-r['not_applicable_count']
    r['total_rmb_bn']=convert(r['total_native'],r['total_currency'],r['period_end'])
    for c in cc:
        c['assets_rmb_bn']=convert(c['assets_native'],c['asset_currency'],c['period_end'])
        c['candidate_rmb_bn']=convert(c['candidate_native'],c['asset_currency'],c['period_end'])
    complete=r['amount_count']+r['not_issued_count']==len(cc)
    subtotal=sum(c['assets_rmb_bn'] or 0 for c in cc)
    r['unissued_without_report']=r['missing'] and r['not_issued_count']==len(cc)
    r['mrf_subtotal_rmb_bn']=subtotal if r['amount_count'] else 0 if complete and (r['available'] or r['unissued_without_report']) else None
    r['mrf_complete_rmb_bn']=None
    if r['aggregate_override_native'] is not None:
        assert r['aggregate_override_currency']==r['total_currency']
        assert r['non_mrf_native'] is not None and math.isclose(r['total_native']-r['non_mrf_native'],r['aggregate_override_native'],abs_tol=0.01), (r['report_id'],r['total_native'],r['non_mrf_native'],r['aggregate_override_native'])
        r['mrf_complete_rmb_bn']=convert(r['aggregate_override_native'],r['aggregate_override_currency'],r['period_end'])
        r['coverage']='差额法合计完整，单类有缺口'
    elif r['pre_fund']:
        r['coverage']='母基金尚未成立'
    elif r['terminated']:
        r['coverage']='基金已终止，本期不适用'
    elif complete:
        r['mrf_complete_rmb_bn']=subtotal
        r['coverage']='当年财报未取得，表内份额均未发行，贡献0' if r['unissued_without_report'] else '表内份额均未发行，贡献0' if r['not_issued_count']==len(cc) else '完整，含近似测算' if any(c['kind']=='近似测算' and c['assets_native'] is not None for c in cc) else '完整，直接披露'
    else:
        r['coverage']='当年报告未取得' if r['missing'] else f"已得{r['amount_count']}/{len(cc)}类小计，缺{r['unknown_count']}类" if r['amount_count'] else 'MRF单类规模未取得或未拆分'
    r['fallback_no_issued']=r['year']==2026 and r['available'] and r['period_end']!='2026-06-30' and r['not_issued_count']==len(cc)
    if r['fallback_no_issued']:
        r['mrf_complete_rmb_bn']=r['mrf_subtotal_rmb_bn']=None
        r['coverage']='回退报告时MRF尚未发行，目标规模缺失'
    r['uses_partial_subtotal']=r['mrf_complete_rmb_bn'] is None and r['amount_count']>0
    r['mrf_selected_rmb_bn']=r['mrf_subtotal_rmb_bn'] if r['uses_partial_subtotal'] else r['mrf_complete_rmb_bn']
    r['mrf_ratio']=r['mrf_selected_rmb_bn']/r['total_rmb_bn'] if r['mrf_selected_rmb_bn'] is not None and r['total_rmb_bn'] else None
    if r['mrf_ratio'] is not None:
        assert 0<=r['mrf_ratio']<1.01,(r['report_id'],r['mrf_ratio'])

stats={'funds':len(funds),'share_classes':len(records),'report_slots':len(reports),'class_slots':len(classes),
       'class_statuses':dict(collections.Counter(c['status'] for c in classes)),
       'by_year':{str(y):{'total_available':sum(r['year']==y and r['total_native'] is not None for r in reports),
                         'mrf_selected':sum(r['year']==y and r['mrf_selected_rmb_bn'] is not None for r in reports),
                         'mrf_positive':sum(r['year']==y and (r['mrf_selected_rmb_bn'] or 0)>0 for r in reports),
                         'partial':sum(r['year']==y and r['uses_partial_subtotal'] for r in reports),
                         'not_issued':sum(r['year']==y and r['not_issued_count']==r['expected_count'] for r in reports),
                         'fund_not_applicable':sum(r['year']==y and (r['pre_fund'] or r['terminated']) for r in reports)} for y in years}}
out={'funds':list(funds.values()),'reports':reports,'classes':classes,'fx':fx_rows,'stats':stats}
(BASE/'canonical.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(stats,ensure_ascii=False,indent=2))
