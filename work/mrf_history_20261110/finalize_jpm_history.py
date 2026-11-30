import ast,copy,fitz,json,re
from pathlib import Path
B=Path('work/mrf_history_20261110');P=B/'jpm_history.json';out=json.loads(P.read_text());TASKS=json.loads(Path('work/mrf_reports_20261110/jpm_hsbc_schroder_pictet_task.json').read_text());T={t['fund_id']:t for t in TASKS}
src=Path('work/mrf_reports_20261110/extract_hsbc_sar.py').read_text();exec('\n\n'.join(ast.get_source_segment(src,n) for n in ast.parse(src).body if isinstance(n,ast.FunctionDef)))
def update(r):
 i=next(i for i,x in enumerate(out) if (x['fund_id'],x['target_year'])==(r['fund_id'],r['target_year']));out[i]=r

def blank_mrf(fid,end,evidence):
 result=[]
 for c in T[fid]['mrf_classes']:
  result.append(dict(sec_id=c['sec_id'],isin=c['isin'],code=c['code'],mrf_name=c['name'],mrf_english_name=c['english_name'],share_currency=c['currency'],inception_date_morningstar=c['inception_date'],status='not_issued_at_report_date',assets_native=None,asset_currency=None,method=None,pdf_page=None,note=evidence,issuance_evidence=evidence))
 return result
fid='FSHKG0897G';p=B/'sources/jpm/jpm_sar_cas_2024.pdf';url='https://fundsresearch.investments.hsbc.com.cn/RBWM/Casdocument.aspx?documentid=632955094'
for year,total,tp in [(2024,2508745883,4),(2023,5645817387,6),(2022,5991400164,None),(2021,None,None)]:
 end=f'{year}-12-31';evidence='2024-12-31半年度报告PDF10页，2023期间单位数比较表仅A/B类；2024期间PRC两类期初均为“-”，本期首次发行726.280和145,255.000份。USD PRC类2025才发行。当前3个MRF类别在2021–2023均未发行。'
 r=meta(fid,f'{year}_interim',end,f'JPMorgan SAR Hong Kong Fund Semi-annual report {year}',p,url,total,tp,target_year=year,report_status='available',basis='Trust Deed NAV',total_basis='Trust Deed NAV',expected_mrf_count=3);r['total_currency']='HKD';r['mrf_classes']=blank_mrf(fid,end,evidence);r.update(mrf_net_assets_by_currency={},mrf_complete=True,all_classes=[],all_class_reconciliation={'status':'not_testable_without_report_fx','note':'MRF类别本期未发行，聚合贡献为0。'})
 if year==2024:
  r.update(hkfrs_total_net_assets_native=2507674163,unamortized_formation_expenses=1071720,total_pdf_page=4,report_actual_period_end='2024-12-31')
  r['all_classes']=[dict(class_name=n,asset_currency=cur,assets=v,pdf_page=11,method='direct') for n,cur,v in [('Class A','HKD',211018929),('Class B','HKD',2296169132),('Class D','HKD',7543),('Class PRC (acc) - RMB','CNY',7345),('Class PRC (acc) - RMB (hedged)','CNY',1457826)]]
  for c in r['mrf_classes']:
   if c['share_currency']!='USD':
    hedged='对冲' in c['mrf_name'];c.update(status='available',matched_report_class='Class PRC (acc) - RMB'+(' (hedged)' if hedged else ''),assets_native=1457826 if hedged else 7345,asset_currency='CNY',method='direct',pdf_page=11,note='原报告按人民币直接披露Trust Deed类别净资产，PDF10页本期新发单位数同时证明2024首次实际发行。')
  r['mrf_net_assets_by_currency']={'CNY':1465171}
 elif year==2023:r.update(report_actual_period_end='2024-12-31',basis='next_year_semiannual_prior_year_period_end_comparative',source_notes='2024中报PDF6页净资产变动表2023同期间比较列，期末5,645,817,387 HKD。原2023报告未独立下载，但同日金额在正式后年报告直接列明。')
 elif year==2022:
  r.update(source_pdf=None,source_url='https://am.jpmorgan.com/content/dam/jpm-am-aem/asiapacific/hk/en/regulatory/financial-report/jfsarhkf.pdf',report_actual_period_end='2023-12-31',report_status='available_indexed_report_only',original_report_obtained=False,basis='official_report_search_index_prior_year_period_end_comparative',total_printed_page=3,source_notes='官方2023-12-31中报搜索索引全文片段印刷3页的2022比较列期末NAV=5,991,400,164 HKD。本次原URL下载返回404，金额仅达到官方原报告搜索索引核验等级，未冒称本地PDF原件核验。',source_text=str(B/'sources/jpm/sar_2022_indexed_evidence.txt'))
  (B/'sources/jpm/sar_2022_indexed_evidence.txt').write_text('Retrieved 2026-11-10 from official JPMorgan report search index.\nSource '+r['source_url']+'\nJPMorgan SAR Hong Kong Fund\nSemi-annual report for the period ended 31 December 2023\nStatement of Changes in Net Assets Attributable to Holders of Redeemable Units\nPeriod ends 31.12.2023 | 31.12.2022\nNet assets attributable to holders of redeemable units at the end of the period\n5,645,817,387 | 5,991,400,164 HKD\nPrinted page 3.\nOriginal URL returned HTTP404 at current retrieval.\n')
 else:r.update(period_end=None,report_status='latest_report_not_obtained_mrf_unissued_confirmed',source_pdf=str(p),source_url=url,report_name='2021 latest period-end report not obtained - 2024 first-issuance evidence retained',expected_report_period_end=end,total_currency=None,basis='MRF_first_issuance_evidence_only',source_notes='2021-12-31母基金总NAV原报告未取得，保留缺失。当前3个MRF份额2024/2025才实际发行，2021聚合贡献可按0。')
 update(r)
# Multi-Asset fund 2023 current and 2022 prior-period-end NAV in 2023 official report.
fid='FS0000E82B';p=B/'sources/jpm/hsbc_cit_hangseng_0c00001ockodir1315973e_2023.pdf';url='https://cms.hangseng.com/ods/0c00001ock/odir/0c00001ockodir1315973e_20230930.pdf';d=fitz.open(p)
for year,total,tp in [(2023,144953640,6),(2022,160849310,30),(2021,None,None)]:
 end=f'{year}-09-30';evidence='2023中报PDF7页本基金BC/BCO/BM2/BM3O各MRF法律类别单位数与NAV均为“-”。2025中报PDF5页当前6类2025-03-31比较列均“-”，2025-09-30首次有期末单位数，与晨星2025-09-26成立日一致。'
 r=meta(fid,f'{year}_interim',end,'HSBC Collective Investment Trust Interim Report 2023'+(' - prior period comparative' if year==2022 else ''),p,url,total,tp,target_year=year,report_status='available',basis='financial_statements_USD_current' if year==2023 else 'next_year_semiannual_prior_year_period_end_comparative',expected_mrf_count=6,report_actual_period_end='2023-09-30')
 r.update(mrf_classes=blank_mrf(fid,end,evidence),mrf_net_assets_by_currency={},mrf_complete=True,all_classes=[],all_class_reconciliation={'status':'not_applicable_mrf_not_issued','note':'当前6个MRF类别尚未发行，本期聚合贡献为0。'})
 if year==2023:
  u=rows(d,[7],216.8,150);n=rows(d,[8],216.8,150);r['all_classes']=classes(u,n);r=rec(r)
 elif year==2022:r['source_notes']='2023中报PDF30页2022-04-01至2022-09-30净资产变动表比较期末，母基金160,849,310 USD。未将2023-03-31比较余额冒作2022-09-30。'
 else:r.update(period_end=None,report_status='latest_report_not_obtained_mrf_unissued_confirmed',report_name='2021 latest period-end report not obtained - later first-issuance evidence retained',expected_report_period_end=end,total_currency=None,basis='MRF_first_issuance_evidence_only',source_notes='2021-09-30母基金最新财报总NAV尚未取得，保留缺失。当前6个MRF类别在2025首次实际发行，2021聚合贡献可按0。')
 update(r)
# Add documentary issuance evidence for every not-yet-issued record, retaining null individual amount.
for r in out:
 if r['fund_id']=='FS0000CQAY':
  for c in r['mrf_classes']:
   if c['status']=='not_issued_at_report_date':c['issuance_evidence']='2022/2023年报全类别表仅HM人民币（累积），无HM每月派息人民币；2025年报PDF37附注3的M人民币、M每月派息人民币及HM每月派息人民币2024比较列均“-”。M美元2025年报2024比较列已存在，2023年报全类表无M美元。按法律类别分开核对。'
 if r['english_name'].startswith('JPMorgan') and 'SAR' not in r['english_name']:
  for c in r['mrf_classes']:
   if c['status']=='not_issued_at_report_date':c['issuance_evidence']='该年度同一基金完整类别单位数/净资产表无此PRC法律类别，晨星成立日晚于本期作为附加核对。原表其他币种/非PRC类别未代入。'
 # Separate coverage counts from availability and retain aggregate zeros solely for confirmed unissued.
 r['available_mrf_count']=sum(c['status'] in ['available','explicit_zero_units'] for c in r['mrf_classes']);r['unissued_mrf_count']=sum(c['status']=='not_issued_at_report_date' for c in r['mrf_classes']);r['missing_mrf_count']=len(r['mrf_classes'])-r['available_mrf_count']-r['unissued_mrf_count'];r['expected_mrf_count']=len(r['mrf_classes'])
 if r['available_mrf_count']==0 and r['unissued_mrf_count']==len(r['mrf_classes']):r['mrf_aggregate_native_confirmed_zero']=True
P.write_text(json.dumps(out,ensure_ascii=False,indent=2))
print('Rows',len(out),'class observations',sum(len(r['mrf_classes']) for r in out));print('Total NAV missing',[(r['target_year'],r['fund_name']) for r in out if r['total_net_assets_native'] is None]);print('Coverage',sum(r['available_mrf_count'] for r in out),sum(r['unissued_mrf_count'] for r in out),sum(r['missing_mrf_count'] for r in out));print('Partial report statuses',[(r['target_year'],r['fund_name'],r['report_status']) for r in out if r['report_status'] not in ['available','found']])
