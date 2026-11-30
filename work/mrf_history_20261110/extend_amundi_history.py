import build_amundi_history as b
import re,json,pathlib,copy,fitz
S=b.SRC
P=pathlib.Path('work/mrf_reports_20261110/sources/amundi_bea_boc')
MAN={x['name']:x['url'] for x in json.load(open(S/'history_downloads.json'))}
MAN.update({x['name']:x['url'] for x in json.load(open(S/'initial_downloads.json'))})
MAN['bea_series_2021_official']='https://www.buim.com/images/data/Fundinfo/AR/Annual_Report_2021_BEA_Union_Investment_Series.pdf'
OLDMAN=json.load(open(P/'manifest.json'))
DOC={}
def doc(n):
 if n not in DOC:DOC[n]=fitz.open((S if (S/(n+'.pdf')).exists() else P)/(n+'.pdf'))
 return DOC[n]
def text(n,p,sort=True):return doc(n)[p-1].get_text(sort=sort)
def numbers(t):return [float(v.replace(',','')) if re.search(r'\d',v) else 0 for v in re.findall(r'(?<![A-Za-z\d])(?:\d[\d,]*(?:\.\d+)?|[−–-])(?![A-Za-z\d])',t)]
def rep(fid,y,n,cur,total,page,**extra):
 return {'period_end':f'{y}-12-31','report_name':f'{y}年度报告','report_url':MAN.get(n,OLDMAN.get(n)),'report_file':str(pathlib.Path(doc(n).name).resolve()),'report_currency':cur,'total_net_assets_native':total,'total_net_assets_currency':cur,'total_source_pdf_page':page,'basis':'基金定期报告净资产口径','mrf_classes':[],'notes':[],**extra}
def cls(fid,code,name,value,cur,page,**extra):
 inp=next(x for x in b.FUNDS[fid]['mrf_classes_input'] if x['code']==code)
 return {'sec_id':inp['sec_id'],'isin':inp['isin'],'code':code,'morningstar_name':inp['name'],'share_currency':inp['currency'],'report_class_name':name,'assets_native':value,'asset_currency':cur,'source_pdf_page':page,'method':'直接披露逐类净资产','issued_status':'期末有流通份额','not_issued':False,'is_approximate':False,**extra}
def absent(fid,code,name,page,note,**extra):
 return cls(fid,code,name,None,None,page,method='截至报告期尚未发行，不适用',issued_status='报告期尚未发行',not_issued=True,issuance_evidence_note=note,**extra)
# Amundi historical direct trading-NAV values.
am_fids=['FSUSA0BBOM','FSUSA0BBON','FSUSA0BBOO','FS0000AFJQ','FS0000D311']
am_tot={2024:[114987821,418919349,57829273,17562169,135605404],2023:[138219020,567329072,54068090,18622708,75662006],2022:[151018988,753598735,48750223,21892962,68649116],2021:[227091084,1240181597,61690133,30753680,154154546]}
am_mrf={2024:{'968033':4602930,'968032':3778401,'968014':412434,'968015':520925,'968078':34449426,'968077':6324689},2023:{'968033':4052944,'968032':3126045,'968014':471499,'968015':614629,'968078':9029917,'968077':885782},2022:{'968033':4012519,'968032':3575250,'968014':476306,'968015':658734,'968078':4986308,'968077':396230},2021:{'968033':5851281,'968032':5172121,'968014':666938,'968015':1124646,'968078':11666160,'968077':1053653}}
for year in [2024,2023,2022,2021]:
 for i,fid in enumerate(am_fids):
  n='amundi_annual' if year==2024 else 'amundi_annual2023_mirror';tp=[28,28,29,29,30][i] if year==2024 else [11,11,12,12,13][i]
  tp=([19,19,24,24,29][i] if year==2021 else tp)
  r=rep(fid,year,n,'USD',am_tot[year][i],tp,basis='招募说明书估值口径（trading NAV）')
  r['evidence_report_period_end']='2025-12-31' if year==2024 else '2023-12-31'
  r['evidence_value_column']=('2024年比较期末' if year==2024 else ('2023年当期期末' if year==2023 else ('2022年比较期末' if year==2022 else '2022年比较年度期初，承接2021年期末')))
  r['notes'].append(f'以{2025 if year==2024 else 2023}年报本期/比较值和业绩历史表核实{year}年12月31日实际期末。逐类净资产栏均为USD，单位NAV栏才为CNH。')
  if year==2021 and i==2:
   n2='amundi_annual2022_em';r['total_corroboration_url']=(S/'amundi_annual2022_em_url.txt').read_text().strip();r['total_corroboration_pdf_page']=10;r['total_corroboration_file']=str((S/(n2+'.pdf')).resolve())
  if year==2021:r['notes'].append('2021年末母基金总额来自2023年报净资产变动表2022年期初，即2021年12月31日结转金额。扫描原图逐一核对。')
  selected={x['code']:x for x in next(f for f in b.CURRENT['funds'] if f['fund_id']==fid)['reports'][0].get('mrf_classes',[])}
  for inp in b.FUNDS[fid]['mrf_classes_input']:
   code=inp['code'];name=inp['english_name'];pg={'968033':281,'968032':281,'968014':286,'968015':286,'968078':289,'968077':289}.get(code)
   if code in am_mrf[year]:
    if year==2024:pg={'968033':97,'968032':97,'968014':103,'968015':103,'968078':107,'968077':107}[code]
    c=cls(fid,code,name,am_mrf[year][code],'USD',pg,method='直接披露逐类交易口径净资产')
    if year!=2024:c['extraction_note']='扫描原报告，Vision OCR后逐项视觉核验表格数值。'
   else:
    pg={'FSUSA0BBOM':85,'FSUSA0BBON':93,'FSUSA0BBOO':99,'FS0000D311':107}[fid]
    c=absent(fid,code,name,None,'2025年报附注9本期新设份额，期初单位为零，2024年未列该类。未以大陆销售起始日替代类别发行日。',issuance_evidence_url=OLDMAN['amundi_annual'],issuance_evidence_pdf_page=pg,source_url=OLDMAN['amundi_annual'])
   r['mrf_classes'].append(c)
  b.put(fid,year,b.finish(r))
b.save()
# BEA Series paired current/prior-year financial statements.
bea_map={'FSUSA09JE7':(0,{'968019':'Class A Accumulating','968016':'Class A Distributing','968021':'Class A Accumulating Hedged (RMB)','968018':'Class A Distributing Hedged (RMB)','968169':'Class A Accumulating (RMB)','968170':'Class A Distributing (RMB)'}),'FS00009JKU':(2,{'968024':'Class A Accumulating Hedged (RMB)'}),'FS0000CFSJ':(3,{'968142':'Class A Accumulating Hedged (RMB)'}),'FS0000D18L':(4,{'968130':'Class A Accumulating (RMB)','968132':'Class A Accumulating Hedged (RMB)'})}
def parse_units(n,pages,ncols):
 units={};navs={}
 for p in pages:
  t=text(n,p)
  for label,note,dest in [('Number of units in issue','a',units),(r'Net asset value per unit\s*\(\d+\)','b',navs)]:
   pat=label+r'\s*[−–-]\s*(.*?)\s*5\('+note+r'\)\s*([^\n]+)'
   for m in re.finditer(pat,t,re.S):
    name=re.sub(r'\s+',' ',m[1]).strip();values=numbers(m[2].replace('US$','').replace('RMB',''))
    assert len(values)==ncols,(n,p,name,len(values),ncols)
    dest[name]=(values,p)
 assert units.keys()==navs.keys(),(n,set(units)-set(navs),set(navs)-set(units))
 return {name:{'units':u[0],'nav':navs[name][0],'page':u[1],'nav_page':navs[name][1]} for name,u in units.items()}

for year,n,pages,tp,ncols,offset in [(2024,'bea_series_annual2025',[98,99,101,102,104,105],95,6,1),(2023,'bea_series_2023',[32,33],31,16,0),(2022,'bea_series_2023',[32,33],31,16,1),(2021,'bea_series_2021_official',[46,47,48],45,28,0)]:
 parsed=parse_units(n,pages,ncols)
 print('PARSED',year,list(parsed))
 for fid,(col,names) in bea_map.items():
  if year==2024:
   col2={'FSUSA09JE7':0,'FS00009JKU':2,'FS0000CFSJ':0,'FS0000D18L':1}[fid];tpage=95 if fid in ['FSUSA09JE7','FS00009JKU'] else 96
   # The six-column pages are split across products, so parse only relevant pages.
   ps=[98,101,104] if fid in ['FSUSA09JE7','FS00009JKU'] else [99,102,105]
   pp=parse_units(n,ps,6)
  else:col2=({'FSUSA09JE7':0,'FS00009JKU':2,'FS0000CFSJ':7,'FS0000D18L':8}[fid] if year==2021 else col);tpage=tp;pp=parsed
  ft=text(n,tpage);m=re.search(r'Financial liabilities\s*([^\n]+)',ft);vals=numbers(m[1]);total=vals[col2*2+offset]
  r=rep(fid,year,n,'USD',total,tpage)
  r['evidence_report_period_end']=f'{2025 if year==2024 else (2023 if year in [2022,2023] else 2021)}-12-31'
  r['evidence_value_column']='当年本期末' if year in [2021,2023] else f'{year}年比较期末'
  allvals=[]
  for name,x in pp.items():
   u=x['units'][col2*2+offset];nv=x['nav'][col2*2+offset];allvals.append({'class_name':name,'units':u,'nav':nv,'assets':u*nv,'pdf_page':x['page']})
  for code,name in names.items():
   x=next((x for x in allvals if x['class_name']==name),None)
   newclass=(code in ['968169','968170'] and year<2025) or (code=='968130' and year<2024)
   if newclass:c=absent(fid,code,name,None,'类别在后期年报才首次发行，目标期财报未列流通单位或NAV。',issuance_evidence_url=OLDMAN['bea_series_annual2025'],issuance_evidence_pdf_page=98 if fid=='FSUSA09JE7' else 99)
   elif x:
    u,nv=x['units'],x['nav'];c=cls(fid,code,name,u*nv,'USD',x['pdf_page'],method='同日units×财报USD单位净值（向下截取两位，近似）',units=u,unit_nav=nv,unit_nav_currency='USD',nav_precision_decimals=2,is_approximate=bool(u),issued_status='期末有流通份额' if u else '已发行但期末流通份额为零',nav_display_precision_bound_native=u*.01)
   else:c=cls(fid,code,name,None,None,None,method='目标期财报未检出该类别，发行状态待核',issued_status='发行状态待核')
   r['mrf_classes'].append(c)
  sm=sum(x['assets'] for x in allvals);bound=sum(x['units'] for x in allvals)*.01
  r['all_classes_estimates']=allvals;r['reconciliation']={'class_assets_sum_native':sm,'reported_total_native':total,'residual_total_minus_sum':total-sm,'rounding_bound_native':bound,'rounding_policy':'财报明确NAV向下截取两位小数，误差[0,0.01)USD/份。','status':'通过' if 0<=total-sm<=bound else '待核'}
  r['notes'].append('财报单位净值均按USD列报，份额认购交易币种另行保留。2021年中国高收益入息基金为中国债券精选基金原名。')
  b.put(fid,year,b.finish(r))
 b.save()
# BEA Global Equity's current cohort R(2)/R(3), preserving historical non-issuance.
capfid='FS00009SFB'
for year,n,page,col,off,total in [(2024,'bea_capital_annual2025',193,0,1,5861389702),(2023,'bea_capital_2023',54,5,0,4707544649),(2022,'bea_capital_2023',54,5,1,2814534734),(2021,'bea_capital_2021',47,5,0,2598458979)]:
 r=rep(capfid,year,n,'HKD',total,page);t=text(n,page);up=t.split('Number of units outstanding',1)[1].split('Net asset value per unit',1)[0];np=t.split('Net asset value per unit',1)[1]
 def caprows(s):
  out={}
  for line in s.splitlines():
   m=re.match(r'\s*[−–-]\s*(Class [AIRDP](?:\([23]\))?)(.*)',line)
   if not m:continue
   rest=re.sub(r'^\s*(?:\(\d+\)\s*)+','',m[2]);v=numbers(rest)
   if len(v)>col*2+off:out[m[1]]=v[col*2+off]
  return out
 uu,nn=caprows(up),caprows(np)
 for code,name,launch in [('968156','Class R(2)','2025-01-06'),('968157','Class R(3)','2024-11-19')]:
  if f'{year}-12-31'<launch:c=absent(capfid,code,name,page,'2025年报PDF195明确发行日期及币种，早于发行日的期末不适用。',launch_date=launch,issuance_evidence_url=OLDMAN['bea_capital_annual2025'],issuance_evidence_pdf_page=195)
  else:
   u,nv=uu[name],nn[name];c=cls(capfid,code,name,u*nv,'HKD',page,method='同日units×财报HKD单位净值（两位小数，近似）',units=u,unit_nav=nv,unit_nav_currency='HKD',nav_precision_decimals=2,is_approximate=bool(u),nav_display_precision_bound_native=u*.005,launch_date=launch)
  r['mrf_classes'].append(c)
 av=[{'class_name':name,'units':u,'nav':nn[name],'assets':u*nn[name]} for name,u in uu.items() if name in nn];sm=sum(x['assets'] for x in av);bd=sum(x['units'] for x in av)*.005
 r['evidence_report_period_end']=f'{2025 if year==2024 else (2023 if year in [2022,2023] else 2021)}-12-31'
 r['evidence_value_column']='当年本期末' if year in [2021,2023] else f'{year}年比较期末'
 r['all_classes_estimates']=av;r['reconciliation']={'class_assets_sum_native':sm,'reported_total_native':total,'residual_total_minus_sum':total-sm,'rounding_bound_native':bd,'status':'通过' if abs(total-sm)<=bd else '待核'}
 b.put(capfid,year,b.finish(r))
b.save()
# BOCHK Wealth Creation uses December-end interim reports published next calendar year.
bo_fids={'FS0000ABUM':('中国高息',2,'CNY',{'968012':'A1'}),'FS0000ABUL':('香港股票',4,'HKD',{'968031':'A7'}),'FS0000CMDU':('亚洲债券',8,'USD',{'968152':'A7','968154':'C3','968155':'C4'})}
for year,pdfpage in [(2021,92),(2022,86),(2023,87),(2024,92)]:
 n=f'boc_aw_{year}';tt=text(n,pdfpage,False);header=tt[:tt.find('中银香港全天候')];classkeys=re.findall(r'([ACXI]\d+)类',header)
 tp=4 if year<2023 else 2;totaltext=text(n,tp);m=re.search(r'归属于份额持有人的\s*净资产\s*([^\n]+)',totaltext);v=numbers(m[1])
 for fid,(term,col,cur,classes) in bo_fids.items():
  r=rep(fid,year,n,cur,v[col],tp,report_name=f'截至{year}年12月31日中期报告');r['report_publication_year']=year+1
  # Native non-sorted text preserves sideways table sequence.
  m=re.search(term.replace('股票','\\s*股票').replace('债券','\\s*债券'),tt);sub=tt[m.end():];dm=re.search(r'(\d{2}\.12\.'+str(year)+r')\s*',sub);valuation=dm[1];row=sub[dm.end():];row=re.split(r'\n\d{2}\.\d{2}\.\d{4}',row,maxsplit=1)[0];vals=[]
  for line in row.splitlines():
   z=line.strip()
   if not z or z=='2':continue
   if re.match(r'不适用',z) or re.search(r'(?:人民币|美元|港元|澳元|元)$',z):vals.append(z)
   if len(vals)==len(classkeys):break
  assert len(vals)==len(classkeys),(year,fid,len(vals),len(classkeys))
  for code,name in classes.items():
   if name not in classkeys:
    c=absent(fid,code,'Class '+name,None,'目标期报告未列该类。2024中报列新类，其2024年6月30日比较份额及NAV为横杠，2024年12月31日首次为正。',issuance_evidence_url=MAN['boc_aw_2024'],issuance_evidence_pdf_page=3)
   else:
    raw=vals[classkeys.index(name)];amt=re.search(r'([\d,]+)',raw)
    if raw.startswith('不适用'):
     c=absent(fid,code,'Class '+name,pdfpage,'业绩表标注不适用2，附注2明确该类别于报告日尚未发行。')
    else:
     c=cls(fid,code,'Class '+name,float(amt[1].replace(',','')),'CNY',pdfpage,method='报告末尾业绩统计表直接披露逐类净资产',assets_date='-'.join(reversed(valuation.split('.'))),raw_report_value=raw)
     if valuation.startswith('30.12'):c['assets_date']='2022-12-30';c['date_note']='报告期末2022-12-31为周六，业绩表列2022-12-30最后估值日，保留实际金额日期。'
   r['mrf_classes'].append(c)
  r['reconciliation']={'status':'直接披露，无NAV乘积误差','reason':'各类按其份额币种列示资产，选定MRF均为人民币。保留母基金报表基础币种，未以不同币种原值硬相加。'}
  r['notes'].append('采用目标报告当前期末表，不采用后期报告中偶有不一致的历史比较值。C3/C4在2024年中报首次出现。')
  if fid=='FS0000ABUL' and year==2024:r['notes'].append('报告正文PDF3香港股票基金的单位数/NAV与末尾PDF92直接披露的当期资产存在不一致。本任务采用末尾当前期末直接资产，不用正文单位数与NAV乘积替换。')
  date_overrides={c['code']:c.get('assets_date') for c in r['mrf_classes']}
  r=b.finish(r)
  for c in r['mrf_classes']:
   if date_overrides[c['code']]:c['assets_date']=date_overrides[c['code']]
  b.put(fid,year,r)
 b.save()
# BOCI September interim, all-currency Class A cannot be allocated to RMB MRF.
for year in [2021,2022,2023,2024]:
 for fid,n,cur in [('FSHKG05HDB',f'boci_global_{year}','USD'),('FSHKG05HDE',f'boci_hk_{year}','HKD')]:
  t=text(n,4,False);m=re.search(r'份額投資者應佔淨資產\s*([\d,]+)',t);total=float(m[1].replace(',',''))
  r=rep(fid,year,n,cur,total,4,period_end=f'{year}-09-'+('29' if year==2023 else '30'),report_name=f'{year}年9月中期报告')
  r['notes'].append('A类跨币种合并披露，只能核实母基金/A类合计，人民币认购份额的独立单位与资产未披露。')
  r['report_class_a_combined_net_assets_native']=total;r['report_class_a_combined_currency']=cur
  for inp in b.FUNDS[fid]['mrf_classes_input']:
   code=inp['code']
   if code=='968195':c=absent(fid,code,inp['english_name'],4,'官方基金说明RMB Hedged于2025-12-18发行，目标期在发行前。',launch_date='2025-12-18',issuance_evidence_url='https://www.boci-pru.com.hk/Doc/Unit_Trust_Factsheet_E/BOC-GEQ_FS_E.pdf',issuance_evidence_pdf_page=1)
   else:c=cls(fid,code,'Class A - RMB',None,None,4,method='A类合并币种资产无法拆分',issued_status='已发行，报告期单独币种规模未披露')
   r['mrf_classes'].append(c)
  b.put(fid,year,b.finish(r))
 b.save()
print('BATCH',b.HIST['qa_summary'])

allreports=[r for f in b.FUNDS.values() for r in f['reports']]
allclasses=[c for r in allreports for c in r['mrf_classes']]
assert len(allreports)==75 and len(allclasses)==190
assert all(r['period_end'][:4]==str(r['target_year']) for r in allreports)
assert all(r.get('total_net_assets_native') is not None for r in allreports)
assert all(c.get('not_issued') or c.get('assets_native') is not None or c['code'] in ['968022','968030'] for c in allclasses)
assert all(r.get('reconciliation',{}).get('status')!='待核' for r in allreports)
b.HIST['status']='completed_with_explicit_gaps'
b.HIST['qa_summary'].update({'share_class_observations':len(allclasses),'class_values_not_issued':sum(bool(c.get('not_issued')) for c in allclasses),'class_values_missing':sum(c.get('assets_native') is None and not c.get('not_issued') for c in allclasses),'class_values_direct':sum(c.get('assets_native') is not None and '直接' in c.get('method','') for c in allclasses),'class_values_zero_outstanding':sum(c.get('assets_native')==0 for c in allclasses),'class_values_approximate':sum(bool(c.get('is_approximate')) for c in allclasses)})
(b.ROOT/'amundi_history.json').write_text(json.dumps(b.HIST,ensure_ascii=False,indent=2)+'\n')
print('FINAL',b.HIST['qa_summary'])
