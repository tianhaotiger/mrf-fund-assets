import fitz,json,re,shutil
from pathlib import Path
B=Path('work/mrf_reports_20261110');S=B/'sources';TASKS=json.loads((B/'jpm_hsbc_schroder_pictet_task.json').read_text());T={t['fund_id']:t for t in TASKS};reports=[]
NUM=r'([\d,]+\.\d+|[–-])'
def val(s):return 0.0 if s in '-–' else float(s.replace(',',''))
def clazz(name,u,n,up,np,udec=.01,ndec=.0001):
 cur=re.search(r'^(HKD|USD|RMB|AUD|GBP)',name).group(1) if 'Class' in name else name.split()[-1]
 return dict(class_name=name,assets=u*n,asset_currency='CNY' if cur=='RMB' else cur,units_outstanding=u,nav_per_unit=n,units_pdf_page=up,nav_pdf_page=np,method='units_x_nav_approximate',rounding_bound=u*ndec/2+abs(n)*udec/2+udec*ndec/4)
def complete(r,fid,mapping):
 t=T[fid];r.update(fund_id=fid,fund_name=t['fund_name'],english_name=t['english_name'],original_report_obtained=True)
 out=[];sums={}
 for c in t['mrf_classes']:
  target=mapping[c['code']];hits=[h for h in r['all_classes'] if h['class_name']==target];row=dict(sec_id=c['sec_id'],isin=c['isin'],code=c['code'],mrf_name=c['name'],mrf_english_name=c['english_name'],share_currency=c['currency'],inception_date_morningstar=c['inception_date'],matched_report_class=target)
  if c['inception_date']>r['period_end']:row.update(status='not_issued_at_report_date',assets_native=None,asset_currency=None,method=None,note='晨星成立日晚于报告期末，单类不适用。')
  elif len(hits)==1:
   h=hits[0];row.update(status='available',assets_native=h['assets'],asset_currency=h['asset_currency'],method='units_x_nav_approximate',pdf_page=h['units_pdf_page'],nav_pdf_page=h['nav_pdf_page'],units_outstanding=h['units_outstanding'],nav_per_unit=h['nav_per_unit'],rounding_bound_native=h['rounding_bound'],note='同一报告期末已发行单位数×同日每单位净资产，披露NAV四位小数，故为近似值。');sums[h['asset_currency']]=sums.get(h['asset_currency'],0)+h['assets']
  else:row.update(status='unmatched',assets_native=None,asset_currency=None,note='无唯一严格类别匹配。')
  out.append(row)
 bycur={};bounds={}
 for h in r['all_classes']:bycur[h['asset_currency']]=bycur.get(h['asset_currency'],0)+h['assets'];bounds[h['asset_currency']]=bounds.get(h['asset_currency'],0)+h['rounding_bound']
 r.update(mrf_classes=out,mrf_net_assets_by_currency=sums,mrf_complete=all(a['status']!='unmatched' for a in out),all_class_reconciliation=dict(status='not_testable_without_report_fx',sum_native_by_currency=bycur,rounding_bound_by_currency=bounds,note='全份额单位数与NAV已配齐，NAV按各份额币种列示。母基金本位币总额直接取财务状况表。未以不同币种直接相加伪作精确勾稽。'))
 return r
SCH_MAP={'968165':'RMB Class M Accumulation','968166':'RMB Class M Distribution','968013':'RMB Hedged Class M Accumulation','968167':'RMB Hedged Class M Distribution'}
pat=r'((?:HKD|USD|RMB|AUD|GBP)(?: Hedged)? Class [ACIMX] (?:Accumulation|Distribution))'
for typ,end,pdf,total,tp,navpg,unitsps,url in [('2026_interim','2025-12-31','schroder_interim2026.pdf',14286504382,26,10,list(range(31,39)),'https://www.fund001.com/webimages/upload2012/2026/03/02/173704352_542_ba5512ac-5be7-31df-bac4-4dee4c0ba6dc.pdf'),('2025_annual','2025-06-30','schroder_annual2025.pdf',14360374021,21,130,[129],'https://www.fund001.com/webimages/upload2012/2025/10/31/172050490_542_77feb456-0e55-3881-b246-ceeecfa8f01b.pdf')]:
 p=S/pdf
 if typ=='2026_interim':shutil.copy2('work/official_sources/jpm_hsbc/schroder_interim_20251231.pdf',p)
 d=fitz.open(p);nav={};units={}
 nt=d[navpg-1].get_text();starts=list(re.finditer(pat,nt))
 for i,m in enumerate(starts):
  block=nt[m.end():starts[i+1].start() if i+1<len(starts) else len(nt)];n=re.search(r'[\d,]+\.\d{4}',block)
  if n:nav[m.group(1)]=val(n.group())
 for pi in unitsps:
  txt=d[pi-1].get_text();starts=list(re.finditer(pat,txt))
  for i,m in enumerate(starts):
   block=txt[m.end():starts[i+1].start() if i+1<len(starts) else len(txt)]
   n=re.search(('期末已发行份额数目\s*' if typ=='2026_interim' else r'[^\d–-]*')+NUM,block)
   if n:units[m.group(1)]=(val(n.group(1)),pi)
 cls=[clazz(n,u,nav[n],pg,navpg) for n,(u,pg) in units.items() if u>0 and n in nav]
 r=dict(report_type=typ,period_end=end,report_name='Schroder Asian Asset Income Fund '+('Semi-Annual Report 2025/2026' if typ=='2026_interim' else 'Annual Report 2025'),publication_date='2026-03-02' if typ=='2026_interim' else '2025-10-31',source_pdf=str(p),source_url=url,total_net_assets_native=total,total_currency='HKD',total_pdf_page=tp,all_classes=cls)
 reports.append(complete(r,'FSUSA0BGJK',SCH_MAP))
# Pictet
PICT_MAP={'968175':'M dm RMB','968176':'HM dm RMB','968168':'M RMB','968076':'M USD','968075':'HM RMB'}
psemi=S/'pictet_interim2026.pdf';shutil.copy2('work/official_sources/root/pictet_semiannual_mirror.pdf',psemi);sd=fitz.open(psemi)
# same-day comparative NAVs also corroborate 2025 annual Chinese label error HM dm RMB shown as HP dm RMB
navs={};page=sd[58];ws=page.get_text('words')
for line in page.get_text().splitlines():pass
for n in ws:
 if n[0]<220 or not re.fullmatch(r'[\d,.]+',n[4]) or n[1]<250:continue
# parse clean text with explicit currency repeated
nt=page.get_text();navpat=r'((?:I|M|P|HI|HM|HP|Z)(?: acc| dm)? (?:USD|HKD|RMB|SGD|AUD|CHF|EUR|JPY))\s+(?:USD|HKD|RMB|SGD|AUD|CHF|EUR|JPY)\s+([\d,.]+)\s+([\d,.]+|-)'
for m in re.finditer(navpat,nt):navs[m.group(1)]=(val(m.group(2)),val(m.group(3)))
cncur={'美元':'USD','人民币':'RMB','港元':'HKD','新加坡元':'SGD','澳元':'AUD','瑞士法郎':'CHF','欧元':'EUR','日元':'JPY'}
for typ,end,p,total,tp in [('2026_interim','2026-03-31',psemi,2824269820,9),('2025_annual','2025-09-30',S/'pictet_annual2025_cn.pdf',1226673893,15)]:
 d=fitz.open(p);units={}
 pages=range(15,19) if typ=='2026_interim' else range(19,23)
 for pi in pages:
  txt=d[pi-1].get_text()
  upat=r'Class ((?:I|M|P|HI|HM|HP|Z)(?: acc| dm)? (?:USD|HKD|RMB|SGD|AUD|CHF|EUR|JPY)) units' if typ=='2026_interim' else r'((?:HI|HM|HP|I|M|P|Z) (?:累计 |每月派息 )?(?:3 )?(?:美元|人民币|港元|新加坡元|澳元|瑞士法郎|欧元|日元))份额'
  matches=list(re.finditer(upat,txt))
  for i,m in enumerate(matches):
   block=txt[m.end():matches[i+1].start() if i+1<len(matches) else len(txt)];n=re.search(('Units outstanding at the end of the period' if typ=='2026_interim' else '年末已发行份额')+r'\s*'+NUM,block)
   if not n:continue
   name=m.group(1)
   if typ=='2025_annual':
    name=name.replace('累计','acc').replace('每月派息','dm');name=' '.join(name.split())
    for cn,en in cncur.items():name=name.replace(cn,en)
   units[name]=(val(n.group(1)),pi)
 cls=[]
 for n,(u,pg) in units.items():
  if u<=0:continue
  if n not in navs:print('MISSINGNAV',n);continue
  v=navs[n][0 if typ=='2026_interim' else 1];h=clazz(n,u,v,pg,59,.0001,.0001)
  if typ=='2025_annual':h['nav_pdf_page']=151 if n not in ['Z acc HKD','Z acc USD'] else 152
  cls.append(h)
 r=dict(report_type=typ,period_end=end,report_name='Pictet HK '+('Unaudited Semi-annual Report 2026' if typ=='2026_interim' else 'Annual Report 2025 (Chinese)'),publication_date=None if typ=='2026_interim' else '2026-02-10',source_pdf=str(p),source_url='https://www.citibank.com.hk/global_docs/english/investments/semi_ann/pic_hk_sar_e.pdf' if typ=='2026_interim' else 'https://dataclouds.cninfo.com.cn/sjother2/fund/2026/20260210/37703e15bdea493d8f9c4e92de68dc13.pdf',total_net_assets_native=total,total_currency='USD',total_pdf_page=tp,all_classes=cls)
 if typ=='2025_annual':r['source_notes']='财务状况表总净资产1,226,673,893 USD。业绩页149误列1,226,674,664 USD，相差771 USD。中文业绩页HM dm RMB对应10.7414误标HP dm RMB；采用同日期2026中报比较列核对法律类别及数值，保留错误提示。';r['nav_crosscheck_source_pdf']=str(psemi);r['nav_crosscheck_pdf_page']=59
 reports.append(complete(r,'FS0000CQAY',PICT_MAP))
(B/'schroder_pictet_extracted.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2))
for r in reports:print(r['fund_id'],r['report_type'],len(r['all_classes']),r['mrf_complete'],[(c['code'],c['status'],c.get('assets_native')) for c in r['mrf_classes']])
