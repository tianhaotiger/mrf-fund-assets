from pathlib import Path
import json,copy,re,fitz
W=Path(__file__).parent
B=W/'sources'/'other'
OLD=Path('work/mrf_reports_20261110/sources/other')
TASK=json.load(open('work/mrf_reports_20261110/other_task.json'))
PREV={f['fund_id']:f for f in json.load(open('work/mrf_reports_20261110/other_results.json'))['funds']}
SELECT={f['fund_id']:f for f in json.load(open('work/mrf_dates_20261110/other_selected.json'))['funds']}
IDS={'FS0000HK4V':44,'FS0000CIIX':22,'FS0000E6PF':29,'FSUSA08DY0':16,'FS0000DHNC':49,'FS0000CGXP':38,'FSHKG05H9Y':11,'FS0000H77Z':45,'FS0000DUNA':31,'FS0000IR58':47,'FSHKG05HFI':2,'FS0000FHCG':35,'FS0000CR48':20,'FSUSA09OW3':3,'FSUSA0B1PF':0}
F={IDS[t['fund_id']]:dict(fund_id=t['fund_id'],fund_name=t['fund_name'],english_name=t['english_name'],mrf_class_count=len(t['mrf_classes']),reports=[])for t in TASK}
T={IDS[t['fund_id']]:t for t in TASK}

def source(key):
 base= B if (B/(key+'.pdf')).exists()else OLD
 path=base/(key+'.pdf');m=base/(key+'.meta.json')
 return str(path.resolve()),json.load(open(m))['url'] if m.exists()else None

def pt(key,p):return fitz.open(source(key)[0])[p-1].get_text(sort=True)
def cls(name,ccy,a,accy,page,code=None,units=None,nav=None,method='财报直接披露',status='报告期有在外份额',notes=''):
 return dict(report_class=name,share_currency=ccy,assets_native=a,asset_currency=accy,pdf_page=page,code=code,units=units,nav=nav,method=method,status=status,notes=notes)
def blank_rows(gid):
 return [dict(sec_id=s['sec_id'],isin=s['isin'],code=s['code'],name=s['name'],share_currency=s['currency'],assets_native=None,asset_currency=None,status='未在官方原报告找到精确类别资产，保留缺口',method=None,pdf_page=None)for s in T[gid]['mrf_classes']]
def recalc(r):
 sums={}
 for c in r['mrf_classes']:
  if c.get('assets_native')is not None:sums[c['asset_currency']]=sums.get(c['asset_currency'],0)+c['assets_native']
 r['mrf_subtotal_native_by_currency']=sums;r['mrf_selected_count']=len(r['mrf_classes']);r['mrf_amount_count']=sum(c.get('assets_native')is not None for c in r['mrf_classes']);r['mrf_not_applicable_count']=sum('不适用'in c['status']for c in r['mrf_classes'])
 r['mrf_subtotal_status']='全部不适用'if r['mrf_not_applicable_count']==len(r['mrf_classes'])else'完整'if r['mrf_amount_count']==len(r['mrf_classes'])else'部分可得，合计仅覆盖已核实份额'if sums else'所选份额金额缺口'
 r['mrf_total_net_assets_native']=next(iter(sums.values()))if len(sums)==1 and r['mrf_subtotal_status']=='完整'else None;r['mrf_total_asset_currency']=next(iter(sums))if r['mrf_total_net_assets_native']is not None else None
 classes=r['all_share_classes'];total=r['total_net_assets_native']
 if r.get('all_classes_coverage'):
  r['all_classes_reconciliation']={'status':'仅录入精确匹配MRF类别，非全类别，不与母基金总值作全类别勾稽'}
 elif classes and total is not None and all(c.get('asset_currency')==r['asset_currency']and c.get('assets_native')is not None for c in classes):
  sm=sum(c['assets_native']for c in classes);diff=sm-total
  r['all_classes_reconciliation']=dict(class_sum_native=sm,currency=r['asset_currency'],difference=diff,status='精确勾稽'if abs(diff)<.01 else'显示值存在差额，保留待核')
 elif classes:r['all_classes_reconciliation']=dict(status='跨币种类别金额保留原币，未采用外部汇率冒充报告估值汇率',native_subtotals={cc:sum(c['assets_native']for c in classes if c.get('asset_currency')==cc and c.get('assets_native')is not None)for cc in set(c.get('asset_currency')for c in classes)})

def report(gid,y,key,total,ccy,page,classes=None,date=None,notes='',basis='会计口径'):
 path,url=source(key)
 r=dict(target_year=y,report_type=f'{y}年报',report_name=f'{F[gid]["english_name"]} {y}历史末期',report_end=date or f'{y}-12-31',report_url=url,local_pdf=path,total_net_assets_native=total,asset_currency=ccy,total_pdf_page=page,total_method='官方财报直接披露',accounting_total_net_assets_native=total,accounting_asset_currency=ccy,accounting_total_pdf_page=page,basis=basis,all_share_classes=classes or [],notes=notes,status='已找到官方原报告',mrf_classes=blank_rows(gid))
 for row in r['mrf_classes']:
  hit=next((c for c in r['all_share_classes']if c.get('code')and c['code']==row['code']),None)
  if hit:row.update({k:v for k,v in hit.items()if k not in ['code','share_currency']})
 recalc(r);F[gid]['reports'].append(r);return r

def get(gid,y):return next(r for r in F[gid]['reports']if r['target_year']==y)
def na(r,codes=None,note='',url=None,page=None,status='报告期所选MRF类别尚未发行，不适用'):
 for c in r['mrf_classes']:
  if codes is None or c['code']in codes:c.update(assets_native=None,asset_currency=None,status=status,method=None,pdf_page=None,notes=note,status_evidence_url=url,status_evidence_pdf_page=page)
 recalc(r)
# Preserve established 2025 extraction and its source evidence without mutating prior artifacts.
for gid,f in F.items():
 old=next((r for r in PREV[f['fund_id']]['reports']if (r.get('report_end')or'').startswith('2025')),None)
 if old:
  r=copy.deepcopy(old);r['target_year']=2025;f['reports'].append(r)
  # Four distributing Income classes have a verified 2026 mainland launch.
  if gid==31:
   ev='https://www.zofund.com/2026/wsnotice/20260929/8affeafcb1be490797541646ebdc4271.pdf'
   na(r,['968191','968192','968193','968194'],'官方首次发售公告PDF3，四个派息类2026-09-29起首次内地销售。',ev,3)
   # Preserve independently supported full MRF subtotal by subtraction.
   r.update(mrf_total_net_assets_native=678467429,mrf_total_asset_currency='CNY',mrf_subtotal_status='差额法完整合计，逐类仍保留未列缺口')
# VP funds, product totals and same-date class units * NAV.
VP=[(16,'vpclassic',2024,'vpclassic_annual2025',49,50,1,824024360,16),(16,'vpclassic',2023,'vpclassic_2023',55,55,0,893894819,22),(16,'vpclassic',2022,'vpclassic_2023',55,55,1,1037132390,22),(16,'vpclassic',2021,'vpclassic_2021',55,55,0,1521786981,23),(22,'vphigh',2024,'vphigh_annual2025',53,54,1,1366415312,16),(22,'vphigh',2023,'vphigh_2023',54,55,0,1435797759,21),(22,'vphigh',2022,'vphigh_2023',54,55,1,1414789064,21),(22,'vphigh',2021,'vphigh_2021',60,61,0,1827486595,24)]
def norm(s):return re.sub(r'\s+',' ',s).strip().lower()
for gid,key,y,src,up,np,col,total,tp in VP:
 units={}
 for line in pt(src,up).splitlines():
  m=re.match(r'\s*((?:Class |[ABCDPXZ] Units).*?)\s{2,}([\d,]+|[–-])\s+([\d,]+|[–-])\s*$',line)
  if m:units[norm(m[1])]=int(m[col+2].replace(',',''))if m[col+2]not in ['–','-']else 0
 rows=[]
 maps={norm(c['report_class']):c.get('code')for c in get(gid,2025)['all_share_classes']}
 for line in pt(src,np).splitlines():
  m=re.match(r'\s*((?:Class |[ABCDPXZ] Units).*?)\s{2,}(USD|RMB|CNH|HKD|AUD|CAD|NZD|GBP|SGD)\s*([\d.]+)\s+(?:(USD|RMB|CNH|HKD|AUD|CAD|NZD|GBP|SGD)\s*([\d.]+)|([–-]))',line)
  if not m:continue
  name=re.sub(r'\s+',' ',m[1]).strip();un=units.get(norm(name));nav=float(m[3]if col==0 else m[5])if col==0 or m[5]else None;cc='CNY'if m[2]=='RMB'else m[2];code=maps.get(norm(name))
  if gid==16:code={'p units classes rmb hedged':'968041','p units classes rmb unhedged':'968040','p units usd':'968042','p units hkd':'968043'}.get(norm(name),code)
  if gid==22:code={'class p mdis rmb':'968065','class p mdis rmb hedged':'968066','class p acc rmb':'968064','class p acc rmb hedged':'968067','class p acc usd':'968068'}.get(norm(name),code)
  rows.append(cls(name,cc,round(un*nav,8)if un is not None and nav is not None else None,cc,np,code,un,nav,'同日NAV×份额测算','近似测算',f'份额数量PDF{up}，类别NAV按报告显示精度。跨币种全类别勾稽未有报告估值汇率。'))
 r=report(gid,y,src,total,'USD',tp,rows,basis='同日NAV×份额，母基金会计净资产')
 if gid==16:
  na(r,['968043'],'P HKD于2025年新发，2025年报PDF49上年末为无在外份额。',source('vpclassic_annual2025')[1],49)
  if y==2021:na(r,['968042'],'2021年报无P USD，2023年报比较栏显示2022年已有该类，2025年报历史最高最低NAV表显示其2022年起。',source(src)[1],55)
 if gid==22 and y<=2023:na(r,['968068'],'2023及2021年报全部在外类别不含P USD，2025年报显示2024年始有该类。',source(src)[1],up)
# VP Asian Income mother fund with new 2026 selected classes.
for y,src,total,p in [(2024,'vpasian_annual2025',229721386,34),(2023,'vpasian_2023',245790840,27),(2022,'vpasian_2023',225241750,27),(2021,'vpasian_2021',347022137,24)]:
 r=report(49,y,src,total,'USD',p);na(r,note='四个P类别官方份额发售公告PDF3，首次发售日2026-09-30。',url='https://cdn-thweb.tianhongjijin.com.cn/fundnotice/惠理基金系列-惠理亚洲股债收益基金基金份额发售公告.pdf',page=3)
# ChinaAMC RMB IG mother launched in June 2022, RA/RI only in 2026.
for y,src,total in [(2024,'chinaamc_rmbig_annual2025',557899195),(2023,'chinaamc_rmbig_2023',599341213),(2022,'chinaamc_rmbig_2022',366891466),(2021,'chinaamc_rmbig_2022',None)]:
 r=report(44,y,src,total,'CNY',11 if total else None)
 if y==2021:r.update(report_end=None,report_type='2021不适用',status='母基金尚未成立',notes='2022年报PDF15明确母基金2022-06-09成立，2021年没有财务期末。')
 na(r,note='2026中报显示RA/RI四类为期内新增，历年报告无此四类。',url=source('chinaamc_rmbig_interim2026')[1],page=8,status='母基金尚未成立，所选份额不适用'if y==2021 else'报告期所选RA/RI类别尚未发行，不适用')
# ChinaAMC allocation direct class net assets, distinct NAV currency and asset currency.
for y,src,p in [(2024,'chinaamc_alloc_annual2025',119),(2023,'chinaamc_alloc_2023',74),(2022,'chinaamc_alloc_2023',74),(2021,'chinaamc_alloc_2023',74)]:
 text=pt(src,p)
 block=re.split(r'(?:As at |)31 December '+str(y),text,flags=re.I)[1];block=re.split(r'(?:As at |)31 December',block,flags=re.I)[0]
 rows=[];maps={'Class R USD':'968116','Class R RMB':'968114','Class R RMB (Hedged)':'968115'}
 for m in re.finditer(r'-\s*(Class.*?)\s+(USD|RMB|HKD)\s*([\d.]+)\s+(?:USD\s*)?([\d,]+)',block):
  name=re.sub(r'\s+',' ',m[1]).replace('RMB(Hedged)','RMB (Hedged)').strip();rows.append(cls(name,'CNY'if m[2]=='RMB'else m[2],int(m[4].replace(',','')),'USD',p,maps.get(name),nav=float(m[3])))
 total={2024:535335578,2023:112186805,2022:57681637,2021:0}.get(y)
 if y==2021:total=sum(c['assets_native']for c in rows)
 r=report(29,y,src,total,'USD',11 if y!=2021 else p,rows,notes='历史金额取官方年报同日期比较披露。')
 if y==2021:na(r,['968114'],'2022年报及后续报告记R RMB2022年初发，2021末不适用。',source('chinaamc_alloc_2022')[1],p)
# Explicit zero balances and fully redeemed categories in the allocation fund.
for y,codes,page in [(2022,['968114','968116'],12),(2023,['968116'],12)]:
 r=get(29,y)
 for row in r['mrf_classes']:
  if row['code']in codes:row.update(assets_native=0,asset_currency='USD',status='报告年内全部赎回，期末无在外份额',method='报告认购赎回及期末份额核实为零',pdf_page=page,units=0,notes='2023原年报PDF12：R USD2022年初10,995,095.84份，加申购616,887.79，减赎回11,611,983.63，期末零。R RMB2022年认购和赎回同为4,999,000份。2023年无R USD新增。')
 recalc(r)
# CSOP direct class assets in USD.
NAMES=[('A HKD','HKD'),('I HKD','HKD'),('A USD','USD'),('I USD','USD'),('A RMB','CNY'),('I RMB','CNY'),('M RMB','CNY'),('AD HKD','HKD'),('AD USD','USD'),('AD RMB','CNY')]
for y,src,p,values,total in [(2024,'csop_annual2025',58,[3592899,6905343,1185146,62522186,38990,3733096,141555011,13721,9682,2690],219558764),(2023,'csop_2023',42,[2977361,6722321,677118,219311373,1713,3634152,85587958],318911996),(2022,'csop_2023',42,[2998782,6488149,854336,16510530,1659,3507556],30361012),(2021,'csop_2023',43,[3208723,6912519,912039,14992684,1770,1378872],27406607)]:
 rows=[cls(n,c,a,'USD',p,'968153'if n=='M RMB'else None)for(n,c),a in zip(NAMES,values)]
 # 2024 total is the exact sum of all ten directly disclosed categories.
 if y==2024:total=sum(values)
 r=report(38,y,src,total,'USD',10 if y==2023 else p,rows,basis='财报直接披露类别净资产')
 if y<2023:na(r,note='2023年报PDF14，M类人民币2023-11-23始发行，2021/2022末不适用。',url=source('csop_2023')[1],page=14)
# CCB explicitly no outstanding RMB units and direct class totals.
for y,src,total,p in [(2024,'ccb_annual2025',73366017,8),(2023,'ccb_2023',79973886,8),(2022,'ccb_2023',124825071,8),(2021,'ccb_2023',184240720,43)]:
 rows=[cls('HKD Class','HKD',total,'HKD',p),cls('RMB Class','CNY',0,'HKD',15 if y==2024 else 25,'968009',units=0,status='报告明确无在外份额',notes='2023年报PDF11/25，2022及2023年均无RMB类别单位；2021年报PDF11/24对2021明确同述。')]
 r=report(3,y,src,total,'HKD',p,rows)
# CISI all direct class assets are HKD, distinct from share currency.
CISI={2024:[63887845,23039949,8941888,55308577,109832451],2023:[66630585,23410450,65138150,49174019,124198910],2022:[95550940,37209761,66519130,59756236,180717524],2021:[193932016,54390400,153208593,82689106,302279423]}
for y,values in CISI.items():
 src,p=('cisi_annual2025',40)if y==2024 else('cisi_2023',45)
 rows=[cls('Class '+n+' ('+c+')','CNY'if c=='RMB'else c,a,'HKD',p,'968148'if n=='M'else None)for(n,c),a in zip([('A','HKD'),('A','USD'),('I','HKD'),('I','USD'),('M','RMB')],values)]
 r=report(35,y,src,sum(values),'HKD',p,rows,basis='招募说明书估值口径',notes='类别直接资产为HKD。2021采用2023原报中回列的同日期比较数，2021原报M类302,279,424HKD，比后续回列多1HKD。')
 accounting={2024:None,2023:328391285,2022:439317161,2021:785787507}[y]
 r.update(trading_total_net_assets_native=sum(values),trading_asset_currency='HKD',trading_total_pdf_page=p,accounting_total_net_assets_native=accounting,accounting_total_pdf_page=10 if y!=2024 else None,basis_note='2023财务状况表PDF10列会计和交易净资产并以成立成本调节。类别合计与交易总NAV勾稽。')
# Fidelity current selected R classes first sold in August 2026.
for y,total in [(2024,1768212000),(2023,1750738000),(2022,None),(2021,None)]:
 r=report(45,y,'fidelity_annual2025',total,'HKD',57 if total else None,notes='母基金历史总值取2025年报PDF57，原单位HKD000已乘1000。'if total else'2021/2022原始年度报告尚未取得，母基金总值留缺口。')
 if total is None:r['status']='历史母基金金额缺口，所选份额尚未发行'
 na(r,note='官方2026年8月月报PDF2列R人民币及R人民币对冲2026-08-10起始。',url='https://www.fidelity.com.cn/media/Fund_Report/MRF/fgif-hk-bond-factsheet-sep.pdf',page=2)
# Taiping selected R class only became available to mainland investors in 2026.
for y,src,total,p in [(2024,'taiping_annual2025',385073329,11),(2023,'taiping_annual2025',316091773,42),(2022,'taiping_interim2026',371830281,12),(2021,'taiping_annual2025',None,None)]:
 r=report(47,y,src,total,'HKD',p,[cls('B HKD','HKD',total,'HKD',p)]if total is not None else[],notes='财报仅B类有在外份额，R类内地份额2026年起。2021母净资产未取得官方原始值。'if y==2021 else'财报仅B类有在外份额，所选R人民币类2026年才面向内地销售。')
 if total is None:r['status']='历史母基金金额缺口，R类未发行'
 ev=next(x for x in SELECT[F[47]['fund_id']]['reports']if x.get('report_end')=='2025-12-31')['mrf_classes'][0]
 na(r,note=ev.get('notes','官方财报仅B类，2026年8月官方招募说明书R类为内地专属。'),url=ev.get('status_evidence_url'),page=ev.get('status_evidence_pdf_page'))
# Interim incremental snapshot. Remaining groups are appended below.
def write():
 for f in F.values():f['reports'].sort(key=lambda r:r['target_year'])
 result=dict(query_date='2026-11-10',selection_policy='固定当前15基金41份额，2021–2025每自然年选实际财报期末最晚一期，按期末自然年归属。保留直接披露及单独标示units×NAV近似测算，2026既有结果不变。',status='历史提取进行中，已核实批次',funds=list(F.values()))
 (W/'other_history.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));return result
write()
# Hang Seng full same-date HKD units and NAV tables.
def hang_table(src,p,col):
 text=pt(src,p);a,b=text.split('Total number of units in issue',1)[1].split('Net asset value per unit',1);u={};v={}
 for block,target in [(a,u),(b,v)]:
  for line in block.splitlines():
   m=re.match(r'\s*(.*?)\s{2,}((?:[\d,.]+|–|-)\s+(?:[\d,.]+|–|-).*)$',line)
   if m:
    ns=re.findall(r'[\d,]+(?:\.\d+)?|[–-]',m[2])
    if len(ns)>=col+1 and ns[col]not in ['–','-']:target[m[1].strip()]=float(ns[col].replace(',',''))
 rows=[]
 for name,un in u.items():
  if name not in v:continue
  share_ccy='CNY'if'RMB'in name else'AUD'if'AUD'in name else'USD'if'USD'in name else'HKD'
  code='968029'if col in [2,4]and'Class M RMB'in name else'968007'if'Class M RMB'in name else'968008'if name=='Accumulation unit – Class A Unit'else None
  rows.append(cls(name,share_ccy,round(un*v[name],8),'HKD',p,code,int(un),v[name],'同日财报HKD NAV×份额测算','近似测算','表中NAV按基金本位币HKD列示，包括人民币对冲类别。'))
 return rows
for gid,y,src,p,col,total,tp in [(2,2024,'hangseng_annual2025',211,1,363514679,210),(2,2023,'hang_2023',223,0,303064815,222),(2,2022,'hang_2023',223,1,350405664,222),(11,2024,'hangseng_annual2025',217,3,2762539714,217),(11,2023,'hang_2023',228,4,2710928383,228),(11,2022,'hang_2023',228,5,2890823638,228)]:
 rows=hang_table(src,p,col)
 if gid==11:
  for c in rows:c['code']='968029'if'Class M RMB'in c['report_class']else None
 r=report(gid,y,src,total,'HKD',tp,rows,basis='同日NAV×份额，母基金会计净资产')
 # Relabel selected rows with correct current share-code mapping.
 if gid==2:
  for c in r['mrf_classes']:
   if c['code']=='968007':
    hit=next(x for x in rows if'Class M RMB'in x['report_class']);c.update({k:v for k,v in hit.items()if k not in ['code','share_currency']})
 recalc(r)
# 2022 original notes explicitly tabulate 2021 units and HKD NAV for each class.
for gid,total,vals in [(2,370315575,[('Income Class A HKD','HKD',287497,27.60,None),('Accumulation Class A HKD','HKD',6356815,35.62,'968008'),('Accumulation Class A1 HKD','HKD',4092907,8.74,None),('Accumulation Class D HKD','HKD',5425035,.9009,None),('Accumulation Class A AUD Hedged','AUD',174380,52.38,None),('Accumulation Class A RMB Hedged','CNY',425047,13.62,None),('Accumulation Class M RMB Hedged','CNY',50654030,1.5862,'968007')]),(11,2437773972,[('Income Class A HKD','HKD',82932086,27.53,None),('Accumulation Class A1 HKD','HKD',4591592,9.58,None),('Accumulation Class D HKD','HKD',10033683,.9948,None),('Accumulation Class A AUD Hedged','AUD',659742,65.78,None),('Accumulation Class A RMB Hedged','CNY',1917639,17.33,None),('Accumulation Class M RMB Hedged','CNY',22071530,1.0822,'968029')])]:
 rows=[cls(n,c,round(u*v,8),'HKD',115,code,u,v,'同日财报HKD NAV×份额测算','近似测算')for n,c,u,v,code in vals];r=report(gid,2021,'hang_2022',total,'HKD',58,rows,basis='同日NAV×份额，母基金会计净资产')
# Bosera original historical reports. PRC RMB classes must stay distinct from ordinary USD classes.
for y,src,p,vals in [(2024,'bosera_2024',36,[('A USD','USD',18604,None),('I USD','USD',216682,None),('PRC A RMB','CNY',477,'968057'),('PRC I RMB','CNY',27218741,'968059'),('S RMB','CNY',27302593,None)]),(2023,'bosera_2023',36,[('A USD','USD',91705,None),('I USD','USD',276349,None),('PRC A RMB','CNY',868,'968057'),('PRC I RMB','CNY',0,'968059')]),(2022,'bosera_2022',45,[('A USD','USD',75028,None),('I USD','USD',2310991,None),('PRC A RMB','CNY',10953,'968057'),('PRC I RMB','CNY',0,'968059')]),(2021,'bosera_2021',57,[('A USD','USD',79652,None),('I USD','USD',8673711,None),('S USD','USD',30837548,None),('PRC A RMB','CNY',12554,'968057'),('PRC I RMB','CNY',0,'968059')])]:
 rows=[cls(n,c,a,'USD',p,code,status='报告期有在外份额'if a else'报告明确无在外份额',notes='零值依据已发行份额附注PDF18；其余类别净资产为表头所示USD。')for n,c,a,code in vals];total=sum(x['assets_native']for x in rows);r=report(20,y,src,total,'USD',9,rows,basis='招募说明书估值口径')
 r.update(trading_total_net_assets_native=total,trading_asset_currency='USD',trading_total_pdf_page=p,accounting_total_net_assets_native=total,mrf_total_net_assets_native=sum(a for n,c,a,code in vals if code),mrf_total_asset_currency='USD',mrf_subtotal_status='差额法完整合计，逐类仍保留未列缺口',mrf_total_method='总交易净资产减全部非MRF类别直接资产，且全部正余额类别精确勾稽')
 if y==2021:r['notes']='2021原报PDF57明确S USD30,837,548与PRC A RMB12,554。2022/2023报告回列2021时标签存在明显错置，因此采用当期原报并以PDF18在外类别核验。'
# Zeal annual original report data and actual last report dates.
for y,src,total,accounting,tp,units,navs,up,np in [(2021,'zeal_2021',2453341944,2453341944,11,[312644523.3074,188705195.7247,96340073.5837,77951.0578,73073018.9506],[2.0847,1.2777,1.8940,1.4840,1.5341],31,44),(2022,'zeal_2022',1923460615,1924023101,10,[287034029.5804,180285057.4825,100902873.6609,129714.5602,87013811.2549],[1.6272,.9972,1.4782,1.1171,1.1659],13,44),(2023,'zeal_2023',1429442757,1428644287,10,[238385716.0494,151578259.0974,99056254.4940,222802.8373,152219190.6038],[1.2435,.7621,1.1273,.8375,.8555],13,46)]:
 rows=[cls(n,c,round(u*v,8),c,np,None,u,v,'同日NAV×份额测算','近似测算',f'份额数量PDF{up}；份额NAV为类别币种，母基金HKD总NAV为已公布定价口径。')for(n,c),u,v in zip([('HKD','HKD'),('HKD Distribution','HKD'),('USD','USD'),('AUD Hedged','AUD'),('RMB Hedged','CNY')],units,navs)]
 r=report(0,y,src,total,'HKD',np,rows,basis='已公布NAV定价口径');row=r['mrf_classes'][0];row.update({k:v for k,v in rows[-1].items()if k not in ['code','share_currency']});row['share_currency']='CNY';recalc(r);r.update(accounting_total_net_assets_native=accounting,accounting_total_pdf_page=tp,trading_total_net_assets_native=total,trading_asset_currency='HKD',trading_total_pdf_page=np,basis_note='报告已公布母净资产与IFRS净资产分别保留，类别NAV×单位使用同一已公布定价口径。')
r=report(0,2024,'zeal_2024',1392430017,'HKD',5,date='2024-06-30',notes='2024年年度会计期间延长至2025-03-13，归入2025。2024自然年末期为2024-06-30中报。中报披露类别单位，没有同日类别NAV，保留份额资产缺口。');r.update(report_type='2024中报',status='官方原中报，类别NAV缺口');r['mrf_classes'][0].update(units=103581518.0923,units_pdf_page=10,status='原报有期末份额但无同日类别NAV，资产缺口',asset_currency='CNY',notes='仅有单位数量，不乘异日NAV。')
# Income Partners direct class net assets in the fund base currency RMB.
for y,src,p,total,a2xb,a2xg,a2x in [(2024,'income_annual2025',91,203395290,3984077,None,19949),(2023,'income_annual2025',92,223080703,490180,None,None),(2022,'income_2023',86,418113303,8166698,None,None),(2021,'income_2023',87,694992168,49881068,27810884,None)]:
 rows=[cls('Class 2XB RMB (Accumulation) Units','CNY',a2xb,'CNY',p,'968122')]
 if a2xg is not None:rows.append(cls('Class 2XG USD-Hedged (Accumulation) Units','USD',a2xg,'CNY',p,'968123'))
 if a2x is not None:rows.append(cls('Class 2X CNH (Accumulation) Units','CNY',a2x,'CNY',p,'968121'))
 r=report(31,y,src,total,'CNY',12 if y in[2023,2022]else p,rows,notes='已列全部可精确匹配的所选累积类。四个派息类2026-09-29起首次内地销售。2XB不能用晨星2024日期判为历史未发行，原报2021已明确有余额。')
 r['all_classes_coverage']='仅保留本次已精确核验所选类别，非全类别表';r['all_classes_reconciliation']={'status':'历史原报全类别表待完整录入，仅列精确匹配MRF类，不将所列合计误作母基金净资产'}
 ev='https://www.zofund.com/2026/wsnotice/20260929/8affeafcb1be490797541646ebdc4271.pdf';na(r,['968191','968192','968193','968194'],'2026-09-29四个派息类别首次内地发售，历史不适用。',ev,3)
get(31,2023).update(accounting_total_net_assets_native=221968166,accounting_total_pdf_page=12,trading_total_net_assets_native=223080703,trading_total_pdf_page=92,trading_asset_currency='CNY',basis='招募说明书估值口径',basis_note='2023原报会计NAV221,968,166，与后续直接类别表总NAV223,080,703相差1,112,537，来自其他应收款减值，详2023原报PDF13。')
# Hang Seng same-currency reconciliation and rounding bounds.
for gid in [2,11]:
 for r in F[gid]['reports']:
  bound=sum(c.get('units',0)*(.00005 if any(s in c['report_class']for s in ['Class M','Class D','Class A USD'])else .005)+.5*(c.get('nav')or 0)for c in r['all_share_classes'])
  qa=r.get('all_classes_reconciliation',{});qa['nav_rounding_error_bound']=bound
  if abs(qa.get('difference',1e100))<=bound:qa['status']='近似测算，全类别差额在显示精度界限内'
# Correct source/page references for CCB zero units.
for y in [2021,2022,2023,2024]:
 r=get(3,y);row=r['mrf_classes'][0];row.update(pdf_page=25 if y==2021 else 14 if y in[2022,2023]else 15,status_evidence_url=source('ccb_2021'if y==2021 else'ccb_2023'if y<2024 else'ccb_annual2025')[1],status_evidence_pdf_page=25 if y==2021 else 14 if y in[2022,2023]else 15)
# Full Income class vectors, copied from original tables and visually checked for scanned 2021/2022 pages.
INAMES=[('1A USD Distribution','USD'),('1A USD Accumulation','USD'),('1E USD Distribution','USD'),('2A USD Distribution','USD'),('2A USD Accumulation','USD'),('2B RMB Distribution','CNY'),('2B RMB Accumulation','CNY'),('2C USD Distribution','USD'),('2D HKD Distribution','HKD'),('2D HKD Accumulation','HKD'),('2E AUD Distribution','AUD'),('2E AUD Accumulation','AUD'),('2F AUD-Hedged Distribution','AUD'),('2F AUD-Hedged Accumulation','AUD'),('2G USD-Hedged Distribution','USD'),('2G USD-Hedged Accumulation','USD'),('2I SGD-Hedged Distribution','SGD'),('2I SGD-Hedged Accumulation','SGD'),('2K EUR-Hedged Distribution','EUR'),('2K EUR-Hedged Accumulation','EUR'),('2L HKD-Hedged Distribution','HKD'),('2L HKD-Hedged Accumulation','HKD'),('2XB RMB Accumulation','CNY'),('2XG USD-Hedged Accumulation','USD'),('4C USD-Hedged Accumulation','USD')]
IVALS={2021:[11291041,50003742,11489817,94622719,34408127,104879498,32055320,21702987,61113236,4652595,739601,56316,8045363,4486621,116358623,18701755,12986594,4855802,7907954,2987894,7168913,784364,49881068,27810884,6001334],2022:[9037632,60455379,5922568,55408279,23187137,45658908,19602915,14851689,40862393,3940652,142642,49006,5143005,3911335,82801192,12087053,9825340,4584428,5244529,465788,2824028,265926,8166698,None,3674781]}
for y,values in IVALS.items():
 r=get(31,y);p=87 if y==2021 else 86;rows=[]
 for (n,c),a in zip(INAMES,values):
  if a is None:continue
  code='968122'if n.startswith('2XB ')else'968123'if n.startswith('2XG ')else None
  rows.append(cls('Class '+n+' Units',c,a,'CNY',p,code))
 r['all_share_classes']=rows;r.pop('all_classes_coverage',None);recalc(r)
for y,p in [(2024,91),(2023,92)]:
 r=get(31,y);rows=[]
 for m in re.finditer(r'(Class .*?Units)\s+([\d,]+)\s+([\d.]+)',pt('income_annual2025',p)):
  name=re.sub(r'\s+',' ',m[1]);cc=next(c for c in ['USD','HKD','RMB','CNH','AUD','EUR','SGD']if c in name)
  code='968122'if 'Class 2XB 'in name else'968123'if 'Class 2XG 'in name else'968121'if 'Class 2X CNH'in name else None
  row=cls(name,'CNY'if cc in['RMB','CNH']else cc,int(m[2].replace(',','')),'CNY',p,code,nav=float(m[3]));row['nav_currency']='CNY';rows.append(row)
 r['all_share_classes']=rows;r.pop('all_classes_coverage',None);recalc(r)
for y in [2021,2022,2023,2024,2025]:
 r=get(31,y);nonmrf=[c for c in r['all_share_classes']if not c.get('code')];nonmrf_total=sum(c['assets_native']for c in nonmrf)
 assert sum(c['assets_native']for c in r['all_share_classes'])==r['total_net_assets_native'],(y,'Income full-class mismatch')
 r.update(mrf_total_net_assets_native=r['total_net_assets_native']-nonmrf_total,mrf_total_asset_currency='CNY',mrf_subtotal_status='差额法完整合计，逐类仍保留未列缺口',mrf_total_method='总净资产减完整非MRF类别直接资产',mrf_non_mrf_total_native=nonmrf_total,mrf_non_mrf_coverage='原报绩效表逐类列全部期末正余额类别，已逐一记录完整非MRF向量，类别合计精确等于母基金同口径总净资产。未列个别MRF类仍留空。',mrf_non_mrf_classes=nonmrf)
for y in range(2021,2026):
 r=get(20,y);nonmrf=[c for c in r['all_share_classes']if not c.get('code')];nonmrf_total=sum(c['assets_native']for c in nonmrf)
 assert abs(sum(c['assets_native']for c in r['all_share_classes'])-r['total_net_assets_native'])<.01,(y,'Bosera full-class mismatch')
 r.update(mrf_non_mrf_total_native=nonmrf_total,mrf_non_mrf_classes=nonmrf,mrf_non_mrf_coverage='非MRF完整向量取all_share_classes中未标所选PRC代码的普通A USD、I USD及如有S类。所有期末正余额类别已经逐一记录，合计精确等于选定交易总净资产。PRC I RMB明确零见当期原报份额附注。未列PRC A/I USD个别金额继续留空。')

get(35,2024).update(accounting_total_net_assets_native=261010710,accounting_total_pdf_page=10,accounting_report_url=source('cisi_annual2025')[1])
get(35,2021).update(accounting_report_url=source('cisi_2021')[1],accounting_local_pdf=source('cisi_2021')[0])
get(31,2023).update(accounting_report_url=source('income_2023')[1],accounting_local_pdf=source('income_2023')[0])

for y in [2021,2022,2023]:
 row=next(c for c in get(22,y)['mrf_classes']if c['code']=='968068')
 row.update(status_evidence_url=source('high_m202410')[1],status_evidence_pdf_page=2,notes='内地代理人2024年10月原月报PDF2列P美元类别基金合同生效日期2024-09-30，早年不适用。')
row=next(c for c in get(16,2021)['mrf_classes']if c['code']=='968042')
row.update(status_evidence_url=source('classic_m202310')[1],status_evidence_pdf_page=1,notes='内地代理人2023年10月原月报PDF1明确P美元类2022年度表现自2022-02-08起算，2021不适用。')
# Missing original amounts stay explicitly unresolved, separate from share-class launch status.
for gid,y in [(45,2021),(45,2022),(47,2021)]:
 get(gid,y)['report_date_verification_status']='该年原始财报未取得，12/31为已知该基金历年常规财年截止日，实际该年报末期尚未原件核验'

# Source financial-report dates remain distinct from the historical comparison date.
for fund in F.values():
 for r in fund['reports']:
  stem=Path(r['local_pdf']).stem if r.get('local_pdf')else''
  if 'terminal'in stem:source_end='2025-03-13'
  elif 'interim2026'in stem:source_end='2026-06-30'
  elif stem=='zeal_2024':source_end='2024-06-30'
  else:
   years=re.findall(r'20(?:21|22|23|24|25)',stem);source_end=years[-1]+'-12-31'if years else r.get('report_end')
  r['source_report_end']=source_end
  r['source_report_type']='终止延长年报'if'terminal'in stem else'中报'if'interim'in stem or stem=='zeal_2024'else'年报'
  r['source_report_name']=fund['english_name']+' '+str(source_end)+' '+r['source_report_type']
  r['report_name']=r['source_report_name']+('（取'+str(r['target_year'])+'比较披露）'if source_end and source_end[:4]!=str(r['target_year'])else'')
for gid,y in [(45,2021),(45,2022),(47,2021)]:
 r=get(gid,y);r['expected_report_period_end']=str(y)+'-12-31';r['report_end']=None;r['report_type']=str(y)+'财报缺口';r['report_name']=r['source_report_name']+'（该表未含目标年母金额）';r['report_date_verification_status']='该年原始财报未取得，实际期末留空，仅存常规财年预期日'
for y in range(2021,2026):
 for c in get(45,y)['mrf_classes']:
  c['launch_date']='2026-08-10';c['status_evidence_document_period_end']='2026-09-30'

# Final structured output, retaining 2025 existing conclusions unchanged except verified class status refinements.
result=write();result['status']='历史75槽提取完成，保留已核实缺口';result['qa_summary']=dict(fund_count=len(F),fund_year_slots=sum(len(f['reports'])for f in F.values()),selected_share_observations=sum(len(r['mrf_classes'])for f in F.values()for r in f['reports']),mother_amounts_available=sum(r['total_net_assets_native']is not None for f in F.values()for r in f['reports']),notes='2021华夏RMB投资级母基金未成立。富达2021/2022及太平2021母净资产原始值未取得。行健2024仅有份额未有同日类别NAV。')
(W/'other_history.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
print(json.dumps(result['qa_summary'],ensure_ascii=False))
