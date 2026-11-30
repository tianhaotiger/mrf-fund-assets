import json,pathlib,fitz,re,copy
B=pathlib.Path('work/mrf_launch_20261110');S=B/'sources/amundi_bea_boc'
H=json.load(open('work/mrf_history_20261110/amundi_history.json'))
MAN={r['ID']:r for r in json.load(open(S/'downloads_manifest.json'))}
def source(key,page,quote=None):
 if key in MAN:
  r=MAN[key];url=r['url'];file=r['file'];title=r['TITLE'];stype='披露平台保存的管理人原文PDF'
 elif key in ['amundi_def_hsbc_launch','amundi_bal_hsbc_launch']:
  r=json.load(open(S/(key+'_source.json')));url=r['source_url'];file=str((S/(key+'.pdf')).resolve());title=r['document_name'];stype='内地销售银行提供的管理人原文PDF'
 else:
  url=f'https://pdf.dfcfw.com/pdf/H2_{key}_1.pdf';file=str((S/(key+'.pdf')).resolve());title=key;stype='披露平台保存的管理人原文PDF'
 return {'source_url':url,'source_page':page,'source_file':file,'source_title':title,'source_type':stype,**({'quote':quote}if quote else{})}
# Approval date, license, and original filing evidence. These are fund-level mainland registration dates.
APP={
'FS00009SFB':('2024-06-28','[2024]1004','AN202501071641832535',2),
'FS0000CMDU':('2021-04-30','[2021]1565','AN202308251595848662',2),
'FSHKG05HDB':('2017-12-21','[2017]2363','AN202106181498484090',2),
'FS0000D18L':('2021-04-30','[2021]1569','AN202407311638500236',2),
'FSHKG05HDE':('2018-05-03','[2018]778','AN202106181498484023',2),
'FSUSA0BBON':('2025-09-01','[2025]1923','amundi_bal_hsbc_launch',2),
'FSUSA09JE7':('2017-12-22','[2017]2372','AN202501071641832533',2),
'FS00009JKU':('2018-02-22','[2018]342','AN201812241279166300',1),
'FS0000D311':('2020-02-03','[2020]203','AN202007091390506107',2),
'FSUSA0BBOM':('2025-09-01','[2025]1922','amundi_def_hsbc_launch',2),
'FSUSA0BBOO':('2018-05-17','[2018]826','AN201811091241765466',2),
'FS0000ABUM':('2016-02-18','[2016]288','AN201608150017101265',2),
'FS0000ABUL':('2018-04-22','[2018]743','AN202003051375890076',2),
'FS0000AFJQ':('2017-06-28','[2017]1055','AN201802060013002035',2),
'FS0000CFSJ':('2021-04-30','[2021]1568','AN202111231530650898',2),
}
LAUNCH={}
def add(codes,date,key,page,quote):
 for code in codes:LAUNCH[code]=(date,key,page,quote)
add(['968156'],'2025-01-10','AN202501071641832535',3,'R(2)类别美元：2025年1月10日')
add(['968157'],'2024-12-09','AN202501071641832535',3,'R(3)类别人民币：2024年12月9日')
add(['968152'],'2023-08-30','AN202308251595848662',3,'本基金在内地公开销售的开始日期为2023年8月30日，首次仅发售A7类。')
add(['968022'],'2021-06-21','AN202106181498484090',2,'本基金在内地公开销售的开始日期为2021年6月21日。')
add(['968195'],'2025-12-31','AN202512241807207387',1,'本基金将于2025年12月31日发行A类－人民币(对冲)基金份额，在内地公开销售。')
add(['968130'],'2024-08-05','AN202407311638500236',3,'A类别人民币(累积)：2024年8月5日。')
add(['968132'],'2021-11-26','AN202407311638500236',3,'A类别人民币(对冲)(累积)：2021年11月26日。')
add(['968030'],'2021-06-21','AN202106181498484023',2,'本基金在内地公开销售的开始日期为2021年6月21日。')
add(['968187','968188','968189','968190'],'2025-11-14','amundi_bal_hsbc_launch',3,'本基金在内地公开销售的开始日期为2025年11月14日。四类代码与类别在PDF2。')
add(['968169','968170'],'2025-01-10','AN202501071641832533',3,'A类别人民币(分派)、A类别人民币(累积)：2025年1月10日。')
add(['968018','968021'],'2018-03-28','AN202501071641832533',3,'A类别人民币(对冲)(分派)、A类别人民币(对冲)(累积)：2018年3月28日。')
add(['968016','968019'],'2018-05-14','AN202501071641832533',3,'A类别(分派)、A类别(累积)：2018年5月14日。')
add(['968024'],'2018-12-27','AN201812241279166300',2,'本基金在内地公开销售的开始日期为2018年12月27日，类别为A人民币对冲累积。')
add(['968173','968174'],'2025-04-10','AN202504101653977312',1,'自2025年4月10日起新增M人民币-累算及M人民币-分派类别在内地销售，代码968173、968174。')
add(['968078','968077'],'2020-07-08','AN202007091390506107',2,'本基金在内地公开销售的开始日期为2020年7月8日，发售两类M人民币对冲累算/分派。')
add(['968183','968184','968185','968186'],'2025-11-14','amundi_def_hsbc_launch',3,'本基金在内地公开销售的开始日期为2025年11月14日。四类代码与类别在PDF2。')
add(['968171','968172'],'2025-04-10','AN202504101653977311',1,'自2025年4月10日起新增M人民币-累算及M人民币-分派类别在内地销售，代码968171、968172。')
add(['968033','968032'],'2018-11-14','AN201811091241765466',2,'本基金在内地公开销售的开始日期为2018年11月14日，发售两类M人民币对冲累算/分派。')
add(['968012'],'2016-08-17','AN201608150017101265',2,'本基金在内地公开销售的开始日期为2016年08月17日，A1人民币类。')
add(['968031'],'2019-11-27','AN202003051375890076',2,'本基金在内地公开销售的开始日期为2019年11月27日，A7人民币-H类。')
add(['968014','968015'],'2017-12-18','AN201802060013002035',2,'本基金在内地公开销售的开始日期为2017年12月18日，发售M人民币对冲累算/分派两类。')
add(['968142'],'2021-11-26','AN202111231530650898',3,'本基金在内地公开销售的开始日期为2021年11月26日，A人民币对冲累积。')
records=[]
for fund in H['funds']:
 fid=fund['fund_id'];ad,license,akey,apage=APP[fid];app=source(akey,apage)
 for c in fund['mrf_classes_input']:
  code=c['code'];r={'fund_id':fid,'fund_name':fund['fund_name'],'sec_id':c['sec_id'],'code':code,'isin':c['isin'],'share_name':c['name'],'approval_date':ad,'approval_license':'证监许可'+license+'号','approval_scope':'基金层面的内地互认注册，不等同于各份额内地首售日','approval_source_url':app['source_url'],'approval_source_page':apage,'approval_evidence':app,'year_overrides':{}}
  if code in LAUNCH:
   dt,key,pg,quote=LAUNCH[code];e=source(key,pg,quote)
   r.update({'mainland_launch_date':dt,'date_kind':'exact_mainland_launch','zero_before_date':dt,'zero_before_date_inclusive':False,'source_url':e['source_url'],'source_page':pg,'source_file':e['source_file'],'evidence_note':quote,'launch_evidence':e,'latest_launch_bound':None})
  else:
   # Exact mainland first sale remains unverified. January10 official sales notice is a proven latest bound.
   hk_issue={'968154':'2024-12-20','968155':'2024-09-23'}[code]
   e=source('AN202501101641880395',1,'自2025年1月10日起中银基金直销柜台面向机构投资者销售，名单明确列968154与968155。新增渠道日只证明届时已售，不作为首次内地发售日。')
   issue={'source_url':'https://pdf.dfcfw.com/pdf/H2_AN202510311772520324_1.pdf','source_page':29,'source_file':str(pathlib.Path('work/mrf_reports_20261110/sources/amundi_bea_boc/boc_aw_annual2025_mirror.pdf').resolve()),'quote':f'2025年6月30日年度报告附注1列本类别首次发行{hk_issue}。'}
   r.update({'mainland_launch_date':None,'date_kind':'already_selling_bound','zero_before_date':ad,'zero_before_date_inclusive':False,'source_url':e['source_url'],'source_page':1,'source_file':e['source_file'],'evidence_note':e['quote']+'未用香港类别运营日或晨星首次净值日替代内地首售日。','launch_evidence':e,'latest_launch_bound':'2025-01-10','latest_launch_bound_inclusive':True,'hk_class_first_issuance_date':hk_issue,'hk_class_issuance_evidence':issue,'launch_uncertainty_interval':{'not_before':hk_issue,'not_after':'2025-01-10','note':'前界由类别尚未发行确定，后界为官方内地实际销售渠道公告，均不宣称精确内地首售日。'}})
   for y in [2021,2022,2023]:r['year_overrides'][str(y)]={'zero_balance_confirmed':True,'note':'官方年度报告明确该类别至2024年才首次发行，2021—2023期末不可能已有该类别流通资产，境内统计0。','source_url':issue['source_url'],'source_page':29}
   r['year_overrides']['2024']={'force_missing':True,'note':'香港类2024已发行且有余额，但截至2024-12-31是否已在内地首售尚未取得证据，官方可证明的已售上界为2025-01-10。不能以香港类成立/首次净值日替代内地首售日，2024境内采用值仍待核。','source_url':e['source_url'],'source_page':1}
  # Explicit pre-sale zeros follow selected actual report period, including BOCI's September reporting.
  for report in fund['reports']:
   y=str(report['target_year']);period=report['period_end'];old=next(x for x in report['mrf_classes']if x['sec_id']==c['sec_id'])
   if r.get('mainland_launch_date') and period<r['mainland_launch_date']:
    r['year_overrides'][y]={'zero_balance_confirmed':True,'note':f'所选财报期末{period}早于该份额内地首售{r["mainland_launch_date"]}，境内MRF采用值0，原报告香港类别资产保留在原报列。','source_url':r['source_url'],'source_page':r['source_page'],'raw_historical_assets_native':old.get('assets_native'),'raw_historical_asset_currency':old.get('asset_currency')}
   elif code in ['968022','968030'] and old.get('assets_native') is None:
    r['year_overrides'][y]={'force_missing':True,'note':f'本类别已于2021-06-21内地首售，{period}在首售之后。原报告A类合并币种披露，人民币单独规模未知，不能按上市前规则填0。','source_url':report['report_url'],'source_page':old.get('source_pdf_page')}
   elif old.get('assets_native')==0 and old.get('units')==0:
    r['year_overrides'][y]={'zero_balance_confirmed':True,'note':'已内地首售，所选期末财报明确该类别流通单位为0，境内统计仍为0。','source_url':report['report_url'],'source_page':old.get('source_pdf_page')}
  r['morningstar_inception_date_not_used_as_mainland_launch']=c.get('inception_date')
  records.append(r)
for r in records:
 r['page']=r['source_page']
 r['approval_page']=r['approval_source_page']
 for o in r['year_overrides'].values():o['page']=o.get('source_page')
assert len(records)==38 and len({r['sec_id']for r in records})==38
# QA: verify every exact source and date against the retained native original, independent of Morningstar inception.
for r in records:
 a=r['approval_evidence'];d=fitz.open(a['source_file']);t=re.sub(r'\s+','',d[a['source_page']-1].get_text());date=r['approval_date'];native=f'{int(date[:4])}年{int(date[5:7])}月{int(date[8:])}日';assert native in t,(r['code'],'approval',native)
 if r['date_kind']=='exact_mainland_launch':
  e=r['launch_evidence'];d=fitz.open(e['source_file']);t=re.sub(r'\s+','',d[e['source_page']-1].get_text());date=r['mainland_launch_date'];native=f'{int(date[:4])}年{int(date[5:7])}月{int(date[8:])}日';assert native in t or (r['code']=='968012'and'2016年08月17日'in t),(r['code'],'launch',native)
counts={'funds':15,'share_classes':38,'approval_dates_verified':38,'exact_mainland_launch_dates':sum(r['date_kind']=='exact_mainland_launch'for r in records),'already_selling_bounds':sum(r['date_kind']=='already_selling_bound'for r in records),'old_positive_to_zero':0,'old_null_not_issued_to_zero':0,'old_missing_after_mainland_launch_retained':0,'old_positive_force_missing':0,'old_explicit_zero_reconfirmed':0}
by={(f['fund_id'],r['target_year'],c['sec_id']):c for f in H['funds']for r in f['reports']for c in r['mrf_classes']}
for r in records:
 for y,o in r['year_overrides'].items():
  old=by[(r['fund_id'],int(y),r['sec_id'])];v=old.get('assets_native')
  if o.get('zero_balance_confirmed'):
   if v is not None and v>0:counts['old_positive_to_zero']+=1
   elif v is None and old.get('not_issued'):counts['old_null_not_issued_to_zero']+=1
   elif v==0:counts['old_explicit_zero_reconfirmed']+=1
  elif o.get('force_missing'):
   if v is None:counts['old_missing_after_mainland_launch_retained']+=1
   elif v>0:counts['old_positive_force_missing']+=1
out={'query_date':'2026-11-10','status':'completed_with_two_bounded_launch_dates','records':records,'qa_summary':counts,'notes':['内地首售日期以管理人/内地代理发售或新增类别原公告核实。未将香港成立日、晨星inception或首个实际净值日充当内地上市日。','36份额为明确内地首售日，BOCHK亚洲债C3/C4仅证明2025-01-10已销售，不能假造更早的精确日。','zero_before_date为排他上界。已售上界只能用于证明从该上界之后已经上市，不能据此推断上界以前均未上市。','year_overrides只提出本组2021—2025历史数据修订，原历史JSON和工作簿均未修改。']}
(B/'amundi_launch.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(counts)
