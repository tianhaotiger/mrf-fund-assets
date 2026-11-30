import ast,copy,fitz,json,re
from pathlib import Path
B=Path('work/mrf_history_20261110');S=B/'sources/jpm';TASKS=json.loads(Path('work/mrf_reports_20261110/jpm_hsbc_schroder_pictet_task.json').read_text());T={t['fund_id']:t for t in TASKS}
source=Path('work/mrf_reports_20261110/extract_hsbc_sar.py').read_text();tree=ast.parse(source);exec('\n\n'.join(ast.get_source_segment(source,n) for n in tree.body if isinstance(n,ast.FunctionDef)))
CN={'美元':'USD','人民币':'RMB','港元':'HKD','澳元':'AUD','欧元':'EUR','加元':'CAD','加拿大元':'CAD','英镑':'GBP','新加坡元':'SGD','新西兰元':'NZD'}
PAT=r'(AC|AM\w*|BC|BCH|BCO|BM\w*|IC|I|ID2|IM\w*|ZD2|ZD|ZC)\s*类\s*[-–−－]\s*(新加坡元|新西兰元|人民币|美元|港元|澳元|欧元|加拿大元|加元|英镑)'
def parse(p):
 d=fitz.open(p);u={};n={};total=None;tp=None;mode=None;started=False
 for pi,page in enumerate(d):
  txt=page.get_text()
  if '财务状况表' in txt or '资产负债表' in txt:started=True
  if not started:continue
  if ('全面收益表' in txt or '综合收益表' in txt) and pi>4:break
  if total is None:
   m=re.search(r'份额持有人应占资产净值\s*([\d,]+)\s*([\d,]+)',txt)
   if m:total=int(m.group(1).replace(',',''));tp=pi+1
  events=[(m.start(),'units') for m in re.finditer(r'已发行份额(?:总数|数量)',txt)]+[(m.start(),'nav') for m in re.finditer(r'每份额资产净值|基金份额资产净值|份额净值',txt)]
  matches=list(re.finditer(PAT,txt))
  for i,m in enumerate(matches):
   before=[e for e in events if e[0]<m.start()]
   if before:mode=max(before)[1]
   if mode is None:continue
   block=txt[m.end():matches[i+1].start() if i+1<len(matches) else len(txt)];numbers=[v for line in block.splitlines() for v in line.split() if re.fullmatch(r'[\d,]+(?:\.\d+)?|[-–−]',v)]
   if not numbers:continue
   v=0 if numbers[0] in '-–−' else float(numbers[0].replace(',',''));key=m.group(1)+' '+CN[m.group(2)];row=dict(name=m.group(0),value=v,page=pi+1)
   (u if mode=='units' else n)[key]=row
  if events:mode=max(events)[1]
 for prefix,canonical in [('AM ','AM2 '),('AMH ','AM3H '),('ZD ','ZD2 ')]:
  for data in [u,n]:
   for key in list(data):
    if key.startswith(prefix) and canonical+key[len(prefix):] not in data:data[canonical+key[len(prefix):]]=data.pop(key)
 # 2021 Asian Bond annual NAV table labels ID2-USD as I-USD, while units/Note9(q) identify ID2.
 if 'ID2 USD' in u and 'ID2 USD' not in n and 'I USD' in n:n['ID2 USD']=n['I USD']
 return d,u,n,total,tp
out=json.loads((B/'jpm_history.json').read_text());inventory=json.loads((S/'hsbc_cas_downloads.json').read_text())
for code,fid,day in [('968101','FS0000DDWQ','07-31'),('968090','FS0000DDWS','07-31'),('968079','FS0000D067','09-30'),('968034','FS0000BOCN','09-30'),('968177','FS0000E82B','09-30')]:
 for year in range(2021,2026):
  p=S/f'hsbc_cas_{code}_{year}.pdf'
  if not p.exists():continue
  d,u,n,total,tp=parse(p);end=f'{year}-{day}';task=T[fid];row=next(r for r in inventory if r['code']==code and str(year) in r['title'])
  r=meta(fid,f'{year}_'+('annual' if day=='07-31' else 'interim'),end,task['fund_name']+str(year)+('年年度报告' if day=='07-31' else '年中期报告'),p,row['url'],total,tp,target_year=year,report_status='available',basis='financial_statements_USD_units_x_same_day_NAV',expected_mrf_count=len(task['mrf_classes']))
  r['all_classes']=classes(u,n);r=rec(match(r));r['extraction_diagnostics']={'units_count':len(u),'nav_count':len(n),'missing_nav_keys':sorted(set(u)-set(n)),'missing_units_keys':sorted(set(n)-set(u))}
  if code=='968101' and year==2021:r['source_notes']='原报告NAV表ID2美元误标为I类美元。按份额数ID2、附注9(q)、NAV行顺序及其他期间类别结构映射，并保留全类勾稽误差。MRF类别不涉及此别名。'
  if code=='968090' and year==2024:r['source_notes']='原报告部分页眉误写截至2023年7月31日，封面、财务状况表及审计签署指向2024，期末按2024-07-31。'
  if code=='968177' and year==2025:r['report_name']+='（更正稿）';r['source_notes']='采用HSBC官方目录2025中报更正稿documentid666054266。原文全类单位数乘财务报表USD单位NAV之和仍比产品总NAV多9,217,321.409 USD，超过披露舍入上界。按原文保留MRF六类乘积近似值并标记勾稽异常。'
  idx=next(i for i,x in enumerate(out) if x['fund_id']==fid and x['target_year']==year);out[idx]=r
  print(year,code,total,'u',len(u),'n',len(n),'classes',len(r['all_classes']),'MRF',sum(c['status']=='available' for c in r['mrf_classes']),'rec',r['all_class_reconciliation']['status'],'diff',r['all_class_reconciliation']['difference_native'],r['extraction_diagnostics'],flush=True)
(B/'jpm_history.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
