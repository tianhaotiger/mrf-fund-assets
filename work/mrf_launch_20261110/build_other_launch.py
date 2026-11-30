import json
from pathlib import Path
B=Path('work/mrf_launch_20261110')
tasks=json.loads(Path('work/mrf_reports_20261110/other_task.json').read_text())
records=[]

def url(stem,folder=None):
    folder=folder or B/'sources/other'
    return json.loads((Path(folder)/f'{stem}.meta.json').read_text())['url']

def make(c,approval,launch,source,page,note,kind='exact_mainland_launch',bound=None):
    return dict(fund_id=c['fund_id'],sec_id=c['sec_id'],code=c['code'],name=c['name'],approval_date=approval,
                mainland_launch_date=launch,latest_launch_bound=bound,zero_before_date=launch or approval,
                date_kind=kind,source_url=source,page=page,evidence_note=note,
                review_prior_not_issued=False,year_overrides={})

for f in tasks:
  for c in f['mrf_classes']:
    code=c['code']; fid=f['fund_id']
    if fid=='FS0000HK4V':
      r=make(c,'2026-02-25','2026-05-11',url('chinaamc_rmbig_launch'),'2–3','原发售公告PDF2注册，PDF2–3逐类代码，PDF3明确2026-05-11首售。本组包括968207美元，不能以晨星首个净值2026-06-04代替法定首售。')
    elif fid=='FS0000CIIX':
      usd=code=='968068'
      r=make(c,'2019-11-12','2020-06-18' if usd else '2020-05-06',url('high_usdlaunch' if usd else 'high_launch'),'2' if usd else '2–3','原发售公告逐类列码并明确首售。美元2020-06-18，四种人民币类别2020-05-06。晨星美元2024-09-27为首个实际净值，不能用其将2021–2023认定未内地发售。')
      if usd:
        r['review_prior_not_issued']=True
        for y in ['2021','2022']:
          r['year_overrides'][y]=dict(force_missing=True,note='已于2020-06-18在内地发售。既往旧年报未列该类及晨星晚起始日期只能说明金额证据不足，不能确认期末零余额。',source_url=r['source_url'],page='2')
        r['year_overrides']['2023']=dict(zero_balance_confirmed=True,note='2024年度份额变动表P累积美元As at 1 January 2024为横线，明确2023年末无在外份额。虽已内地发售，该年度可按真实零余额归零。',source_url=url('vphigh_annual2024'),page='22')
    elif fid=='FS0000E6PF':
      r=make(c,'2021-02-24','2021-07-09','https://www.cgbchina.com.cn/noticeNewDetail.gsp?id=2388409','银行官网转载原发售公告印刷页1–2','正式销售机构官网完整转载发售公告，三类968114/968115/968116均2021-07-09首售。原华夏官网招募书PDF7另核注册为2021-02-24，[2021]556号。')
      r['approval_source_url']=url('chinaamc_alloc_prospectus')
      if code=='968114':
        r['review_prior_not_issued']=True
        r['year_overrides']['2021']=dict(force_missing=True,note='R人民币于2021-07-09已可在内地销售。晨星首个净值2022-04-22及2022年报仅列其他非零类别不足以确认2021年末该类未发行或零余额。',source_url=r['source_url'],page='原发售公告印刷页1–2')
    elif fid=='FSUSA08DY0':
      if code=='968042': stem='classic_usdlaunch'; launch='2020-06-18'; page='2'
      elif code=='968043': stem='classic_hkdlaunch'; launch='2021-07-23'; page='2'
      else: stem='classic_launch2019'; launch='2019-03-18'; page='2–3'
      r=make(c,'2018-12-06',launch,url(stem),page,'内地代理天弘原发售公告分别确认人民币首售2019-03-18、美元2020-06-18、港元2021-07-23。不得以晨星首个实际NAV代替法定内地首售。')
      if code=='968042':
        r['review_prior_not_issued']=True
        r['year_overrides']['2021']=dict(zero_balance_confirmed=True,note='2023年报中2022年度P Units美元变动表As at 1 January 2022为横线，明确2021年末该类无在外份额。',source_url=url('vpclassic_2023','work/mrf_history_20261110/sources/other'),page='26')
      elif code=='968043':
        r['review_prior_not_issued']=True
        for y in ['2021','2022','2023']:
          r['year_overrides'][y]=dict(force_missing=True,note='港元P类2021-07-23已在内地发售。旧报告未列该类及晨星2025年首净值仅支持金额待核，不能确认历史零余额。',source_url=r['source_url'],page='2')
        r['year_overrides']['2024']=dict(zero_balance_confirmed=True,note='2025年报P Units港元变动表As at 1 January 2025为横线，明确2024年末无在外份额。',source_url=url('vpclassic_annual2025','work/mrf_reports_20261110/sources/other'),page='19')
    elif fid=='FS0000DHNC':
      r=make(c,'2026-07-27','2026-09-30',url('vpasian_launch','work/official_sources/other'),'2–3','原发售公告PDF2注册并列出四类968243–968246，PDF3明确2026-09-30内地首售。')
    elif fid=='FS0000CGXP':
      r=make(c,'2023-08-01','2023-11-22',url('csop_launch_original'),'2–3','华泰资管官网原发售公告，PDF2注册及M代码968153，PDF3首售2023-11-22。2023年报所述份额issued2023-11-23与内地法定首售日期分别保留。')
    elif fid=='FSHKG05H9Y':
      r=make(c,'2018-04-23','2018-07-30','https://www.ccb.com/cn/fund/news/upload/20180726_1532571999/20180726102630673645.pdf','2','建行官网原发售公告PDF2第1、5、6、8项明确注册2018-04-23、当前仅M人民币对冲968029在内地发售及首售2018-07-30。原PDF通过联网检索读取，本地TLS下载失败。')
    elif fid=='FS0000H77Z':
      r=make(c,'2026-02-25','2026-08-10',url('fidelity_launch'),'2–3','富达官网原发售公告PDF2明确注册，首发只包括R人民币968209及R人民币对冲968212，PDF3明确2026-08-10首售。另有官方2026-07-29新闻稿相互印证。')
    elif fid=='FS0000DUNA':
      if code in ['968121','968122']:
        launch='2021-07-05'; stem='income_launch2021'; folder=None
      elif code=='968123':
        launch='2021-07-06'; stem='income_usdlaunch2021'; folder=None
      else:
        launch='2026-09-29'; stem='income_agent_launch2026'; folder='work/mrf_dates_20261110/sources/other'
      r=make(c,'2021-02-24',launch,url(stem,folder),'2–3','原发售公告明确2X累积及2XB累积2021-07-05、2XG累积美元对冲2021-07-06，四种派息类别968191–968194于2026-09-29新增内地发售。晨星较晚的起始净值日不改变原发售日期。')
    elif fid=='FS0000IR58':
      r=make(c,'2026-02-25','2026-08-18',url('taiping_launch_republication'),'2','2026-08-12原发售公告PDF2第1、5、6、8项明确注册、R人民币968222及2026-08-18内地首售。公开披露平台转载的原文本，与兴业官网招募书注册日期相互核对。')
      r['source_host_note']='公告原文本，东方财富披露平台副本，代理官网公开列表访问见既存招募书取证记录'
    elif fid=='FSHKG05HFI':
      if code=='968007':
        r=make(c,'2015-12-18','2016-02-29','https://fund.ccb.com/cn/fund/news/upload/20160914_1473816696/2016914085026450580.pdf','2','建行官网原发售公告PDF2第1、5、6、8项明确注册2015-12-18 [2015]2959号、目前内地仅M人民币对冲968007发售及2016-02-29内地首售。原PDF通过联网检索读取，本地TLS下载失败。')
        r['approval_source_url']='https://www.ccb.com/cn/public/20160121_1453358339/20160226104930508148.pdf'
      else:
        r=make(c,'2015-12-18',None,'https://ccb.com/chn/attachDir/2026/04/2026043015563919988.pdf','1','建行官网2026-04-30产品资料概要第1页脚注明A累积收益份额尚未在内地发售，具体发售时间另行公告。香港A类已有NAV与资产不能代替其内地发售状态。截至该日以前内地统计贡献0，2026-06-30上市状态待核。','approval_only')
        r['zero_through_date']='2026-04-30';r['not_yet_selling_as_of']='2026-04-30';r['review_prior_not_issued']=True
        r['year_overrides']['2026']=dict(force_missing=True,note='2026-04-30仍未内地发售，未取得6月30日前新增发售或此后仍未发售证据，2026年中内地统计贡献应待核，不能直接沿用全球A类金额。',source_url=r['source_url'],page='1')
        r['local_copy']='work/mrf_launch_20261110/sources/other/hang_ce_kfs202604_republication.pdf'
    elif fid=='FS0000FHCG':
      r=make(c,'2021-04-30','2021-09-29',url('cisi_launch'),'2–3','兴证全球基金官网原发售公告PDF2注册2021-04-30 [2021]1567号及M人民币968148，PDF3内地首售2021-09-29。')
    elif fid=='FS0000CR48':
      r=make(c,'2019-11-12','2020-04-09',url('bosera_launch'),'原DOC重要提示第1、5、6、8项','博时官网原发售公告列明四种PRC A人民币/A美元/I人民币/I美元及代码968057–968060，统一首售2020-04-09。2021–2025 PRC美元金额缺口均在内地首售之后，不能归为首售前0，也不能用非PRC美元替代。')
    elif fid=='FSUSA09OW3':
      r=make(c,'2016-02-17',None,'https://fund.ccb.com/cn/fund/news/upload/20170410_1491806690/20170410144548040129.pdf','1','建行官网2017-04-10发布的2017-04-07单位净值公告原PDF逐项列明968009及净值9.9900，确认本类不晚于2017-04-07已内地销售。准确首售日仍待原公告。2021–2025真零余额另有报告证据，保留。','already_selling_bound','2017-04-07')
      r['approval_source_url']='https://www.ccb.com/chn/attachDir/2024/11/2024112514310624864.pdf'
    elif fid=='FSUSA0B1PF':
      r=make(c,'2015-12-18','2016-01-04',url('zeal_launch'),'2','天弘原发售公告PDF2明确人民币对冲代码968006及2016-01-04内地首售。2024同日NAV缺口在内地首售之后，不能置0。')
      r['code']='968006';r['input_code']=None
    else: raise AssertionError(fid)
    records.append(r)
assert len(records)==41
assert len({r['sec_id'] for r in records})==41
(B/'other_launch.json').write_text(json.dumps(dict(query_date='2026-11-10',records=records),ensure_ascii=False,indent=2))
print(len(records),'records',sum(len(r['year_overrides']) for r in records),'year overrides')
print({k:sum(r['date_kind']==k for r in records) for k in sorted(set(r['date_kind'] for r in records))})
