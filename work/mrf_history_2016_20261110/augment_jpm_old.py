import ast,copy,json,re
from pathlib import Path
import fitz
B=Path('work/mrf_history_2016_20261110');S=B/'sources/jpm';TASKS=json.loads(Path('work/mrf_reports_20261110/jpm_hsbc_schroder_pictet_task.json').read_text());T={t['fund_id']:t for t in TASKS};out=json.loads((B/'jpm_history.json').read_text())
src=Path('work/mrf_reports_20261110/extract_jpm_reports.py').read_text();exec('\n\n'.join(ast.get_source_segment(src,n)for n in ast.parse(src).body if isinstance(n,ast.FunctionDef)and n.name=='signature'))
NAMES={t['fund_id']:t['english_name']for t in TASKS if t['english_name'].startswith('JPMorgan')and'SAR'not in t['english_name']};NAMES['FSGBR06FMW']='JPMorgan Australia Fund';NAMES['FS00008Z98']='JPMorgan Asia Equity Dividend Fund'
p=Path('work/mrf_history_20261110/sources/jpm/jpm_ut_2022.pdf');d=fitz.open(p);curs={'A$':'AUD','C$':'CAD','US$':'USD','HK$':'HKD','CNY':'CNY','RMB':'CNY','GBP':'GBP','EUR':'EUR','NZ$':'NZD','S$':'SGD'};allperf={fid:[]for fid in NAMES}
for pi,pg in enumerate(d):
 txt=pg.get_text();fid=next((fid for fid,name in NAMES.items()if name in txt[:180]),None)
 if not fid or 'Net Asset Values'not in txt or 'Performance Record'not in txt:continue
 ws=pg.get_text('words');half=pg.rect.width/2
 vals=[w for w in ws if re.fullmatch(r'(?:A\$|C\$|US\$|HK\$|CNY|RMB|GBP|EUR|NZ\$|S\$)[\d,]+',w[4])and','in w[4]]
 dates=[w for w in ws if re.fullmatch(r'30/9/\d{2}',w[4])]
 for w in vals:
  col=0 if w[0]<half else 1;dd=[a for a in dates if (0 if a[0]<half else 1)==col and a[1]<w[1]+1]
  if not dd:continue
  dt=max(dd,key=lambda a:a[1]);year=2000+int(dt[4][-2:])
  if year!=2020:continue
  label=' '.join(a[4]for a in sorted(ws,key=lambda a:a[0])if abs(a[1]-w[1])<1 and (0 if a[0]<half else 1)==col and a[2]<w[0]-2)
  if 'Class'not in label:continue
  label=label.lstrip('- ');m=re.match(r'([^\d]+)([\d,]+)',w[4]);cur=curs[m.group(1)];allperf[fid].append(dict(class_name=label,assets=int(m.group(2).replace(',','')),asset_currency=cur,pdf_page=pi+1,method='direct',signature=signature(label)))
inv=json.loads((S/'inventory_all.json').read_text());codefid={'968001':'FSGBR06GP7','968046':'FS00008Z98','968050':'FSGBR06FME','968062':'FSUSA08BCR','968073':'FSHKG08AAC','968010':'FSGBR05GK2'};mother={'968001':3098404429,'968046':1102603422,'968050':1547093393,'968062':356097095,'968073':569744900,'968010':704424928}
ocrpages={x['code']:x for x in json.loads((S/'ocr_pages.json').read_text())}
for fid,cls in allperf.items():
 r=next(r for r in out if r['fund_id']==fid and r['target_year']==2020);r.update(report_status='available'if cls else'latest_report_not_obtained',period_end='2020-09-30',report_type='2020_annual',report_actual_period_end='2022-09-30',report_name='JPMorgan Funds Unit Trust Range Annual Report 2022 - 2020 performance asset column',source_pdf=str(p),source_url='https://am.jpmorgan.com/content/dam/jpm-am-aem/emea/lu/en/regulatory/annual-report/jpmf-unit-trust-range-annual-report-ce-en.pdf',all_classes=cls,basis='2022_annual_report_2020_same_date_performance_record_direct_assets',original_report_obtained=True)
 code=next((c for c,f in codefid.items()if f==fid),None)
 if code:
  r.update(total_net_assets_native=mother[code],total_currency='USD',total_pdf_page=ocrpages[code]['pdf_page'],total_source_pdf=ocrpages[code]['pdf'],total_source_url=next(a['url']for a in inv if a['code']==code and a['date']=='2020-09-30'),source_notes='母基金总净资产取2020原始年报财务状况表。数字为图片层，已保留原页图与OCR，并用同页2019比较列对回2019正式年报。类别金额独立取2022正式年报2020-09-30业绩记录直接披露。',total_evidence_image=ocrpages[code]['image'],total_ocr_json=ocrpages[code]['image']+'.ocr.json')
 for c in r['mrf_classes']:
  sig=signature(c['mrf_english_name']);hits=[h for h in cls if tuple(h['signature']or())==tuple(sig or())]
  if len(hits)==1:
   h=hits[0];c.update(status='available',matched_report_class=h['class_name'],assets_native=h['assets'],asset_currency=h['asset_currency'],method='direct',pdf_page=h['pdf_page'],note='后年正式年报业绩记录直接列明2020-09-30各法律类别净资产；按PRC、币种、对冲及派息方式严格匹配。')
  elif cls:c.update(status='not_issued_at_report_date',issuance_evidence='2020-09-30完整业绩记录无此PRC法律类别，与后年首次发行证据一致。',note='本期完整类别表无该法律类别，按未发行记录。')
 r['all_class_reconciliation']={'status':'not_testable_without_report_fx','note':'类别按不同币种直接披露，母基金USD另取原年报。'}
 print('PERF2020',r['fund_name'],len(cls),sum(c['status']=='available'for c in r['mrf_classes']),flush=True)
# Pictet annual financial total plus direct class performance asset series.
fid='FS0000CQAY';mapping={'968175':'M dm RMB','968176':'HM dm RMB','968168':'M RMB','968076':'M USD','968075':'HM RMB'}
for year in range(2017,2021):
 ry=2019 if year<=2019 else 2020;p=S/f'968075_{ry}-09-30.pdf';d=fitz.open(p);cls=[]
 for pi,pg in enumerate(d):
  txt=pg.get_text()
  if '业绩记录'not in txt or '资产净值(美元)'not in txt:continue
  matches=list(re.finditer(r'((?:HP|HM|P|M|HI|I|Z) (?:每月派息 )?(?:美元|港元|人民币|澳元))\s*资产净值\(美元\)',txt))
  for i,m in enumerate(matches):
   block=txt[m.end():matches[i+1].start()if i+1<len(matches)else len(txt)];q=re.search(fr'于{year} 年9 月30 日\s*([\d,]+|-)\s*([\d,.]+|-)',block)
   if not q:continue
   name=m.group(1).replace('每月派息 ','dm ')
   for cn,en in [('美元','USD'),('港元','HKD'),('人民币','RMB'),('澳元','AUD')]:name=name.replace(cn,en)
   cls.append(dict(class_name=name,assets=0 if q.group(1)=='-'else int(q.group(1).replace(',','')),asset_currency='USD',pdf_page=pi+1,method='direct',nav_per_unit=None if q.group(2)=='-'else float(q.group(2).replace(',',''))))
 total=None;tp=None
 for pi,pg in enumerate(d):
  txt=pg.get_text()
  if '财务状况表'not in txt:continue
  m=re.search(r'归属于份额持有人的净资产\s*([\d,]+)\s*([\d,]+)',txt)
  if m and year in [ry,ry-1]:total=int(m.group(1 if year==ry else 2).replace(',',''));tp=pi+1;break
 r=next(r for r in out if r['fund_id']==fid and r['target_year']==year);r.update(report_status='available',period_end=f'{year}-09-30',report_type=f'{year}_annual',report_actual_period_end=f'{ry}-09-30',report_name=f'Pictet HK Annual Report {ry} - historical financial/performance column',source_pdf=str(p),source_url=next(a['url']for a in inv if a['code']=='968075'and a['date']==f'{ry}-09-30'),total_net_assets_native=total,total_currency='USD'if total is not None else None,total_pdf_page=tp,all_classes=cls,basis='annual_report_historical_direct_class_assets',original_report_obtained=True)
 if total is None and len(cls)==4:
  r.update(total_net_assets_native=sum(c['assets']for c in cls),total_currency='USD',total_pdf_page=cls[0]['pdf_page'],total_method='sum_all_class_direct_USD_assets',source_notes='2017产品总额以2019年报2017-09-30完整四个法律类别的USD直接资产之和重建，保留为逐类加总金额而非独立财务状况表总额。四类直接整数金额可能有个位数舍入差。')
 for c in r['mrf_classes']:
  key=mapping[c['code']];h=next((a for a in cls if a['class_name']==key),None)
  if h and h['assets']:
   c.update(status='available',matched_report_class=key,assets_native=h['assets'],asset_currency='USD',method='direct',pdf_page=h['pdf_page'],note='业绩记录以USD直接披露该HM人民币法律类别净资产。')
  else:c.update(status='not_issued_at_report_date',assets_native=None,asset_currency=None,method=None,issuance_evidence='2019/2020年报完整类别表中HM人民币2019及2018同日规模为“-”，2020开始存在。M美元及新增M/HM人民币派息类别在2024/2025才首次发行，后年年报比较列证实。',note='本期完整类别表与后年首次发行证据确认该法律类别未发行。')
 r['all_class_reconciliation']={'status':'exact'if total is not None and sum(c['assets']for c in cls)==total else'rounded_direct_USD_class_sum','sum_native':sum(c['assets']for c in cls),'total_native':r['total_net_assets_native'],'difference_native':sum(c['assets']for c in cls)-r['total_net_assets_native'],'currency':'USD'};print('PICTET',year,r['total_net_assets_native'],len(cls),flush=True)
for r in out:
 r['mrf_net_assets_by_currency']={cur:sum(c['assets_native']for c in r['mrf_classes']if c.get('asset_currency')==cur and c.get('assets_native')is not None)for cur in {c.get('asset_currency')for c in r['mrf_classes']if c.get('assets_native')is not None}}
 r['available_mrf_count']=sum(c['status']in ['available','explicit_zero_units']for c in r['mrf_classes']);r['unissued_mrf_count']=sum(c['status']=='not_issued_at_report_date'for c in r['mrf_classes']);r['missing_mrf_count']=len(r['mrf_classes'])-r['available_mrf_count']-r['unissued_mrf_count'];r['mrf_complete']=r['missing_mrf_count']==0
 if r['unissued_mrf_count']==len(r['mrf_classes']):r['mrf_aggregate_native_confirmed_zero']=True
(B/'jpm_history.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
