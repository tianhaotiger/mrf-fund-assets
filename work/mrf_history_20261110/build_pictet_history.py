import ast,fitz,json,re
from pathlib import Path
B=Path('work/mrf_history_20261110');TASKS=json.loads(Path('work/mrf_reports_20261110/jpm_hsbc_schroder_pictet_task.json').read_text());T={t['fund_id']:t for t in TASKS}
src=Path('work/mrf_reports_20261110/extract_schroder_pictet.py').read_text();exec('\n\n'.join(ast.get_source_segment(src,n) for n in ast.parse(src).body if isinstance(n,ast.FunctionDef)))
PICT_MAP={'968175':'M dm RMB','968176':'HM dm RMB','968168':'M RMB','968076':'M USD','968075':'HM RMB'}
CN={'美元':'USD','人民币':'RMB','港元':'HKD','新加坡元':'SGD','澳元':'AUD','瑞士法郎':'CHF','欧元':'EUR','日元':'JPY'}
PAT=r'((?:HI|HM|HP|I|M|P|Z) (?:累计 |每月派息 )?(?:3 )?(?:美元|人民币|港元|新加坡元|澳元|瑞士法郎|欧元|日元))'
def name(v):
 v=' '.join(v.replace('累计','acc').replace('每月派息','dm').split())
 for cn,en in CN.items():v=v.replace(cn,en)
 return v
out=json.loads((B/'jpm_history.json').read_text())
for year,ry,p,url,navpages in [(2021,2022,B/'sources/jpm/pictet_2022_cn.pdf','https://cdn-thweb.tianhongjijin.com.cn/fundnotice/瑞士百达策略收益基金年度报告（截至2022年9月30日止）.pdf',[35,36,37,38]),(2022,2022,B/'sources/jpm/pictet_2022_cn.pdf','https://cdn-thweb.tianhongjijin.com.cn/fundnotice/瑞士百达策略收益基金年度报告（截至2022年9月30日止）.pdf',[35,36,37,38]),(2023,2023,B/'sources/jpm/pictet_2023.pdf','https://pdf.dfcfw.com/pdf/H2_AN202401311619774875_1.pdf',[36]),(2024,2025,Path('work/mrf_reports_20261110/sources/pictet_annual2025_cn.pdf'),'https://dataclouds.cninfo.com.cn/sjother2/fund/2026/20260210/37703e15bdea493d8f9c4e92de68dc13.pdf',[37,38])]:
 d=fitz.open(p);idx=0 if year==ry else 1;units={};nav={}
 for pi in range(19,23):
  txt=d[pi-1].get_text();ms=list(re.finditer(PAT+r'份额',txt))
  for i,m in enumerate(ms):
   block=txt[m.end():ms[i+1].start() if i+1<len(ms) else len(txt)];q=re.search(r'年末已发行份额\s*([\d,.]+|-)\s*([\d,.]+|-)',block)
   if q:units[name(m.group(1))]=(val(q.group(idx+1)),pi)
 for pi in navpages:
  txt=d[pi-1].get_text();ms=list(re.finditer(PAT,txt))
  for i,m in enumerate(ms):
   block=txt[m.end():ms[i+1].start() if i+1<len(ms) else len(txt)]
   q=re.search(r'归属于份额持有人的净资产\(每份额\)\s*([\d,.]+|-)\s*([\d,.]+|-)',block) if ry==2022 else re.search(r'(?:美元|人民币|港元|新加坡元|澳元|瑞士\s*法郎|欧元|日元)\s*([\d,.]+|-)\s*([\d,.]+|-)',block)
   if q:nav[name(m.group(1))]=(val(q.group(idx+1)),pi)
 cls=[]
 for n,(u,up) in units.items():
  if n in nav and u>0:
   v,np=nav[n];cur=n.split()[-1];cls.append(dict(class_name=n,assets=u*v,asset_currency='CNY' if cur=='RMB' else cur,units_outstanding=u,nav_per_unit=v,units_pdf_page=up,nav_pdf_page=np,method='units_x_nav_approximate',rounding_bound=u*.00005+v*.00005+.0000000025))
 tt=d[14].get_text();tot=re.search(r'归属于份额持有人的净资产\s*([\d,]+)\s*([\d,]+)',tt);total=int(tot.group(idx+1).replace(',',''))
 r=dict(report_type=f'{year}_annual',target_year=year,report_status='available',period_end=f'{year}-09-30',report_actual_period_end=f'{ry}-09-30',report_name=f'Pictet HK Annual Report {ry} (Chinese)',publication_date=None,source_pdf=str(p),source_url=url,total_net_assets_native=total,total_currency='USD',total_pdf_page=15,basis='annual_report_current_column' if idx==0 else 'annual_report_prior_year_comparative',all_classes=cls,expected_mrf_count=5)
 r=complete(r,'FS0000CQAY',PICT_MAP)
 if year in [2021,2022]:
  # The performance record separately discloses class net assets in USD, use direct amount.
  value={2021:957407,2022:654845}[year]
  h=next(c for c in r['mrf_classes'] if c['code']=='968075');h.update(assets_native=value,asset_currency='USD',method='direct',pdf_page=136,note='业绩记录直接披露HM人民币法律类别净资产，以USD列报；优先使用直接金额。')
  r['mrf_net_assets_by_currency']={'USD':value};r['source_notes']='HM人民币类资产规模以2022年报业绩记录直接披露USD金额。单位数及人民币NAV保留作独立核对。'
 idxout=next(i for i,a in enumerate(out) if a['fund_id']=='FS0000CQAY' and a['target_year']==year);out[idxout]=r
 print(year,total,'units',len(units),'nav',len(nav),'all',len(cls),[(c['code'],c['status'],c.get('assets_native')) for c in r['mrf_classes']],flush=True)
(B/'jpm_history.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
