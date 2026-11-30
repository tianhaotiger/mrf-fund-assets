import json
from pathlib import Path
B=Path('work/mrf_reports_20261110');reports=[]
for name in ['jpm_unittrust_extracted.json','hsbc_sar_extracted.json','schroder_pictet_extracted.json']:
 rows=json.loads((B/name).read_text())
 for r in rows:
  r.setdefault('original_report_obtained',True)
  r.setdefault('requested_report_obtained',True)
  r.setdefault('report_status','requested_report_obtained' if r['original_report_obtained'] else 'comparative_column_only')
  r['expected_mrf_count']=len(r['mrf_classes'])
  r['covered_mrf_count']=sum(c['status'] in ['available','explicit_zero_units'] for c in r['mrf_classes'])
  r['not_issued_mrf_count']=sum(c['status']=='not_issued_at_report_date' for c in r['mrf_classes'])
  r['unknown_mrf_secids']=[c['sec_id'] for c in r['mrf_classes'] if c['status'] not in ['available','explicit_zero_units','not_issued_at_report_date']]
  r['all_report_classes_count']=len(r['all_classes'])
  r['disclosed_mrf_subtotal_by_currency']=r['mrf_net_assets_by_currency'].copy()
  if not r['covered_mrf_count'] and r['not_issued_mrf_count']==r['expected_mrf_count']:
   r['mrf_aggregate_contribution_native']=0
   r['mrf_aggregate_note']='报告期末全部表内MRF份额尚未发行，适用汇总贡献为0，各单类仍标不适用。'
  if r['fund_id'] in ['FS0000DDWQ','FS0000DDWS']:
   knownnames={c['matched_report_class'] for c in r['mrf_classes'] if c['status']=='available'}
   other=[c for c in r['all_classes'] if c['class_name'] not in knownnames]
   residual=r['total_net_assets_native']-sum(c['assets'] for c in other)
   bound=sum(c['rounding_bound'] for c in other)+.5
   r['mrf_residual_candidate_interval']={'currency':'USD','center_native':residual,'lower_native':max(0,residual-bound),'upper_native':residual+bound,'method':'product_total_minus_disclosed_non_mrf_classes','status':'conditional_candidate_only','assumption':'财报中已列的非MRF类别涵盖该产品全部非MRF资产。未列CAD/EUR类的真实发行或余额状态仍未知，区间仅作条件测算，不能据此将其单类填0。'}
  if r['fund_id'] in ['FS0000D067','FS0000E82B'] and r['report_status']=='2026_interim_missing_reference_only':
   r['mrf_data_quality_review']=True
   r['all_class_reconciliation']['source_issue_note']=('参考2025中报PDF11页Class AM3O-RMB NAV列为4.916 USD，全类加总超母基金约7432万美元，超过舍入上界，已视觉核实原文确为4.916。' if r['fund_id']=='FS0000D067' else '参考2025中报全类单位数×USD NAV总和120,000,470.409，超过产品总额110,783,149，差额9,217,321.409 USD，远超36,121.6865 USD舍入上界。')
   for c in r['mrf_classes']:
    if c['status']=='available':c['note']+='该参考中报全类勾稽超出披露舍入上界，此值须复核，不可作为已确认2026中报数据。'
  reports.append(r)
 (B/name).write_text(json.dumps(rows,ensure_ascii=False,indent=2))
(B/'jpm_hsbc_schroder_pictet_results.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2))
print('reports',len(reports),'funds',len(set(r['fund_id'] for r in reports)),'mrf records',sum(len(r['mrf_classes']) for r in reports))
for r in reports:print(r['fund_id'],r['report_type'],r['period_end'],r['expected_mrf_count'],r['covered_mrf_count'],r['not_issued_mrf_count'],r['unknown_mrf_secids'],r['report_status'])
