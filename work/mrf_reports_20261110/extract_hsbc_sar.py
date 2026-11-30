import json,re,fitz,shutil
from pathlib import Path
B=Path('work/mrf_reports_20261110');S=B/'sources';TASKS=json.loads((B/'jpm_hsbc_schroder_pictet_task.json').read_text());T={t['fund_id']:t for t in TASKS}
reports=[]
def meta(fid,typ,end,name,file,url,total,page,**extra):
 t=T[fid]
 return dict(fund_id=fid,fund_name=t['fund_name'],english_name=t['english_name'],report_type=typ,report_name=name,period_end=end,source_pdf=str(file),source_url=url,total_net_assets_native=total,total_currency='USD',total_pdf_page=page,original_report_obtained=True,**extra)
def match(r):
 t=T[r['fund_id']];out=[];sums={};classes=r['all_classes']
 for c in t['mrf_classes']:
  raw=c.get('english_name') or c['name'];m=re.search(r'\b(BM3H|BM3O|BM2|BCH|BCO|BC)[ -]+(USD|HKD|RMB|AUD|EUR|CAD)\b',raw)
  if not m:
   label=re.search(r'\b(BM3H|BM3O|BM2|BCH|BCO|BC)',raw).group(1);cur='CAD' if '加元' in raw else 'EUR';key=label+' '+cur
  else:key=m.group(1)+' '+m.group(2)
  hits=[h for h in classes if h.get('signature')==key]
  d=dict(sec_id=c['sec_id'],isin=c['isin'],code=c['code'],mrf_name=c['name'],mrf_english_name=c.get('english_name'),share_currency=c['currency'],inception_date_morningstar=c['inception_date'],matched_report_class=None,assets_native=None,asset_currency=None,method=None,pdf_page=None)
  if c['inception_date']>r['period_end']:
   d.update(status='not_issued_at_report_date',note='晨星成立日晚于报告期末，单份额不适用。')
  elif len(hits)==1:
   h=hits[0];d.update(status='available' if h['units_outstanding'] else 'explicit_zero_units',matched_report_class=h['class_name'],assets_native=h['assets'],asset_currency='USD',method='units_x_nav_approximate',pdf_page=h['units_pdf_page'],nav_pdf_page=h['nav_pdf_page'],units_outstanding=h['units_outstanding'],nav_per_unit=h['nav_per_unit'],rounding_bound_native=h['rounding_bound'],note='同日份额数×财报本位USD每份净资产，份额名中的HKD/RMB等不改变财报金额的USD币种。单位数取整、NAV三位小数，故为近似值。');sums['USD']=sums.get('USD',0)+h['assets']
  else:d.update(status='not_separately_listed',note='按ISIN对应的BM3H加元/欧元类别核对，财报全类别份额数及NAV表未单列此类。未将缺列金额当作0。')
  out.append(d)
 r.update(mrf_classes=out,mrf_net_assets_by_currency=sums,mrf_complete=all(c['status']!='not_separately_listed' for c in out))
 return r

def rows(doc,pages,right,label_limit,mode=None,col_index=None):
 out={}
 for pi in pages:
  ws=doc[pi-1].get_text('words')
  if col_index is not None:
   ys=sorted([w for w in ws if w[4] in ['2025','2026'] and 150<w[1]<190],key=lambda w:w[0])
   right=ys[col_index][2]
  nav_locations=doc[pi-1].search_for('Net asset value per unit')
  nav_y=min((a.y0 for a in nav_locations),default=10000)
  for n in ws:
   if mode=='units' and n[1]>nav_y:continue
   if mode=='nav' and n[1]<nav_y:continue
   if abs(n[2]-right)>3.1 or not re.fullmatch(r'[\d,.]+|[-–]',n[4]):continue
   label=' '.join(w[4] for w in sorted(ws,key=lambda w:w[0]) if w[0]<label_limit and abs(w[1]-n[1])<1)
   if 'Class' not in label and 'class' not in label:continue
   m=re.search(r'(AC|AM\w*|BC|BCH|BCO|BM\w*|IC|ID2|IM2|ZD2|ZC)\s*[–-]\s*(USD|HKD|RMB|AUD|EUR|CAD|GBP|SGD|NZD)',label)
   if m:out[m.group(1)+' '+m.group(2)]={'name':label,'value':float(n[4].replace(',','')) if n[4] not in '-–' else 0,'page':pi}
 return out

def classes(units,nav):
 result=[]
 for k,u in units.items():
  n=nav.get(k)
  if n is None:continue
  if not u['value']:continue
  v=u['value']*n['value'];bound=u['value']*.0005+abs(n['value'])*.5+.00025
  result.append(dict(class_name=u['name'],signature=k,asset_currency='USD',assets=v,units_outstanding=u['value'],nav_per_unit=n['value'],units_pdf_page=u['page'],nav_pdf_page=n['page'],rounding_bound=bound,method='units_x_nav_approximate'))
 return result

def rec(r):
 total=sum(c['assets'] for c in r['all_classes']);bound=sum(c['rounding_bound'] for c in r['all_classes']);diff=total-r['total_net_assets_native']
 r['all_class_reconciliation']=dict(status='within_disclosure_rounding_bound' if abs(diff)<=bound else 'outside_rounding_bound',sum_native=total,total_native=r['total_net_assets_native'],difference_native=diff,absolute_rounding_bound_native=bound,currency='USD',note='单位数按整数、NAV按0.001披露。误差上限含两者四舍五入影响；若类已零份额则不纳入。')
 return r
# IFT
for typ,end,file,origin in [('2026_interim','2026-01-31','hsbc_ift_interim2026.pdf','hsbc_ift_semi.pdf'),('2025_annual','2025-07-31','hsbc_ift_annual2025.pdf','hsbc_ift_annual.pdf')]:
 p=S/file;shutil.copy2(Path('work/official_sources/jpm_hsbc')/origin,p);d=fitz.open(p)
 for fid,sp,np,total,tp in [('FS0000DDWQ',[3,4],[4],2508857332,3),('FS0000DDWS',[110,111],[111,112],791590267,110)]:
  if typ=='2026_interim':u=rows(d,sp,331.67,270,"units");n=rows(d,np,331.67,270,"nav")
  else:u=rows(d,[8],232.45 if fid=='FS0000DDWQ' else 385.52,190);n=rows(d,[9],232.45 if fid=='FS0000DDWQ' else 385.52,190);total=3047010692 if fid=='FS0000DDWQ' else 1039050026;tp=7
  r=meta(fid,typ,end,'HSBC Investment Funds Trust '+('Interim Report 2026' if typ=='2026_interim' else 'Annual Report 2025'),p,'https://www.assetmanagement.hsbc.com.hk/api/v1/download/document/hk0000349503/hk/en/'+('semi%20annual%20report' if typ=='2026_interim' else 'annual%20report'),total,tp)
  r['all_classes']=classes(u,n);reports.append(rec(match(r)))
# CIT 2025 comparative column and latest reference interim
for typ,end,file,is_ref in [('2025_annual','2025-03-31','hsbc_cit_annual2026_comparatives.pdf',False),('2026_interim','2025-09-30','hsbc_cit_current_semi.pdf',True)]:
 p=S/file
 if not is_ref:shutil.copy2('work/official_sources/jpm_hsbc/hsbc_cit_annual.pdf',p)
 d=fitz.open(p)
 for fid in ['FS0000BOCN','FS0000D067','FS0000E82B']:
  if not is_ref:
   idx={'FS0000BOCN':5,'FS0000D067':9,'FS0000E82B':1}[fid];up=[12,13] if fid!='FS0000E82B' else [14,15];np=[18,19] if fid!='FS0000E82B' else [20,21];right=[246.0355,304.5955,362.9155,421.2355,479.7955,538.1155,596.4355,654.9955,713.3155,771.6355][idx];limit=180
   total,tp={'FS0000BOCN':(36067512,9),'FS0000D067':(1019741110,9),'FS0000E82B':(98185108,10)}[fid]
  else:
   up=[6] if fid=='FS0000BOCN' else [7];np=[10] if fid=='FS0000BOCN' else [11];idx=4 if fid=='FS0000BOCN' else (0 if fid=='FS0000D067' else 2)
   ys=sorted([w for w in d[up[0]-1].get_text('words') if w[4]=='2025' and 130<w[1]<145],key=lambda w:w[0]);right=ys[idx][2];limit=105
   total,tp={'FS0000BOCN':(34689281,3),'FS0000D067':(784849957,4),'FS0000E82B':(110783149,4)}[fid]
  u=rows(d,up,right,limit,col_index=idx if not is_ref else None);n=rows(d,np,right,limit,col_index=idx if not is_ref else None)
  url='https://www.assetmanagement.hsbc.com.hk/api/v1/download/document/'+('hk0000317518/hk/en/semi%20annual%20report' if is_ref else 'hk0000886041/hk/en/annual%20report')
  r=meta(fid,typ,end,'HSBC Collective Investment Trust '+('Interim Report 2025' if is_ref else 'Annual Report 2026 - 2025 comparative column'),p,url,total,tp)
  if not is_ref:r.update(original_report_obtained=False,actual_source_report_period_end='2026-03-31',note='未取得独立2025年报，金额来自2026年报同一基金2025-03-31比较列。')
  else:r.update(requested_report_obtained=False,report_status='2026_interim_missing_reference_only',note='官方现行中报链接仍为Interim Report 2025，实际期末2025-09-30。本条仅作最新可得中报参考，不能冒作2026中报。')
  r['all_classes']=classes(u,n);reports.append(rec(match(r)))
# SAR direct
fid='FSHKG0897G';t=T[fid]
for typ,end,file,url,total,hkfrs,adj,totalpg,vals in [
 ('2026_interim','2025-12-31','jpm_sar_semi_2026.pdf','https://am.jpmorgan.com/content/dam/jpm-am-aem/asiapacific/hk/en/regulatory/semi-annual-report/sfin_jfsarhkf.pdf',2675489843,2674634006,855837,3,[('Class A (acc) - HKD','HKD',149158777,9),('Class B (acc) - HKD','HKD',2504390054,9),('Class D (acc) - HKD','HKD',10093,9),('Class PRC (acc) - RMB','CNY',6826887,9),('Class PRC (acc) - RMB (hedged)','CNY',9045517,9),('Class PRC (acc) - USD','USD',543617,10)]),
 ('2025_annual','2025-06-30','jpm_sar_annual2025_cn.pdf','https://www.cifm.com/fund/968159/announce/202510/P020251031310572610076.pdf',1714534645,1713569980,964665,9,[('Class A (acc) - HKD','HKD',151915401,16),('Class B (acc) - HKD','HKD',1560515974,16),('Class D (acc) - HKD','HKD',8951,16),('Class PRC (acc) - RMB','CNY',24188,16),('Class PRC (acc) - RMB (hedged)','CNY',1886895,16)])]:
 r=meta(fid,typ,end,'JPMorgan SAR Hong Kong Fund '+('Semi-annual report' if typ=='2026_interim' else 'Annual Report 2025'),S/file,url,total,totalpg);r.update(total_currency='HKD',total_basis='Trust Deed NAV',hkfrs_total_net_assets_native=hkfrs,unamortized_formation_expenses=adj)
 r['all_classes']=[dict(class_name=n,asset_currency=c,assets=v,pdf_page=pg,method='direct') for n,c,v,pg in vals];out=[];sums={}
 for c in t['mrf_classes']:
  key='Class PRC (acc) - '+('USD' if c['currency']=='USD' else ('RMB (hedged)' if '对冲' in c['name'] else 'RMB'))
  h=next((a for a in r['all_classes'] if a['class_name']==key),None);row=dict(sec_id=c['sec_id'],isin=c['isin'],code=c['code'],mrf_name=c['name'],mrf_english_name=c['english_name'],share_currency=c['currency'],inception_date_morningstar=c['inception_date'])
  if c['inception_date']>end:row.update(status='not_issued_at_report_date',assets_native=None,asset_currency=None,method=None,note='份额成立日晚于报告期末，单类不适用。')
  elif h:row.update(status='available',matched_report_class=key,assets_native=h['assets'],asset_currency=h['asset_currency'],method='direct',pdf_page=h['pdf_page']);sums[h['asset_currency']]=sums.get(h['asset_currency'],0)+h['assets']
  else:row.update(status='unmatched')
  out.append(row)
 r.update(mrf_classes=out,mrf_net_assets_by_currency=sums,mrf_complete=all(a['status']!='unmatched' for a in out),all_class_reconciliation=dict(status='not_testable_without_report_fx',note='逐类资产依份额币种披露。选用信托契约总净资产以保持类别口径一致，另留HKFRS总额及成立费用调整。'))
 reports.append(r)
(B/'hsbc_sar_extracted.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2))
for r in reports:print(r['fund_id'],r['report_type'],r['period_end'],len(r['all_classes']),r['mrf_complete'],r['mrf_net_assets_by_currency'],r['all_class_reconciliation'])
