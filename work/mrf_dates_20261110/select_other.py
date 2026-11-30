from pathlib import Path
import copy,hashlib,json
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT.parent/'mrf_reports_20261110'/'other_results.json'
source_hash=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
result=copy.deepcopy(json.loads(SOURCE.read_text()))
for fund in result['funds']:
 for report in fund['reports']:
  target='2026-06-30' if report['report_type']=='2026中报' else '2025-12-31'
  report['target_period']=target
  report['selection_reason']='官方报告实际期末与目标日期一致，复用已核实的产品总净资产及MRF份额数据。'
  report['selection_status']='命中目标日期'
  if fund['fund_id']=='FSUSA0B1PF':
   report['target_period']=target
   report['selection_status']='基金已终止，不适用'
   report['selection_reason']='基金已于2025-03-28终止，目标期末无存续官方报告。2025-03-13终止审计仅作状态证据，未用作目标期末资产。'
   report['status_evidence']={'termination_date':'2025-03-28','termination_notice_url':'https://cdn-thweb.tianhongjijin.com.cn/fundnotice/关于行健宏扬中国基金终止的公告.pdf','last_audit_end':'2025-03-13','last_audit_url':'https://cdn-thweb.tianhongjijin.com.cn/fundnotice/行健宏扬中国基金审计报告.pdf','last_audit_pdf_page':8,'notes':'终止审计最后估值日2025-03-13的零净资产不作2025-12-31或2026-06-30的观测值。'}
   for key in ['report_name','report_end','report_url','local_pdf','total_net_assets_native','asset_currency','total_pdf_page','total_method','accounting_total_net_assets_native','accounting_total_pdf_page','accounting_asset_currency','basis']:
    report[key]=None
   report['all_share_classes']=[]
   report['all_classes_reconciliation']={'status':'目标期末已终止，不适用'}
   for share in report['mrf_classes']:
    for key in ['assets_native','asset_currency','pdf_page','method','asset_basis']:
     share[key]=None
    share['status']='基金已于2025-03-28终止，目标期末不适用'
   report.update(status='目标期末基金已终止，不适用',notes='未以终止审计报告期替代目标日期，亦未填零。',mrf_amount_count=0,mrf_not_applicable_count=1,mrf_subtotal_native_by_currency={},mrf_total_net_assets_native=None,mrf_total_asset_currency=None,mrf_subtotal_status='基金已终止，不适用')
  if fund['fund_id']=='FS0000DUNA':
   for share in report['mrf_classes']:
    if share['code'] in ['968191','968192','968193','968194']:
     share.update(status='目标期末尚未发售，不适用',assets_native=None,asset_currency=None,launch_date='2026-09-29',status_evidence_url='https://www.zofund.com/2026/wsnotice/20260929/8affeafcb1be490797541646ebdc4271.pdf',status_evidence_pdf_page=3,notes='官方内地代理中欧基金2026-09-29发售公告PDF2列明已发售四累积类与本次四分派类，PDF3明确四分派类开始销售日2026-09-29。管理人2025-08说明书PDF79明确这些2X/2XA/2XB/2XG类仅供内地互认投资者。故目标日期均尚未发售。')
     share['additional_status_evidence']={'url':'https://www.incomepartners.com/system/files/IPMVHYBF_EM_and_Addendum_Aug_2025_EN.pdf','pdf_page':79,'finding':'2X/2XA/2XB/2XG累积及分派类仅向内地互认投资者开放。'}
   report['mrf_not_applicable_count']=sum('不适用'in s['status'] for s in report['mrf_classes'])
   report['mrf_missing_class_count']=sum(s['assets_native']is None and '不适用'not in s['status']for s in report['mrf_classes'])
   report['mrf_missing_codes']=['968123']
   if report['report_type']=='2025年报':
    report['mrf_non_mrf_coverage']='年报PDF90列当期全部22个正余额类，合计精确等于总NAV。非MRF其余20类已逐一扣除，MRF正余额为2X CNH累积及2XB RMB累积。2XG累积精确类名未列金额，四分派MRF类另由官方发售公告确认目标期末尚未发售。'
   report['additional_source_review']={'official_agent_interim_url':'https://www.zofund.com/2026/wsnotice/20260907/f3673b18823f4074860ceb39951f55b9.pdf','finding':'新增核查官方代理中文版2026中报，仍只列2X累积及2XB累积正余额，2XG累积的精确类别未列净资产或在外份额。四分派类由期后发售证据确定不适用，未填零。'}
  if fund['fund_id'] in ['FS0000DUNA','FS0000CR48'] and target=='2026-06-30':
   known=[s for s in report['mrf_classes'] if s.get('assets_native')is not None]
   missing=[s for s in report['mrf_classes'] if s.get('assets_native')is None and '不适用'not in s['status']]
   currencies={s['asset_currency']for s in known}
   assert len(currencies)==1
   currency=next(iter(currencies))
   subtotal=sum(s['assets_native']for s in known)
   report.update(mrf_total_net_assets_native=subtotal,mrf_total_asset_currency=currency,mrf_total_is_partial=True,mrf_subtotal_status='部分可得小计，缺失类仍留空',mrf_total_method='已取得MRF份额净资产测算值求和，包含明确零余额，未列类保持缺失',mrf_missing_class_count=len(missing),mrf_missing_codes=[s['code']for s in missing],mrf_subtotal_covered_codes=[s['code']for s in known],mrf_subtotal_native_by_currency={currency:subtotal},mrf_total_precision='近似测算')
   report['selection_reason']+=' 已取得的MRF份额形成部分可得小计，未使用其他日期填补缺失类别。'
   if fund['fund_id']=='FS0000CR48':
    report['additional_source_review']={'findings':['2026中报PDF5只列A USD/I USD/PRC A RMB/S USD四个正余额类别，PDF7-8明确PRC I RMB及S RMB期末为零。','PRC A USD与PRC I USD未列精确金额，未将普通A USD/I USD当作对应MRF类别。','官方9月月报列普通A USD ISIN HK0000284007、普通I USD HK0000284015；MRF表PRC A USD HK0000552148、PRC I USD HK0000552155，ISIN不同，保持两个缺口。'],'source_url':report['report_url'],'pdf_page':[5,7,8],'identity_check_url':'https://www.bosera.com.hk/en-US/products/fund/detail/SLIEO'}
  # Always retain a ready-to-review count after date/status revisions.
  report['mrf_amount_count']=sum(s.get('assets_native')is not None for s in report['mrf_classes'])
  report['mrf_not_applicable_count']=sum('不适用'in s['status']for s in report['mrf_classes'])
  report['mrf_missing_class_count']=sum(s.get('assets_native')is None and '不适用'not in s['status']for s in report['mrf_classes'])
result['query_date']='2026-11-10'
result['status']='按目标期末重新选定，保留部分可得小计及明确缺口'
result['selection_targets']=['2025-12-31','2026-06-30']
result['source_file_sha256']=source_hash
result['coverage']={'fund_count':len(result['funds']),'mrf_share_count':sum(f['mrf_class_count']for f in result['funds']),'report_slots':30,'matched_target_reports':28,'terminated_not_applicable_slots':2,'fallback_reports':0}
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==source_hash
output=ROOT/'other_selected.json';output.write_text(json.dumps(result,ensure_ascii=False,indent=2))
print('wrote',output)
for target in result['selection_targets']:
 reports=[r for f in result['funds']for r in f['reports']if r['target_period']==target]
 print(target,{'target_matches':sum(r['selection_status']=='命中目标日期'for r in reports),'numeric_total':sum(r['total_net_assets_native']is not None for r in reports),'numeric_shares':sum(r['mrf_amount_count']for r in reports),'not_applicable_shares':sum(r['mrf_not_applicable_count']for r in reports),'missing_shares':sum(r['mrf_missing_class_count']for r in reports)})
print('original unchanged',source_hash)
