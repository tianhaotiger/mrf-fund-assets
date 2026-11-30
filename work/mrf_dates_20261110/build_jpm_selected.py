import ast,copy,json,re,fitz
from pathlib import Path
B=Path('work/mrf_dates_20261110');OLD=Path('work/mrf_reports_20261110');TASKS=json.loads((OLD/'jpm_hsbc_schroder_pictet_task.json').read_text());T={t['fund_id']:t for t in TASKS};old=json.loads((OLD/'jpm_hsbc_schroder_pictet_results.json').read_text())
# Reuse the existing table reader without rerunning its source-writing top-level code.
module=ast.parse((OLD/'extract_hsbc_sar.py').read_text());functions=[n for n in module.body if isinstance(n,ast.FunctionDef)];ns={'T':T,'re':re};exec(compile(ast.Module(body=functions,type_ignores=[]),'<existing HSBC readers>','exec'),ns)
new=[]
# Fresh extraction of the current CIT 2026 annual report, current rather than comparative column.
d=fitz.open(B/'sources/hsbc_cit_annual_current.pdf')
for fid,idx,total,tp,up,np in [('FS0000BOCN',4,28195291,9,[12,13],[18,19]),('FS0000D067',8,579013803,9,[12,13],[18,19]),('FS0000E82B',0,402374313,10,[14,15],[20,21])]:
 u=ns['rows'](d,up,0,180,col_index=idx);n=ns['rows'](d,np,0,180,col_index=idx)
 r=ns['meta'](fid,'2026_annual','2026-03-31','HSBC Collective Investment Trust Annual Report 2026',B/'sources/hsbc_cit_annual_current.pdf','https://www.assetmanagement.hsbc.com.hk/api/v1/download/document/hk0000886041/hk/en/annual%20report',total,tp)
 r['all_classes']=ns['classes'](u,n);ns['rec'](ns['match'](r));r.update(basis='基金本位USD每份额NAV口径，与财务状况表总净资产同口径',target_period='2026-06-30',exact_target_date=False,selection_reason='未取得2026-06-30逐类资产，现行官方annual report实际为2026-03-31，较现行2025-09-30中报更新，选为截至2026-11-10最新可得MRF份额数据。',report_status='latest_available_fallback',requested_report_obtained=True,original_report_obtained=True)
 new.append(r)
 print('CIT',fid,len(r['all_classes']),r['mrf_net_assets_by_currency'],r['all_class_reconciliation'])
# SAR exact 2026-06-30, direct Trust Deed class totals and a matching total denominator.
r=copy.deepcopy(next(r for r in old if r['fund_id']=='FSHKG0897G'and r['period_end']=='2025-12-31'))
r.update(report_type='2026_annual',report_name='JPMorgan SAR Hong Kong Fund Annual Report for year ended 30 June 2026',period_end='2026-06-30',publication_date='2026-10-30',source_url='https://am.jpmorgan.com/content/dam/jpm-am-aem/asiapacific/hk/en/regulatory/annual-report/afin_jfsarhkf.pdf',source_pdf=str(B/'sources/jpm_sar_annual_current.pdf'),total_net_assets_native=2698364593,total_pdf_page=8,hkfrs_total_net_assets_native=2697615811,unamortized_formation_expenses=748782,basis='Trust Deed NAV（信托契约净资产）',target_period='2026-06-30',exact_target_date=True,selection_reason='实际期末严格命中2026-06-30，选用2026年度报告，逐类与母基金均为信托契约净资产。',report_status='exact_date_match')
vals=[('Class A (acc) - HKD','HKD',133916507,15),('Class B (acc) - HKD','HKD',2518758405,15),('Class D (acc) - HKD','HKD',9220,15),('Class PRC (acc) - RMB','CNY',8232705,15),('Class PRC (acc) - RMB (hedged)','CNY',23023214,15),('Class PRC (acc) - USD','USD',1220482,16)]
r['all_classes']=[dict(class_name=n,asset_currency=c,assets=v,pdf_page=p,method='direct')for n,c,v,p in vals]
for c in r['mrf_classes']:
 h=next(h for h in r['all_classes']if h['class_name']==c['matched_report_class']);c.update(assets_native=h['assets'],asset_currency=h['asset_currency'],pdf_page=h['pdf_page'])
r.update(mrf_net_assets_by_currency={'CNY':31255919,'USD':1220482},disclosed_mrf_subtotal_by_currency={'CNY':31255919,'USD':1220482});new.append(r)
# Existing exact December 2025 reports are selected for the 2025 target.
for fid in ['FSHKG0897G','FSUSA0BGJK']:
 r=copy.deepcopy(next(r for r in old if r['fund_id']==fid and r['period_end']=='2025-12-31'))
 r.update(target_period='2025-12-31',exact_target_date=True,selection_reason='实际期末严格命中2025-12-31。报告名称为中期/半年度报告，按实际日期选用。',report_status='exact_date_match',basis='Trust Deed NAV（信托契约净资产）'if fid=='FSHKG0897G'else'同日单位数×份额币种NAV近似值，母基金以HKD列报')
 new.append(r)
# Most recent verified reports for other 2026-target funds.
for fid in T:
 if fid in ['FSHKG0897G','FS0000BOCN','FS0000D067','FS0000E82B']:continue
 candidates=[r for r in old if r['fund_id']==fid and r.get('requested_report_obtained',True) and r.get('original_report_obtained',True)]
 r=copy.deepcopy(max(candidates,key=lambda r:r['period_end']))
 r.update(target_period='2026-06-30',exact_target_date=r['period_end']=='2026-06-30',selection_reason='未取得2026-06-30逐类资产，选用截至2026-11-10最新可得MRF份额数据的官方定期报告，实际日期'+r['period_end']+'。较新月报只列母基金规模和类别单位净值，未取得可用同日类别总资产或单位数。',report_status='latest_available_fallback')
 if fid.startswith('FS') and r['english_name'].startswith('JPMorgan'):
  r.update(basis='逐类直接净资产按份额币种披露，母基金以USD列报',source_pdf=str(B/'sources/jpm_unit_semi_current.pdf'))
 if fid in ['FS0000DDWQ','FS0000DDWS']:
  r.update(basis='财报单位数×本位USD每份额NAV近似值',source_pdf=str(B/'sources/hsbc_ift_semi_current.pdf'),mrf_subtotal_status='仅已披露9类MRF份额小计，缺2类CAD/EUR；逐类缺失保持空值',mrf_selected_subtotal_by_currency=copy.deepcopy(r['mrf_net_assets_by_currency']))
  r['notes']='本表11个MRF份额中仅9类有可得数据，CAD/EUR两类未在当前财报全类别表单列，不按0填报。已披露9类合计可用，但不代表11类完整合计。'
 if fid=='FSUSA0BGJK':r['basis']='同日单位数×份额币种NAV近似值，母基金以HKD列报'
 if fid=='FS0000CQAY':r['basis']='同日单位数×份额币种NAV近似值，母基金以USD列报'
 for c in r['mrf_classes']:
  if c['status']=='not_issued_at_report_date':
   c['note']=c.get('note','')+'本次目标为2026-06-30，但所选回退报告实际日期为'+r['period_end']+'，此处仅说明所选报告日未发行，不能表示2026-06-30资产为0。'
 if all(c['status']=='not_issued_at_report_date'for c in r['mrf_classes']):
  r['mrf_net_assets_by_currency']={};r['disclosed_mrf_subtotal_by_currency']={};r['mrf_complete']=False;r['mrf_aggregate_contribution_native']=None;r['mrf_aggregate_note']='最近公开定期报告截止2026-03-31早于全部MRF类2026年4月及6月成立日，未取得这些类发行后的官方资产数据，不填0。';r['report_status']='latest_report_has_no_mrf_data'
 new.append(r)
# Strict December 2025 gaps, retaining identities but no balances from a different day.
for fid,t in T.items():
 if any(r['fund_id']==fid and r['target_period']=='2025-12-31'for r in new):continue
 candidates=sorted([r for r in old if r['fund_id']==fid],key=lambda r:r['period_end'])
 classes=[]
 for c in t['mrf_classes']:
  notissued=c['inception_date']>'2025-12-31'
  classes.append(dict(sec_id=c['sec_id'],isin=c['isin'],code=c['code'],mrf_name=c['name'],mrf_english_name=c.get('english_name'),share_currency=c['currency'],inception_date_morningstar=c['inception_date'],matched_report_class=None,assets_native=None,asset_currency=None,method=None,pdf_page=None,status='not_issued_at_target_date'if notissued else'target_date_data_missing',note=('晨星份额成立日晚于2025-12-31，单类留空。'if notissued else'未取得2025-12-31同日官方类别资产或同日单位数×NAV，不以其他报告期末或母基金规模替代。')))
 r=dict(fund_id=fid,fund_name=t['fund_name'],english_name=t['english_name'],report_type=None,report_name=None,period_end=None,publication_date=None,source_url=None,source_pdf=None,total_net_assets_native=None,total_currency=None,total_pdf_page=None,all_classes=[],mrf_classes=classes,mrf_net_assets_by_currency={},mrf_complete=False,original_report_obtained=False,requested_report_obtained=False,target_period='2025-12-31',exact_target_date=False,report_status='exact_target_date_missing',selection_reason='2025年必须实际2025-12-31。已核实可得报告实际日期为'+','.join(sorted(set(r['period_end']for r in candidates)))+'，均不等于12/31；未取得官方同日逐类资产统计表或可复算的同日单位数，保留缺失。',checked_reports=[dict(report_name=r['report_name'],period_end=r['period_end'],source_url=r['source_url'],source_pdf=r['source_pdf'])for r in candidates],basis=None)
 new.append(r)
for r in new:
 r['query_date']='2026-11-10';r['expected_mrf_count']=len(r['mrf_classes']);r['covered_mrf_count']=sum(c.get('assets_native')is not None for c in r['mrf_classes']);r['not_issued_mrf_count']=sum('not_issued' in c['status']for c in r['mrf_classes']);r['unknown_mrf_secids']=[c['sec_id']for c in r['mrf_classes']if c.get('assets_native')is None and 'not_issued'not in c['status']];r['all_report_classes_count']=len(r['all_classes']);r['disclosed_mrf_subtotal_by_currency']=copy.deepcopy(r['mrf_net_assets_by_currency'])
 # Recompute metadata after selection. Never substitute a partial sum for complete MRF assets.
 r['mrf_subtotal_is_partial']=bool(r['unknown_mrf_secids']);r['mrf_report_date']=r['period_end']
new.sort(key=lambda r:(list(T).index(r['fund_id']),r['target_period']))
assert len(new)==30 and len({(r['fund_id'],r['target_period'])for r in new})==30
(B/'jpm_selected.json').write_text(json.dumps(new,ensure_ascii=False,indent=2))
for r in new:print(r['fund_id'],r['target_period'],r['period_end'],r['report_status'],r['covered_mrf_count'],r['mrf_net_assets_by_currency'])
