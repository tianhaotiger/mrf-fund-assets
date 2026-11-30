from pathlib import Path
import json,re,shutil,fitz
W=Path(__file__).parent
B=W/'sources'/'other'
TASK=json.loads((W/'other_task.json').read_text())
OLD={x['group_id']:x for x in json.loads((W.parent/'official_other.json').read_text())['funds']}
ROOT={x['group_id']:x for x in json.loads((W.parent/'official_root.json').read_text())['funds']}
IDS={'FS0000HK4V':44,'FS0000CIIX':22,'FS0000E6PF':29,'FSUSA08DY0':16,'FS0000DHNC':49,'FS0000CGXP':38,'FSHKG05H9Y':11,'FS0000H77Z':45,'FS0000DUNA':31,'FS0000IR58':47,'FSHKG05HFI':2,'FS0000FHCG':35,'FS0000CR48':20,'FSUSA09OW3':3}
KEYS={44:'chinaamc_rmbig',22:'vphigh',29:'chinaamc_alloc',16:'vpclassic',49:'vpasian',38:'csop',11:'hangseng',45:'fidelity',31:'income',47:'taiping',2:'hangseng',35:'cisi',20:'bosera',3:'ccb'}
PAGES={44:7,22:9,29:7,16:8,49:7,38:4,11:203,45:271,31:9,47:5,2:199,35:4,20:5,3:4}
TOTAL25={44:(1361232041,'CNY',11),22:(1643546175,'USD',16),29:(1869341452,'USD',11),16:(1095383920,'USD',16),49:(491531854,'USD',34),38:(1260426133,'USD',10),11:(3797627373,'HKD',217),45:(1957720000,'HKD',228),31:(859551174,'CNY',13),47:(452583054,'HKD',11),2:(447506011,'HKD',210),35:(210677060,'HKD',10),20:(14310731,'USD',11),3:(72537196,'HKD',8)}
# Source copies preserve official original bytes, with sorted text regenerated for extraction.
for gid,key in KEYS.items():
 dest=B/(key+'_interim2026.pdf')
 if dest.exists():continue
 src=(W.parent/'official_sources'/'root'/'hangseng_interim.pdf') if key=='hangseng' else (W.parent/'official_sources'/'taiping'/'taiping_official_interim_20260630.pdf') if key=='taiping' else W.parent/'official_sources'/'other'/((('fid' if key=='fidelity'else key)+'_interim.pdf'))
 if src.exists():
  shutil.copy2(src,dest);d=fitz.open(dest);(B/(key+'_interim2026.txt')).write_text('\n'.join('=== PDF PAGE %s ===\n%s'%(i+1,p.get_text(sort=True))for i,p in enumerate(d)))
  url=ROOT[gid]['latest_share_assets_url'] if key=='hangseng' else 'https://tgt.xyyh.com.cn/custody/introduct' if key=='taiping' else OLD[gid]['report_url']
  (B/(key+'_interim2026.meta.json')).write_text(json.dumps({'url':url},ensure_ascii=False))
def url(key):return json.loads((B/(key+'.meta.json')).read_text())['url']
def pt(key,p):
 return fitz.open(B/(key+'.pdf'))[p-1].get_text(sort=True)
def cls(name,ccy,amount,accy,page,code=None,units=None,nav=None,method='直接披露',status='已核实',notes=''):
 return dict(report_class=name,share_currency=ccy,assets_native=amount,asset_currency=accy,pdf_page=page,code=code,units=units,nav=nav,method=method,status=status,notes=notes)
def oldcls(s):
 return cls(s.get('share_class',s.get('class_name')),s.get('share_currency'),s.get('share_assets_native',s.get('assets_native')),s.get('asset_currency'),s.get('assets_source_pdf_page',s.get('assets_source_page')),s.get('original_wind_code',s.get('wind_code')),s.get('units'),s.get('nav_per_unit',s.get('unit_nav')),s.get('method',s.get('assets_method','')),s.get('issued_status',''),s.get('notes',''))
def match(report,task,updates=None):
 arr=[]
 for r in task['mrf_classes']:
  hit=next((c for c in report['all_share_classes'] if c.get('code') and c['code'].replace('.OF','')==r.get('code')),None)
  row=dict(sec_id=r['sec_id'],isin=r['isin'],code=r.get('code'),name=r['name'],share_currency=r['currency'],assets_native=None,asset_currency=None,status='未在报告找到精确类别，保留缺口',method=None,pdf_page=None)
  if hit:row.update({k:v for k,v in hit.items() if k not in ['code','share_currency']})
  if updates:
   u=next((x for x in updates if str(x.get('code','')).replace('.OF','')==r.get('code')),None)
   if u and hit is None and '不适用' in u.get('issued_status',''):
    row.update(status='报告期尚未发行，不适用',notes=u.get('notes'),launch_date=u.get('launch_date'),status_evidence_url=u.get('issuance_evidence_url'),status_evidence_pdf_page=u.get('issuance_evidence_pdf_page'))
  arr.append(row)
 report['mrf_classes']=arr
 report['mrf_selected_count']=len(arr)
 report['mrf_amount_count']=sum(x['assets_native'] is not None for x in arr)
 report['mrf_not_applicable_count']=sum('不适用' in x['status'] for x in arr)
 sums={}
 for r in arr:
  if r.get('assets_native')is not None:sums[r['asset_currency']]=sums.get(r['asset_currency'],0)+r['assets_native']
 report['mrf_subtotal_native_by_currency']=sums
 report['mrf_subtotal_status']='完整' if report['mrf_amount_count']==len(arr) else '全部不适用' if report['mrf_not_applicable_count']==len(arr) else '部分可得，合计仅覆盖已核实份额'
 report['mrf_total_net_assets_native']=next(iter(sums.values())) if len(sums)==1 and report['mrf_subtotal_status']=='完整' else None
 report['mrf_total_asset_currency']=next(iter(sums)) if len(sums)==1 and report['mrf_subtotal_status']=='完整' else None

def rep(gid,typ,amount,ccy,page,classes,notes=''):
 key=KEYS[gid]+'_'+('interim2026' if typ=='2026中报'else'annual2025')
 return dict(report_type=typ,report_name=KEYS[gid]+' '+typ,report_end='2026-06-30' if typ=='2026中报'else'2025-12-31',report_url=url(key),local_pdf=str((B/(key+'.pdf')).resolve()),total_net_assets_native=amount,asset_currency=ccy,total_pdf_page=page,total_method='产品全部份额合计净资产，财报直接披露',all_share_classes=classes,notes=notes,status='已找到官方原报告')
def reconcile(r):
 c=r['all_share_classes'];ccy=r['asset_currency'];common=all((x.get('asset_currency')==ccy or x.get('assets_native')==0) and x.get('assets_native') is not None for x in c)
 if common and c:
  total=sum(x['assets_native'] for x in c);diff=total-r['total_net_assets_native'];r['all_classes_reconciliation']={'class_sum_native':total,'currency':ccy,'difference':diff,'status':'精确勾稽' if abs(diff)<.01 else '测算差额待核','relative_difference_pct':diff/r['total_net_assets_native']*100 if r['total_net_assets_native']else 0}
 else:r['all_classes_reconciliation']={'status':'类别币种混合，待统一实际报告日汇率勾稽','native_subtotals':{cc:sum(x['assets_native']for x in c if x.get('asset_currency')==cc and x.get('assets_native')is not None) for cc in {x.get('asset_currency')for x in c}}}
# Annual direct assets.
AN={}
text=pt('chinaamc_alloc_annual2025',119).split('31 December 2025',1)[1].split('31 December 2024',1)[0]
ma={'Class R USD':'968116','Class R RMB':'968114','Class R RMB (Hedged)':'968115'}
AN[29]=[]
for m in re.finditer(r'-\s*(Class.*?)\s+(USD|RMB|HKD)\s*([\d.]+)\s+([\d,]+)',text):
 name=re.sub(r'\s+',' ',m.group(1)).replace('RMB(Hedged)','RMB (Hedged)').strip();AN[29].append(cls(name,'CNY'if m.group(2)=='RMB'else m.group(2),int(m.group(4).replace(',','')),'USD',119,ma.get(name),nav=float(m.group(3))))
AN[44]=[]
t=pt('chinaamc_rmbig_annual2025',87).split('As at 31 December 2025',1)[1].split('As at 31 December 2024',1)[0]
for m in re.finditer(r'-\s*(Class.*?)\s+(USD|RMB|HKD)\s*([\d.]+)\s+RMB\s*([\d,]+)',t):
 name=re.sub(r'\s+',' ',m.group(1)).strip();AN[44].append(cls(name,'CNY'if m.group(2)=='RMB'else m.group(2),int(m.group(4).replace(',','')),'CNY',87,nav=float(m.group(3))))
AN[44].append(cls('Class I-ACC-RMB','CNY',0,'CNY',87,status='报告无在外份额'))
AN[35]=[cls('Class '+n+' ('+cc+')','CNY'if cc=='RMB'else cc,a,'HKD',40,'968148'if n=='M'else None)for n,cc,a in [('A','HKD',57381728),('A','USD',18778172),('I','HKD',0),('I','USD',37637039),('M','RMB',96880121)]]
AN[38]=[cls(n,c,a,'USD',57,'968153'if 'M RMB' in n else None)for n,c,a in [('A HKD','HKD',4634502),('I HKD','HKD',7329722),('A USD','USD',1124540),('I USD','USD',16656482),('A RMB','CNY',878425),('I RMB','CNY',3962520),('M RMB','CNY',1198723348),('AD HKD','HKD',151340),('AD USD','USD',26961132),('AD RMB','CNY',4122)]]
AN[31]=[]
for m in re.finditer(r'(Class .*?Units)\s+([\d,]+)\s+([\d.]+)',pt('income_annual2025',90)):
 name=re.sub(r'\s+',' ',m.group(1)).replace('(Accumulation)Units','(Accumulation) Units');cc=next(x for x in ['USD','HKD','RMB','CNH','AUD','EUR','SGD']if x in name);code={'Class 2X CNH (Accumulation) Units':'968121','Class 2XB RMB (Accumulation) Units':'968122'}.get(name);AN[31].append(cls(name,'CNY'if cc=='RMB'else cc,int(m.group(2).replace(',','')),'CNY',90,code,nav=float(m.group(3))))
AN[3]=[cls('HKD Class','HKD',72537196,'HKD',43),cls('RMB Class','CNY',0,'CNY',25,'968009',units=0,status='报告明确无在外份额')]
# Annual same-day units * NAV, left separately by class currency.
for gid,key,up,np in [(16,'vpclassic',49,50),(22,'vphigh',53,54)]:
 un={}
 for line in pt(key+'_annual2025',up).splitlines():
  m=re.match(r'\s*((?:Class |[ABCDPXZ] Units).*?)\s{2,}([\d,]+)\s+',line)
  if m:un[re.sub(r'\s+',' ',m.group(1)).lower()]=int(m.group(2).replace(',',''))
 rows=[]
 maps={s['share_class'].lower():str(s.get('original_wind_code')or'').replace('.OF','')or None for s in OLD[gid]['share_classes']}
 for line in pt(key+'_annual2025',np).splitlines():
  m=re.match(r'\s*((?:Class |[ABCDPXZ] Units).*?)\s{2,}(USD|RMB|CNH|HKD|AUD|CAD|NZD|GBP|SGD)([\d.]+)\s+',line)
  if m:
   name=re.sub(r'\s+',' ',m.group(1));cc='CNY'if m.group(2)=='RMB'else m.group(2);units=un.get(name.lower());nav=float(m.group(3));rows.append(cls(name,cc,round(units*nav,8)if units is not None else None,cc,np,maps.get(name.lower()),units,nav,'同日NAV×份额测算','测算待跨币种勾稽','units见PDF'+str(up)))
 AN[gid]=rows
# Annual Hang Seng numeric tables use HKD NAV for all currency classes.
for gid,vals,page in [(2,[('Class A HKD Income','HKD',257422,30.29,None),('Class A1 HKD Accumulation','HKD',7717088,10.46,None),('Class A HKD Accumulation','HKD',4308611,42.64,'968008'),('Class D HKD Accumulation','HKD',7025838,1.0784,None),('Class A AUD Hedged Accumulation','AUD',264062,54.30,None),('Class A RMB Hedged Accumulation','CNY',633156,13.92,None),('Class M RMB Hedged Accumulation','CNY',90072949,1.6044,'968007')],211),(11,[('Class A1 HKD Accumulation','HKD',20405009,11.54,None),('Class A HKD Income','HKD',95577075,30.35,None),('Class D HKD Accumulation','HKD',14341303,1.1980,None),('Class A AUD Hedged Accumulation','AUD',577599,68.74,None),('Class A RMB Hedged Accumulation','CNY',2537767,17.85,None),('Class M RMB Hedged Accumulation','CNY',460593881,1.1100,'968029'),('Class A USD Accumulation','USD',574831,83.7211,None)],217)]:
 AN[gid]=[cls(n,c,round(u*v,8),'HKD',page,code,u,v,'同日财报HKD NAV×份额测算','近似测算')for n,c,u,v,code in vals]
# Bosera annual source is a scanned PDF. Numbers were visually checked on pages 11,21,22.
AN[20]=[cls(n,c,a,'USD',46,code,method='直接披露，招募说明书估值口径',status='已核实' if a else '报告明确零份额',notes='PDF46直接列总类别资产USD；零份额见PDF21')for n,c,a,code in [('Class A USD','USD',1588,None),('Class I USD','USD',14304451,None),('PRC Class A RMB','CNY',3577,'968057'),('PRC Class I RMB','CNY',0,'968059'),('Class S RMB','CNY',0,None),('Class S USD','USD',1056,None)]]
# Other reports contain only non-MRF classes. Launch evidence is applied after matching.
AN[49]=[]
AN[45]=[cls('Class '+n+' HKD','HKD',round(u*v,8),'HKD',57,units=u,nav=v,method='同日NAV×份额测算',status='近似测算，按两位小数截位假设',notes='NAV见PDF57，units见PDF254-255')for n,u,v in [('A',40166.887,135.66),('B',125309354.709,15.57),('C',3887.385,10.47)]]
AN[47]=[cls('B HKD','HKD',452583054,'HKD',11)]
FUNDS=[]
for task in TASK:
 fid=task['fund_id'];gid=IDS.get(fid);fund={'fund_id':fid,'fund_name':task['fund_name'],'english_name':task['english_name'],'mrf_class_count':len(task['mrf_classes']),'reports':[]}
 if gid:
  if gid in OLD:
   f=OLD[gid];total=f['fund_total_native'];ccy=f['fund_total_currency'];classes=[oldcls(s)for s in f['share_classes']]
  elif gid in ROOT:
   f=ROOT[gid];total=f['reported_fund_assets_native'];ccy=f['reported_fund_assets_currency'];classes=[oldcls(s)for s in f['share_classes']]
  else:total,ccy,classes=423758508,'HKD',[cls('B HKD','HKD',423758508,'HKD',5)]
  r=rep(gid,'2026中报',total,ccy,PAGES[gid],classes)
  match(r,task,OLD.get(gid,{}).get('original_updates'));reconcile(r);fund['reports'].append(r)
  a,c,p=TOTAL25[gid];r=rep(gid,'2025年报',a,c,p,AN[gid]);match(r,task);reconcile(r);fund['reports'].append(r)
  if gid in [44,45,47,49]:
   for r in fund['reports']:
    if gid==44 and r['report_type']=='2026中报':continue
    if gid==44:
     for c in r['mrf_classes']:c.update(status='报告期尚未发行，不适用',notes='2025年报仅A/I类，无RA/RI类；2026中报显示四类为期内新增份额。',status_evidence_url=url('chinaamc_rmbig_interim2026'),status_evidence_pdf_page=8)
    else:
     for c in r['mrf_classes']:
      c.update(status='报告期尚未发行，不适用',launch_date='2026-08-10'if gid==45 else'2026-08-18'if gid==47 else'2026-09-30')
      if gid in [45,49]:
       u=OLD[gid]['original_updates'][0];c.update(status_evidence_url=u.get('issuance_evidence_url'),status_evidence_pdf_page=u.get('issuance_evidence_pdf_page'),notes=u.get('notes'))
    r['mrf_not_applicable_count']=len(r['mrf_classes']);r['mrf_subtotal_status']='全部不适用';r['mrf_total_net_assets_native']=None;r['mrf_total_asset_currency']=None
 else:
  for typ in ['2026中报','2025年报']:
   r=dict(report_type=typ,report_name='行健宏扬中国基金终止年报（2025年发布）'if typ=='2025年报'else None,report_end='2025-03-13'if typ=='2025年报'else None,report_url=url('zeal_terminal_audit')if typ=='2025年报'else url('zeal_termination_notice'),local_pdf=str((B/'zeal_terminal_audit.pdf').resolve())if typ=='2025年报'else None,total_net_assets_native=0 if typ=='2025年报'else None,asset_currency='HKD',total_pdf_page=8 if typ=='2025年报'else None,total_method='终止年报直接披露'if typ=='2025年报'else None,all_share_classes=[cls('人民币（对冲）份额类别','CNH',0,'HKD',11,units=0,status='最后估值日全部赎回，零在外份额')]if typ=='2025年报'else[],status='2025-03-28终止，2026中报不适用'if typ=='2026中报'else'官方终止年报，实际最后估值日2025-03-13',notes='报告封面及财报明确延长报告期为2024-01-01至2025-03-13；3/28终止，不将该报告冒充12/31余额。')
   match(r,task)
   r['mrf_classes'][0].update(assets_native=0 if typ=='2025年报'else None,asset_currency='HKD',status='最后估值日明确零份额'if typ=='2025年报'else'基金已于2025-03-28终止，不适用',pdf_page=11 if typ=='2025年报'else None,status_evidence_url=url('zeal_termination_notice'))
   r['mrf_total_net_assets_native']=0 if typ=='2025年报'else None;r['mrf_total_asset_currency']='HKD'if typ=='2025年报'else None;r['mrf_subtotal_status']='完整，明确零值'if typ=='2025年报'else'终止，不适用';fund['reports'].append(r)
 FUNDS.append(fund)

# Keep accounting and trading totals separately. The selected denominator follows the class-assets basis.
for fund in FUNDS:
 gid=IDS.get(fund['fund_id'])
 for r in fund['reports']:
  r['accounting_total_net_assets_native']=r['total_net_assets_native']
  r['accounting_total_pdf_page']=r['total_pdf_page']
  r['accounting_asset_currency']=r['asset_currency']
  r['basis']='会计口径'
  if gid==44 and r['report_type']=='2025年报':
   r.update(trading_total_net_assets_native=1361589634,trading_total_pdf_page=37,trading_asset_currency='CNY',basis_note='PDF37将交易NAV与IFRS净资产调节，成立费用36,727及年末估值320,866。MRF四类该年不适用，选定总值保留会计口径。')
   r['all_classes_reconciliation'].update(comparison_total_native=1361589634,comparison_basis='招募说明书估值口径',difference=-2,status='类别交易NAV之和与交易总NAV相差2人民币，属整数展示差')
  if gid==20 and r['report_type']=='2025年报':
   r.update(total_net_assets_native=14310672,total_pdf_page=46,trading_total_net_assets_native=14310672,trading_total_pdf_page=46,trading_asset_currency='USD',basis='招募说明书估值口径',basis_note='PDF46各类总NAV全部USD，合计14,310,672。PDF47脚注明确按招募说明书估值。会计NAV14,310,731另列。')
   reconcile(r)
   nonmrf=sum(c['assets_native']for c in r['all_share_classes']if not c.get('code'))
   r.update(mrf_total_net_assets_native=14310672-nonmrf,mrf_total_asset_currency='USD',mrf_subtotal_status='差额法完整合计，逐类仍保留未列缺口',mrf_total_method='交易总净资产减全部已披露非MRF类别资产',mrf_non_mrf_total_native=nonmrf,mrf_non_mrf_coverage='PDF21明确仅六个在外类别，其中四类正余额；PDF46正余额全列，非MRF为A USD/I USD/S USD及明确零余额S RMB。全部正余额合计与选定交易总NAV精确勾稽。未列PRC A/I USD逐类保持空。')
  if gid==31 and r['report_type']=='2025年报':
   nonmrf=sum(c['assets_native']for c in r['all_share_classes']if not c.get('code'))
   r.update(mrf_total_net_assets_native=r['total_net_assets_native']-nonmrf,mrf_total_asset_currency='CNY',mrf_subtotal_status='差额法完整合计，逐类仍保留未列缺口',mrf_total_method='总净资产减全部非MRF类别直接净资产',mrf_non_mrf_total_native=nonmrf,mrf_non_mrf_coverage='年报PDF90列当期全部22个正余额类，合计精确等于总NAV。非MRF其余20类已逐一纳入扣除，MRF正余额2X CNH Acc及2XB RMB Acc，其他5个MRF精确类名未列金额。')
  if gid==3:
   for c in r['all_share_classes']:
    if c['assets_native']==0:c['asset_currency']='HKD'
   r['mrf_classes'][0]['asset_currency']='HKD';r['mrf_subtotal_native_by_currency']={'HKD':0};r['mrf_total_asset_currency']='HKD';reconcile(r)
  if gid in [2,11,31] and (gid!=31 or r['report_type']=='2026中报'):
   bound=0
   for c in r['all_share_classes']:
    if c.get('units')and c.get('nav'):
     places=4 if gid in [2,11]and any(x in c['report_class']for x in ['Class M','Class D','Class A USD'])else 2
     bound+=c['units']*.5*10**(-places)+.5*c['nav']
   qa=r['all_classes_reconciliation'];qa.update(nav_rounding_error_bound=bound,units_display_assumption='单位数按整数显示，NAV按报告两位/四位显示，界限含半单位误差')
   if abs(qa.get('difference',1e99))<=bound:qa['status']='近似测算，全份额差额在显示精度界限内'
  if gid==45:
   qa=r['all_classes_reconciliation'];units=sum(c['units']for c in r['all_share_classes']);qa.update(half_cent_bound=units*.005,one_cent_truncation_bound=units*.01,status='近似测算，需采用合同价格两位小数向下截位假设',assumption='招募说明书PDF123-124明确申赎价截位两位，但报告业绩表未单列精度规则，保留假设。')
  if gid==47:
   for c in r['mrf_classes']:
    c.pop('launch_date',None);c.update(status='报告未列R类，期末仅B类有在外份额',status_evidence_url=r['report_url'],status_evidence_pdf_page=5 if r['report_type']=='2026中报'else 11,notes='官方报告仅B类别，原MRF表2026-08-18成立日作为辅助核对。2026年8月官方招募说明书仅供内地R类，尚未找到官方首发日原公告。未按0填报。')
   r['mrf_subtotal_status']='期末仅B类，MRF R类未列，无规模填值'
  if gid is None:
   r['mrf_amount_count']=1 if r['report_type']=='2025年报'else 0;r['mrf_not_applicable_count']=0 if r['report_type']=='2025年报'else 1;r['mrf_subtotal_native_by_currency']={'HKD':0}if r['report_type']=='2025年报'else{}

  if gid in [16,22]:
   r['mrf_subtotal_status']='全部选定份额有测算值，待跨币种勾稽'
   r['mrf_total_method']='同日财报单位数乘类别币种NAV，各币种分列后由主表统一换算'
   r['all_classes_reconciliation']['notes']='财报未直接披露各类总净资产，所保留数值均为候选测算。应使用实际期末一致汇率检查全份额合计，未完成前不可标精确。'
  if gid==47:
   for c in r['mrf_classes']:
    c.update(status='报告期尚未发行，不适用',status_evidence_url='https://tgt.xyyh.com.cn/custody/introduct',status_evidence_pdf_page=103,notes='官方2026年8月内地招募说明书PDF103将B列作目前可投资类别，R仅为专门增设的内地类别且不香港发售；PDF7注册日2026-02-25。两期财报均仅B类。MRF晨星表成立日2026-08-18为辅助证据，官方首发公告日期未另取得。')
   r['mrf_not_applicable_count']=1;r['mrf_subtotal_status']='全部不适用'
  for c in r['mrf_classes']:
   c['asset_basis']='招募说明书估值口径' if (gid==20 and r['report_type']=='2025年报')or 'NAV' in (c.get('method')or'') else r['basis']

  r['report_name']=fund['english_name']+' - '+r['report_type'] if gid else r['report_name']
  if gid==31:
   r.update(trading_total_net_assets_native=r['accounting_total_net_assets_native'],trading_total_pdf_page=9 if r['report_type']=='2026中报'else 63,trading_asset_currency='CNY',basis='招募说明书估值口径',basis_note='2026中报PDF9明确将会计总NAV与按Prospectus总NAV并列且数值相同；2025年报PDF63调节及PDF90直接类别资产与会计总NAV相同。')
   for c in r['mrf_classes']:c['asset_basis']='招募说明书估值口径'
  if gid==20 and r['report_type']=='2026中报':
   r.update(basis='会计口径',basis_note='单位数及NAV同来自中报PDF5财务状况表，与会计总NAV同页；以该财报NAV测算，未另引基金公布的交易价格。中报无单独交易总NAV调节表。')
   for c in r['mrf_classes']:c['asset_basis']='会计口径，财务状况表NAV测算'
   for c in r['all_share_classes']:c['asset_basis']='会计口径，财务状况表NAV测算'
  if gid==20 and r['report_type']=='2025年报':
   r['total_method']='将报告全部正余额类别交易净资产直接披露金额加总'
   r['trading_total_method']='全部正余额类别交易净资产加总，PDF21核实全类别覆盖，PDF46列金额'
  if gid in [16,22]:
   for c in r['mrf_classes']:c['asset_basis']='财报单位NAV测算，保留类别币种'
   r['basis_note']='类别NAV来自财务状况表/财报附注单位净资产，未直接披露类别总NAV。年报尾部基金总NAV与财务表一致。全部类别币种测算未完成基金自用汇率勾稽。'
  r['mrf_amount_count']=sum(c.get('assets_native')is not None for c in r['mrf_classes'])
  r['mrf_not_applicable_count']=sum('不适用' in c['status']for c in r['mrf_classes'])
# Count selected-share records after status updates.
OUT={'query_date':'2026-11-10','coverage':{'fund_count':15,'mrf_share_count':41,'report_slots':30,'report_totals_numeric':29,'unavailable_interim_terminated_funds':1},'status':'已完成原报告提取，跨币种测算勾稽及明确标注缺口保留','funds':FUNDS}
(W/'other_results.json').write_text(json.dumps(OUT,ensure_ascii=False,indent=2))
print([(f['fund_name'],[(r['report_type'],r.get('total_net_assets_native'),r.get('mrf_amount_count'),r.get('mrf_subtotal_status'))for r in f['reports']])for f in FUNDS])
