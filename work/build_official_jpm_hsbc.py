import json,re
from pathlib import Path

ROOT=Path('work/official_sources/jpm_hsbc')
TARGET='2026-06-30'
GROUPS=json.loads(Path('work/portfolio_groups.json').read_text())
IDS=[1,4,15,17,18,21,23,26,27,28,40,41,46]
JPM_REPORT='https://am.jpmorgan.com/content/dam/jpm-am-aem/asiapacific/hk/en/regulatory/semi-annual-report/sfin_jf.pdf'
SAR_REPORT='https://am.jpmorgan.com/content/dam/jpm-am-aem/asiapacific/hk/en/regulatory/annual-report/afin_jfsarhkf.pdf'
CIT_REPORT='https://www.assetmanagement.hsbc.com.hk/api/v1/download/document/hk0000886041/hk/en/annual%20report'
IFT_REPORT='https://www.assetmanagement.hsbc.com.hk/api/v1/download/document/hk0000349503/hk/en/semi%20annual%20report'
FACTBASE='https://am.jpmorgan.com/content/dam/jpm-am-aem/asiapacific/hk/en/literature/fact-sheet/'
FACTS={1:FACTBASE+'jpmorgan_asian_total_return_bond_e.pdf',4:FACTBASE+'jpmorgan_pacific_securities_e.pdf',17:FACTBASE+'jpmorgan_asia_equity_dividend_e.pdf',18:FACTBASE+'jpmorgan_global_bond_e.pdf',21:FACTBASE+'jpmorgan_pacific_tech_e.pdf',23:FACTBASE+'jpmorgan_asia_growth_e.pdf',40:FACTBASE+'sarhkf.pdf',46:FACTBASE+'jpmorgan_asia_equity_high_income_e.pdf'}
JPM_NAMES={1:'JPMorgan Asian Total Return Bond Fund',4:'JPMorgan Pacific Securities Fund',17:'JPMorgan Asia Equity Dividend Fund',18:'JPMorgan Global Bond Fund',21:'JPMorgan Pacific Technology Fund',23:'JPMorgan Asia Growth Fund',40:'JPMorgan SAR Hong Kong Fund',46:'JPMorgan Asia Equity High Income Fund'}
data=json.loads((ROOT/'jpm_parsed_classes.json').read_text())+json.loads((ROOT/'hsbc_cit_parsed_classes.json').read_text())+json.loads((ROOT/'hsbc_ift_parsed_classes.json').read_text())
# The unusually wrapped headers on this one report page require explicit transcription.
highincome_names=['AUD Class (acc)','AUD Hedged Class (mth)','CAD Hedged Class (mth)','GBP Hedged Class (mth)','HKD Class (mth)','RMB Hedged Class (icn)','RMB Hedged Class (mth)','USD Class (acc)','USD Class (mth)','USD Class I2 (acc)']
for row,name in zip([r for r in data if r['group_id']==46],highincome_names):
    row['class_name']=name
sar=[('Class A (acc) - HKD','HKD',133916507,1880556.274,15),('Class B (acc) - HKD','HKD',2518758405,28211298.018,15),('Class D (acc) - HKD','HKD',9220,776.490,15),('Class PRC (acc) - RMB','CNY',8232705,817420.110,15),('Class PRC (acc) - RMB (hedged)','CNY',23023214,2068535.670,15),('Class PRC (acc) - USD','USD',1220482,128526.620,16)]
for name,cur,amt,units,page in sar:
    data.append({'group_id':40,'fund_name':JPM_NAMES[40],'class_name':name,'asset_currency':cur,'assets_original':amt,'assets_date':TARGET,'units_outstanding':units,'pdf_page':page,'printed_page':page-2,'assets_method':'年报直接披露，各类按Trust Deed计算的资产净值'})

nav_funds={f['id']:f for f in json.loads((ROOT/'hsbc_nav_api.json').read_text())['funds']}
HSBC_FUNDS={15:'FS0000BOCN',26:'FS0000D067',27:'FS0000DDWS',28:'FS0000DDWQ',41:'FS0000E82B'}
for gid,fid in HSBC_FUNDS.items():
    FACTS[gid]='https://www.assetmanagement.hsbc.com.hk/api/v1/download/document/'+nav_funds[fid]['shareClasses'][0]['isin'].lower()+'/hk/en/factsheet'
FACTS[41]='https://www.assetmanagement.hsbc.com.hk/api/v1/download/document/hk0000469194/hk/en/factsheet'

def attrs(name,gid):
    if gid in HSBC_FUNDS:
        n=name.replace('Class','').strip()
        m=re.search(r'(AM3H|AM3O|BM3H|BM3O|AM2|BM2|IM2|ID2|ZD2|BCH|BCO|AC|BC|IC)\s*[–-]\s*([A-Z]{3})',n)
        if not m:
            raise ValueError((gid,name))
        cls,cur=m.groups()
        return {'class_label':cls,'share_currency':'CNY' if cur=='RMB' else cur,'hedged':True if cls.endswith('H') else ('对冲属性需核实' if cls.endswith('O') else False),'distribution':'累积' if cls.endswith('C') or cls in ['BCO','BCH'] else '派息（具体频率依条款）','signature':cls+cur}
    cur=re.search(r'\b(AUD|CAD|GBP|HKD|NZD|CNY|RMB|USD|EUR|SGD)\b',name).group(1)
    cur='RMB' if cur=='CNY' else cur
    distribution=re.search(r'\((acc|mth|icn|icp|san|div)\)',name).group(1)
    label='PRC' if 'PRC' in name else ''
    if gid==40 and not label:
        label=re.search(r'Class ([ABD])',name).group(1)
    if not label:
        m=re.search(r'Class (X|C|I2|Digital)\b',name)
        label=m.group(1) if m else ''
    hedge='hedged' in name.lower()
    return {'class_label':label,'share_currency':'CNY' if cur=='RMB' else cur,'hedged':hedge,'distribution':{'acc':'累积','mth':'每月派息','icn':'icn每月派息','icp':'icp派息','san':'半年派息','div':'派息'}[distribution],'signature':label+cur+str(hedge)+distribution}

def original_attrs(record,gid):
    name=record['name']
    if gid in HSBC_FUNDS:
        m=re.search(r'(BCO|BCH|BC|BM3O|BM3H|BM2)[- ]',name)
        cur='RMB' if record['currency']=='CNY' else record['currency']
        return m.group(1)+cur
    cur='RMB' if record['currency']=='CNY' else record['currency']
    hedge='对冲' in name or 'HDG' in name
    dist='icn' if 'icn' in name else ('mth' if '派息' in name else 'acc')
    return 'PRC'+cur+str(hedge)+dist

funds=[]
updates=[]
for group in GROUPS:
    gid=group['group_id']
    if gid not in IDS:
        continue
    source=SAR_REPORT if gid==40 else (IFT_REPORT if gid in [27,28] else CIT_REPORT if gid in HSBC_FUNDS else JPM_REPORT)
    existing={original_attrs(r,gid):r for r in group['records']}
    seen=set()
    classes=[]
    for row in [r for r in data if r['group_id']==gid]:
        a=attrs(row['class_name'],gid)
        original=existing.get(a['signature'])
        if original:
            seen.add(original['code'])
        page=row.get('pdf_page') or row['units_pdf_page']
        is_target=row['assets_date']==TARGET
        record={
            'share_class_name':row['fund_name']+' - '+row['class_name'],
            'class_name':row['class_name'],**{k:v for k,v in a.items() if k!='signature'},
            'wind_code':original['code'] if original else None,
            'original_name':original['name'] if original else None,
            'morningstar_id':original.get('morningstar_id') if original else None,
            'mutual_recognition_status':'原表互认' if original else '待确认',
            'mutual_recognition_evidence_url':'https://cifm.com/fund/'+original['code'].split('.')[0]+'/' if original and gid not in HSBC_FUNDS else None,
            'issued_evidence_url':source,'issued_evidence_pdf_page':page,
            'issued_evidence_date':row['assets_date'],
            'issue_status_at_target':'已发行' if is_target else '此前财报已发行，6/30存续及单位数未披露',
            'assets_original':row['assets_original'] if is_target else None,
            'asset_currency':row['asset_currency'],
            'assets_date':TARGET if is_target else None,
            'assets_source_url':source if is_target else None,
            'assets_source_pdf_page':page if is_target else None,
            'assets_method':row.get('assets_method','财报直接披露') if is_target else None,
            'target_date_gap':None if is_target else '未取得2026-06-30同日份额净资产或同日份额数，其他日期财报只用于已发行类别证据',
            'historical_assets_original':row['assets_original'],'historical_asset_currency':row['asset_currency'],'historical_assets_date':row['assets_date'],
            'historical_assets_method':row.get('assets_method','财报直接披露'),
            'historical_units_outstanding':row.get('units_outstanding'),
            'historical_nav_presentation_currency':row.get('nav_per_unit_presentation_currency'),
        }
        if gid in HSBC_FUNDS:
            nav=next((n for n in nav_funds[HSBC_FUNDS[gid]]['shareClasses'] if n['name'].replace(' ','')==a['signature'][:len(a['class_label'])]+'-'+('RMB' if a['share_currency']=='CNY' else a['share_currency'])),None)
            if nav:
                record.update({'isin':nav['isin'],'official_nav_page_url':'https://www.assetmanagement.hsbc.com.hk/en/individual-investor/fund-centre/'+nav['isin'].lower(),'current_nav_name':nav['name']})
        classes.append(record)
        if original and is_target:
            updates.append({'group_id':gid,'code':original['code'],'assets_original':row['assets_original'],'asset_currency':row['asset_currency'],'assets_date':TARGET,'source_url':source,'pdf_page':page,'method':record['assets_method']})
    for original in group['records']:
        if original['code'] in seen:
            continue
        signature=original_attrs(original,gid)
        cur='RMB' if original['currency']=='CNY' else original['currency']
        h='对冲' in original['name'] or 'HDG' in original['name']
        d='icn' if 'icn' in original['name'] else ('mth' if '派息' in original['name'] else 'acc')
        cls='PRC '+cur+(' Hedged' if h else '')+' Class ('+d+')'
        issued_url='https://cifm.com/fund/'+original['code'].split('.')[0]+'/'
        classes.append({'share_class_name':JPM_NAMES.get(gid,group['names'][0])+' - '+cls,'class_name':cls,'class_label':'PRC','share_currency':original['currency'],'hedged':h,'distribution':{'acc':'累积','mth':'每月派息','icn':'icn每月派息'}[d],'wind_code':original['code'],'original_name':original['name'],'morningstar_id':original.get('morningstar_id'),'mutual_recognition_status':'原表互认','issued_evidence_url':issued_url,'issued_evidence_date':original['values'][5][:10],'issue_status_at_target':'原表成立日早于或等于6/30，官网产品页确认类别存在','assets_original':None,'asset_currency':original.get('native_currency',original['currency']),'assets_date':None,'assets_source_url':None,'assets_source_pdf_page':None,'assets_method':None,'target_date_gap':'未取得2026-06-30同日份额净资产或同日份额数。该类别在2026-03-31财报中未列示，保留原表身份并以官网产品页作现存类别证据。'})
    fund_name=JPM_NAMES.get(gid,next(r['fund_name'] for r in data if r['group_id']==gid))
    if gid in HSBC_FUNDS:
        signatures={attrs(c['class_name'],gid)['signature'] for c in classes}
        for nav in nav_funds[HSBC_FUNDS[gid]]['shareClasses']:
            a=attrs('Class '+nav['name'],gid)
            if a['signature'] in signatures:
                continue
            source_url='https://www.assetmanagement.hsbc.com.hk/en/individual-investor/fund-centre/'+nav['isin'].lower()
            nav_data={v['columnId']:v.get('value') for v in nav['data']}
            classes.append({'share_class_name':fund_name+' - '+nav['name'],'class_name':'Class '+nav['name'],**{k:v for k,v in a.items() if k!='signature'},'wind_code':None,'original_name':None,'mutual_recognition_status':'待确认','isin':nav['isin'],'issued_evidence_url':source_url,'issued_evidence_date':nav_data.get('PriceDate','').strip(),'issue_status_at_target':'查询日官网有非零NAV，6/30是否已发行待核','assets_original':None,'asset_currency':None,'assets_date':None,'assets_source_url':None,'assets_source_pdf_page':None,'assets_method':None,'target_date_gap':'该类未出现在2026-01-31正份额清单，官网查询日有NAV，未取得6/30发行及资产数据','current_nav_observation':nav_data.get('Nav','').strip()})
    funds.append({'group_id':gid,'fund_name':fund_name,'target_date':TARGET,'latest_monthly_date':'2026-09-30','latest_monthly_url':FACTS[gid],'share_classes':classes,'inventory_count':len(classes),'target_assets_count':sum(r['assets_original'] is not None for r in classes),'inventory_basis':'官方最近可查财报期末正份额/正资产类别与原表销售类别合并。财报之后全部类别变化尚未获得全量验证。','notes':'份额币种与资产报告币种独立记录。只有2026-06-30同日资产列为选用规模，其他日期数据仅在历史证据字段保留。'})

output={'target_date':TARGET,'query_date':'2026-11-09','funds':funds,'original_updates':updates,'notes':['JPMorgan Unit Trust Range最近已取得财报为2026-03-31中报。HSBC Collective Investment Trust为2026-03-31年报。HSBC Investment Funds Trust为2026-01-31中报。这三类报告的资产数均未选用于6/30。','HSBC官网AUM接口reportingDate=2026-06-30实测仍返回2026-11-06最新值，不作为历史6/30数据。']}
Path('work/official_jpm_hsbc.json').write_text(json.dumps(output,ensure_ascii=False,indent=2))
print('funds',len(funds),'classes',sum(len(f['share_classes']) for f in funds),'original',sum(bool(r['wind_code']) for f in funds for r in f['share_classes']),'target_values',sum(f['target_assets_count'] for f in funds))
print([(f['group_id'],f['inventory_count'],f['target_assets_count']) for f in funds])
