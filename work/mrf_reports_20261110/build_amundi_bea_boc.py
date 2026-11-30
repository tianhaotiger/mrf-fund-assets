import json,pathlib,re,fitz
from decimal import Decimal
BASE=pathlib.Path('work/mrf_reports_20261110')
SRC=BASE/'sources/amundi_bea_boc'
TASK=json.load(open(BASE/'amundi_bea_boc_task.json'))
OLD={x['group_id']:x for x in json.load(open('work/official_amundi_bea_boc.json'))['funds']}
MAN=json.load(open(SRC/'manifest.json'))
GIDS={'FS00009SFB':39,'FS0000CMDU':37,'FSHKG05HDB':9,'FS0000D18L':33,'FSHKG05HDE':12,'FSUSA0BBON':43,'FSUSA09JE7':8,'FS00009JKU':10,'FS0000D311':25,'FSUSA0BBOM':42,'FSUSA0BBOO':14,'FS0000ABUM':5,'FS0000ABUL':13,'FS0000AFJQ':7,'FS0000CFSJ':34}
FUNDS={GIDS[x['fund_id']]:{'fund_id':x['fund_id'],'fund_name':x['fund_name'],'english_name':x['english_name'],'mrf_class_count':len(x['mrf_classes']),'mrf_classes_input':x['mrf_classes'],'reports':[]} for x in TASK}
DOC={}
def txt(doc,page,sort=True):
 if doc not in DOC:DOC[doc]=fitz.open(SRC/(doc+'.pdf'))
 return DOC[doc][page-1].get_text(sort=sort)
def num(s):
 s=s.strip().replace(',','')
 return float(s) if re.search(r'\d',s) else 0.
def nums(s):return [num(x) for x in re.findall(r'(?<![A-Za-z])(?:\d[\d,]*(?:\.\d+)?|[−–-])(?![A-Za-z])',s)]
def report(gid,period,doc,date,currency,total,totalpage,basis='基金定期报告净资产口径'):
 r={'period_key':period,'report_name':{'annual_2025':'2025年度报告','interim_2026':'2026中期报告'}[period], 'actual_report_title':txt(doc,1).strip(), 'period_end':date,'report_url':MAN.get(doc),'report_file':str((SRC/(doc+'.pdf')).resolve()),'report_currency':currency,'total_net_assets_native':total,'total_net_assets_currency':currency,'total_source_pdf_page':totalpage,'basis':basis,'mrf_classes':[],'notes':[]}
 FUNDS[gid]['reports'].append(r);return r
def mrf(gid,code,name,value,currency,method,page,units=None,nav=None,navcurr=None,status='已发行在外',**extra):
 inp=next(c for c in FUNDS[gid]['mrf_classes_input'] if str(c['code'])==str(code))
 return {'sec_id':inp['sec_id'],'isin':inp['isin'],'code':inp['code'],'morningstar_name':inp['name'],'report_class_name':name,'share_currency':inp['currency'],'assets_native':value,'asset_currency':currency,'method':method,'source_pdf_page':page,'units':units,'unit_nav':nav,'unit_nav_currency':navcurr,'issued_status':status,'match_basis':'原晨星表SecID/ISIN固定，依Wind代码对应的官方类别名称、币种、累积/分派及对冲属性逐一匹配',**extra}
def close(r):
 cs=r['mrf_classes'];known=[x for x in cs if x['assets_native'] is not None]
 by={}
 for c in known:by[c['asset_currency']]=by.get(c['asset_currency'],0)+c['assets_native']
 r['mrf_sum_native_by_currency']=by;r['mrf_values_available']=len(known);r['mrf_values_missing']=sum(c['assets_native'] is None and c.get('applicable') is not False for c in cs);r['mrf_classes_not_applicable']=sum(c.get('applicable') is False for c in cs)
 r['mrf_coverage_status']='完整' if len(cs)==len(known) else '部分或缺失'
 if len(by)==1 and len(cs)==len(known):r['mrf_sum_native']=next(iter(by.values()));r['mrf_sum_currency']=next(iter(by))
 else:r['mrf_sum_native']=None;r['mrf_sum_currency']=None

# Amundi annual Note9 contains direct accounting and trading NAV per class in USD.
am_annual_allpages={42:[77,79,81,83,85],43:[87,89,91,93,95],14:[96,97,98,99],7:[100,101,102,103],25:[104,105,106,107,108]}
am_selected={
42:{'968183':(85,0,84),'968184':(85,1,84),'968185':(85,2,84),'968186':(85,3,84)},
43:{'968187':(93,4,92),'968188':(95,0,94),'968189':(95,1,94),'968190':(95,2,94)},
14:{'968033':(97,4,97),'968032':(97,6,97),'968171':(99,0,99),'968172':(99,1,99)},
7:{'968014':(103,2,103),'968015':(103,4,103)},
25:{'968078':(107,0,107),'968077':(107,2,107),'968173':(107,4,107),'968174':(108,0,108)}}
def am_assets(page):
 t=txt('amundi_annual',page);line=next(l for l in t.splitlines() if '(Note 13)' in l and re.search(r'\d[,\d]*\s*$',l))
 return nums(line.split('(Note 13)',1)[1])
def am_current_values(page):
 t=txt('amundi_annual',page);yr=next((l for l in t.splitlines() if re.search(r'2025',l) and len(re.findall('2025|2024',l))>0),None)
 if not yr:yr=next(l for l in txt('amundi_annual',page-1).splitlines() if '2025' in l and len(re.findall('2025|2024',l))>1)
 years=re.findall('2025|2024',yr);values=am_assets(page)
 assert len(years)==len(values),(page,years,values)
 return [v for y,v in zip(years,values) if y=='2025']
# Total values use annual statement of changes / Note13 and corresponding interim prior-year audited balance.
am_annual_totals={42:(108587678,108538671,201),43:(346896015,346847008,201),14:(74222524,74222524,29),7:(16283532,16283532,29),25:(170259513,170259513,30)}
# These three totals below are audited sums and checked against the annual fund totals after extraction.
for gid in [42,43,14,7,25]:
 total,accounting,tp=am_annual_totals[gid]
 allvalues=[v for page in am_annual_allpages[gid] for v in am_current_values(page)]
 sm=sum(allvalues)
 r=report(gid,'annual_2025','amundi_annual','2025-12-31','USD',total,tp,'招募说明书估值口径（trading NAV）')
 r['accounting_total_net_assets_native']=accounting;r['accounting_total_currency']='USD'
 r['all_classes_net_assets_sum_native']=sm;r['all_classes_net_assets_currency']='USD'
 r['reconciliation']={'class_count':len(allvalues),'class_assets_sum_native':sm,'reported_total_native':total,'residual_total_minus_sum':total-sm,'rounding_bound_native':len(allvalues)*.5,'status':'通过' if abs(total-sm)<=len(allvalues)*.5 else '待核对总额'}
 for c in FUNDS[gid]['mrf_classes_input']:
  code=str(c['code']);page,idx,apage=am_selected[gid][code];val=am_assets(page)[idx];acc=am_assets(apage)[idx]
  oldc=next(x for x in OLD[gid]['share_classes'] if x.get('wind_code','')==code+'.OF')
  r['mrf_classes'].append(mrf(gid,code,oldc['share_class_name'],val,'USD','直接披露逐类交易口径净资产',page,accounting_assets_native=acc,accounting_asset_currency='USD',accounting_source_pdf_page=apage))
 r['notes'].append('2025年报附注9逐类列示USD会计/交易资产，选择trading值与同口径母基金总NAV匹配。')
 if gid==25:
  r['notes'].append('PDF107第二列标题漏写M，但PDF359业绩表完整标注Classic M RMB (Hedged) Distribution并重复净资产15,880,090USD，消除名称歧义。PDF108漏写trading，PDF360明确重复同值535,975USD。')
  for c in r['mrf_classes']:
   c['corroboration_pdf_page']=359 if c['code'] in ['968078','968077'] else 360
 close(r)
 r=report(gid,'interim_2026','amundi_interim','2026-06-30','USD',OLD[gid]['fund_assets_original'],OLD[gid]['fund_assets_evidence_pdf_page'],'招募说明书估值口径（trading NAV）')
 # Interim explicitly discloses accounting total separately for newly launched M classes.
 r['accounting_total_net_assets_native']={42:83506366,43:285843771}.get(gid,OLD[gid]['fund_assets_original']);r['accounting_total_currency']='USD'
 for c in FUNDS[gid]['mrf_classes_input']:
  code=str(c['code']);x=next(x for x in OLD[gid]['share_classes'] if x.get('wind_code','')==code+'.OF')
  r['mrf_classes'].append(mrf(gid,code,x['share_class_name'],x['assets_original'],x['asset_currency'],'同日流通份额×披露单位净值（近似，交易口径）',x['asset_evidence_pdf_page'],x['units_outstanding'],x['nav_used'],x['asset_currency'],nav_precision_decimals=2))
 r['all_classes_estimates_by_currency']={}
 for c in OLD[gid]['share_classes']:
  curr=c['asset_currency'];r['all_classes_estimates_by_currency'][curr]=r['all_classes_estimates_by_currency'].get(curr,0)+c['assets_original']
 r['reconciliation']={'status':'无法按财报内部汇率完整勾稽','reason':'中报只列份额币种NAV，未列统一USD逐类资产或估值汇率。全份额乘积涉及USD/HKD/CNH/AUD/CAD/EUR/GBP/NZD，不能将不同币种直接相加。选定MRF类同为CNH，可合计其原币近似值。','force_allocation':False}
 r['notes'].append('中报MRF金额均为同日units×两位NAV近似值。新设M类成立成本按招募说明书摊销，选定总额采用同一交易口径。')
 close(r)

# BEA Series annual units/NAV are uniformly USD, rounded down to two decimals.
bea_pages={98:{0:8,2:10},99:{0:34,1:33},101:{0:8,2:10},102:{0:34,1:33},104:{0:8,2:10},105:{0:34,1:33}}
bea_all={g:[] for g in [8,10,33,34]}
for page,mapping in bea_pages.items():
 t=txt('bea_series_annual2025',page)
 pat=r'Number of units in issue -\s*(.*?)\s*5\(a\)(.*?)Net asset value per unit \(3\) -\s*(.*?)\s*5\(b\)(.*?)(?=Number of units in issue|\n\s*\d+\s*$)'
 for m in re.finditer(pat,t,re.S):
  name=re.sub(r'\s+',' ',m[1]).strip();units=nums(m[2]);navs=nums(m[4].replace('US$',''))[:6]
  assert len(units)==6 and len(navs)==6,(page,name,units,navs)
  for col,gid in mapping.items():
   u,nav=units[col*2],navs[col*2]
   bea_all[gid].append({'class_name':name,'units':u,'nav':nav,'assets':u*nav,'pdf_page':page})
bea_codes={8:{'968019':'Class A Accumulating','968016':'Class A Distributing','968021':'Class A Accumulating Hedged (RMB)','968018':'Class A Distributing Hedged (RMB)','968169':'Class A Accumulating (RMB)','968170':'Class A Distributing (RMB)'},10:{'968024':'Class A Accumulating Hedged (RMB)'},33:{'968130':'Class A Accumulating (RMB)','968132':'Class A Accumulating Hedged (RMB)'},34:{'968142':'Class A Accumulating Hedged (RMB)'}}
bea_totals={8:(341124270,95),10:(94527510,95),33:(410745878,96),34:(13569977,96)}
for gid in [8,10,33,34]:
 total,tp=bea_totals[gid];r=report(gid,'annual_2025','bea_series_annual2025','2025-12-31','USD',total,tp)
 for code,name in bea_codes[gid].items():
  x=next(x for x in bea_all[gid] if x['class_name']==name)
  r['mrf_classes'].append(mrf(gid,code,name,x['assets'],'USD','同日units×财报USD单位净值（向下截取两位，近似）',x['pdf_page'],x['units'],x['nav'],'USD','期末有流通份额' if x['units'] else '已发行但期末流通份额为零',nav_precision_decimals=2))
 r['all_classes_estimates']=bea_all[gid];sm=sum(x['assets'] for x in bea_all[gid]);bound=sum(x['units'] for x in bea_all[gid])*.01
 r['reconciliation']={'class_assets_sum_native':sm,'reported_total_native':total,'residual_total_minus_sum':total-sm,'rounding_bound_native':bound,'rounding_policy':'财报明确单位NAV按招募说明书向下取两位小数，单份额误差范围[0,0.01)USD。','status':'通过' if 0<=total-sm<=bound else '待核'}
 r['notes'].append('份额交易币种与NAV报表币种区分。所有财报单位NAV统一USD。')
 close(r)
 r=report(gid,'interim_2026','bea_series_interim','2026-06-30','USD',OLD[gid]['fund_assets_original'],OLD[gid]['fund_assets_evidence_pdf_page'])
 for c in FUNDS[gid]['mrf_classes_input']:
  code=str(c['code']);x=next((x for x in OLD[gid]['share_classes'] if x.get('wind_code','')==code+'.OF'),None)
  if x:r['mrf_classes'].append(mrf(gid,code,x['share_class_name'],x['assets_original'],x['asset_currency'],'同日units×财报USD单位净值（向下截取两位，近似）',x['asset_evidence_pdf_page'],x['units_outstanding'],x['nav_used'],'USD',nav_precision_decimals=2))
  else:r['mrf_classes'].append(mrf(gid,code,bea_codes[gid][code],0,'USD','财报期末单位数量为零',72,0,None,'USD','已发行但期末流通份额为零'))
 r['reconciliation']=OLD[gid]['reconciliation'];close(r)

# BEA Global Equity annual. Financial-report NAVs are in HKD for all classes.
t=txt('bea_capital_annual2025',193)
unitpart=t.split('Number of units outstanding',1)[1].split('Net asset value per unit',1)[0];navpart=t.split('Net asset value per unit',1)[1]
def cap_rows(text):
 out={}
 for line in text.splitlines():
  if not re.match(r'^\s*[-−–]\s*Class',line):continue
  clean=re.sub(r'^\s*[-−–]\s*','',line);m=re.match(r'(Class [AIRDP](?:\([23]\))?)(.*)',clean)
  name=m[1];rest=m[2]
  rest=re.sub(r'^\s*(?:\(\d+\)\s*)+','',rest)
  values=nums(rest)
  if len(values)>=12:out[name]=values[0]
 return out
units=cap_rows(unitpart);navs=cap_rows(navpart)
assert set(units)==set(navs),(units,navs)
r=report(39,'annual_2025','bea_capital_annual2025','2025-12-31','HKD',9059188438,193)
allcap=[{'class_name':n,'units':u,'nav':navs[n],'assets':u*navs[n]} for n,u in units.items() if u]
for code,name in [('968156','Class R(2)'),('968157','Class R(3)')]:
 r['mrf_classes'].append(mrf(39,code,name,units[name]*navs[name],'HKD','同日units×财报HKD单位净值（两位小数，近似）',193,units[name],navs[name],'HKD',nav_precision_decimals=2))
r['all_classes_estimates']=allcap;sm=sum(x['assets'] for x in allcap);bound=sum(x['units'] for x in allcap)*.005
r['reconciliation']={'class_assets_sum_native':sm,'reported_total_native':r['total_net_assets_native'],'residual_total_minus_sum':r['total_net_assets_native']-sm,'rounding_bound_native':bound,'status':'通过' if abs(r['total_net_assets_native']-sm)<=bound else '待核'};close(r)
r=report(39,'interim_2026','bea_capital_interim','2026-06-30','HKD',OLD[39]['fund_assets_original'],110)
for code,name in [('968156','Class R(2)'),('968157','Class R(3)')]:
 x=next(x for x in OLD[39]['share_classes'] if x.get('wind_code','')==code+'.OF')
 r['mrf_classes'].append(mrf(39,code,name,x['assets_original'],'HKD','同日units×财报HKD单位净值（两位小数，近似）',110,x['units_outstanding'],x['nav_used'],'HKD',nav_precision_decimals=2))
r['reconciliation']=OLD[39]['reconciliation'];close(r)

# BOCHK Wealth Creation Series. Fiscal year end June30, interim is December31.
MAN['boc_aw_annual2025_mirror']='https://pdf.dfcfw.com/pdf/H2_AN202510311772520324_1.pdf'
boc_mrf={5:{'968012':('Class A1 RMB',111419865,118352024,297)},13:{'968031':('Class A7 RMB-H',1740357,11591493,297)},37:{'968152':('Class A7 RMB-H',129616473,170886012,297),'968154':('Class C3 RMB-H',39902137,1679120657,299),'968155':('Class C4 RMB',1001504420,3485570559,299)}}
boc_tot={5:('CNY',251443939,253208784),13:('HKD',145809858,169853239),37:('USD',226236516,957514616)}
for gid in [5,13,37]:
 currency,total2025,total2026=boc_tot[gid]
 for period,doc,date,total,index in [('annual_2025','boc_aw_annual2025_mirror','2025-06-30',total2025,1),('interim_2026','boc_aw_interim','2025-12-31',total2026,2)]:
  r=report(gid,period,doc,date,currency,total,9 if period=='annual_2025' else 2)
  r['actual_report_period_label']='年度报告截至2025年6月30日' if period=='annual_2025' else '中期报告截至2025年12月31日，于2026年发布'
  for code,x in boc_mrf[gid].items():
   name=x[0];amount=x[index];page=x[3] if period=='annual_2025' else 112
   r['mrf_classes'].append(mrf(gid,code,name,amount,'CNY','报告末尾业绩统计表直接披露逐类净资产',page))
  r['reconciliation']={'status':'直接披露，无NAV乘积误差','reason':'末尾业绩统计表逐类资产以该类别币种列示，与财务报表基础币种可能不同，MRF选定类均人民币可直接合计。未跨币种硬相加。'}
  if period=='annual_2025':r['notes'].append('旧管理人年度报告固定链接已被2026-06-30年报覆盖，采用公开披露平台保存的管理人原报告PDF。封面与审计报告明确2025-06-30/2025-10-31。')
  else:r['notes'].append('官网文件名含2024，实际封面为2025-12-31中报。当前期末逐类资产采用本期统计表，不使用该表历史列中部分不一致的2025-06-30比较值。')
  close(r)

# BOCI 2025 annual reports. A-class assets combine currencies, so RMB MRF assets cannot be split.
MAN['boc_invest_annual2025_mirror']='https://pdf.dfcfw.com/pdf/H2_AN202507301718193239_1.pdf'
MAN['boc_global_annual2025_mirror']='https://pdf.dfcfw.com/pdf/H2_AN202507301718193244_1.pdf'
for gid,doc,currency,total in [(9,'boc_global_annual2025_mirror','USD',168351360),(12,'boc_invest_annual2025_mirror','HKD',2199794942)]:
 r=report(gid,'annual_2025',doc,'2025-03-31',currency,total,7)
 for c in FUNDS[gid]['mrf_classes_input']:
  if c['code']=='968195':
   x=mrf(gid,c['code'],'Class A RMB (Hedged)',None,None,'报告期尚未发行，不适用',None,status='报告期尚未发行，不适用',applicable=False,launch_date_from_input='2025-12-18')
   x['notes']='2025-03-31年报无此对冲类，2026-03-31年报该类为正且2025-03-31比较值不适用。规模不填0。'
  else:
   x=mrf(gid,c['code'],'Class A - RMB',None,None,'财报A类按类别合并币种披露，无法拆出人民币份额',37 if gid==12 else 40,status='已发行，单独币种规模未披露',applicable=True)
   x['notes']='A类以不同币种认购/报价，但财报单位数及净资产均为A类合计。人民币NAV不能反推出单独单位数，亦无完整非MRF资产可供差额法。'
  r['mrf_classes'].append(x)
 r['report_class_a_combined_net_assets_native']=total;r['report_class_a_combined_currency']=currency
 r['reconciliation']={'status':'基金总额已核实，MRF币种子类无法拆分','reason':'A类币种合并披露，不能以母基金或A类总额代替仅人民币MRF份额规模。'}
 r['notes'].append('管理人现行BOCHK_AR.pdf已覆盖2026-03-31报告，本次采用2025-03-31管理人原报告披露镜像，基金总资产另与官方2026年报2025比较值交叉核对。')
 close(r)

# BOCI reports pending retrieval/period verification, never replace 2026 interim with 2025Sep.
for gid in [9,12]:
 r={'period_key':'interim_2026','report_name':'2026中期报告','period_end':None,'report_url':None,'report_currency':None,'total_net_assets_native':None,'total_net_assets_currency':None,'basis':None,'mrf_classes':[],'notes':['官方现有BOCHK_IR.pdf封面为2025-09-30，并非2026-09-30。尚未找到目标期中报，缺口保留。'],'status':'目标期报告未取得','latest_available_interim_date':'2025-09-30','latest_available_interim_url':MAN['boc_invest_interim']}
 FUNDS[gid]['reports'].append(r)
 for c in FUNDS[gid]['mrf_classes_input']:r['mrf_classes'].append(mrf(gid,c['code'],c['english_name'],None,None,'目标期报告未取得',None,status='待核'))
 close(r)

# Enrich source and precision metadata without changing numerical values.
for gid,f in FUNDS.items():
 for r in f['reports']:
  for c in r['mrf_classes']:
   c['assets_date']=r.get('period_end') if c['assets_native'] is not None else None
   c['source_url']=r.get('report_url')
   c['basis']=r.get('basis')
   c['is_approximate']=c['assets_native'] is not None and c['assets_native']!=0 and '直接' not in c['method']
   if c.get('units') and c.get('nav_precision_decimals')==2:
    c['nav_display_precision_bound_native']=c['units']*(.01 if gid in [8,10,33,34] else .005)
   if gid==39:
    c['match_evidence_pdf_page']=195
    c['match_evidence_source_url']=MAN['bea_capital_annual2025']
    c['match_evidence_note']='财报明确R(2)为USD、R(3)为RMB，发行日期分别2025-01-06、2024-11-19，与晨星输入ISIN对应份额属性及日期一致。'
  if gid in [8,10,33,34,39] and r['period_key']=='interim_2026':
   q=r['reconciliation']
   q['status']='通过' if q.get('within_rounding_bound') else '待核'
   q['rounding_policy']='向下取两位NAV，误差[0,0.01)USD/份' if gid!=39 else '两位NAV显示精度按±0.005HKD/份检验'
  if gid in [5,13,37] and r['period_key']=='interim_2026':
   r['fiscal_year_ending']='2026-06-30'
  if gid in [42,43,14,7,25] and r['period_key']=='interim_2026':
   r['precision_note']='单独各类为同日单位数乘两位NAV的近似值。跨币种全类别加总缺基金内部估值汇率，尚无法完成全基金统一USD勾稽。'

out={'query_date':'2026-11-10','funds':list(FUNDS.values()),'source_manifest':MAN,'status':'completed_with_explicit_gaps','notes':['所有日期均读取原文封面/表头，不由URL文件名推断。','仅MRF输入表所列SecID构成分子范围。估算与直接值分列标注。未取得目标期报告不以月报或晨星规模填补。']}
(SRC/'manifest.json').write_text(json.dumps(MAN,ensure_ascii=False,indent=2)+'\n')
(BASE/'amundi_bea_boc_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
for gid,f in FUNDS.items():
 print(gid,f['fund_name'])
 for r in f['reports']:print(' ',r['period_key'],r.get('period_end'),r.get('total_net_assets_native'),r.get('mrf_sum_native'),r.get('mrf_sum_currency'),r.get('reconciliation',{}).get('status'),r.get('reconciliation',{}).get('residual_total_minus_sum'))
