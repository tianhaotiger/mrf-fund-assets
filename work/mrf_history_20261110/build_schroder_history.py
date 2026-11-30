import ast,fitz,json,re
from pathlib import Path
B=Path('work/mrf_history_20261110');TASKS=json.loads(Path('work/mrf_reports_20261110/jpm_hsbc_schroder_pictet_task.json').read_text());T={t['fund_id']:t for t in TASKS}
src=Path('work/mrf_reports_20261110/extract_schroder_pictet.py').read_text();exec('\n\n'.join(ast.get_source_segment(src,n) for n in ast.parse(src).body if isinstance(n,ast.FunctionDef)))
SCH_MAP={'968165':'RMB Class M Accumulation','968166':'RMB Class M Distribution','968013':'RMB Hedged Class M Accumulation','968167':'RMB Hedged Class M Distribution'}
pat=r'((?:HKD|USD|RMB|AUD|GBP)(?: Hedged)? Class [ACIMX] (?:Accumulation|Distribution))'
def getunits(doc,idx=0):
 units={}
 for pi,page in enumerate(doc):
  txt=page.get_text()
  if 'Number of units in issue at the end of the period' not in txt:continue
  matches=list(re.finditer(pat,txt))
  for i,m in enumerate(matches):
   block=txt[m.end():matches[i+1].start() if i+1<len(matches) else len(txt)];q=re.search(r'Number of units in issue at the end of the period\s*[^\d–-]*([\d,.]+|[–-])\s*([\d,.]+|[–-])',block)
   if q:units[m.group(1)]=(val(q.group(idx+1)),pi+1)
 return units

def getnav(txt):
 out={};cp=r'Class ([ACIMX])';pp=r'((?:HKD|USD|RMB|AUD|GBP)(?: Hedged)?) (Accumulation|Distribution) Units';events=[(m.start(),m.group(1)) for m in re.finditer(cp,txt)];matches=list(re.finditer(pp,txt))
 for i,m in enumerate(matches):
  before=[e for e in events if e[0]<m.start()]
  if not before:continue
  cl=max(before)[1];block=txt[m.end():matches[i+1].start() if i+1<len(matches) else len(txt)];n=re.search(r'[\d,]+\.\d{4}',block)
  if n:out[m.group(1)+' Class '+cl+' '+m.group(2)]=val(n.group())
 return out
out=json.loads((B/'jpm_history.json').read_text());inv=json.loads((B/'sources/jpm/schroder_cas_downloads.json').read_text())
for year in [2021,2022,2023,2024]:
 if year==2024:
  p=Path('work/mrf_reports_20261110/sources/schroder_interim2026.pdf');d=fitz.open(p);units=getunits(d,1);txt=(B/'sources/jpm/schroder_2024_interim_sina.txt').read_text();start=txt.find('NET ASSET VALUE PER UNIT');end=txt.find('DISTRIBUTIONS',start);nav=getnav(txt[start:end]);url='https://money.finance.sina.com.cn/fund/go.php/vAkFundInfo_JJGKXX/q/4339732.phtml';total=15030473423;tp=None
 else:
  p=B/f'sources/jpm/schroder_{year}_interim.pdf';d=fitz.open(p);units=getunits(d);nav=getnav(d[9].get_text());url=next(a['url'] for a in inv if str(year) in a['title']);tp=None;total=None
  for pi,pg in enumerate(d):
   t=pg.get_text()
   if 'Statement of Financial Position' in t and 'Net assets attributable to unitholders' in t:
    q=re.search(r'Net assets attributable to unitholders[^\d]*([\d,]+)\s+([\d,]+)',t)
    if q:total=int(q.group(1).replace(',',''));tp=pi+1;break
 cls=[clazz(n,u,nav[n],up,10) for n,(u,up) in units.items() if u>0 and n in nav]
 r=dict(report_type=f'{year}_interim',target_year=year,report_status='available',period_end=f'{year}-12-31',report_name=f'Schroder Asian Asset Income Fund Unaudited Semi-Annual Report {year}',publication_date=None,source_pdf=str(p) if year<2024 else None,source_url=url,total_net_assets_native=total,total_currency='HKD',total_pdf_page=tp,all_classes=cls,expected_mrf_count=4,basis='financial_statements_units_x_same_day_class_currency_NAV')
 r=complete(r,'FSUSA0BGJK',SCH_MAP)
 if year<2024:
  for c in r['mrf_classes']:
   if c['status']=='not_issued_at_report_date':c['note']=f'{year}中报全类单位数和NAV表无此法律类别，2025中报PDF35–36的2024比较列显示相关M人民币非对冲/派息类别2024下半年才首次发行99.80份，确认本期未发行。'
 else:
  r.update(source_text=str(B/'sources/jpm/schroder_2024_interim_sina.txt'),source_format='full_report_html_mirror_and_next_year_PDF_comparative',source_notes='2024中报全文镜像印刷6页提供2024-12-31各类NAV。2024单位数以2025中报PDF35–36比较列核对。产品总NAV15,030,473,423 HKD同时见原2024财务状况表及投资组合末行。2024报告PDF本次未取得，保留全文镜像及后年PDF对照。',units_source_pdf=str(p),units_source_url='https://www.fund001.com/webimages/upload2012/2026/03/02/173704352_542_ba5512ac-5be7-31df-bac4-4dee4c0ba6dc.pdf',nav_printed_page=6)
  for c in r['mrf_classes']:
   if c['status']=='available':c['nav_pdf_page']=None;c['nav_printed_page']=6;c['note']='2025中报2024比较列单位数×2024中报全文镜像同日NAV，四位NAV近似；M新类别在2024下半年首次发行99.80份。'
  for h in r['all_classes']:h['nav_pdf_page']=None;h['nav_printed_page']=6
 idx=next(i for i,a in enumerate(out) if a['fund_id']=='FSUSA0BGJK' and a['target_year']==year);out[idx]=r
 print(year,total,'u',len(units),'nav',len(nav),'classes',len(cls),[(c['code'],c['status'],c.get('assets_native')) for c in r['mrf_classes']],flush=True)
(B/'jpm_history.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
