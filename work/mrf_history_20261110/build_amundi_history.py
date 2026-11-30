import copy,json,pathlib,re,fitz
ROOT=pathlib.Path('work/mrf_history_20261110');SRC=ROOT/'sources/amundi_bea_boc'
CURRENT=json.load(open('work/mrf_dates_20261110/amundi_selected.json'))
HIST=json.load(open(ROOT/'amundi_history.json'))
FUNDS={f['fund_id']:f for f in HIST['funds']}

def save():
 known=[r for f in FUNDS.values() for r in f['reports'] if r.get('period_end')]
 HIST['funds']=list(FUNDS.values());HIST['status']='分批处理中';HIST['qa_summary']={'fund_count':len(FUNDS),'target_slots':75,'class_slots':190,'report_slots_with_date':len(known),'reports_with_total':sum(r.get('total_net_assets_native') is not None for r in known),'classes_with_assets':sum(c.get('assets_native') is not None for r in known for c in r['mrf_classes'])}
 (ROOT/'amundi_history.json').write_text(json.dumps(HIST,ensure_ascii=False,indent=2)+'\n')

def put(fid,y,r):
 r['target_year']=y;r['target_period']=str(y);r['selection_reason']='当年实际财报期末最晚，按实际日期归年';r['status']='已完成提取'
 f=FUNDS[fid];i=next(i for i,x in enumerate(f['reports']) if x['target_year']==y);f['reports'][i]=r

def finish(r):
 cs=r['mrf_classes'];known=[c for c in cs if c.get('assets_native') is not None];absent=[c for c in cs if c.get('not_issued')]
 by={}
 for c in known:by[c['asset_currency']]=by.get(c['asset_currency'],0)+c['assets_native']
 r['mrf_sum_native_by_currency']=by;r['mrf_values_available']=len(known);r['mrf_not_issued_count']=len(absent);r['mrf_values_missing']=len(cs)-len(known)-len(absent)
 r['mrf_sum_native']=next(iter(by.values())) if len(by)==1 else (0 if len(absent)==len(cs) else None);r['mrf_sum_currency']=next(iter(by)) if len(by)==1 else (r.get('total_net_assets_currency') if len(absent)==len(cs) else None)
 r['mrf_sum_is_partial']=r['mrf_values_missing']>0 and bool(known);r['mrf_coverage_status']='部分' if r['mrf_sum_is_partial'] else ('完整' if r['mrf_values_missing']==0 else '缺失')
 for c in cs:
  c['source_url']=c.get('source_url') or r.get('report_url');c['assets_date']=r['period_end'] if c.get('assets_native') is not None else None;c['basis']=r.get('basis')
 return r

# Reuse the validated 2025 December-end reports for Amundi, BEA and BOCHK Wealth.
for f in CURRENT['funds']:
 fid=f['fund_id']
 if fid in ['FSHKG05HDB','FSHKG05HDE']:continue
 r=copy.deepcopy(next(r for r in f['reports'] if r['target_period']=='2025-12-31'));put(fid,2025,finish(r))
# BOCI's latest actual fiscal report end in calendar 2025 is September30.
for fid,total,curr,page in [('FSHKG05HDB',201318721,'USD',136),('FSHKG05HDE',2541453417,'HKD',135)]:
 f=FUNDS[fid]
 r={'target_year':2025,'period_end':'2025-09-30','report_name':'BOCHK Investment Funds Interim Report as of30September2025','report_url':'https://www.boci-pru.com.hk/Doc/Unit_Trust_Fund_Reports_C/BOCHK_IR.pdf','report_file':str(pathlib.Path('work/mrf_reports_20261110/sources/amundi_bea_boc/boc_invest_interim.pdf').resolve()),'report_currency':curr,'total_net_assets_native':total,'total_net_assets_currency':curr,'total_source_pdf_page':page,'basis':'基金定期报告净资产口径','mrf_classes':[],'notes':['当年期末最晚定期报告为9月30日，中报A类合并币种披露，人民币份额单独规模未披露。']}
 for c in f['mrf_classes_input']:
  x={'sec_id':c['sec_id'],'isin':c['isin'],'code':c['code'],'morningstar_name':c['name'],'share_currency':c['currency'],'report_class_name':c['english_name'],'assets_native':None,'asset_currency':None,'method':'A类合并币种资产无法拆分','source_pdf_page':page,'issued_status':'已发行，报告期单独币种规模未披露','not_issued':False}
  if c['code']=='968195':x.update({'method':'截至报告期尚未发行，不适用','issued_status':'截至2025-09-30尚未发行','not_issued':True,'launch_date':'2025-12-18','issuance_evidence_url':'https://www.boci-pru.com.hk/Doc/Unit_Trust_Factsheet_E/BOC-GEQ_FS_E.pdf','issuance_evidence_pdf_page':1})
  r['mrf_classes'].append(x)
 put(fid,2025,finish(r))
save();print(HIST['qa_summary'])
