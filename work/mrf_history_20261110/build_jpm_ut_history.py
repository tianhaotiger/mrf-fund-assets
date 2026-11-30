import ast,copy,fitz,json,re
from pathlib import Path
BASE=Path('work/mrf_history_20261110'); TASKS=json.loads(Path('work/mrf_reports_20261110/jpm_hsbc_schroder_pictet_task.json').read_text()); OUT=BASE/'jpm_history.json'
source=Path('work/mrf_reports_20261110/extract_jpm_reports.py').read_text(); tree=ast.parse(source)
code='\n\n'.join(ast.get_source_segment(source,n) for n in tree.body if isinstance(n,ast.FunctionDef))
code=code.replace("w[4] in ['2025','2024']", "re.fullmatch(r'20\\d{2}',w[4])")
NAMES={f['fund_id']:f['english_name'] for f in TASKS if f['english_name'].startswith('JPMorgan') and 'SAR' not in f['english_name']}
CURRENCIES={'USD':'USD','US$':'USD','HKD':'HKD','HK$':'HKD','CNY':'CNY','RMB':'CNY','AUD':'AUD','A$':'AUD','CAD':'CAD','C$':'CAD','NZD':'NZD','NZ$':'NZD','GBP':'GBP','EUR':'EUR','SGD':'SGD','S$':'SGD'};ISO=set(CURRENCIES)
exec(code)
reports=json.loads(OUT.read_text())
sources=[(2021,2022,'jpm_ut_2022.pdf','https://am.jpmorgan.com/content/dam/jpm-am-aem/emea/lu/en/regulatory/annual-report/jpmf-unit-trust-range-annual-report-ce-en.pdf'),(2022,2022,'jpm_ut_2022.pdf','https://am.jpmorgan.com/content/dam/jpm-am-aem/emea/lu/en/regulatory/annual-report/jpmf-unit-trust-range-annual-report-ce-en.pdf'),(2023,2024,'jpm_ut_2023_sunlife.pdf','https://www.sunlife.com.hk/content/dam/sunlife/regional/hong-kong/documents/E_WJFMU_ANNUAL_REPORT.pdf'),(2024,2024,'jpm_ut_2023_sunlife.pdf','https://www.sunlife.com.hk/content/dam/sunlife/regional/hong-kong/documents/E_WJFMU_ANNUAL_REPORT.pdf')]
for year,reportyear,file,url in sources:
 end=f'{year}-09-30'; path=BASE/'sources/jpm'/file
 NAMES['FSGBR06FMW']='JPMorgan Australia Fund' if year<=2022 else 'JPMorgan Asia Equity High Income Fund'
 found=extract(path,end);doc=fitz.open(path)
 for fid,metrics in found.items():
  task=next(f for f in TASKS if f['fund_id']==fid); name=NAMES[fid]
  for pi,p in enumerate(doc):
   txt=p.get_text()
   if name not in txt or not 0<=txt.find('Statement of Financial Position')<450:continue
   m=re.search(r'Net assets attributable to\s+holders of redeemable\s+units\s*(?:\[[^\]]+\])?\s*([\d,]+)\s*([\d,]+)',txt)
   if m:metrics['total_net_assets_native']=int(m.group(1 if year==reportyear else 2).replace(',',''));metrics['total_pdf_page']=pi+1;break
  for c in metrics['all_classes']:c['asset_currency']=CURRENCIES[c['asset_currency']]
  matched=[];totals={}
  for cls in task['mrf_classes']:
   sig=signature(cls['english_name']);hits=[c for c in metrics['all_classes'] if tuple(c['signature'] or ())==tuple(sig or ())]
   rec={'sec_id':cls['sec_id'],'isin':cls['isin'],'code':cls['code'],'mrf_name':cls['name'],'mrf_english_name':cls['english_name'],'share_currency':cls['currency'],'inception_date_morningstar':cls['inception_date'],'matched_report_class':None,'assets_native':None,'asset_currency':None,'method':None,'pdf_page':None}
   if cls['inception_date']>end:rec.update(status='not_issued_at_report_date',note=f'晨星份额成立日{cls["inception_date"]}晚于期末，单份额金额不适用；聚合贡献按0。')
   elif len(hits)==1:
    h=hits[0];rec.update(status='available',matched_report_class=h['class_name'],assets_native=h['assets'],asset_currency=h['asset_currency'],method='direct',pdf_page=h['pdf_page'],note='按PRC法律类别、币种、对冲及累积/派息严格匹配。');totals[h['asset_currency']]=totals.get(h['asset_currency'],0)+h['assets']
   else:rec.update(status='unmatched',note=f'报告类别匹配数{len(hits)}，待人工核对。',candidates=[c['class_name'] for c in hits])
   matched.append(rec)
  result={'fund_id':fid,'fund_name':task['fund_name'],'english_name':task['english_name'],'target_year':year,'report_type':str(year)+'_annual','report_status':'available','report_name':f'JPMorgan Funds Unit Trust Range Audited annual report {reportyear}','period_end':end,'publication_date':None,'source_url':url,'source_pdf':str(path),'basis':'annual_report_current_column' if year==reportyear else 'annual_report_prior_year_comparative','report_actual_period_end':f'{reportyear}-09-30',**metrics,'mrf_classes':matched,'mrf_net_assets_by_currency':totals,'mrf_complete':not any(c['status']=='unmatched' for c in matched),'expected_mrf_count':len(matched),'all_class_reconciliation':{'status':'not_testable_without_report_fx','note':'逐类按各类别币种直接披露，母基金USD；无报告期折算率，不能跨币种硬加。'}}
  if fid=='FSGBR06FMW':result['fund_name_history_note']='2023-12-21由JPMorgan Australia Fund更名JPMorgan Asia Equity High Income Fund并改变投资目标。2021–2023母基金历史值属于更名前基金，同一Trust Deed。2024年报PDF89页附注1载明改名。'
  idx=next(i for i,r in enumerate(reports) if r['fund_id']==fid and r['target_year']==year);reports[idx]=result
  print(year,task['fund_name'],metrics['total_net_assets_native'],len(metrics['all_classes']),[(c['code'],c['status']) for c in matched],flush=True)
 OUT.write_text(json.dumps(reports,ensure_ascii=False,indent=2))
