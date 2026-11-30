import ast,copy,json,re
from pathlib import Path
import fitz
B=Path('work/mrf_history_2016_20261110');S=B/'sources/jpm';TASKS=json.loads(Path('work/mrf_reports_20261110/jpm_hsbc_schroder_pictet_task.json').read_text());T={t['fund_id']:t for t in TASKS}
old=json.loads(Path('work/mrf_history_20261110/jpm_history.json').read_text());rows=[]
for t in TASKS:
 template=next(r for r in old if r['fund_id']==t['fund_id'] and r['target_year']==2021)
 for year in range(2016,2021):
  mrf=[]
  for c in template['mrf_classes']:
   d={k:copy.deepcopy(c[k]) for k in ['sec_id','isin','code','mrf_name','mrf_english_name','share_currency','inception_date_morningstar'] if k in c}
   d.update(status='unmatched',assets_native=None,asset_currency=None,method=None,pdf_page=None,note='该年原报告金额尚待查证，内地首售前0值由独立获批/首售证据登记应用。')
   if c['status']=='not_issued_at_report_date' and c.get('issuance_evidence'):
    d.update(status='not_issued_at_report_date',note='后年正式报告类别首次发行证据确认本期尚未发行。',issuance_evidence=c['issuance_evidence'])
   mrf.append(d)
  rows.append(dict(fund_id=t['fund_id'],fund_name=t['fund_name'],english_name=t['english_name'],target_year=year,report_type=f'{year}_historical',report_status='latest_report_not_obtained',period_end=None,expected_report_period_end=f'{year}-'+('12-31'if t['fund_id'] in ['FSUSA0BGJK','FSHKG0897G']else '07-31'if t['fund_id']in ['FS0000DDWQ','FS0000DDWS']else'09-30'),report_name=f'{year} latest actual period-end financial report pending',source_url=None,source_pdf=None,total_net_assets_native=None,total_currency=None,total_pdf_page=None,all_classes=[],mrf_classes=mrf,mrf_net_assets_by_currency={},expected_mrf_count=len(mrf),basis='historical_report_search_pending',mrf_complete=False))
def update(r):
 idx=next(i for i,x in enumerate(rows)if x['fund_id']==r['fund_id']and x['target_year']==r['target_year']);rows[idx]=r

def save():
 for r in rows:
  r['available_mrf_count']=sum(c['status']in ['available','explicit_zero_units']for c in r['mrf_classes']);r['unissued_mrf_count']=sum(c['status']=='not_issued_at_report_date'for c in r['mrf_classes']);r['missing_mrf_count']=len(r['mrf_classes'])-r['available_mrf_count']-r['unissued_mrf_count'];r['mrf_complete']=r['missing_mrf_count']==0
  if r['unissued_mrf_count']==len(r['mrf_classes']):r['mrf_aggregate_native_confirmed_zero']=True
 (B/'jpm_history.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
save()
# Reuse official-report parsers, without their top-level export side effects.
def defs(path,ns):
 s=Path(path).read_text();exec('\n\n'.join(ast.get_source_segment(s,n)for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)),ns)
ns=dict(T=T,TASKS=TASKS,re=re,fitz=fitz);defs('work/mrf_reports_20261110/extract_hsbc_sar.py',ns);defs('work/mrf_history_20261110/build_hsbc_history.py',ns)
ns['CN']={'美元':'USD','人民币':'RMB','港元':'HKD','澳元':'AUD','欧元':'EUR','加元':'CAD','加拿大元':'CAD','英镑':'GBP','新加坡元':'SGD','新西兰元':'NZD'};ns['PAT']=r'(AC|AM\w*|BC|BCH|BCO|BM\w*|IC|I|ID2|IM\w*|ZD2|ZD|ZC)\s*类\s*[-–−－]\s*(新加坡元|新西兰元|人民币|美元|港元|澳元|欧元|加拿大元|加元|英镑)'
def parse_hsbc(p):
 d=fitz.open(p);u={};n={};total=None;tp=None;mode=None
 pat=ns['PAT'].replace('IC|I|ID2','IC|I|ID|ID2')
 for pi,page in enumerate(d):
  txt=page.get_text()
  if not (('财务状况表' in txt or '资产负债表'in txt)and ('已发行份额'in txt or '份额净值'in txt or '份额资产净值'in txt or re.search(r'份额持有人应占资产净值\s*[\d,]+',txt))):continue
  q=re.search(r'份额持有人应占资产净值\s*([\d,]+)\s*([\d,]+)',txt)
  if q:total=int(q.group(1).replace(',',''));tp=pi+1
  events=[(m.start(),'units')for m in re.finditer(r'已发行份额(?:总数|数量)',txt)]+[(m.start(),'nav')for m in re.finditer(r'每份额资产净值|基金份额资产净值|份额净值',txt)]
  matches=list(re.finditer(pat,txt))
  for i,m in enumerate(matches):
   before=[e for e in events if e[0]<m.start()]
   if before:mode=max(before)[1]
   if mode is None:continue
   block=txt[m.end():matches[i+1].start()if i+1<len(matches)else len(txt)];numbers=[v for line in block.splitlines()for v in line.split()if re.fullmatch(r'[\d,]+(?:\.\d+)?|[-–−]',v)]
   if not numbers:continue
   value=0 if numbers[0]in '-–−'else float(numbers[0].replace(',',''));key=m.group(1)+' '+ns['CN'][m.group(2)]
   if p.name.startswith('968101_2020')and mode=='units'and key=='BC RMB'and '9(f)'in block:key='BC HKD'
   (u if mode=='units'else n)[key]=dict(name=m.group(0),value=value,page=pi+1)
  if events:mode=max(events)[1]
 for prefix,canonical in [('AM ','AM2 '),('AMH ','AM3H '),('ZD ','ZD2 '),('ID ','ID2 ')]:
  for data in [u,n]:
   for key in list(data):
    if key.startswith(prefix)and canonical+key[len(prefix):]not in data:data[canonical+key[len(prefix):]]=data.pop(key)
 return d,u,n,total,tp
ns['parse']=parse_hsbc
inv=json.loads((S/'inventory.json').read_text())+json.loads((S/'inventory_all.json').read_text())
def source_url(code,year,kind):
 hits=[a for a in inv if a['code']==code and (a.get('date','').startswith(str(year)) or str(year) in a['title'])and (('中期'in a['title']or'半年'in a['title'])==(kind=='interim'))]
 return hits[0]['url'] if hits else None
for code,fid,day in [('968101','FS0000DDWQ','07-31'),('968090','FS0000DDWS','07-31'),('968079','FS0000D067','09-30'),('968034','FS0000BOCN','09-30')]:
 for year in range(2018,2021):
  kind='annual'if day=='07-31'else'interim';p=S/f'{code}_{year}_{kind}.pdf'
  if not p.exists():p=S/f'{code}_{year}-{day}.pdf'
  if not p.exists():continue
  d,u,n,total,tp=ns['parse'](p)
  if total is None:continue
  r=ns['meta'](fid,f'{year}_{kind}',f'{year}-{day}',T[fid]['fund_name']+str(year)+'年'+kind,p,source_url(code,year,kind),total,tp,target_year=year,report_status='available',basis='financial_statements_USD_units_x_same_day_NAV',expected_mrf_count=len(T[fid]['mrf_classes']))
  r['all_classes']=ns['classes'](u,n);r=ns['rec'](ns['match'](r));r['extraction_diagnostics']={'units_count':len(u),'nav_count':len(n),'missing_nav_keys':sorted(set(u)-set(n))};update(r);print('HSBC',year,code,total,len(u),len(n),r['mrf_net_assets_by_currency'],r['all_class_reconciliation']['status'],flush=True)
save()
# Schroder 2016-2020 manager tables.
SC={'968165':'RMB Class M Accumulation','968166':'RMB Class M Distribution','968013':'RMB Hedged Class M Accumulation','968167':'RMB Hedged Class M Distribution'}
for year in range(2016,2021):
 p=S/f'968166_{year}-12-31.pdf';d=fitz.open(p);units={};nav={};lastclass=None;mode='units';total=None;tp=None
 for pi,pg in enumerate(d):
  txt=pg.get_text()
  q=re.search(r'Net assets attributable to unitholders[^\d]*([\d,]+)\s*([\d,]+)',txt)
  if q and total is None:total=int(q.group(1).replace(',',''));tp=pi+1
  if pi>12:continue
  if 'NET ASSET VALUE PER UNIT'in txt.upper():mode='nav'
  if 'DISTRIBUTION\n'in txt:break
  events=[(m.start(),'class',m.group(1)or m.group(2))for m in re.finditer(r'Class ([ACIMX])\b|([ACIMX]) Class',txt)]
  matches=list(re.finditer(r'((?:HKD|USD|RMB|AUD|GBP)(?: Hedged)?) (Accumulation|Distribution) Units',txt))
  for i,m in enumerate(matches):
   ev=[e for e in events if e[0]<m.start()]
   if ev:lastclass=max(ev)[2]
   if lastclass is None:continue
   block=txt[m.end():matches[i+1].start()if i+1<len(matches)else len(txt)];nums=re.findall(r'[\d,]+\.\d{2,4}|[–-]',block)
   if not nums:continue
   value=float(nums[0].replace(',',''))if nums[0]not in ['–','-']else 0
   key=m.group(1)+' Class '+lastclass+' '+m.group(2);(nav if mode=='nav'else units)[key]=(value,pi+1)
  if events:lastclass=max(events)[2]
 if total is None:
  for pi,pg in enumerate(d):
   txt=pg.get_text();q=re.search(r'Net assets attributable to unitholders[^\d]*([\d,]+)',txt)
   if q:total=int(q.group(1).replace(',',''));tp=pi+1;break
 cls=[]
 for key,(u,up)in units.items():
  if key not in nav:continue
  n,np=nav[key];cur=key.split()[0];bound=u*(.005 if year==2016 else .00005)+abs(n)*.005+.00000025
  cls.append(dict(class_name=key,assets=u*n,asset_currency='CNY'if cur=='RMB'else cur,units_outstanding=u,nav_per_unit=n,units_pdf_page=up,nav_pdf_page=np,method='units_x_nav_approximate',rounding_bound=bound))
 r=next(copy.deepcopy(r)for r in rows if r['fund_id']=='FSUSA0BGJK'and r['target_year']==year);r.update(report_status='available',period_end=f'{year}-12-31',report_type=f'{year}_interim',report_name=f'Schroder Asian Asset Income Fund Unaudited Semi-Annual Report {year}',source_pdf=str(p),source_url=source_url('968166',year,'interim'),total_net_assets_native=total,total_currency='HKD',total_pdf_page=tp,all_classes=cls,basis='financial_statements_units_x_same_day_class_currency_NAV',original_report_obtained=True)
 for c in r['mrf_classes']:
  key=SC[c['code']];h=next((h for h in cls if h['class_name']==key),None);c['matched_report_class']=key
  if h:c.update(status='available',assets_native=h['assets'],asset_currency=h['asset_currency'],method=h['method'],pdf_page=h['units_pdf_page'],nav_pdf_page=h['nav_pdf_page'],units_outstanding=h['units_outstanding'],nav_per_unit=h['nav_per_unit'],rounding_bound_native=h['rounding_bound'],note='该实际期末完整份额数×同日类别NAV。2016 NAV两位小数，其后四位小数，保留相应近似误差。')
  else:c.update(status='not_issued_at_report_date',issuance_evidence='本期完整单位数和NAV类别表无此M法律类别；2025中报2024同日比较列确认非对冲/派息M类别2024下半年首次发行。',note='依据完整类别表及后年首次发行证据，本期未发行。')
 r['mrf_net_assets_by_currency']={cur:sum(c['assets_native']for c in r['mrf_classes']if c.get('asset_currency')==cur and c.get('assets_native')is not None)for cur in {c.get('asset_currency')for c in r['mrf_classes']if c.get('assets_native')is not None}};r['all_class_reconciliation']={'status':'not_testable_without_report_fx','note':'完整类别单位数及同日NAV按各币种列报，母基金HKD总额独立取财务状况表。'};update(r);print('SCH',year,total,len(cls),r['mrf_net_assets_by_currency'],flush=True)
save()
