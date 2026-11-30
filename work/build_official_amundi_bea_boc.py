import datetime
import json
import pathlib
import re

import fitz

ROOT = pathlib.Path('/Users/tianhaotiger/Documents/Codex/2026-11-09/zai/work')
P = ROOT / 'official_sources/amundi_bea_boc'
GROUPS = {g['group_id']: g for g in json.loads((ROOT / 'portfolio_groups.json').read_text())}
FUNDS = {}
URLS = json.loads((P / 'source_manifest.json').read_text())
AMUNDI_IR = 'https://www.amundi.com.hk/dl/doc/periodic-report/HK0000319415/ENG/HKG/RETAIL/20260831'
BEA_IR = URLS['bea_series_interim']
BEA_CAP_IR = URLS['bea_capital_interim']
BOC_AR = URLS['boc_aw_annual']

def fund(group_id, name, monthly_url=None, monthly_date=None):
    record = {'group_id': group_id, 'fund_name': name, 'latest_monthly_date': monthly_date, 'latest_monthly_url': monthly_url,
              'share_classes': [], 'original_updates': [], 'notes': [], 'coverage_date': '2026-11-09'}
    FUNDS[group_id] = record
    return record

def new_class(name, share_currency, hedge, distribution, amount=None, asset_currency=None, date=None, method=None, url=None, page=None, units=None, nav=None):
    return {'share_class_name': name, 'share_currency': share_currency, 'currency_hedged': hedge, 'distribution': distribution,
            'assets_original': amount, 'asset_currency': asset_currency, 'assets_date': date, 'asset_method': method,
            'units_outstanding': units, 'nav_used': nav, 'asset_evidence_url': url, 'asset_evidence_pdf_page': page,
            'issued_evidence_url': url, 'issued_evidence_pdf_page': page, 'issued_evidence_date': date,
            'issued_evidence_type': '财务报告期末流通份额大于零' if units is not None and units > 0 else None,
            'wind_code': None, 'mainland_mrf_status': '新增份额，内地互认待确认', 'notes': []}

def attach_code(row, code):
    row['wind_code'] = code
    row['mainland_mrf_status'] = '原表内地互认份额'

def money(s):
    return float(s.replace(',', '')) if re.search(r'\d', s) else 0.0

amundi = fitz.open(P / 'amundi_interim.pdf')
amundi_pages = {6: [(42, 'Amundi HK - Defensive Balanced Fund')], 7: [(43, 'Amundi HK - Balanced Fund')],
                9: [(14, 'Amundi HK - Growth Fund'), (7, 'Amundi HK - New Generation Asia Pacific Equity Dividend Fund')],
                11: [(25, 'Amundi HK - Disruptive Opportunities Equity Fund')]}
for gid, name in [(42, 'Amundi HK - Defensive Balanced Fund'), (43, 'Amundi HK - Balanced Fund'), (14, 'Amundi HK - Growth Fund'),
                  (7, 'Amundi HK - New Generation Asia Pacific Equity Dividend Fund'), (25, 'Amundi HK - Disruptive Opportunities Equity Fund')]:
    f = fund(gid, name)
    f['financial_report_date'] = '2026-06-30'
    f['financial_report_url'] = AMUNDI_IR
    f['notes'].append('2026年中报提供各类流通份额与保留两位小数的单位净值，缺少各类精确净资产。所列规模为同日units×NAV估算，金额币种为各类单位净值币种。月报只披露全基金规模。')
    f['notes'].append('清单以最新2026-06-30财务报告中正流通份额为底，另核对官网现行零售类别与净值。新增M类别若未获得发行证据，列入original_updates，未计入已发行类别。')
amundi_map = {
    42: {'Classic M RMB (Hedged) Accumulation': '968183.OF', 'Classic M RMB (Hedged) Distribution': '968184.OF', 'Classic M RMB Accumulation': '968185.OF', 'Classic M RMB Distribution': '968186.OF'},
    43: {'Classic M RMB (Hedged) Accumulation': '968187.OF', 'Classic M RMB (Hedged) Distribution': '968188.OF', 'Classic M RMB Accumulation': '968189.OF', 'Classic M RMB Distribution': '968190.OF'},
    14: {'Classic M RMB (Hedged) Accumulation': '968033.OF', 'Classic M RMB (Hedged) Distribution': '968032.OF', 'Classic M RMB Accumulation': '968171.OF', 'Classic M RMB Distribution': '968172.OF'},
    7: {'Classic M RMB (Hedged) Accumulation': '968014.OF', 'Classic M RMB (Hedged) Distribution': '968015.OF'},
    25: {'Classic M RMB (Hedged) Accumulation': '968078.OF', 'Classic M RMB (Hedged) Distribution': '968077.OF', 'Classic M RMB Accumulation': '968173.OF', 'Classic M RMB Distribution': '968174.OF'}
}
for page_no, sections in amundi_pages.items():
    text = amundi[page_no-1].get_text(sort=True)
    gid = sections[0][0]
    for line in text.splitlines():
        if 'New Generation Asia Pacific Equity' in line:
            gid = 7
        if 'Global Bond Income Fund' in line:
            break
        if not re.match(r'^\s*-\s+', line):
            continue
        cells = re.split(r'\s{2,}', re.sub(r'^\s*-\s+', '', line).strip())
        if len(cells) < 5:
            continue
        name, current_units, prior_units, current_nav = cells[:4]
        units = money(current_units)
        nav_match = re.match(r'(US\$|HKD|CNH|CNY|AUD|CAD|EUR|GBP|NZD)\s*([\d.]+)', current_nav)
        if not nav_match or units == 0:
            FUNDS[gid].setdefault('inactive_classes', []).append({'share_class_name': name, 'units_outstanding': units, 'date': '2026-06-30', 'evidence_url': AMUNDI_IR, 'pdf_page': page_no})
            continue
        currency = 'USD' if nav_match[1] == 'US$' else nav_match[1]
        nav = float(nav_match[2])
        row = new_class(name, currency, '(Hedged)' in name, '累积' if 'Accumulation' in name else '分派',
                        units*nav, currency, '2026-06-30', '同日流通份额×披露单位净值（两位小数估算）', AMUNDI_IR, page_no, units, nav)
        row['rounding_note'] = '单位净值保留两位小数，乘积为近似份额净资产。'
        if name in amundi_map[gid]:
            attach_code(row, amundi_map[gid][name])
        FUNDS[gid]['share_classes'].append(row)

for gid in [42,43,14,7,25]:
    matched = {r['wind_code'] for r in FUNDS[gid]['share_classes'] if r['wind_code']}
    for original in GROUPS[gid]['records']:
        if original['code'] not in matched:
            FUNDS[gid]['original_updates'].append({'wind_code': original['code'], 'name': original['name'], 'assets_original': None,
                'reason': '原表成立日在2026-06-30之后。2026-06-30财报未列该新增类别，官网香港零售选择器未覆盖M类别，6月30日规模不适用。',
                'input_inception_date': str(original['values'][5])[:10], 'status': '6月30日尚未成立（原表日期），不适用', 'evidence_url': AMUNDI_IR})

bea_names = {8: 'BEA Union Investment Asian Bond and Currency Fund', 10: 'BEA Union Investment Asia Pacific Multi Income Fund',
             33: 'BEA Union Investment Asian Strategic Bond Fund', 34: 'BEA Union Investment China Bond Selection Fund', 39: 'BEA Union Investment Global Equity Fund'}
bea_fs = {8:'ABC',10:'APM',33:'ASB',34:'CHY',39:'GLE'}
for gid, name in bea_names.items():
    f = fund(gid,name,URLS['bea_fs_'+bea_fs[gid]],'2026-09-30')
    f['financial_report_date'] = '2026-06-30'
    f['financial_report_url'] = BEA_CAP_IR if gid == 39 else BEA_IR
    f['notes'].append('最新2026-09-30月报只列全基金规模。2026-06-30中报按类披露units及单位净值，未逐类直接披露净资产，所列乘积均为近似估算。')

bea_doc = fitz.open(P / 'bea_series_interim.pdf')
for page_no, column_map in [(72,{0:8,2:10,3:34}),(73,{0:33}),(74,{0:8,4:33})]:
    text = bea_doc[page_no-1].get_text(sort=True)
    current_class = None
    current_units = None
    for line in text.splitlines():
        stripped=line.strip()
        if stripped.startswith('Class '):
            current_class=stripped
        elif stripped.startswith('Number of units in issue'):
            current_units = re.split(r'\s{2,}', stripped)[1:]
        elif stripped.startswith('Net asset value per unit as reported') and current_class and current_units:
            navs = re.split(r'\s{2,}', stripped)[1:]
            active_map = column_map
            if page_no == 74:
                active_map = {0:8} if 'Class N' in current_class and len(FUNDS[8]['share_classes']) < 13 else {0:33}
            for col,gid in active_map.items():
                idx=col*2
                if idx >= len(current_units) or idx >= len(navs):
                    continue
                units=money(current_units[idx]); nav=money(navs[idx])
                if units <= 0:
                    continue
                share_currency = 'USD'
                aliases={'US$':'USD','HK$':'HKD','RMB':'CNH','AU$':'AUD','EUR':'EUR','NZ$':'NZD'}
                match=re.search(r'\((US\$|HK\$|RMB|AU\$|EUR|NZ\$)\)',current_class)
                if match:share_currency=aliases[match[1]]
                name=current_class
                row=new_class(name,share_currency,'Hedged' in name,'分派' if 'Distributing' in name else '累积',units*nav,'USD','2026-06-30',
                    '同日units×财报USD单位净值（向下截取两位小数，近似值）',BEA_IR,page_no,units,nav)
                row['rounding_note']='中报注释明确财报单位净值向下截取两位小数，计算结果略低于精确净资产。财报单位净值统一USD，并非各份额交易币种。'
                FUNDS[gid]['share_classes'].append(row)

# Fix the two independent tables on PDF page 74 without relying on repeated class labels.
for gid in [8,33]:
    FUNDS[gid]['share_classes']=[x for x in FUNDS[gid]['share_classes'] if x['share_class_name']!='Class N Distributing']
for gid,units,nav in [(8,126696.72,9.80),(33,2780506.24,9.74)]:
    FUNDS[gid]['share_classes'].append(new_class('Class N Distributing','USD',False,'分派',units*nav,'USD','2026-06-30',
        '同日units×财报USD单位净值（向下截取两位小数，近似值）',BEA_IR,74,units,nav))

bea_code_map={
    8:{('Class A Accumulating (US$)'):'968019.OF','Class A Distributing (US$)':'968016.OF','Class A Accumulating Hedged (RMB)':'968021.OF','Class A Distributing Hedged (RMB)':'968018.OF','Class A Accumulating (RMB)':'968169.OF','Class A Distributing (RMB)':'968170.OF'},
    10:{'Class A Accumulating Hedged (RMB)':'968024.OF'},
    33:{'Class A Accumulating (RMB)':'968130.OF','Class A Accumulating Hedged (RMB)':'968132.OF'},
    34:{'Class A Accumulating Hedged (RMB)':'968142.OF'}
}
for gid,mapping in bea_code_map.items():
    for row in FUNDS[gid]['share_classes']:
        if row['share_class_name'] in mapping:attach_code(row,mapping[row['share_class_name']])

cap = fitz.open(P/'bea_capital_interim.pdf')
text=cap[109].get_text(sort=True)
unit_section=text.split('Number of units outstanding',1)[1].split('Net asset value per unit',1)[0]
nav_section=text.split('Net asset value per unit',1)[1]
global_units={};global_nav={}
for section,out in [(unit_section,global_units),(nav_section,global_nav)]:
    for line in section.splitlines():
        if not re.match(r'^\s*[–−-]\s*Class',line):continue
        cells=re.split(r'\s{2,}',line.strip())
        name=re.sub(r'^\s*[–−-]\s*','',cells[0])
        name=re.sub(r'\s+\(\d\).*$','',name)
        values=cells[1:]
        if len(values)>=12:out[name]=money(values[10])
for name,units in global_units.items():
    if units<=0:continue
    nav=global_nav[name]
    row=new_class(name,{'Class R(2)':'USD','Class R(3)':'CNH'}.get(name,'HKD'),False,'累积',units*nav,'HKD','2026-06-30',
        '同日units×财报HKD单位净值（两位小数估算）',BEA_CAP_IR,110,units,nav)
    if name=='Class R(2)':attach_code(row,'968156.OF')
    if name=='Class R(3)':attach_code(row,'968157.OF')
    FUNDS[39]['share_classes'].append(row)

nav_rows=json.loads((P/'bea_nav_rows.json').read_text())
for gid,name in bea_names.items():
    for tr in [r for r in nav_rows if r[0]==name]:
        category=tr[2].replace('Class ','')
        share_currency=tr[3].split()[0].replace('RMB','CNH')
        hedged='Hedged' in tr[3]
        distribution='分派' if 'Distributing' in category else '累积'
        def comparable(row):
            class_name=row['share_class_name']
            head=re.match(r'Class ([A-Z]+\d*\(?\d*\)?)',class_name)[1]
            tr_head=re.match(r'([A-Z]+\d*\(?\d*\)?)',category)[1]
            return head==tr_head and row['share_currency']==share_currency and row['currency_hedged']==hedged and row['distribution']==distribution
        row=next((r for r in FUNDS[gid]['share_classes'] if comparable(r)),None)
        if row is None:
            row=new_class(tr[2]+' '+tr[3],share_currency,hedged,distribution)
            row['notes'].append('2026-11-05官网日NAV有值，最新中报未有该类份额规模。')
            FUNDS[gid]['share_classes'].append(row)
        row.update({'latest_nav':float(tr[4].replace('$','').replace(',','')),'latest_nav_date':'2026-11-05',
            'issued_evidence_url':'https://www.buim.com/fund-price','issued_evidence_date':'2026-11-05','issued_evidence_type':'官网日NAV有值'})
        if row['assets_original'] is None:
            row['reference_date_status']='当前已发行，6月30日无流通份额证据及规模'
            if gid==10 and 'UA1' in row['share_class_name']:
                row.update({'launch_date':'2026-09-21','reference_date_status':'2026-06-30尚未发行，不适用',
                    'launch_evidence_url':URLS['bea_fs_APM'],'launch_evidence_pdf_page':1,
                    'isin':'HK0001355616' if row['share_currency']=='HKD' else 'HK0001355624'})

FUNDS[34]['original_updates'].append({'wind_code':'968142.OF','name':'东亚联丰中国债券精选基金A-CNY HDG累积','assets_original':0,'asset_currency':'USD','assets_date':'2026-06-30',
    'reason':'中报Class A Accumulating Hedged (RMB)在中国债券精选基金列units及NAV均为横线，表示期末无流通份额。当前官网日NAV仅列4个派息类。原表晨星累积类无本期流通份额。',
    'evidence_url':BEA_IR,'evidence_pdf_page':72,'status':'本期无流通份额，不计已发行在外类别'})

# The BOCHK report prints this landscape table sideways. Native extraction order retains rows.
boc=fitz.open(P/'boc_aw_annual.pdf')
boc_text=boc[154].get_text(sort=False)
parts=re.split(r'– Class (\w+) units\n',boc_text)
aw_meta={5:('BOCHK All Weather China High Yield Bond Fund',1,'boc_fs_china_hy','CNY'),
         13:('BOCHK All Weather Hong Kong Equity Fund',2,'boc_fs_hkaw','HKD'),
         37:('BOCHK All Weather Asian Bond Fund',4,'boc_fs_asian','USD')}
for gid,(name,col,fs,base_currency) in aw_meta.items():
    f=fund(gid,name,URLS[fs],'2026-09-30');f['financial_report_url']=BOC_AR;f['financial_report_date']='2026-06-30'
    f['notes'].append('最新2026-09-30月报仅披露全基金规模。最新2026-06-30年报Note10给各已发行类units与两位小数NAV，规模按同日乘积估算，币种分别跟随各类NAV。官网文件名虽含2014，实际报告封面日期为2026-06-30。')
    for n in range(1,len(parts),2):
        category=parts[n];tokens=parts[n+1].split()
        fields=tokens[:18];section=fields[col*3:col*3+3]
        if len(section)<3 or section[0]=='–':continue
        currency=section[0].replace('RMB','CNY');units=money(section[1]);nav=money(section[2])
        if units<=0:continue
        hedge=category in ({5:['A4','A8'],13:['A3','A7'],37:['A7','C3']}[gid])
        distribution='累积' if gid==13 else '分派'
        if gid==37 and category.startswith('X'):
            distribution='财报类别表未明确派息政策'
        row=new_class('Class '+category+' '+section[0]+(' Hedged' if hedge else ''),currency,hedge,distribution,units*nav,currency,'2026-06-30',
            '同日已发行units×财报NAV（两位小数估算）',BOC_AR,155,units,nav)
        mapping={5:{'A1':'968012.OF'},13:{'A7':'968031.OF'},37:{'A7':'968152.OF','C3':'968154.OF','C4':'968155.OF'}}
        if category in mapping[gid]:attach_code(row,mapping[gid][category])
        f['share_classes'].append(row)

for gid,isin in {42:'HK0000059730',43:'HK0000059771',14:'HK0000059813',25:'HK0000319415'}.items():
    FUNDS[gid]['latest_monthly_date']='2026-09-30'
    FUNDS[gid]['latest_monthly_url']='https://www.amundi.com.hk/dl/doc/monthly-factsheet/'+isin+'/ENG/HKG/RETAIL/AMUNDI/20260930'
FUNDS[7]['notes'].append('未能在当前官网香港零售入口定位本基金的最新月报，6月30日份额清单和规模证据来自官方中报。')

BOCI_AR='https://www.boci-pru.com.hk/Doc/Unit_Trust_Fund_Reports_C/BOCHK_AR.pdf'
GLOBAL_FS='https://www.boci-pru.com.hk/Doc/Unit_Trust_Factsheet_E/BOC-GEQ_FS_E.pdf'
BOCI_NEWS='https://www.boci-pru.com.hk/Doc/invest_insight_E/IFNewsletter_E.pdf'
for gid,name,classes,ev_url,ev_page,ev_date in [
    (9,'BOCHK Global Equity Fund',[('Class A - USD Units','USD',False,'HK0000039765',None),('Class A - RMB Units','CNY',False,'HK0000257680','968022.OF'),('Class A - RMB (Hedged) Units','CNY',True,'HK0001231031','968195.OF')],GLOBAL_FS,1,'2026-09-30'),
    (12,'BOCHK Hong Kong Equity Fund',[('Class A - HKD Units','HKD',False,None,None),('Class A - RMB Units','CNY',False,None,'968030.OF')],BOCI_NEWS,5,'2026-07-31')]:
    f=fund(gid,name,GLOBAL_FS if gid==9 else None,'2026-09-30' if gid==9 else None)
    f['financial_report_date']='2026-03-31';f['financial_report_url']=BOCI_AR
    f['coverage_status']='2026-06-30份额净资产未披露'
    f['notes'].append('官网最新年报截至2026-03-31，中报链接内容仍为2025-09-30，均不满足统一2026-06-30日期。已检得的月报和月度newsletter仅披露全基金规模、各类NAV，没有6月30日各类units或净资产，故所有6月30日规模保留空缺。')
    f['notes'].append('官方月报/说明书为不同币种类别列出独立发行日与ISIN，按实际类别保留。年报非对冲Class A将不同币种合计披露，不能分摊为各币种份额规模。')
    for class_name,currency,hedge,isin,code in classes:
        row=new_class(class_name,currency,hedge,'累积')
        row.update({'isin':isin,'issued_evidence_url':ev_url,'issued_evidence_pdf_page':ev_page,'issued_evidence_date':ev_date,
            'issued_evidence_type':'官网月报/官方月度newsletter列示实际NAV、独立类别和发行日','asset_evidence_url':BOCI_AR,
            'asset_evidence_pdf_page':242 if gid==9 else 239,'assets_date':None,'reference_date_status':'缺少2026-06-30份额规模，保留空缺'})
        if code:attach_code(row,code)
        f['share_classes'].append(row)
        if code:f['original_updates'].append({'wind_code':code,'assets_original':None,'assets_date':None,'reason':'未检得2026-06-30各币种类别单独规模。2026-03-31年报属于异期数据，不采用。','evidence_url':BOCI_AR,'evidence_pdf_page':row['asset_evidence_pdf_page']})

for gid,f in FUNDS.items():
    f['reference_date']='2026-06-30'
    f['issued_classes_with_june30_assets']=sum(r['assets_original'] is not None and r['assets_date']=='2026-06-30' for r in f['share_classes'])
    f['class_count']=len(f['share_classes'])
    f['coverage_status']=f.get('coverage_status','已取得6月30日units及NAV，规模为两位小数NAV乘积估算')

fund_totals={42:(83529511,'USD',AMUNDI_IR,5),43:(285866773,'USD',AMUNDI_IR,5),14:(44735570,'USD',AMUNDI_IR,8),
    7:(19154434,'USD',AMUNDI_IR,8),25:(167285938,'USD',AMUNDI_IR,10),8:(234139078,'USD',BEA_IR,70),
    10:(151912136,'USD',BEA_IR,70),33:(388350972,'USD',BEA_IR,71),34:(11667730,'USD',BEA_IR,70),
    39:(12115546397,'HKD',BEA_CAP_IR,110),5:(217585169,'CNY',BOC_AR,8),13:(149482416,'HKD',BOC_AR,8),37:(873761093,'USD',BOC_AR,8)}
for gid,(amount,currency,url,page) in fund_totals.items():
    f=FUNDS[gid];f.update({'fund_assets_original':amount,'fund_asset_currency':currency,'fund_assets_date':'2026-06-30','fund_assets_evidence_url':url,'fund_assets_evidence_pdf_page':page})
    rows=[r for r in f['share_classes'] if r['assets_original'] is not None]
    if all(r['asset_currency']==currency for r in rows):
        estimate=sum(r['assets_original'] for r in rows)
        bound=sum(r['units_outstanding'] for r in rows)*(.01 if gid in [8,10,33,34] else .005)
        f['reconciliation']={'share_estimates_sum':estimate,'fund_assets_exact':amount,'residual':amount-estimate,
            'nav_rounding_maximum_bound':bound,'within_rounding_bound':abs(amount-estimate)<=bound}

output={'funds':[FUNDS[gid] for gid in sorted(FUNDS)],'query_date':'2026-11-09','reference_date':'2026-06-30','source_scope':'基金管理人官网及其官网原文PDF','notes':['所有选用规模日期均为2026-06-30。缺失值保留null。人民币汇率由主任务统一处理。','本组规模均由当日units与官方保留两位小数NAV相乘估算，不能视作直接披露的精确净资产。BEA除环球股票为HKD会计单位净值外，其余为USD会计单位净值，已与交易币种区分。']}
(ROOT/'official_amundi_bea_boc.json').write_text(json.dumps(output,ensure_ascii=False,indent=2))
print(json.dumps({g:{'fund':f['fund_name'],'shares':len(f['share_classes']),'codes':[r['wind_code'] for r in f['share_classes'] if r['wind_code']]} for g,f in FUNDS.items()},ensure_ascii=False,indent=2))
