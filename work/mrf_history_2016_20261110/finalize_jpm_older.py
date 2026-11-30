import copy,json,re
from pathlib import Path
import fitz
B=Path('work/mrf_history_2016_20261110');S=B/'sources/jpm';out=json.loads((B/'jpm_history.json').read_text());inv=json.loads((S/'inventory.json').read_text())+json.loads((S/'inventory_all.json').read_text())
def row(fid,year):return next(r for r in out if r['fund_id']==fid and r['target_year']==year)
def url(code,date):return next(a['url']for a in inv if a['code']==code and(a.get('date')==date or (date[:4]in a['title']and ('年度'in a['title']if date.endswith('07-31')else True))))
# Same-day official annual-report historical total NAVs.
for code,fid,values,page in [('968101','FS0000DDWQ',{2016:3385714159,2017:2396009475,2018:1815778109},102),('968090','FS0000DDWS',{2016:785400152,2017:968077720,2018:710376463},90)]:
 p=S/f'{code}_2019_annual.pdf'
 for year,value in values.items():
  r=row(fid,year);r.update(report_status='available',period_end=f'{year}-07-31',report_type=f'{year}_annual',report_actual_period_end='2019-07-31',report_name=f'{r["fund_name"]}2019年报历史期末总净资产表',source_pdf=str(p),source_url=url(code,'2019-07-31'),total_net_assets_native=value,total_currency='USD',total_pdf_page=page,basis='annual_report_historical_same_date_fund_NAV_direct',source_notes='2019年报业绩记录直接列示2019/2018/2017/2016各实际7月31日期末母基金总净资产。原财务状况表2018比较列同时核对。')
# End-of-year NAV from the opening of a subsequent reporting period.
for fid,year,code,ry,page,value in [('FS00008Z98',2016,'968046',2018,7,1774824574),('FSGBR06FME',2016,'968050',2018,11,1249093146),('FSUSA08BCR',2017,'968062',2019,7,150769396),('FSHKG08AAC',2017,'968073',2019,7,249427406)]:
 r=row(fid,year);p=S/f'{code}_{ry}-09-30.pdf';r.update(report_status='available',period_end=f'{year}-09-30',report_type=f'{year}_annual',report_actual_period_end=f'{ry}-09-30',report_name=f'{r["fund_name"]}{ry}年报净资产变动表历史年初余额',source_pdf=str(p),source_url=url(code,f'{ry}-09-30'),total_net_assets_native=value,total_currency='USD',total_pdf_page=page,basis='subsequent_annual_report_prior_column_opening_balance',source_notes=f'{ry}年报净资产变动表{ry-1}年度比较列年初余额，等于{year}-09-30期末净资产。报告年份与金额对应实际期末单独列示。')
# Australia Fund was subsequently renamed Asia Equity High Income Fund.
au=S/'jpm_ut_2020_uob.pdf';auurl='https://doc.morningstar.com/Document/320429356.msdoc/?clientid=chinateam&key=4ceb1f0a7331680c'
for year,value,page in [(2018,30445838,144),(2019,26453312,143),(2020,23964449,143)]:
 r=row('FSGBR06FMW',year);r.update(report_status='available',period_end=f'{year}-09-30',report_type=f'{year}_annual',report_actual_period_end='2020-09-30',report_name='JPMorgan Australia Fund Annual Report 2020 - historical same-fund balance',source_pdf=str(au),source_url=auurl,original_source_url='https://directbank.uobchina.com.cn/directBank/cms/3011/uobFundDoc/QDUT034USD--320429356.pdf',total_net_assets_native=value,total_currency='USD',total_pdf_page=page,basis='annual_report_current_column'if year==2020 else'annual_report_prior_year_comparative'if year==2019 else'prior_column_opening_balance_equals_previous_period_end',source_notes='原UOB公开镜像在本次下载返回502，按公开文件名中的Morningstar文档编号取得同一正式报告。PDF143页财务状况表图像已目视核对2020/2019净资产，PDF144页2019年初余额对应2018-09-30。',fund_name_history_note='同一法律基金在2023-12-21由JPMorgan Australia Fund更名为JPMorgan Asia Equity High Income Fund并改变投资目标，历史母基金规模属于更名前基金。')
# Direct report-documented commencement, preserving null for the not-yet-existing mother fund.
cp=Path('work/mrf_reports_20261110/sources/hsbc_cit_annual2026_comparatives.pdf');cu='https://www.assetmanagement.hsbc.com.hk/api/v1/download/document/hk0000886041/hk/en/annual%20report'
for fid,years,inception in [('FS0000E82B',range(2016,2021),'2021-01-15'),('FS0000D067',[2016],'2017-02-27')]:
 for year in years:
  r=row(fid,year);r.update(report_status='母基金尚未成立',period_end=None,report_actual_period_end='2026-03-31',source_report_end='2026-03-31',report_name='HSBC Collective Investment Trust Annual Report 2026 - Note 1 commencement evidence',source_pdf=str(cp),source_url=cu,total_net_assets_native=None,total_currency=None,total_pdf_page=54,basis='official_report_documented_mother_fund_pre_inception',mother_fund_inception_date=inception,source_notes=f'2026正式年报PDF54页附注1明确母基金开始营运日{inception}。目标{year}年早于母基金存在，不将母规模填0或标成定报未取得。')
# A first reporting period began on incorporation. There was no 2016 annual accounting period-end.
r=row('FS0000CQAY',2016);r.update(report_status='成立当年尚无独立财报期末',period_end=None,report_actual_period_end='2019-09-30',source_report_end='2019-09-30',source_pdf=str(S/'968075_2019-09-30.pdf'),source_url=url('968075','2019-09-30'),report_name='Pictet HK Annual Report 2019 - first reporting-period evidence',total_net_assets_native=None,total_currency=None,basis='first_accounting_period_2016_09_30_to_2017_09_30',source_notes='2019年报PDF16页附注1确认2016-09-30成立并首次发行，PDF86–87业绩纪录明确首次会计期间为2016-09-30至2017-09-30。2016不存在单独期末财报，母规模保留不适用。',mother_fund_inception_date='2016-09-30')
# Earlier same-year totals retained as explicitly dated references, not the missing later half-year.
for fid,year,p,page,value,day in [('FS0000D067',2018,S/'968079_2019-03-31.pdf',10,1300171309,'03-31'),('FS0000BOCN',2016,S/'968034_2018_annual.pdf',47,70766354,'03-31'),('FS0000BOCN',2017,S/'968034_2018_annual.pdf',47,83760093,'03-31')]:
 r=row(fid,year);r.update(reference_period_end=f'{year}-{day}',reference_total_net_assets_native=value,reference_total_currency='USD',reference_source_pdf=str(p),reference_pdf_page=page,reference_note='当年3月31日总净资产已取得，9月30日实际中报未取得。仅作较早期末参考，未代填年度最晚财报主金额。')
# Use the latest genuinely obtained same-year end when the later interim is unavailable.
for fid,year,code,source_end in [('FS0000D067',2018,'968079','2019-03-31'),('FS0000BOCN',2016,'968034','2018-03-31'),('FS0000BOCN',2017,'968034','2018-03-31')]:
 r=row(fid,year);r.update(report_status='available_earlier_year_end_latest_not_verified',period_end=r['reference_period_end'],report_type=f'{year}_annual',report_actual_period_end=source_end,report_name=f'{r["fund_name"]}年度报告历史3月31日总净资产',source_pdf=r['reference_source_pdf'],source_url=url(code,source_end),total_net_assets_native=r['reference_total_net_assets_native'],total_currency='USD',total_pdf_page=r['reference_pdf_page'],basis='latest_obtained_same_year_actual_end_annual_report_historical_total',latest_within_year_verified=False,source_notes='按当年最新已取得且真实的3月31日财报期末列示。该年更晚9月30日中报未取得，故未宣称已核实当年度最晚报告。MRF各类均处于内地首售前，境内分子为0，不与不同日期正资产混合。')
# Correct source-label errors in HSBC 2020.
r=row('FS0000DDWQ',2020);r['source_notes']='2020年报PDF10的BC9(f)单位数18,177行误标为人民币，与PDF11 NAV BC港元、附注9(f)及全类USD勾稽对应，映射为BC港元。ID美元按ID2后续同一法律类对应。全部17类USD单位数×USD财报NAV勾稽在披露舍入界内。'
for r in out:
 # Full legal table/source reference accompanies every non-issuance marker, avoiding an inception-date-only inference.
 for c in r['mrf_classes']:
  if c['status']=='not_issued_at_report_date':
   c['issuance_evidence']=c.get('issuance_evidence')or'该年正式财务报表完整单位数及NAV类别表无此新增内地法律类别，后年首次发行或新增类别公告予以核对。'
   c['issuance_evidence_source_url']=r.get('source_url');c['issuance_evidence_source_pdf']=r.get('source_pdf')
  # No currency-mixed all-class sum is represented as an exact reconciliation.
 r['available_mrf_count']=sum(c['status']in ['available','explicit_zero_units']for c in r['mrf_classes']);r['unissued_mrf_count']=sum(c['status']=='not_issued_at_report_date'for c in r['mrf_classes']);r['missing_mrf_count']=len(r['mrf_classes'])-r['available_mrf_count']-r['unissued_mrf_count'];r['mrf_complete']=r['missing_mrf_count']==0
 r['mrf_net_assets_by_currency']={cur:sum(c['assets_native']for c in r['mrf_classes']if c.get('asset_currency')==cur and c.get('assets_native')is not None)for cur in {c.get('asset_currency')for c in r['mrf_classes']if c.get('assets_native')is not None}}
 if r['unissued_mrf_count']==len(r['mrf_classes']):r['mrf_aggregate_native_confirmed_zero']=True
 elif r.get('mrf_aggregate_native_confirmed_zero'):del r['mrf_aggregate_native_confirmed_zero']
for r in out:
 if r['target_year']==2020 and r.get('total_source_url'):
  clsurl=r['source_url'];clspdf=r['source_pdf'];clsend=r['report_actual_period_end']
  for c in r['mrf_classes']:
   if c.get('assets_native')is not None:c.update(source_url=clsurl,source_pdf=clspdf,source_report_end=clsend,asset_basis='2022年报2020-09-30业绩记录同日类别直接资产')
  r.update(source_url=r['total_source_url'],source_pdf=r['total_source_pdf'],report_actual_period_end='2020-09-30',report_name=r['fund_name']+'2020年正式年度报告（类别金额交叉引用2022年报历史列）',basis='母基金2020正式年报净资产，类别采用2022年报同日历史资产列')
(B/'jpm_history.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
# Extend only the already documentary-validated first-issuance overrides for the three 2024 legal class additions.
lp=Path('work/mrf_launch_20261110/jpm_launch.json');launch=json.loads(lp.read_text());changes=[]
for l in launch['records']:
 if l['code']not in ['968163','968164','968162']:continue
 evidence=copy.deepcopy(l['year_overrides']['2021'])
 for year in range(2016,2021):
  d=copy.deepcopy(evidence);rr=row(l['fund_id'],year);d['note']='本年完整PRC已发行类别表亦无该新增非对冲人民币法律类别。'+d['note'];d['historical_report_source_url']=rr.get('source_url');d['historical_report_source_pdf']=rr.get('source_pdf');d['historical_class_table_pages']=sorted({c['pdf_page']for c in rr['all_classes']if c.get('pdf_page')});l['year_overrides'][str(year)]=d;changes.append(dict(code=l['code'],year=year,**d))
lp.write_text(json.dumps(launch,ensure_ascii=False,indent=2));(B/'jpm_launch_override_additions.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2))
print('Rows',len(out),'share observations',sum(len(r['mrf_classes'])for r in out),'mother positive',sum(r.get('total_net_assets_native')is not None for r in out),'preinception',sum(r['report_status']=='母基金尚未成立'for r in out))
print('MRF coverage',sum(r['available_mrf_count']for r in out),sum(r['unissued_mrf_count']for r in out),sum(r['missing_mrf_count']for r in out))
print('Mother genuine gaps',[(r['target_year'],r['fund_name'])for r in out if r.get('total_net_assets_native')is None and r['report_status']not in ['母基金尚未成立','成立当年尚无独立财报期末']])
