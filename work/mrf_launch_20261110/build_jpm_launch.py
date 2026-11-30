import copy,json,re,collections,fitz
from pathlib import Path
B=Path('work/mrf_launch_20261110');S=B/'sources';TASKS=json.loads(Path('work/mrf_reports_20261110/jpm_hsbc_schroder_pictet_task.json').read_text());H=json.loads(Path('work/mrf_history_20261110/jpm_history.json').read_text());M=json.loads((B/'source_manifest.json').read_text())+json.loads((B/'more_manifest.json').read_text());URL={m['id']:m['url'] for m in M};URL['jpm_aehi_icn_correct']='https://www.cifm.com/fund/968213/announce/202606/P020260615300383495687.pdf';URL['jpm_atrb_new2024_sina']='https://vip.stock.finance.sina.com.cn/fund/go.php/vAkFundInfo_JJGKXX/q/4157444.phtml';URL['hsbc_bond_initial_cgb']='https://m.cgbchina.com.cn/noticeNewDetail.gsp?id=1908798'
# Fund-level mainland registration date, verified from Chinese sale/prospectus documents.
FUND={
 'FS0000CQAY':('2020-02-03','290364927',2,'2020-07-28','290364927',2),
 'FSGBR06FMW':('2026-02-25','654396988',2,'2026-04-13','654396988',3),
 'FS00008Z98':('2019-01-24','jpm_div_old',1,'2019-03-01','jpm_div_old',1),
 'FSUSA0BGJK':('2017-05-24','schroder_notice2026',1,'2017-07-28','schroder_notice2026',1),
 'FSGBR06GP7':('2015-12-18','jpm_atrb_old',1,'2016-01-11','jpm_atrb_old',1),
 'FSGBR06FME':('2019-01-23','jpm_bond_old',1,'2019-03-29','jpm_bond_old',1),
 'FSUSA08BCR':('2019-11-12','jpm_tech_old',1,'2020-02-24','jpm_tech_old',1),
 'FS0000DDWQ':('2020-02-03','558937939',7,'2020-05-11','hsbc_bond_initial_cgb',None),
 'FSHKG08AAC':('2020-02-03','jpm_growth_old',1,'2020-04-15','jpm_growth_old',1),
 'FSGBR05GK2':('2016-02-15','jpm_pacific_old',1,'2016-03-08','jpm_pacific_old',1),
 'FS0000DDWS':('2020-02-03','hsbc_high_initial2020',2,'2020-05-11','hsbc_high_initial2020',4),
 'FS0000D067':('2020-02-03','hsbc_highincome_initial',2,'2020-04-15','hsbc_highincome_initial',4),
 'FS0000E82B':('2025-09-01','619894616',2,'2025-09-26','619894616',4),
 'FSHKG0897G':('2024-06-28','554628653',2,'2024-12-17','554628653',3),
 'FS0000BOCN':('2018-10-09','hsbc_wave_notice',1,'2019-02-11','hsbc_wave_notice',1),
}
EXACT={
 '968076':('2024-06-07','515752785',3,'2024发售公告明确本次M美元首售2024-06-07，初始2020只首售HM人民币。'),
 '968168':('2025-01-16','pictet_new2025jan',1,'新增M人民币类别在内地销售公告明确自2025-01-16。'),
 '968175':('2025-07-04','pictet_new2025jul',1,'新增M每月派息人民币类别和HM每月派息人民币类别公告明确自2025-07-04，并列代码968175/968176。'),
 '968176':('2025-07-04','pictet_new2025jul',1,'新增M每月派息人民币类别和HM每月派息人民币类别公告明确自2025-07-04，并列代码968175/968176。'),
 '968223':('2026-06-15','jpm_aehi_icn_correct',1,'本次新增PRC人民币对冲icn月派类别明确自2026-06-15内地公开销售。'),
 '968220':('2026-04-22','jpm_div_icn',1,'本次新增PRC人民币对冲icn月派类别明确自2026-04-22内地公开销售。'),
 '968219':('2026-04-22','jpm_atrb_icn',1,'本次新增PRC人民币对冲icn月派类别明确自2026-04-22内地公开销售。'),
 '968221':('2026-04-22','jpm_bond_icn',1,'本次新增PRC人民币对冲icn月派类别明确自2026-04-22内地公开销售。'),
 '968165':('2024-11-25','schroder_new2024',1,'新增公告明确M人民币累积、人民币派息、人民币对冲派息三类自2024-11-25内地销售。香港旧M对冲累积另为2017-07-28。'),
 '968166':('2024-11-25','schroder_new2024',1,'新增公告明确M人民币累积、人民币派息、人民币对冲派息三类自2024-11-25内地销售。'),
 '968167':('2024-11-25','schroder_new2024',1,'新增公告明确M人民币累积、人民币派息、人民币对冲派息三类自2024-11-25内地销售。'),
 '968160':('2025-08-27','612232571',3,'2025发售公告明确本次PRC美元累积2025-08-27首售，已在2024-12-17首售的仅PRC人民币两类。'),
}
records=[]
for f in TASKS:
 approval,aid,apage,launch,lid,lpage=FUND[f['fund_id']]
 for c in f['mrf_classes']:
  code=c['code'];r=dict(fund_id=f['fund_id'],fund_name=f['fund_name'],sec_id=c['sec_id'],code=code,share_name=c['name'],approval_date=approval,approval_scope='fund_level_mainland_registration',approval_source_url=URL[aid],approval_page=apage,mainland_launch_date=launch,latest_launch_bound=launch,zero_before_date=launch,date_kind='exact_mainland_launch',evidence_note=f'官方内地销售文件明确基金获批{approval}，所对应初售类别自{launch}在内地公开销售。approval_date为母基金内地获批日，新增类别日期另按单类公告。',source_url=URL[lid],page=lpage,source_pdf=str(S/(lid+'.pdf')) if (S/(lid+'.pdf')).exists() else None,year_overrides={})
  if code in EXACT:
   date,id,pg,note=EXACT[code];r.update(mainland_launch_date=date,latest_launch_bound=date,zero_before_date=date,evidence_note=note+' approval_date为母基金注册日，不代表该新增类同日首售。',source_url=URL[id],page=pg,source_pdf=str(S/(id+'.pdf')))
  if code in ['968110','968111','968099','968100']:
   id='hsbc_high_initial2020' if code in ['968099','968100'] else 'hsbc_bond_initial_cgb';r.update(mainland_launch_date=None,latest_launch_bound=None,zero_before_date=approval,date_kind='approval_only',evidence_note='法律文件列为可在内地销售的BM3H加元/欧元类别，但2020初次发售公告仅实际首售另外9类，未包括本类。本次未取得其后单独首售或开放销售公告，不能把晨星2020-05-11记为本类实际内地首售。只能确认母基金注册日前境内为0，注册后首售及余额均继续未知。',source_url=URL[id],page=3 if id=='hsbc_high_initial2020' else None,source_pdf=str(S/(id+'.pdf')) if id=='hsbc_high_initial2020' else None)
   for y in range(2021,2027):r['year_overrides'][str(y)]={'force_missing':True,'note':'已过基金获批日，但本类实际内地首售日未知。原财报未单列，缺列不能当0，晨星成立日不作首售证据。','source_url':URL[id],'page':r['page']}
  if code in ['968163','968164']:
   r.update(mainland_launch_date=None,latest_launch_bound='2025-01-21',zero_before_date=approval,date_kind='already_selling_bound',evidence_note='2024-10-29新增类别公告明确当时全基金仍暂停申购，本新增类也暂时不能购买，恢复将另行公告。2025-01-21恢复申购公告PDF2逐码列968163/968164，证明最晚该日已开放。精确首次开放日期未核到，不以晨星/官网成立日2024-10-31代替。',source_url=URL['jpm_atrb_old'],page=2,source_pdf=str(S/'jpm_atrb_old.pdf'),class_addition_source_url=URL['jpm_atrb_new2024_sina'],class_addition_date='2024-10-29',issuer_class_inception_date='2024-10-31',issuer_inception_source_url='https://www.cifm.com/images/fund/fund_2697.xml',issuer_mainland_issue_date_field=None)
   for y in range(2021,2025):r['year_overrides'][str(y)]={'zero_balance_confirmed':True,'note':'2024-10-29正式新增内地类别公告，此前不存在该新增内地销售类别。另2025年报PDF191两类At the beginning of the year均为“-”，直接确认2024-09-30期初无在外份额。原2021–2024零值由新增公告及报告证据支持，未采用晨星日期。','source_url':'https://am.jpmorgan.com/content/dam/jpm-am-aem/asiapacific/hk/en/regulatory/annual-report/afin_jf.pdf','page':191,'evidence_period_end':'2024-09-30','evidence_pdf':'work/mrf_reports_20261110/sources/jpm_unittrust_annual2025.pdf','class_addition_source_url':URL['jpm_atrb_new2024_sina']}
  if code=='968162':
   r.update(mainland_launch_date=None,latest_launch_bound='2025-01-02',zero_before_date=approval,date_kind='already_selling_bound',evidence_note='2024-10-29新增类别公告决定新增PRC人民币累积内地销售，未给具体开始日。2025-01-02发布的内地基金说明书已将本类列为目前提供的内地类别，作为在售证据上界。官网明确成立2024-10-31但发行日期字段为空，未将成立日冒作精确首售日。',source_url=URL['559152309'],page=10,source_pdf=str(S/'559152309.pdf'),class_addition_source_url=URL['jpm_pacific_new2024'],class_addition_date='2024-10-29',issuer_class_inception_date='2024-10-31',issuer_inception_source_url='https://www.cifm.com/images/fund/fund_2697.xml',issuer_mainland_issue_date_field=None)
   for y in range(2021,2025):r['year_overrides'][str(y)]={'zero_balance_confirmed':True,'note':'2024-10-29正式新增内地类别公告；2025年报PDF799的该PRC人民币累积At the beginning of the year为“-”，直接确认2024-09-30无在外份额。原2021–2024零值由新增公告及报告证据支持，未采用晨星日期。','source_url':'https://am.jpmorgan.com/content/dam/jpm-am-aem/asiapacific/hk/en/regulatory/annual-report/afin_jf.pdf','page':799,'evidence_period_end':'2024-09-30','evidence_pdf':'work/mrf_reports_20261110/sources/jpm_unittrust_annual2025.pdf','class_addition_source_url':URL['jpm_pacific_new2024']}
  if code=='968013':r['evidence_note']='M人民币对冲累积香港类别2015已有资产，官方内地公告明确母基金2017-05-24获批、2017-07-28内地首售。香港成立或最早NAV日不替代内地首售日。'
  if f['fund_id']=='FS0000BOCN':r['evidence_note']='官方暂停公告追述2018-10-09获批、2019-02-11内地公开销售。产品资料有于内地发行份额2019-02-12的记录，前者是正式首售开始日，后者是发行/NAV记录日，未混同。'
  # Re-audit each historical not-issued judgment against mainland launch evidence.
  old=[(h,c0) for h in H if h['fund_id']==f['fund_id'] for c0 in h['mrf_classes'] if c0['sec_id']==c['sec_id'] and c0['status']=='not_issued_at_report_date']
  for h,c0 in old:
   y=str(h['target_year']);end=h['period_end'] or h.get('expected_report_period_end') or y+'-12-31'
   if y in r['year_overrides']:continue
   if r['mainland_launch_date'] and end<r['mainland_launch_date']:
    r['year_overrides'][y]={'zero_balance_confirmed':True,'zero_reason':'before_exact_mainland_launch','note':f'该实际财报期末{end}早于官方单类内地首售{r["mainland_launch_date"]}，按境内MRF口径为0。原始全球法律类别金额仍保留。','source_url':r['source_url'],'page':r['page']}
   elif end<r['approval_date']:
    r['year_overrides'][y]={'zero_balance_confirmed':True,'zero_reason':'before_mainland_approval','note':f'期末{end}早于内地获批{r["approval_date"]}，境内MRF为0。','source_url':r['approval_source_url'],'page':r['approval_page']}
   else:r['year_overrides'][y]={'force_missing':True,'note':'原未发行判定没有被精确内地首售日期或明确0单位报告证据覆盖，撤销仅凭晨星成立日的0判定，改回未知。','source_url':r['source_url'],'page':r['page']}
  
  selected2026=next((a for a in json.loads(Path('work/mrf_dates_20261110/jpm_selected.json').read_text()) if a['fund_id']==f['fund_id'] and a.get('target_period')=='2026-06-30'),None)
  if selected2026 and selected2026.get('period_end') and r['mainland_launch_date'] and selected2026['period_end']<r['mainland_launch_date']:
   r['year_overrides']['2026']={'zero_balance_confirmed':True,'zero_reason':'before_exact_mainland_launch','note':f'所采用2026财报实际期末{selected2026["period_end"]}早于该类正式内地首售{r["mainland_launch_date"]}，境内MRF统计为0，原始全球类别值保留。','source_url':r['source_url'],'page':r['page']}
  records.append(r)
assert len(records)==92 and len({r['sec_id'] for r in records})==92
out={'schema_version':'mainland_launch_v1','coverage':'15 funds, 92 fixed Morningstar share classes','records':records,'qa':{'record_count':len(records),'fund_count':len({r['fund_id'] for r in records}),'date_kind_counts':dict(collections.Counter(r['date_kind'] for r in records)),'historical_not_issued_review_count':sum(c['status']=='not_issued_at_report_date' for h in H for c in h['mrf_classes']),'historical_not_issued_revert_to_unknown':[],'cad_eur_launch_unknown_codes':['968110','968111','968099','968100'],'class_2024_exact_launch_unknown_codes':['968162','968163','968164']},'policy_notes':['审批日仅证明此前境内MRF规模为0，不意味着审批后已售。','精确首售日前境内MRF口径为0，保留原始全球法律类别净资产。','already_selling_bound为最晚已售证据上界，不能据此把整个上界以前时期全判0。','四个IFT加元/欧元类登记后首售未知，2021–2026财报缺列仍为未知。','未改原历史或Excel。']}
for r in records:
 for y,o in r['year_overrides'].items():
  if o.get('force_missing') and r['code'] not in ['968110','968111','968099','968100']:out['qa']['historical_not_issued_revert_to_unknown'].append({'sec_id':r['sec_id'],'code':r['code'],'year':y})
(B/'jpm_launch.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(json.dumps(out['qa'],ensure_ascii=False,indent=2));print('overrides',collections.Counter('zero' if o.get('zero_balance_confirmed') else 'unknown' for r in records for o in r['year_overrides'].values()))
