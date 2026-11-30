import sys,pathlib,json,copy,re
sys.path.insert(0,'work/mrf_history_2016_20261110/.python_lib')
import fitz
ROOT=pathlib.Path('work/mrf_history_2016_20261110');S=ROOT/'sources/amundi_bea_boc';OLD=pathlib.Path('work/mrf_history_20261110/sources/amundi_bea_boc')
D=json.load(open('work/mrf_history_20261110/amundi_history.json'));D['query_date']='2026-11-10';D['selection_policy']='2016–2020 each calendar year latest actual financial report end. Later same-date comparative columns accepted.'
F={f['fund_id']:f for f in D['funds']}
for f in F.values():
 f['reports']=[]
 for y in range(2016,2021):
  f['reports'].append({'target_year':y,'target_period':str(y),'period_end':None,'status':'待补原报告','total_net_assets_native':None,'total_net_assets_currency':None,'mrf_classes':[{'sec_id':c['sec_id'],'isin':c['isin'],'code':c['code'],'morningstar_name':c['name'],'share_currency':c['currency'],'assets_native':None,'asset_currency':None,'not_issued':False,'method':'历史报告继续核查'} for c in f['mrf_classes_input']],'notes':[]})
def finish(r):
 cs=r['mrf_classes'];by={}
 for c in cs:
  if c.get('assets_native') is not None:by[c['asset_currency']]=by.get(c['asset_currency'],0)+c['assets_native']
  c.setdefault('source_url',r.get('report_url'));c.setdefault('assets_date',r.get('period_end') if c.get('assets_native') is not None else None);c.setdefault('basis',r.get('basis'))
 n=sum(c.get('assets_native') is not None for c in cs);a=sum(bool(c.get('not_issued')) for c in cs);m=len(cs)-n-a
 r.update(mrf_sum_native_by_currency=by,mrf_values_available=n,mrf_not_issued_count=a,mrf_values_missing=m,mrf_sum_native=next(iter(by.values())) if len(by)==1 else (0 if a==len(cs) else None),mrf_sum_currency=next(iter(by)) if len(by)==1 else (r.get('total_net_assets_currency') if a==len(cs) else None),mrf_sum_is_partial=m>0 and bool(n),mrf_coverage_status='部分' if m>0 and n else ('完整' if m==0 else '缺失'))
 return r
def put(fid,y,r):
 r.update(target_year=y,target_period=str(y),selection_reason='当年实际财报期末最晚，按实际日期归年',status='已完成提取' if r.get('total_net_assets_native') is not None else r.get('status','已检索保留缺口'))
 f=F[fid];f['reports'][y-2016]=finish(r)
def save():
 rs=[r for f in F.values() for r in f['reports']];cs=[c for r in rs for c in r['mrf_classes']]
 D.update(funds=list(F.values()),status='分批处理中',qa_summary={'fund_count':len(F),'target_slots':len(rs),'class_slots':len(cs),'report_slots_with_date':sum(bool(r.get('period_end')) for r in rs),'reports_with_total':sum(r.get('total_net_assets_native') is not None for r in rs),'classes_with_assets':sum(c.get('assets_native') is not None for c in cs),'classes_not_issued':sum(bool(c.get('not_issued')) for c in cs)})
 (ROOT/'amundi_history.json').write_text(json.dumps(D,ensure_ascii=False,indent=2)+'\n')
DOC={}
def doc(n):
 p=n if isinstance(n,pathlib.Path) else ((S/(n+'.pdf')) if (S/(n+'.pdf')).exists() else OLD/(n+'.pdf'))
 if str(p) not in DOC:
  DOC[str(p)]=fitz.open(p)
  for page in DOC[str(p)]:
   if page.rotation:page.remove_rotation()
 return DOC[str(p)]
def text(n,p,sort=True):return doc(n)[p-1].get_text(sort=sort)
def nums(t):return [float(v.replace(',','')) if re.search(r'\d',v) else 0 for v in re.findall(r'(?<![A-Za-z\d])(?:\d[\d,]*(?:\.\d+)?|[−–-])(?![A-Za-z\d])',t)]
def url(n):
 if isinstance(n,pathlib.Path):return None
 if n=='bea_series_2021_official':return 'https://www.buim.com/images/data/Fundinfo/AR/Annual_Report_2021_BEA_Union_Investment_Series.pdf'
 if n=='amundi_growth2017':return 'https://fundsresearch.investments.hsbc.com.cn/RBWM/Casdocument.aspx?documentid=196800694'
 if n=='boc_official_2020':return 'https://www.bochkam.com/attachment/Interim_Report_2020.pdf'
 if re.search(r'AN\d+',n):return 'https://pdf.dfcfw.com/pdf/H2_'+re.search(r'AN\d+',n)[0]+'_1.pdf'
 return ('https://www.buim.com/images/data/Fundinfo/AR/'+('Annual_Report_'+n[-4:]+'_BEA_Union_Investment_Series.pdf' if n.startswith('bea_series') else 'Annual_Report_'+n[-4:]+'_BEA_Union_Investment_Capital_Growth_Fund.pdf'))
def rep(fid,y,n,cur,total,page,**extra):
 return {'period_end':f'{y}-12-31','report_name':f'{y}年度报告','report_url':url(n),'report_file':str(pathlib.Path(doc(n).name).resolve()),'report_currency':cur,'total_net_assets_native':total,'total_net_assets_currency':cur,'total_source_pdf_page':page,'basis':'基金定期报告净资产口径','mrf_classes':[],'notes':[],**extra}
def cls(fid,code,name,val,cur,page,**extra):
 c=next(c for c in F[fid]['mrf_classes_input'] if c['code']==code)
 return {'sec_id':c['sec_id'],'isin':c['isin'],'code':code,'morningstar_name':c['name'],'share_currency':c['currency'],'report_class_name':name,'assets_native':val,'asset_currency':cur,'source_pdf_page':page,'method':'直接披露逐类净资产','not_issued':False,'is_approximate':False,'issued_status':'期末有流通份额',**extra}
def absent(fid,code,name,note,page=None,**extra):return cls(fid,code,name,None,None,page,not_issued=True,method='截至报告期尚未发行，不适用',issued_status='报告期尚未发行',issuance_evidence_note=note,**extra)
save()
# BEA Series, retaining reported USD per-unit amounts rather than currency labels in class names.
bea_map={'FSUSA09JE7':{'968019':'Class A Accumulating','968016':'Class A Distributing','968021':'Class A Accumulating Hedged (RMB)','968018':'Class A Distributing Hedged (RMB)','968169':'Class A Accumulating (RMB)','968170':'Class A Distributing (RMB)'},'FS00009JKU':{'968024':'Class A Accumulating Hedged (RMB)'},'FS0000CFSJ':{'968142':'Class A Accumulating Hedged (RMB)'},'FS0000D18L':{'968130':'Class A Accumulating (RMB)','968132':'Class A Accumulating Hedged (RMB)'}}
def parse_units(n,pages,ncols):
 out={};units={};navs={}
 for p in pages:
  t=text(n,p)
  for label,note,dest in [('Number of units in issue','a',units),(r'Net asset value per unit\s*\(\d+\)','b',navs)]:
   for m in re.finditer(label+r'\s*[−–-]\s*(.*?)\s*5\('+note+r'\)\s*([^\n]+)',t,re.S):
    name=re.sub(r'\s+',' ',m[1]).strip();s=re.sub(r'(\.\d{2})(?=\d)',r'\1 ',m[2]);v=nums(s)
    assert len(v)==ncols,(n,p,name,len(v),ncols)
    dest[name]=(v,p)
 assert units.keys()==navs.keys(),(n,units.keys()-navs.keys(),navs.keys()-units.keys())
 return {name:{'units':u[0],'nav':navs[name][0],'page':u[1],'nav_page':navs[name][1]} for name,u in units.items()}
for y,n,pages,tp,ncols,off,ix in [(2020,'bea_series_2021_official',[46,47,48],45,28,1,{'FSUSA09JE7':0,'FS00009JKU':2,'FS0000CFSJ':7,'FS0000D18L':8}),(2019,'bea_series_2019',[52,53,54],51,24,0,{'FSUSA09JE7':0,'FS00009JKU':2,'FS0000CFSJ':7,'FS0000D18L':8}),(2018,'bea_series_2018',[48,49],47,29,0,{'FSUSA09JE7':3,'FS00009JKU':6,'FS0000CFSJ':11,'FS0000D18L':12}),(2017,'bea_series_2018',[48,49],47,29,1,{'FSUSA09JE7':3,'FS00009JKU':6,'FS0000CFSJ':11,'FS0000D18L':12})]:
 pp=parse_units(n,pages,ncols);tt=text(n,tp);line=next(l for l in tt.splitlines() if l.startswith('Financial liabilities'));vals=nums(line.replace('Financial liabilities',''));vals=vals[1:] if len(vals)==ncols+1 else vals
 assert len(vals)==ncols,(y,'total',len(vals))
 for fid,names in bea_map.items():
  col=ix[fid]*2+off;total=vals[col];r=rep(fid,y,n,'USD',total,tp);r['evidence_report_period_end']=('2021-12-31' if y==2020 else '2019-12-31' if y==2019 else '2018-12-31');r['evidence_value_column']='当前年度' if y in [2018,2019] else f'{y}年比较期末'
  av=[{'class_name':name,'units':v['units'][col],'nav':v['nav'][col],'assets':v['units'][col]*v['nav'][col],'pdf_page':v['page']} for name,v in pp.items()]
  for code,name in names.items():
   x=next((x for x in av if x['class_name']==name),None)
   if code in ['968169','968170','968130']:
    old=next(rr for rr in json.load(open('work/mrf_history_20261110/amundi_history.json'))['funds'] if rr['fund_id']==fid)['reports'][0]
    ev=next((c for c in old['mrf_classes'] if c['code']==code),{})
    c=absent(fid,code,name,'后期报告列明该类别在2024/2025年才首次发行。',issuance_evidence_url=ev.get('issuance_evidence_url'),issuance_evidence_pdf_page=ev.get('issuance_evidence_pdf_page'))
   elif x:
    u,nv=x['units'],x['nav'];c=cls(fid,code,name,u*nv,'USD',x['pdf_page'],units=u,unit_nav=nv,unit_nav_currency='USD',method='同日units×财报USD单位净值（向下截取两位，近似）',is_approximate=bool(u),nav_precision_decimals=2,nav_display_precision_bound_native=u*.01,issued_status='期末有流通份额' if u else '报告完整类别表该期流通单位及NAV均为横杠，采用零余额')
   else:c=cls(fid,code,name,None,None,None,method='报告未列该类，发行状态另核')
   r['mrf_classes'].append(c)
  sm=sum(x['assets'] for x in av);bd=sum(x['units'] for x in av)*.01
  # Prior-year statutory NAV may differ from the trading NAV underlying class unit values.
  if not 0<=total-sm<=bd and y==2017:
   adj=next((l for l in tt.splitlines() if l.startswith('Net assets attributable to unitholders (at last traded')),None)
   if adj:
    vv=nums(adj);vv=vv[1:] if len(vv)==ncols+1 else vv
    if len(vv)==ncols:r['statutory_total_net_assets_native']=total;total=vv[col];r['total_net_assets_native']=total;r['basis']='财报招募说明书估值口径（last traded market prices）'
  r['all_classes_estimates']=av;r['reconciliation']={'class_assets_sum_native':sm,'reported_total_native':total,'residual_total_minus_sum':total-sm,'rounding_bound_native':bd,'rounding_policy':'财报NAV向下截取两位USD。','status':'通过' if -.01<=total-sm<=bd+.01 else '待核'}
  put(fid,y,r)
 save()
# 2016 mothers from the 2018 report's historical performance table.
for fid,total in [('FSUSA09JE7',246798150),('FS00009JKU',344909134),('FS0000CFSJ',32742801),('FS0000D18L',None)]:
 r=rep(fid,2016,'bea_series_2018','USD',total,40,evidence_report_period_end='2018-12-31',evidence_value_column='2016年12月31日历史业绩列')
 if fid=='FS0000D18L':
  r.update(status='母基金尚未成立',period_end=None,fund_not_established=True,fund_inception_date='2017-02-24');r['notes'].append('2018年报PDF65明列亚洲策略债券基金发行日2017-02-24，2016年母基金未成立，不将母基金资产填0。')
 for code,name in bea_map[fid].items():
  if code in ['968169','968170','968130']:c=absent(fid,code,name,'后期报告列明该类于2024/2025年首次发行。')
  elif fid=='FS0000D18L':c=absent(fid,code,name,'母基金于2017-02-24才成立，2016尚未发行。',65,issuance_evidence_url=url('bea_series_2018'),issuance_evidence_pdf_page=65)
  elif code in ['968021','968024','968142']:c=cls(fid,code,name,None,None,48,issued_status='目标期香港余额未核实，内地首售前贡献另按0处理',method='2016原报告尚未取得，后期零余额不足以证明目标期金额')
  else:c=cls(fid,code,name,None,None,None,method='2016年原报告尚未取得，后期报告不足以拆分该类实际香港余额',issued_status='内地首售前，香港余额未核实')
  r['mrf_classes'].append(c)
 put(fid,2016,r)
# BEA Global Equity current MRF classes were first issued in 2024/2025.
for y,total,n,page in [(2016,395359136,'bea_capital_2018',14),(2017,924726557,'bea_capital_2018',47),(2018,1044130721,'bea_capital_2018',47),(2019,1650815675,'bea_capital_2020',47),(2020,2121595917,'bea_capital_2020',47)]:
 fid='FS00009SFB';r=rep(fid,y,n,'HKD',total,page,basis='财报招募说明书估值口径（last traded market prices）' if y in [2016,2017] else '基金定期报告净资产口径',evidence_report_period_end='2018-12-31' if y<=2018 else '2020-12-31',evidence_value_column=f'{y}年实际期末列')
 for code,name,launch in [('968156','Class R(2)','2025-01-06'),('968157','Class R(3)','2024-11-19')]:
  r['mrf_classes'].append(absent(fid,code,name,'2025年报PDF195明确首次发行日期，早于发行日前不适用。',launch_date=launch,issuance_evidence_url='https://www.buim.com/images/data/Fundinfo/AR/20260430_BEA_Union_Investment_Capital_Growth_Fund_2025AR.pdf?m=1777515488',issuance_evidence_pdf_page=195))
 if y==2017:r['statutory_total_net_assets_native']=924885231;r['notes'].append('采用与份额净值相同的last-traded交易口径，法定报表当期比较NAV为924,885,231港元，保留另列。')
 put(fid,y,r)
save()
# BOCHK Wealth, year-end interim reports. Preserve class assets in CNY.
bo={'FS0000ABUM':(1,2,'CNY',{'968012':'A1'}),'FS0000ABUL':(2,4,'HKD',{'968031':'A7'}),'FS0000CMDU':(4,8,'USD',{'968152':'A7','968154':'C3','968155':'C4'})}
boreps=[(2016,'968012_20170227_AN201702280368837889',37,4),(2017,'968012_20180228_AN202007091390505839',51,4),(2018,'968012_20190228_AN202007091390505852',53,4),(2019,'968012_20200228_AN202007091390505851',81,4),(2020,'boc_official_2020',195,4)]
for y,n,cp,tp in boreps:
 tt=text(n,cp,False);firstdate=re.search(r'31\.12\.'+str(y),tt).start();keys=list(dict.fromkeys(re.findall(r'([ACXI]\d+)[类類]',tt[:firstdate])))
 starts=list(re.finditer(r'31\.12\.'+str(y),tt));rows=[]
 for m in starts:
  sub=tt[m.end():];sub=re.split(r'\n\d{1,2}\.\d{1,2}\.\d{4}',sub,maxsplit=1)[0]
  vv=re.findall(r'(?:人民[币幣])?[\d,]+(?:\.\d+)?(?:人民[币幣]|美元|港元|澳元|元)|不[适適]用\s*\d*',sub)
  rows.append(vv[:len(keys)])
 totaltext=text(n,tp);match=re.search(r'(?:归属于份额持有人的\s*净资产|歸屬於份額持有人之\s*資產淨值|歸屬於單位持有人之\s*資產淨值|歸屬於單位持有人\s*資產淨值|歸屬於單位持有人的\s*資產淨值|歸屬於單位持有人之\s*淨資產)\s*([\d,]+[^\n]*)',totaltext)
 if not match and y==2020:
  totaltext=text(n,4);match=re.search(r'Net assets attributable to\s*unitholders\s*([\d,]+[^\n]*)',totaltext)
 assert match,(y,'no total',tp,totaltext[-1200:]);totals=nums(match[1]);assert len(totals)>=8,(y,len(totals),match[0])
 for fid,(row,col,cur,cs) in bo.items():
  tpage=tp
  if y==2017 and fid=='FS0000CMDU':
   alt=re.search(r'归属于份额持有人的净资产\s*([\d,]+[^\n]*)',text(n,6));total=nums(alt[1])[0];tpage=6
  else:total=totals[col]
  r=rep(fid,y,n,cur,total,tpage,report_name=f'截至{y}年12月31日中期报告');r['report_publication_year']=y+1
  if y==2020:r['report_url']='https://www.bochkam.com/attachment/Interim_Report_2020.pdf';r['total_source_pdf_page']=4
  assert len(rows[row])==len(keys),(y,row,len(rows[row]),len(keys))
  for code,k in cs.items():
   if k in keys:
    raw=rows[row][keys.index(k)]
    if raw.startswith(('不适用','不適用')):c=absent(fid,code,'Class '+k,'业绩表标注不适用，页末附注明确该类别尚未发行。',cp)
    else:
     value=float(re.search(r'[\d,]+(?:\.\d+)?',raw)[0].replace(',',''));c=cls(fid,code,'Class '+k,value,'CNY',cp,raw_report_value=raw,method='报告业绩表直接披露逐类资产净值')
   else:c=absent(fid,code,'Class '+k,'后期2024年报告首次列新类C3/C4，2024-06-30比较份额/NAV为横杠，2024-12-31首次为正。',issuance_evidence_url='https://pdf.dfcfw.com/pdf/H2_AN202503031644005927_1.pdf',issuance_evidence_pdf_page=3)
   r['mrf_classes'].append(c)
  if y==2016 and fid=='FS0000CMDU':
   r['statutory_total_net_assets_native']=r['total_net_assets_native'];r['total_net_assets_native']=52357685;r['basis']='报告成交价NAV口径，保留法定报表开办费用调整另列';r['notes'].append('2016首期亚洲债券法定净资产52,309,650USD，直接份额资产采用成交价NAV，匹配母基金成交价总额52,357,685USD，差48,035USD开办费用调整。原报PDF4明确并列。')
  r['reconciliation']={'status':'直接披露，无NAV乘积误差','reason':'逐类资产均为人民币，母基金按报表基础币种另列，未将不同币种原值相加。'}
  put(fid,y,r)
 save()
# Amundi MRF cohort. Class asset columns are USD, while unit NAV columns are CNH.
amnew='968014_20210430_AN202104301488767766';amgrowth='968033_20210430_AN202104301488767397';amdis='968078_20210430_AN202104301488767398';am18='968014_20190430_AN202007091390506133';am16='968014_20171213_AN202007091390506144'
am_old={f['fund_id']:f for f in json.load(open('work/mrf_history_20261110/amundi_history.json'))['funds']}
amtotal={
'FSUSA0BBOO':{2016:(43373630,am16,11),2017:(55353667,'968033_20190430_AN202007091390506159',10),2018:(34728561,'968033_20190430_AN202007091390506159',10),2019:(64693181,amgrowth,10),2020:(52611394,amgrowth,10)},
'FS0000AFJQ':{2016:(30961856,am16,10),2017:(37165524,am18,10),2018:(35628266,am18,10),2019:(36085857,amnew,10),2020:(22323575,amnew,10)},
'FS0000D311':{2016:(None,am16,None),2017:(18897843,'968078_20200703_AN202007091390506114',12),2018:(62845457,'968078_20200703_AN202007091390506114',10),2019:(41466803,amdis,10),2020:(157193032,amdis,10)}}
amvalues={2018:{'968033':16352,'968032':0,'968014':624787,'968015':3573020},2019:{'968033':16524204,'968032':11993200,'968014':1957258,'968015':6872025},2020:{'968033':6197229,'968032':4262642,'968014':1429944,'968015':2830763,'968078':9637257,'968077':812961}}
for fid in ['FSUSA0BBOM','FSUSA0BBON','FSUSA0BBOO','FS0000AFJQ','FS0000D311']:
 for y in range(2016,2021):
  if fid in amtotal:total,n,tp=amtotal[fid][y]
  else:
   total=None;n={2016:am16,2017:'amundi_growth2017',2018:am18,2019:'968014_20200429_AN202007091390506141',2020:amnew}[y];tp=None
  r=rep(fid,y,n,'USD',total,tp,basis='财报交易口径（trading NAV）')
  if n=='amundi_growth2017':r['report_url']='https://fundsresearch.investments.hsbc.com.cn/RBWM/Casdocument.aspx?documentid=196800694'
  evyear=2020 if n in [amnew,amgrowth,amdis] else (2019 if '20200703' in n or n=='968014_20200429_AN202007091390506141' else 2018 if n in [am18,'968033_20190430_AN202007091390506159'] else y)
  r['evidence_report_period_end']=f'{evyear}-12-31';r['evidence_value_column']=('2018年期初结转，等于2017年12月31日期末' if fid=='FS0000D311' and y==2017 else f'{y}年实际期末/同日比较列')
  if fid in ['FSUSA0BBOM','FSUSA0BBON']:
   r['status']='已取到当年伞基金定报摘录，母基金规模尚缺';r['notes'].append('内地旧年度报告为已获批子基金的摘录，审计范围及封面列出平稳/均衡，但正文删减了其财务报表。继续检索官网、恒生英文报告镜像及汇丰披露存档，尚未取得包含该子基金母规模的完整旧伞报告。')
  if fid=='FS0000D311' and y==2016:
   r['period_end']=None;r['status']='2016-12-29已成立，2016期末报告未取得';r['fund_inception_date']='2016-12-29';r['notes'].append('创新动力于2016-12-29成立，不能将2016视为母基金未成立。2016内地摘录仅列增长及亚太新动力，未取得该基金2016实际期末报表，也未据后期报告日冒充2016。');r['inception_evidence_url']=url(amdis);r['inception_evidence_pdf_page']=58
  for inp in F[fid]['mrf_classes_input']:
   code=inp['code'];name=inp['english_name'];value=amvalues.get(y,{}).get(code)
   if value is not None:
    src=amnew if fid=='FS0000AFJQ' else amgrowth if fid=='FSUSA0BBOO' else amdis;pg=61 if fid=='FS0000AFJQ' else (61 if code=='968033' else 62) if fid=='FSUSA0BBOO' else 60
    c=cls(fid,code,name,value,'USD',pg,method='报告业绩表直接披露逐类交易净资产',source_url=url(src),source_file=str(pathlib.Path(doc(src).name).resolve()),evidence_report_period_end='2020-12-31',evidence_value_column=f'{y}年12月31日期末列',issued_status='期末有流通份额' if value else '完整业绩表该类期末资产为横杠，零余额')
   elif code in ['968033','968032','968014','968015','968078','968077']:
    if fid=='FS0000AFJQ':source=am18;pg=26;note='2018年报附注9该M类别仅列2018首年，并明确年初为零，年内首次申购。2017年报未列M类别。'
    elif fid=='FSUSA0BBOO':source='968033_20190430_AN202007091390506159';pg=55;note='2018年报业绩表M人民币对冲累算2017/2016均为横杠，2018为首年；M对冲分派在2019才首次列入且期初单位为零。'
    else:source=amdis;pg=29;note='2020年报附注9 M对冲累算/分派均年初为零、2020年首发，业绩表2018/2019均为横杠。'
    c=absent(fid,code,name,note,pg,issuance_evidence_url=url(source),issuance_evidence_pdf_page=pg)
   else:
    prior=next(c for rr in am_old[fid]['reports'] for c in rr['mrf_classes'] if c['code']==code and c.get('not_issued'))
    c=absent(fid,code,name,prior.get('issuance_evidence_note','2025年首次设立类别，历史年份尚未发行。'),issuance_evidence_url=prior.get('issuance_evidence_url'),issuance_evidence_pdf_page=prior.get('issuance_evidence_pdf_page'))
   r['mrf_classes'].append(c)
  r['reconciliation']={'status':'逐类净资产直接披露','reason':'直接读取USD资产净值栏，未将CNH单位净值误作资产币种。'}
  if fid=='FSUSA0BBOO' and y==2020:
   av=[1048835,40786511,6197229,4262642,316177];r['reconciliation'].update(all_classes_sum_native=sum(av),reported_total_native=total,residual_total_minus_sum=total-sum(av),status='全类别资产精确核对通过')
  put(fid,y,r)
save()
# BOCI original 2020 annual reports retain seven-year mother NAV histories.
# For 2016–2019 only March actual period-end was obtained, so do not present it as September.
bci=[('FSHKG05HDB','968022_20210618_AN202106181498484018','968022_20210618_AN202106181498484019','USD',35,{2016:89537396,2017:100336433,2018:113687959,2019:118658890,2020:133403669}),('FSHKG05HDE','968030_20210618_AN202106181498484021','968030_20210618_AN202106181498484022','HKD',33,{2016:1721008347,2017:1976632109,2018:2157322474,2019:2234939954,2020:1776256914})]
for fid,ann,inter,cur,ap,values in bci:
 for y,total in values.items():
  n=inter if y==2020 else ann;pg=4 if y==2020 else ap;end=f'{y}-09-30' if y==2020 else f'{y}-03-31'
  r=rep(fid,y,n,cur,total,pg,period_end=end,report_name='2020年9月中期报告' if y==2020 else '2020年3月年度报告历史净资产表',evidence_report_period_end='2020-09-30' if y==2020 else '2020-03-31',evidence_value_column=f'{end}实际期末历史列')
  r['report_class_a_combined_net_assets_native']=total;r['report_class_a_combined_currency']=cur
  if y<2020:r.update(selection_reason='当前可取得报告中本年实际期末最晚的历史列为3月31日，9月中报尚未取得',latest_within_year_verified=False,status='母规模历史列已取到，年内更晚9月报告继续核查');r['notes'].append('保留实际3月31日期末，未按披露日或较晚报告日回填历史日期。检索官网报告下载、披露平台及汇丰存档，未取得2016–2019对应9月中报；本值是本次可得的当年最新实际财报期末。')
  else:r['latest_within_year_verified']=True
  r['notes'].append('A类跨币种合并，人民币认购份额独立资产未披露。2021-06-21才在内地首售，之前境内贡献由首售规则置0，香港类实际资产不擅自置0。')
  for inp in F[fid]['mrf_classes_input']:
   if inp['code']=='968195':c=absent(fid,inp['code'],inp['english_name'],'官方概要明确人民币对冲类别于2025-12-18发行。',launch_date='2025-12-18',issuance_evidence_url='https://www.boci-pru.com.hk/Doc/Unit_Trust_Factsheet_E/BOC-GEQ_FS_E.pdf',issuance_evidence_pdf_page=1)
   else:c=cls(fid,inp['code'],'Class A - RMB',None,None,pg,method='A类跨币种合并披露，人民币认购币种无法拆分',issued_status='单独币种规模未披露')
   r['mrf_classes'].append(c)
  put(fid,y,r)
  if y<2020:r['selection_reason']='当前可取得报告中本年实际期末最晚的历史列为3月31日，9月中报尚未取得';r['status']='母规模历史列已取到，年内更晚9月报告继续核查'
save()
# Explicit source-level QA.
rs=[r for f in F.values() for r in f['reports']];cs=[c for r in rs for c in r['mrf_classes']]
assert len(rs)==75 and len(cs)==190
assert all(not r.get('period_end') or r['period_end'][:4]==str(r['target_year']) for r in rs)
assert all(set(c['sec_id'] for c in r['mrf_classes'])==set(c['sec_id'] for c in f['mrf_classes_input']) for f in F.values() for r in f['reports'])
assert all(r.get('reconciliation',{}).get('status')!='待核' for r in rs)
D['status']='completed_with_explicit_gaps'
D['qa_summary'].update({'class_values_not_issued':sum(bool(c.get('not_issued')) for c in cs),'class_values_missing_raw_report':sum(c.get('assets_native') is None and not c.get('not_issued') for c in cs),'class_values_direct':sum(c.get('assets_native') is not None and '直接' in c.get('method','') for c in cs),'class_values_approximate':sum(bool(c.get('is_approximate')) for c in cs),'reports_with_unverified_later_within_year':sum(r.get('latest_within_year_verified')==False for r in rs),'fund_not_established_slots':sum(bool(r.get('fund_not_established')) for r in rs)})
(ROOT/'amundi_history.json').write_text(json.dumps(D,ensure_ascii=False,indent=2)+'\n')
print(D['qa_summary'])
