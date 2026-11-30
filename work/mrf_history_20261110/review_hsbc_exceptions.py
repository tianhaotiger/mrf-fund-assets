import ast,copy,fitz,json,re
from pathlib import Path
B=Path('work/mrf_history_20261110');P=B/'jpm_history.json';data=json.loads(P.read_text())
s=Path('work/mrf_reports_20261110/extract_hsbc_sar.py').read_text();exec('\n\n'.join(ast.get_source_segment(s,n) for n in ast.parse(s).body if isinstance(n,ast.FunctionDef) and n.name=='rec'))
summary=[]
def row(fid,y):return next(r for r in data if r['fund_id']==fid and r['target_year']==y)
# Correct the two non-MRF IM2 unit numbers using the independently supported roll-forward.
r=row('FS0000DDWS',2022);r['all_class_reconciliation_before_special_review']=copy.deepcopy(r['all_class_reconciliation']);corrections=[]
for signature,units in [('IM2 HKD',47894739),('IM2 USD',16066763)]:
 h=next(h for h in r['all_classes'] if h['signature']==signature);old=h['units_outstanding'];h['reported_units_financial_position']=old;h['reported_units_financial_position_pdf_page']=10;h['units_outstanding']=units;h['units_pdf_page']=21;h['assets']=units*h['nav_per_unit'];h['rounding_bound']=units*.0005+abs(h['nav_per_unit'])*.5+.00025;h['units_selection_note']='采用同报告PDF21单位变动表；PDF10财务状况表两类单位数对调。PDF79/81派息附注再次支持。';corrections.append({'signature':signature,'financial_position_units':old,'rollforward_units':units,'rollforward_pdf_page':21,'independent_distribution_pdf_page':79 if signature=='IM2 HKD' else 81})
rec(r);r['source_internal_conflicts']=corrections;r['visual_recheck']={'status':'completed','pdf_pages':[9,10,11,21],'mrf_unit_rollforward_pdf_pages':[18,19,20],'mrf_units_changed':False,'mrf_NAV_changed':False,'mrf_classes_checked':9,'finding':'母总及2022列视觉核实；9个MRF单位数逐项与单位变动表一致、NAV逐项与USD列一致。巨额差异由两项非MRF单位原报对调造成，已按变动表取值。'}
r['source_notes']='专门视觉复核确认原报内部错误。PDF10财务状况表将非MRF IM2港元16,066,763与IM2美元47,894,739期末单位数对调。采用PDF21单位变动表及PDF79/81分红附注支持的港元47,894,739、美元16,066,763后，全类乘积与母总差异为-246,169.584 USD，处于368,938.823 USD披露舍入界内。9个MRF原采用单位数和USD NAV均已逐项复核，金额不受此原报错误影响。'
r['summary_note']='已纠正原报两项非互认份额单位数对调，9个可得互认份额金额逐项复核通过。另2个加元/欧元互认类仍未单列。'
summary.append({'fund_id':r['fund_id'],'year':2022,'resolution':'resolved_source_internal_unit_swap','mrf_values_changed':False,'note':r['summary_note'],'reconciliation':r['all_class_reconciliation']})
# Add a non-MRF Canadian-dollar AM3H class missed by the Chinese currency spelling.
r=row('FS0000DDWQ',2024);r['all_class_reconciliation_before_special_review']=copy.deepcopy(r['all_class_reconciliation'])
if not any(h['signature']=='AM3H CAD' for h in r['all_classes']):
 units=15307;nav=16.437;r['all_classes'].append(dict(class_name='AM3H 类 - 加拿大元',signature='AM3H CAD',asset_currency='USD',assets=units*nav,units_outstanding=units,nav_per_unit=nav,units_pdf_page=9,nav_pdf_page=10,rounding_bound=units*.0005+nav*.5+.00025,method='units_x_nav_approximate'))
rec(r);r['extraction_diagnostics']['units_count']=21;r['extraction_diagnostics']['nav_count']=21;r['visual_recheck']={'status':'completed','pdf_pages':[8,9,10],'mrf_unit_rollforward_pdf_pages':[15,16,17],'mrf_units_changed':False,'mrf_NAV_changed':False,'mrf_classes_checked':9,'finding':'修复非MRF AM3H加拿大元因完整币种名称未匹配的漏项。9个MRF单位数与变动表一致，NAV视觉逐项核实。'}
r['source_notes']='原报告部分页眉误写截至2023年7月31日，封面、财务状况表及审计签署指向2024，期末按2024-07-31。专门复核修复底稿此前漏提取的非MRF AM3H加拿大元类15,307份×16.437 USD，同PDF9/10页。补齐后全类差异-145,294.695 USD，处于248,580.512 USD舍入界内。9个可得MRF单位数与PDF15–17变动表逐项一致，金额均保持。'
r['summary_note']='已补齐非互认AM3H加拿大元类，修复全类勾稽；9个可得互认份额值复核通过。另2个加元/欧元互认类仍未单列。'
summary.append({'fund_id':r['fund_id'],'year':2024,'resolution':'resolved_non_mrf_currency_spelling_omission','mrf_values_changed':False,'note':r['summary_note'],'reconciliation':r['all_class_reconciliation']})
# The remaining three residuals are in source figures, after visual/date/column/roll-forward checks.
for fid,y,pages,unitpages,count,note in [
 ('FS0000DDWQ',2022,[9,10,11],[16,17,18],9,'母总、2022年度列、9个互认类别单位数及USD每份NAV已视觉逐项核对，单位数与单位变动表一致。全类差异+388,498.030 USD超过190,762.583 USD舍入界，来源未解释，互认金额仅按原报乘积近似列示并保留待核标志。'),
 ('FS0000D067',2025,[4,5,6],[11,12],9,'母总及2025-09-30当前列已视觉确认，9个互认类别单位数与PDF11–12变动表逐项一致，USD每份NAV与PDF6原表逐项一致。全类差异-943,302.622 USD超过276,102.955 USD舍入界，互认金额保留为原报近似值并标记原报待核。PDF5/6大标题2024为原文旧标题，列头、页眉及变动表均为2025。'),
 ('FS0000E82B',2025,[4,5],[10,11],6,'采用官方2025中报更正稿。母总和2025-09-30当前列视觉确认，6个互认类别单位数与PDF10–11变动表一致，USD每份NAV与PDF5一致，并与PDF40按类计价货币NAV对照。全类差异+9,217,321.409 USD超过36,121.687 USD舍入界，互认金额保留原报近似值并显式标记原报勾稽异常。')]:
 r=row(fid,y);r['visual_recheck']={'status':'completed','pdf_pages':pages,'mrf_unit_rollforward_pdf_pages':unitpages,'mrf_units_changed':False,'mrf_NAV_changed':False,'mrf_classes_checked':count,'finding':note};r['source_notes']=note;r['summary_note']=note;r['mrf_quality_flag']='source_reconciliation_unresolved_after_visual_and_rollforward_check'
 for c in r['mrf_classes']:
  if c['status']=='available':c['quality_flag']=r['mrf_quality_flag'];c['note']=c.get('note','')+' 专门视觉复核与单位变动表核对通过，但全类勾稽仍超舍入界，作为原报近似值并标待核。'
 summary.append({'fund_id':fid,'year':y,'resolution':'unresolved_source_reconciliation','mrf_values_changed':False,'note':note,'reconciliation':r['all_class_reconciliation']})
r=row('FSHKG0897G',2022);r['report_name']='JPMorgan SAR Hong Kong Fund Semi-annual report 2023 - 2022 period-end comparative (official report index only)'
P.write_text(json.dumps(data,ensure_ascii=False,indent=2))
(B/'hsbc_special_recheck.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
qa_path=B/'jpm_history_qa.json';qa=json.loads(qa_path.read_text());qa['all_class_reconciliation_exceptions']=[{'fund_id':r['fund_id'],'name':r['fund_name'],'year':r['target_year'],**r['all_class_reconciliation']} for r in data if r.get('all_class_reconciliation',{}).get('status')=='outside_rounding_bound'];qa['special_recheck']=summary;qa_path.write_text(json.dumps(qa,ensure_ascii=False,indent=2))
for r in summary:print(r['fund_id'],r['year'],r['resolution'],r['reconciliation']['difference_native'],r['reconciliation']['absolute_rounding_bound_native'])
# Preserve the spelling fix in the extraction script, without rerunning and losing source-review metadata.
p=B/'build_hsbc_history.py';s=p.read_text();s=s.replace("'加元':'CAD'","'加元':'CAD','加拿大元':'CAD'").replace('澳元|欧元|加元|英镑)', '澳元|欧元|加拿大元|加元|英镑)');p.write_text(s)
