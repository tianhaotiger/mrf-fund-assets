from pathlib import Path
import json,copy,re,sys
sys.path.insert(0,str(Path(__file__).parent/'deps'))
import pymupdf as fitz
W=Path(__file__).parent;B=W/'sources/other'
BASE=[B,Path('work/mrf_history_20261110/sources/other'),Path('work/mrf_reports_20261110/sources/other')]
TASK=json.load(open('work/mrf_reports_20261110/other_task.json'))
IDS={'FS0000HK4V':44,'FS0000CIIX':22,'FS0000E6PF':29,'FSUSA08DY0':16,'FS0000DHNC':49,'FS0000CGXP':38,'FSHKG05H9Y':11,'FS0000H77Z':45,'FS0000DUNA':31,'FS0000IR58':47,'FSHKG05HFI':2,'FS0000FHCG':35,'FS0000CR48':20,'FSUSA09OW3':3,'FSUSA0B1PF':0}
T={IDS[t['fund_id']]:t for t in TASK}
F={gid:dict(fund_id=t['fund_id'],fund_name=t['fund_name'],english_name=t['english_name'],mrf_class_count=len(t['mrf_classes']),reports=[])for gid,t in T.items()}
LAUNCH={r['sec_id']:r for r in json.load(open('work/mrf_launch_20261110/other_launch.json'))['records']}
def source(key):
 for b in BASE:
  p=b/(key+'.pdf')
  if p.exists():
   m=b/(key+'.meta.json');return str(p.resolve()),json.load(open(m)).get('url')if m.exists()else None
 return None,None
def pt(key,p):return fitz.open(source(key)[0])[p-1].get_text(sort=True)
def cls(name,ccy,a,accy,p,code=None,units=None,nav=None,method='官方财报直接披露',status='报告期有在外份额',notes=''):
 return dict(report_class=name,share_currency=ccy,assets_native=a,asset_currency=accy,pdf_page=p,code=code,units=units,nav=nav,method=method,status=status,notes=notes)
def blank(gid):return[dict(sec_id=s['sec_id'],isin=s['isin'],code=s['code'],name=s['name'],share_currency=s['currency'],assets_native=None,asset_currency=None,status='原始财报未取得，历史金额缺口',method=None,pdf_page=None)for s in T[gid]['mrf_classes']]
def recalc(r):
 sums={}
 for c in r['mrf_classes']:
  if c.get('assets_native')is not None:sums[c['asset_currency']]=sums.get(c['asset_currency'],0)+c['assets_native']
 r['mrf_subtotal_native_by_currency']=sums;r['mrf_selected_count']=len(r['mrf_classes']);r['mrf_amount_count']=sum(c.get('assets_native')is not None for c in r['mrf_classes']);r['mrf_not_applicable_count']=0
 r['mrf_subtotal_status']='完整'if r['mrf_amount_count']==len(r['mrf_classes'])else'部分可得，合计仅覆盖已核实份额'if sums else'所选份额金额缺口'
 r['mrf_total_net_assets_native']=next(iter(sums.values()))if len(sums)==1 and r['mrf_subtotal_status']=='完整'else None;r['mrf_total_asset_currency']=next(iter(sums))if r['mrf_total_net_assets_native']is not None else None
 cs=r['all_share_classes'];total=r['total_net_assets_native']
 if r.get('all_classes_coverage'):r['all_classes_reconciliation']={'status':'仅录入精确匹配MRF类别，非全类别，不与母基金总值作全类别勾稽'}
 elif cs and total is not None and all(c.get('asset_currency')==r['asset_currency']and c.get('assets_native')is not None for c in cs):
  sm=sum(c['assets_native']for c in cs);r['all_classes_reconciliation']=dict(class_sum_native=sm,currency=r['asset_currency'],difference=sm-total,status='精确勾稽'if abs(sm-total)<.01 else'近似测算或口径差异，差额保留')
 elif cs:r['all_classes_reconciliation']={'status':'跨币种保留原币，未用外部汇率冒充报告估值汇率'}
def get(gid,y):return next(r for r in F[gid]['reports']if r['target_year']==y)
def put(gid,y,key,total,ccy,p,rows=None,date=None,source_end=None,notes='',basis='会计口径'):
 path,url=source(key)if key else(None,None)
 r=get(gid,y);r.update(report_type=str(y)+'年报',report_name=F[gid]['english_name']+' '+str(source_end or date or f'{y}-12-31')+' 年报',report_end=date or f'{y}-12-31',report_url=url,local_pdf=path,total_net_assets_native=total,asset_currency=ccy,total_pdf_page=p,total_method='官方财报直接披露',accounting_total_net_assets_native=total,accounting_asset_currency=ccy,accounting_total_pdf_page=p,basis=basis,all_share_classes=rows or[],notes=notes,status='已找到官方原报告',source_report_end=source_end or date or f'{y}-12-31',source_report_type='年报')
 for c in r['mrf_classes']:
  hit=next((x for x in rows or[]if x.get('code')==c['code']),None)
  if hit:c.update({k:v for k,v in hit.items()if k not in['code','share_currency']})
  elif path:c['status']='原报未单列精确匹配类别资产，保留缺口'
 recalc(r);return r
for gid,t in T.items():
 for y in range(2016,2021):F[gid]['reports'].append(dict(target_year=y,report_type=str(y)+'财报缺口',report_name=F[gid]['english_name']+' '+str(y)+' 历史财报',report_end=None,expected_report_period_end=f'{y}-12-31',source_report_end=None,report_url=None,local_pdf=None,total_net_assets_native=None,asset_currency=None,total_pdf_page=None,total_method=None,accounting_total_net_assets_native=None,accounting_asset_currency=None,accounting_total_pdf_page=None,basis=None,all_share_classes=[],notes='尚未取得目标年度官方原报或同日期比较数。',status='历史原报金额缺口',mrf_classes=blank(gid)))
# Exact mother-fund amounts from official statements and same-date comparative columns.
for gid,key,sy,vals,p in[(16,'vpclassic_2017',2017,{2016:1405075000,2017:1575601366},23),(16,'vpclassic_2019',2019,{2018:1017869745,2019:1192133426},21),(16,'vpclassic_2020',2020,{2020:1426255312},22),(22,'vphigh_2017',2017,{2016:3490888320,2017:3303819196},20),(22,'vphigh_2019',2019,{2018:2548544757,2019:2467110304},22),(22,'vphigh_2020',2020,{2020:1925917788},22)]:
 for y,a in vals.items():put(gid,y,key,a,'USD',p,source_end=f'{sy}-12-31',notes='目标年与原报告年不同者取同日期历史比较列。')
# Exact current selected VP classes, with units and same-day NAV at display precision.
for y,src,col in[(2019,'vpclassic_2020',1),(2020,'vpclassic_2020',0)]:
 d=fitz.open(source(src)[0]);up=np=None
 for i,p in enumerate(d):
  tx=p.get_text(sort=True)
  if 'Number of units and the net asset value per unit at the reporting date' in tx:up=i+1
  if up and i+1>=up and 'Net asset value per unit'in tx and 'P Units classes RMB Hedged'in tx:np=i+1;break
 unit={}
 for line in pt(src,up).splitlines():
  m=re.match(r'\s*(P Units classes.*?)\s{2,}([\d,]+|–)\s+([\d,]+|–)\s*$',line)
  if m:unit[m[1].strip()]=int(m[col+2].replace(',',''))if m[col+2]!='–'else 0
 rows=[]
 for line in pt(src,np).splitlines():
  m=re.match(r'\s*(P Units classes.*?)\s{2,}RMB([\d.]+)\s+RMB([\d.]+)',line)
  if m:
   n=m[1].strip();u=unit[n];v=float(m[col+2]);code='968041'if 'Hedged'in n else'968040';rows.append(cls(n,'CNY',round(u*v,8),'CNY',np,code,u,v,'同日NAV×份额测算','近似测算',f'份额数量PDF{up}，NAV按报告显示精度。'))
 r=get(16,y);r['all_share_classes']=rows;r['all_classes_coverage']='仅录入MRF类别';
 for row in r['mrf_classes']:
  hit=next((c for c in rows if c['code']==row['code']),None)
  if hit:row.update({k:v for k,v in hit.items()if k not in['code','share_currency']})
 recalc(r)
rows=[]
for n,u,v,code in [('Class P MDis RMB',13197,11.8607,'968065'),('Class P MDis RMB Hedged',13031,13.1000,'968066'),('Class P Acc RMB',53690,12.4117,'968064'),('Class P Acc RMB Hedged',261102,13.4544,'968067')]:rows.append(cls(n,'CNY',round(u*v,8),'CNY',59,code,u,v,'同日NAV×份额测算','近似测算','份额数量PDF58，NAV PDF59。'))
r=get(22,2020);r['all_share_classes']=rows;r['all_classes_coverage']='仅录入MRF类别'
for row in r['mrf_classes']:
 hit=next((c for c in rows if c['code']==row['code']),None)
 if hit:row.update({k:v for k,v in hit.items()if k not in['code','share_currency']})
recalc(r)
# CCB reports directly disclose class-level net assets in their own currencies.
for y,key,total,tp,hkd,cny,cp,sy in[(2016,'ccb_2017',521025376,8,521025376,0,33,2017),(2017,'ccb_2019',325232353,8,319043269,5170942,42,2019),(2018,'ccb_2019',211556064,8,206716841,4249223,42,2019),(2019,'ccb_2019',210945174,8,205289009,5069712,42,2019),(2020,'ccb_2020',242367885,7,242367885,0,42,2020)]:
 rows=[cls('HKD Class','HKD',hkd,'HKD',cp),cls('RMB Class','CNY',cny,'CNY',cp,'968009',status='报告明确无在外份额'if not cny else'报告期有在外份额')]
 r=put(3,y,key,total,'HKD',tp,rows,source_end=f'{sy}-12-31',notes='RMB类别2017-03-29发行，原报明确日期。2016无该类别，2020全部499,850单位赎回。类别资产为各自币种，母基金为HKD。')
 if y==2017:r.update(accounting_total_pdf_page=8,total_pdf_page=8,notes=r['notes']+' 母基金2017会计总额来源2017原报PDF8，类别直接值来自2019原报PDF42。',mother_source_url=source('ccb_2017')[1],mother_local_pdf=source('ccb_2017')[0])
 r['mrf_classes'][0].update(class_launch_date='2017-03-29',status_evidence_url=source('ccb_2017')[1],status_evidence_pdf_page=21,status_evidence_document_period_end='2017-12-31',status_evidence_note='RMB class was launched on 29 March 2017。仅类别发行证据，未冒充内地法定首售。')
# Zeal pricing NAV and original per-class units.
for y,src,units,navs,total,up,np in[(2018,'zeal_2019',[398194725.1496,169843802.5954,89582891.0904,93208.2892,259810134.9779],[1.3302,.9011,1.2043,1.0151,1.0140],1828171488,31,43),(2019,'zeal_2020',[317672063.8363,123942031.9828,83628149.9598,93208.2892,170620564.9487],[1.6608,1.1251,1.5122,1.2454,1.2380],1888688721,31,43),(2020,'zeal_2020',[283735914.4361,143740973.5689,82859847.7726,102247.1686,69478838.4746],[2.4749,1.6643,2.2613,1.7918,1.8197],2545677502,31,43)]:
 rows=[cls(n,c,round(u*v,8),c,np,'968006'if c=='CNY'else None,u,v,'同日NAV×份额测算','近似测算',f'份额数量PDF{up}，类别NAV为各自币种。')for(n,c),u,v in zip([('HKD','HKD'),('HKD Distribution','HKD'),('USD','USD'),('AUD Hedged','AUD'),('RMB Hedged','CNY')],units,navs)]
 r=put(0,y,src,total,'HKD',np,rows,source_end='2019-12-31'if y==2018 else'2020-12-31',basis='已公布NAV定价口径')
 r.update(trading_total_net_assets_native=total,trading_asset_currency='HKD',trading_total_pdf_page=np)
# Mother-fund establishment evidence, official originals.
for gid,launch,key,p in[(44,'2022-06-09','chinaamc_rmbig_2022',15),(29,'2018-08-28','chinaamc_alloc_2018',14),(35,'2019-08-01','cisi_2019',1)]:
 for y in range(2016,min(2021,int(launch[:4]))):
  r=get(gid,y);r.update(status='母基金尚未成立',notes='官方原报明确母基金成立日期'+launch,report_url=source(key)[1],local_pdf=source(key)[0],source_report_end=key[-4:]+'-12-31',mother_inception_date=launch,mother_inception_source_url=source(key)[1],mother_inception_pdf_page=p)
# Existing 2021 reports may provide exact 2020 comparative mother values and source original remains disclosed.
for f in F.values():
 for r in f['reports']:recalc(r)
def write():
 out=dict(query_date='2026-11-10',selection_policy='固定本次15基金41份额，2016—2020按实际财报期末归属各自然年。官方原报或后续同日期比较值。份额资产保留原币，内地首售前境内贡献由已核日期判0。',funds=list(F.values()))
 out['qa_summary']=dict(fund_count=len(F),fund_year_slots=75,selected_share_observations=205,mother_amounts_available=sum(r['total_net_assets_native']is not None for f in F.values()for r in f['reports']))
 (W/'other_history.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print(json.dumps(out['qa_summary'],ensure_ascii=False));return out
write()
# Hang Seng original statements give all class units and fund-base-currency HKD NAV.
def norm(s):return re.sub(r'\s+','',s).translate(str.maketrans({'⼈':'人','⺠':'民','⽤':'用','⾏':'行','⽇':'日','⽣':'生'})).replace('–','-').replace('—','-')
def hang_rows(key,p,col,gid):
 tx=pt(key,p);a=tx.split('已发行基金份额总数目',1)[1]
 aa=re.split(r'每基金份额资产净值|份额净值',a,maxsplit=1);u={};v={}
 for bl,tgt in zip(aa,[u,v]):
  for ln in bl.splitlines():
   m=re.match(r'\s*((?:派息|累积).*?)\s{2,}([\d,.]+|-)\s+([\d,.]+|-)\s*$',ln)
   if m:
    ns=[m[2],m[3]]
    if ns[col]!='-':tgt[norm(m[1])]=(m[1].strip(),float(ns[col].replace(',','')))
 rows=[]
 for nn,(name,un)in u.items():
  if nn not in v:continue
  nav=v[nn][1];share='CNY'if'人民币'in nn else'AUD'if'澳元'in nn else'HKD'
  code=('968029'if gid==11 else'968007')if'M类人民币'in nn else'968008'if nn=='累积收益基金份额-A类基金份额'and gid==2 else None
  rows.append(cls(name,share,round(un*nav,8),'HKD',p,code,int(un),nav,'同日财报HKD NAV×份额测算','近似测算','本表NAV按母基金本位币港元列示，包括人民币对冲类别。'))
 return rows
for gid,y,key,p,col in[(2,y,'hang_cei_'+str(y),9 if y<2020 else 11,0)for y in range(2016,2021)]+[(11,2016,'hang_index_2017',10,1),(11,2017,'hang_index_2017',10,0),(11,2018,'hang_index_2018',10,0),(11,2019,'hang_index_2019',9,0),(11,2020,'hang_index_2020',12,0)]:
 tx=pt(key,p);line=next(ln for ln in tx.splitlines()if ln.strip().startswith('基金份额持有人的资产净值'));nums=re.findall(r'[\d,]+',line);total=int(nums[col].replace(',',''));rows=hang_rows(key,p,col,gid)
 r=put(gid,y,key,total,'HKD',p,rows,source_end='2017-12-31'if y==2016 and gid==11 else f'{y}-12-31',basis='同日NAV×份额，母基金会计净资产')
 bound=sum(c['units']*(.00005 if c.get('nav',0)<10 else.005)+.5*c['nav']for c in rows);qa=r.get('all_classes_reconciliation',{});qa['nav_rounding_error_bound']=bound
 if abs(qa.get('difference',1e100))<=bound:qa['status']='近似测算，全类别差额在显示精度界限内'
# ChinaAMC fixed-income allocation mother totals, including pre-launch years.
for y,total in[(2018,24587063),(2019,42893584),(2020,83908918)]:
 key='chinaamc_alloc_'+str(y);r=put(29,y,key,total,'USD',11,notes='2018仅I类，列作权益。母规模为全类别会计净资产。所选R类在2021年内地首售。')
# Value Partners Asian Income Fund only began operations in November 2017.
for y,total in[(2018,77153750),(2019,95001715),(2020,87638615)]:put(49,y,'vpasian_2020',total,'USD',176,source_end='2020-12-31')
# CISI pricing and accounting total remain separately stored.
r=put(35,2019,'cisi_2019',77203237,'HKD',9,basis='招募说明书估值口径');r.update(accounting_total_net_assets_native=75828850,accounting_total_pdf_page=9,trading_total_net_assets_native=77203237,trading_asset_currency='HKD',trading_total_pdf_page=9,basis_note='定价净资产与IFRS净资产差额为未摊销成立成本1,374,387HKD。')
# Bosera direct RMB-class assets, separate from globally available USD classes.
for y,vals in[(2018,[('A USD','USD',6336964,None),('I USD','USD',43056703,None)]),(2019,[('A USD','USD',284593,None),('I USD','USD',98392579,None)]),(2020,[('A USD','USD',66580,None),('I USD','USD',91724879,None),('PRC A RMB','CNY',74775,'968057'),('PRC I RMB','CNY',48597581,'968059')])]:
 rows=[cls(n,c,a,'USD',61,code)for n,c,a,code in vals];r=put(20,y,'bosera_2020',sum(x['assets_native']for x in rows),'USD',61,rows,source_end='2020-12-31',basis='招募说明书估值口径',notes='完整类别表为报告显示的全部正余额类别，2020人民币A/I为内地专属PRC类别，普通USD类别未与现行PRC USD份额混同。')
 r.update(trading_total_net_assets_native=r['total_net_assets_native'],trading_asset_currency='USD',trading_total_pdf_page=61)
# Each selected row retains launch evidence, without treating a generic share inception as mainland launch.
for fund in F.values():
 for r in fund['reports']:
  for row in r['mrf_classes']:
   ev=LAUNCH[row['sec_id']];row['launch_date']=ev.get('mainland_launch_date');row['status_evidence_url']=row.get('status_evidence_url')or ev.get('source_url');row['status_evidence_pdf_page']=row.get('status_evidence_pdf_page')or ev.get('page');row['launch_date_kind']=ev.get('date_kind')
  recalc(r)
write()
# Older Zeal official annual reports, retrieved as unchanged PDF copies from a disclosure distributor.
for y,units,navs,total in[(2016,[493302016.2770,89862562.4464,104793378.5007,98164.9257,109094550.8406],[1.3927,1.0465,1.2652,1.0728,1.1120],1944620232),(2017,[486451725.0888,80147961.6593,97623249.0130,97186.1855,310027238.2900],[1.9889,1.4229,1.8043,1.5168,1.4862],3011635928)]:
 rows=[cls(n,c,round(u*v,8),c,43,'968006'if c=='CNY'else None,u,v,'同日NAV×份额测算','近似测算','份额数量PDF31，NAV PDF43，类别NAV为各自币种。')for(n,c),u,v in zip([('HKD','HKD'),('HKD Distribution','HKD'),('USD','USD'),('AUD Hedged','AUD'),('RMB Hedged','CNY')],units,navs)]
 r=put(0,y,'zeal_2017',total,'HKD',43,rows,source_end='2017-12-31',basis='已公布NAV定价口径',notes='发行人2017年报原PDF，东方财富披露平台保留副本。2016取同日期比较数。');r.update(trading_total_net_assets_native=total,trading_asset_currency='HKD',trading_total_pdf_page=43,source_is_issuer_report_mirror=True)
# Visual verification of a scanned CISI report.
r=put(35,2020,'cisi_2020',368888475,'HKD',10,basis='招募说明书估值口径',notes='扫描原报PDF10已视觉核实，两种口径分别保留。');r.update(accounting_total_net_assets_native=367900843,accounting_total_pdf_page=10,trading_total_net_assets_native=368888475,trading_asset_currency='HKD',trading_total_pdf_page=10,basis_note='定价与IFRS资产净值差额为未摊销成立成本987,632HKD。')
# Correct mother/source alignment for CCB 2017, while retaining its later exact class comparison table.
r=get(3,2017);r.update(report_url=source('ccb_2017')[1],local_pdf=source('ccb_2017')[0],source_report_end='2017-12-31',report_name=F[3]['english_name']+' 2017-12-31 年报')
for c in r['all_share_classes']+r['mrf_classes']:
 c['source_url']=source('ccb_2019')[1];c['source_report_end']='2019-12-31';c['local_pdf']=source('ccb_2019')[0]
# Preserve precise launch evidence in every selected row after all report updates.
for fund in F.values():
 for r in fund['reports']:
  for row in r['mrf_classes']:
   ev=LAUNCH[row['sec_id']];row['launch_date']=ev.get('mainland_launch_date');row['status_evidence_url']=row.get('status_evidence_url')or ev.get('source_url');row['status_evidence_pdf_page']=row.get('status_evidence_pdf_page')or ev.get('page');row['launch_date_kind']=ev.get('date_kind')
  recalc(r)
write()
# ZEAL current Morningstar row has no mainland code. Match by the sole selected CNY-hedged ISIN, never null code equality.
for r in F[0]['reports']:
 hit=next(c for c in r['all_share_classes']if c['share_currency']=='CNY');row=r['mrf_classes'][0];row.update({k:v for k,v in hit.items()if k not in['code','share_currency']});row['share_currency']='CNY';recalc(r)
# Correct display-precision bounds from each original HKD NAV cell.
for gid in[2,11]:
 for r in F[gid]['reports']:
  k=Path(r['local_pdf']).stem;p=r['total_pdf_page'];tx=pt(k,p);_,navblock=re.split(r'每基金份额资产净值|份额净值',tx,maxsplit=1)
  prec={}
  for ln in navblock.splitlines():
   m=re.match(r'\s*((?:派息|累积).*?)\s{2,}([\d,.]+|-)\s+([\d,.]+|-)\s*$',ln)
   if m:
    val=m[3]if gid==11 and r['target_year']==2016 else m[2]
    if val!='-':prec[norm(m[1])]=len(val.partition('.')[2])
  for c in r['all_share_classes']:c['nav_display_decimals']=prec[norm(c['report_class'])]
  bound=sum(c['units']*.5*10**(-c['nav_display_decimals'])+.5*c['nav']for c in r['all_share_classes']);qa=r['all_classes_reconciliation'];qa['nav_rounding_error_bound']=bound
  if abs(qa.get('difference',1e100))<=bound:qa['status']='近似测算，全类别差额在显示精度界限内'
write()
# Bosera 2018 issuer annual report on a disclosure distributor includes 2016/2017 class totals.
for y,vals in[(2016,[('A USD','USD',4537518,None),('I USD','USD',17498283,None)]),(2017,[('A USD','USD',6158782,None),('I USD','USD',26047080,None)])]:
 rows=[cls(n,c,a,'USD',51,code)for n,c,a,code in vals];r=put(20,y,'bosera_2018_em',sum(c['assets_native']for c in rows),'USD',51,rows,source_end='2018-12-31',basis='招募说明书估值口径',notes='发行人2018年报PDF51的同日期比较表，东方财富披露平台保留原PDF副本。');r.update(source_is_issuer_report_mirror=True,trading_total_net_assets_native=r['total_net_assets_native'],trading_asset_currency='USD',trading_total_pdf_page=51)
# Income Partners 2020 issuer report is scanned. Totals have been read visually from original performance tables.
for y,total,p in[(2018,941893827,101),(2019,1840381681,100),(2020,976077829,99)]:
 r=put(31,y,'income_2020_em',total,'CNY',p,source_end='2020-12-31',basis='招募说明书估值口径',notes='扫描版发行人2020年报，东方财富披露平台原PDF副本。业绩表资产净值合计已视觉核实，按成立和认购费用调整后口径。所选2X等类别在2021/2026内地首售。');r.update(source_is_issuer_report_mirror=True,trading_total_net_assets_native=total,trading_asset_currency='CNY',trading_total_pdf_page=p)
# VPAIF first financial period crossed calendar years. Do not fabricate a 2017 financial-report end.
r=get(49,2016);r.update(status='母基金尚未成立',notes='2018原年报PDF26明确母基金2017-11-13开始营运。',report_url=source('vpasian_2018')[1],local_pdf=source('vpasian_2018')[0],source_report_end='2018-12-31',mother_inception_date='2017-11-13',mother_inception_source_url=source('vpasian_2018')[1],mother_inception_pdf_page=26)
r=get(49,2017);r.update(status='首个财务年度延长至2018，2017年内无已核实财报期末',notes='2018原年报PDF16/26明确首个财报期间2017-11-13至2018-12-31。2017不能将后一期金额当年末值。',report_url=source('vpasian_2018')[1],local_pdf=source('vpasian_2018')[0],source_report_end='2018-12-31',mother_inception_date='2017-11-13')
for fund in F.values():
 for r in fund['reports']:
  for row in r['mrf_classes']:
   ev=LAUNCH[row['sec_id']];row['launch_date']=ev.get('mainland_launch_date');row['status_evidence_url']=row.get('status_evidence_url')or ev.get('source_url');row['status_evidence_pdf_page']=row.get('status_evidence_pdf_page')or ev.get('page');row['launch_date_kind']=ev.get('date_kind')
  recalc(r)
result=write();result['status']='2016—2020提取完成，保留已核实资料缺口';result['qa_summary']['mrf_share_amounts_available']=sum(c['assets_native']is not None for f in F.values()for r in f['reports']for c in r['mrf_classes']);result['qa_summary']['unestablished_mother_slots']=sum(r['status']=='母基金尚未成立'for f in F.values()for r in f['reports']);result['qa_summary']['mother_missing']=[dict(fund_id=f['fund_id'],fund_name=f['fund_name'],year=r['target_year'],status=r['status'])for f in F.values()for r in f['reports']if r['total_net_assets_native']is None]
(W/'other_history.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
# Preserve post-launch 2020 USD-class gaps explicitly. Current USD classes must not be inferred from similarly named global classes.
for gid,codes,key,page,note in[(16,['968042'],'vpclassic_2020',55,'2020-06-18已内地首售。2020原报期末完整份额数量/NAV表仅列P RMB Hedged及P RMB Unhedged，未列P USD。不能由未列直接认定为0。'),(22,['968068'],'vphigh_2020',58,'2020-06-18已内地首售。2020原报PDF58/59完整在外份额/NAV表仅列四个P人民币类，未列P Acc USD。不能由未列直接认定为0。'),(20,['968058','968060'],'bosera_2020',61,'2020-04-09已内地首售。2020原报PDF18/61列普通A/I USD及PRC A/I RMB，未单独列PRC USD。普通USD与本次所选PRC USD类别不得混同，保留缺口。')]:
 r=get(gid,2020)
 for c in r['mrf_classes']:
  if c['code']in codes:c.update(status='已内地首售，原报未单列精确类别金额',notes=note,pdf_page=page,source_url=source(key)[1],source_report_end='2020-12-31')
 recalc(r)
# Confirm exact mother inception and extended first period separately from mainland share launch.
SEARCH_LOG=[dict(fund_id='FS0000CGXP',years=[2016,2017,2018,2019,2020],checked=['管理人产品页面（直接访问403）','内地代理华泰证券定报存档及现存2022/2023原报','东方财富968153全部67条定期披露，最早原年报为2022'],finding='尚未取得2016—2020母规模原值，MRF M类2023-11-23内地首售，境内历史贡献应按首售规则判0'),dict(fund_id='FS0000H77Z',years=[2016,2017,2018,2019,2020],checked=['富达中国现行MRF报告列表','富达香港旧年度报告入口及历史关键词检索','东方财富968209全部5条定期披露'],finding='本轮已取得原报告仅2025/2026，2025原报历史总值仅回列至2023。历史母金额缺口，当前R份额2026首售'),dict(fund_id='FS0000DUNA',years=[2016,2017],checked=['弘收官网产品文件，现列定报2023起','东方财富968121全部73条定期披露，最早2020原年报'],finding='2020原年报已补2018—20，2016/17母金额尚未取得，当前MRF类别2021/2026首售'),dict(fund_id='FS0000IR58',years=[2016,2017,2018,2019,2020],checked=['管理人官网及兴业银行香港互认基金披露页面','既有2025原年度报告及2026中报','中英文旧年报关键词检索'],finding='旧母金额原值尚未找到，当前R类2026首售'),dict(fund_id='FS0000DHNC',years=[2017],checked=['2018发行人原年报PDF16/26'],finding='首个财报期间明确为2017-11-13至2018-12-31，2017无该年报期末，母金额留空，不能挪用2018金额')]
result=write();result.update(status='2016—2020提取完成，保留已核实资料缺口',search_log=SEARCH_LOG)
result['qa_summary'].update(mrf_share_amounts_available=sum(c['assets_native']is not None for f in F.values()for r in f['reports']for c in r['mrf_classes']),unestablished_mother_slots=sum(r['status']=='母基金尚未成立'for f in F.values()for r in f['reports']),post_launch_2020_share_gaps=[dict(fund_id=F[gid]['fund_id'],code=code,year=2020)for gid,codes in[(16,['968042']),(22,['968068']),(20,['968058','968060'])]for code in codes],mother_missing=[dict(fund_id=f['fund_id'],fund_name=f['fund_name'],year=r['target_year'],status=r['status'])for f in F.values()for r in f['reports']if r['total_net_assets_native']is None])
(W/'other_history.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
(W/'other_search_log.json').write_text(json.dumps(SEARCH_LOG,ensure_ascii=False,indent=2))
