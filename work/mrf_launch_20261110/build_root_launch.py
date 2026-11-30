import json
from pathlib import Path

BASE=Path(__file__).resolve().parent
TASK=json.loads((BASE.parent/'mrf_reports_20261110/root_task.json').read_text())
SOURCES={r['name']:r for r in json.loads((BASE/'root_sources.json').read_text())}
records=[]


def add(fund,c,approval,launch,source,page,note,**extra):
    records.append({'fund_id':fund['fund_id'],'sec_id':c['sec_id'],'code':c['code'],'name':c['name'],
                    'approval_date':approval,'mainland_launch_date':launch,
                    'zero_before_date':launch or approval,
                    'date_kind':'exact_mainland_launch' if launch else 'already_selling_bound',
                    'source_url':source,'page':page,'evidence_note':note,'year_overrides':{},**extra})


for fund in TASK:
    for c in fund['mrf_classes']:
        fid=fund['fund_id']
        if fid=='FS0000D17Z':
            add(fund,c,'2021-02-25','2021-05-17','https://www.efunds.com.hk/aboutus/content/117.html',None,
                '管理人2021-05-17新闻稿明确当日在内地正式开售，首发三类为美元、人民币、人民币对冲。2025-01-02恢复申购公告另确认注册2021-02-25及首售2021-05-17。',
                approval_source_url='https://cdn.efunds.com.cn/owch/data/bulletin/20250102/关于易方达精选策略系列-易方达(香港)精选债券基金恢复内地申购业务的公告.pdf')
        elif fid=='FS0000E1M6':
            usd=c['code'] in ['968149','968150']
            source=SOURCES['gaoteng_usd_launch_2021' if usd else 'gaoteng_launch_2021']['url']
            add(fund,c,'2021-04-30','2021-08-12' if usd else '2021-07-26',source,'2–3',
                '内地代理中欧官网原发售公告明确人民币四类2021-07-26已公开销售，美元累积及派息两类2021-08-12开始销售，代码968149/968150另列。注册文号以原发售公告[2021]1566号为准，部分后续恢复公告写1556号。')
        elif fid=='FS0000CK75':
            if c['code']=='968056':
                add(fund,c,'2019-04-12','2019-08-22',SOURCES['haitong_launch_2019']['url'],2,
                    '原发售公告PDF2明确注册2019-04-12，H人民币968056于2019-08-22在内地公开销售。')
            elif c['code']=='968112':
                add(fund,c,'2019-04-12','2021-03-29',SOURCES['haitong_newclasses_2021']['url'],1,
                    '内地代理建行官网2021-03-26增加份额公告PDF1明确H人民币对冲2021-03-29在内地公开发售。母基金2019-04-12注册。')
            else:
                add(fund,c,'2019-04-12',None,SOURCES['haitong_newclasses_2021']['url'],'1–2',
                    '2021-03-26公告H美元发售日待另行公告，精确首售日暂未取得。2022年报PDF18明确H类只适用于中国内地投资者，PDF53比较列2021-12-31 H美元已持有资产76美元，故可证不晚于该日已有内地份额。本次各历史期末从2021-12-31起均晚于该已销售证据上界。',
                    latest_launch_bound='2021-12-31',bound_source_url='https://e.ccb.com/chn/attachDir/2023/04/2023042716123432051.pdf',bound_page='18、53')
        elif fid=='FS0000D6WK':
            add(fund,c,'2026-07-29','2026-10-20',SOURCES['efund_equity_launch_2026']['url'],'2–3',
                '2026年10月原发售公告PDF2明确注册2026-07-29及首次发售仅M人民币累积968233，PDF3明确内地公开销售开始日2026-10-20。本次2021—2025及2026-06-30均在首售前，境内MRF统计为0。')
        elif fid=='FS0000D4JG':
            add(fund,c,'2021-04-30','2021-10-18',SOURCES['ubs_launch_2021']['url'],2,
                '天弘作为内地代理的原发售公告PDF2明确M人民币-acc代码968151，2021-04-30注册、2021-10-18内地公开销售。')

assert len(records)==14 and len({r['sec_id'] for r in records})==14
(BASE/'root_launch.json').write_text(json.dumps({'query_date':'2026-11-10','records':records},ensure_ascii=False,indent=2)+'\n')
print('Saved14share classes with mainland date evidence')
