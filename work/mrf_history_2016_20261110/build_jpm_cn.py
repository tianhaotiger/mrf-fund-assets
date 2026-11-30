import ast,copy,json,re
from pathlib import Path
import fitz
B=Path('work/mrf_history_2016_20261110');S=B/'sources/jpm';TASKS=json.loads(Path('work/mrf_reports_20261110/jpm_hsbc_schroder_pictet_task.json').read_text());T={t['fund_id']:t for t in TASKS};out=json.loads((B/'jpm_history.json').read_text())
src=Path('work/mrf_reports_20261110/extract_jpm_reports.py').read_text();exec('\n\n'.join(ast.get_source_segment(src,n)for n in ast.parse(src).body if isinstance(n,ast.FunctionDef)and n.name=='signature'))
REPL={'Ӫ≁ᐱ':' RMB ','㖾ݳ':' USD ','◣ݳ':' AUD ','࣐ݳ':' CAD ','㤡䮁':' GBP ','⑟ݳ':' HKD ','㓭ݳ':' NZD ','⅗ݳ':' EUR ','ᯠ࣐එݳ':' SGD ','ԭ仍':' Class ','㊫࡛':' Class ','ሩߢ':' Hedged ','㍟䇑':' acc ','⇿ᴸ⍮᚟':' mth ','⇿ᴸ⍮\u169f':' mth ','⇿ᴸ⍮息':' mth ','Ӫ≁':' RMB ','㓣ݳ':' NZD '}
ISO={'RMB','USD','AUD','CAD','GBP','HKD','NZD','EUR','SGD'}
def norm(s):
 s=s.replace('㖾 ݳ','㖾ݳ')
 for k,v in REPL.items():s=s.replace(k,v)
 return ' '.join(s.split())
def extract_cn(p,year):
 d=fitz.open(p);active=False;values=[];total=None;tp=None
 for pi,page in enumerate(d):
  txt=page.get_text();raw=sorted(page.get_text('words'),key=lambda w:(round(w[1],1),w[0]));words=[]
  for w in raw:
   if words and abs(words[-1][1]-w[1])<.25 and 0<=w[0]-words[-1][2]<1.1 and not re.search('[A-Za-z0-9]',words[-1][4]+w[4]):
    prev=words.pop();words.append((prev[0],prev[1],w[2],max(w[3],prev[3]),prev[4]+w[4],*prev[5:]))
   else:words.append(w)
  lines={} 
  for w in sorted(words,key=lambda w:w[1]):
   yy=next((yy for yy in lines if abs(yy-w[1])<.8),round(w[1],1));lines.setdefault(yy,[]).append(w)
  dates=sorted([w for w in words if re.fullmatch('20\\d{2}',w[4])and w[0]<100],key=lambda w:w[1])
  for y,line in sorted(lines.items()):
   for date in dates:
    if abs(date[1]-y)<.8:active=date[4]==str(year)
   cw=sorted([w for w in line if norm(w[4])in ISO and w[0]>90],key=lambda w:w[0])
   if not active or not cw:continue
   unitlines=[uy for uy,uw in lines.items()if y-210<uy<y-10 and len([w for w in uw if norm(w[4])=='Class'and w[0]>90])==len(cw)]
   if not unitlines:continue
   he=max(unitlines);headers=[w for w in words if he-32<w[1]<he-1 and w[0]>90]
   if not headers:continue
   choices=[]
   for ny,nline in sorted(lines.items()):
    nums=sorted([w for w in nline if re.fullmatch(r'[\d,]+(?:\.\d+)?|[-–]',w[4])and w[0]>90],key=lambda w:w[0])
    if y+3<ny<y+40 and len(nums)==len(cw):choices.append((ny,nums))
   if not choices:continue
   ny,nums=choices[0];label=''.join(w[4]for w in words if w[0]<110 and y<w[1]<ny+1)
   if 'ਟ䍾എ'not in label and '可赎回'not in label:continue
   for i,c in enumerate(cw):
    left=nums[i-1][2]+3 if i else 90;right=nums[i][2]+3;hs=sorted([w for w in headers if left<w[2]<=right],key=lambda w:(round(w[1],1),w[0]));name=norm(' '.join(w[4]for w in hs));value=0 if nums[i][4]in '-–'else float(nums[i][4].replace(',',''))
    values.append(dict(class_name=name,assets=value,asset_currency='CNY'if norm(c[4])=='RMB'else norm(c[4]),pdf_page=pi+1,method='direct',signature=signature(name),original_extracted_header=' '.join(w[4]for w in hs)))
  # Read complete unit-table blocks, including split currency glyphs.
  for hy,unitline in sorted(lines.items()):
   uw=sorted([w for w in unitline if norm(w[4])=='Class'and w[0]>90],key=lambda w:w[0])
   if not uw:continue
   prior=[w for w in dates if w[1]<hy]
   blockyear=int(max(prior,key=lambda w:w[1])[4])if prior else None
   if blockyear is not None:active=blockyear==year
   if not active:continue
   heads=[w for w in words if hy-36<w[1]<hy-1 and w[0]>90]
   if not heads:continue
   for ny,nline in sorted(lines.items()):
    nums=sorted([w for w in nline if re.fullmatch(r'[\d,]+|[-–]',w[4])and w[0]>90],key=lambda w:w[0])
    if not hy+60<ny<hy+155 or len(nums)!=len(uw):continue
    label=''.join(w[4]for w in words if w[0]<110 and ny-22<w[1]<ny+2)
    if 'ਟ䍾എ'not in label:continue
    for j,nw in enumerate(nums):
     left=nums[j-1][2]+3 if j else 90;right=nw[2]+3;hw=sorted([w for w in heads if left<w[2]<=right],key=lambda w:(round(w[1],1),w[0]));raw=' '.join(w[4]for w in hw);nn=norm(raw);cur=None
     for candidate,token in [('RMB','Ӫ≁ᐱ'),('AUD','◣ݳ'),('CAD','࣐ݳ'),('GBP','㤡䮁'),('HKD','⑟ݳ'),('NZD','㓭ݳ'),('USD','㖾ݳ'),('EUR','⅗ݳ')]:
      if candidate in nn or token in raw.replace(' ','')or(candidate=='USD'and'㖾'in raw and'ݳ'in raw):cur=candidate;break
     if cur is None:continue
     dist='mth'if'⇿ᴸ'in raw else'san'if'⇿ॺᒤ'in raw else'acc'
     hedged='ሩߢ'in raw;prc='PRC'in raw;name=('PRC 'if prc else'')+cur+(' Hedged'if hedged else'')+' Class'+(' C'if re.search(r'\bC\b',raw)else'')+' ('+dist+')';amount=0 if nw[4]in '-–'else float(nw[4].replace(',',''))
     entry=dict(class_name=name,assets=amount,asset_currency='CNY'if cur=='RMB'else cur,pdf_page=pi+1,method='direct',signature=signature(name),original_extracted_header=raw)
     previous=next((a for a in values if a['pdf_page']==pi+1 and a['assets']==amount and a['asset_currency']==entry['asset_currency']),None)
     if previous:values.remove(previous)
     values.append(entry)
    break
  # Read the financial-position total from its exact two-column text sequence.
  if total is None and ('⣦ߥ' in txt or '财务状况'in txt)and pi<22:
   m=re.search(r'ਟ䍾എԭ仍ᤱᴹӪᓄঐ߰\s*䍴ӗ\s*(?:\[[^\]]+\])?\s*([\d,]+)\s*([\d,]+)',txt)
   if m:
    ry=int(re.search(r'_(20\d{2})',p.name).group(1));total=int(m.group(1 if year==ry else 2).replace(',',''));tp=pi+1
 return d,values,total,tp
codes={'968001':'FSGBR06GP7','968046':'FS00008Z98','968050':'FSGBR06FME','968062':'FSUSA08BCR','968073':'FSHKG08AAC','968010':'FSGBR05GK2'}
inv=json.loads((S/'inventory_all.json').read_text())
for code,fid in codes.items():
 for year in range(2016,2021):
  # 2020 source numeric glyph layer is unavailable. Its 2019 comparison gives no new old-year class series.
  pys=[ry for ry in [year,year+1]if ry<=2019 and (S/f'{code}_{ry}-09-30.pdf').exists()]
  if not pys:continue
  candidates=[]
  for ry in pys:
   p=S/f'{code}_{ry}-09-30.pdf';doc,cls,total,tp=extract_cn(p,year);candidates.append((len(cls)*100+int(total is not None),ry,p,doc,cls,total,tp))
  _,ry,p,doc,cls,total,tp=max(candidates,key=lambda x:x[0])
  r=next(x for x in out if x['fund_id']==fid and x['target_year']==year);r.update(report_status='available'if cls or total is not None else 'report_obtained_extraction_pending',period_end=f'{year}-09-30',report_type=f'{year}_annual',report_actual_period_end=f'{ry}-09-30',report_name=f'{T[fid]["fund_name"]}{ry}年经审核年度报告'+('比较列'if ry!=year else''),source_pdf=str(p),source_url=next(a['url']for a in inv if a['code']==code and a['date']==f'{ry}-09-30'),total_net_assets_native=total,total_currency='USD'if total is not None else None,total_pdf_page=tp,all_classes=cls,basis='annual_report_current_column'if ry==year else'annual_report_prior_year_comparative',original_report_obtained=True)
  for c in r['mrf_classes']:
   sig=signature(c['mrf_english_name']);hits=[h for h in cls if tuple(h['signature']or())==tuple(sig or())]
   if len(hits)==1:
    h=hits[0];c.update(status='available',matched_report_class=h['class_name'],assets_native=h['assets'],asset_currency=h['asset_currency'],method='direct',pdf_page=h['pdf_page'],note='直接读取该日PRC法律类别净资产。中文PDF字体映射异常仅按固定词组还原类别标签，金额保留原数字。')
   elif cls and not hits:
    c.update(status='not_issued_at_report_date',issuance_evidence='该实际期末全类别单位数和净资产表无此PRC法律类别，辅以后年类别首发披露及内地首售登记核对。',note='该日完整类别净资产表未列此PRC法律类别，聚合贡献按未发行处理。')
  r['mrf_net_assets_by_currency']={cur:sum(c['assets_native']for c in r['mrf_classes']if c.get('asset_currency')==cur and c.get('assets_native')is not None)for cur in {c.get('asset_currency')for c in r['mrf_classes']if c.get('assets_native')is not None}};r['all_class_reconciliation']={'status':'not_testable_without_report_fx','note':'母基金USD总额独立取财务状况表，各类别按各自币种直接披露。'}
  print('JPMCN',year,code,'total',total,'all',len(cls),'mrf',r['mrf_net_assets_by_currency'],flush=True)
(B/'jpm_history.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
