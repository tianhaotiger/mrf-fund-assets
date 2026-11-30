import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
WORK = ROOT.parents[1]
GROUPS = {g['group_id']: g for g in json.loads((WORK / 'portfolio_groups.json').read_text())}
DATE = '2026-06-30'
funds = []

def source(key):
    return json.loads((ROOT / (key + '.meta.json')).read_text())['url']

def page_text(key, page):
    text = (ROOT / (key + '.txt')).read_text()
    parts = re.split(r'=== PDF PAGE (\d+) ===', text)
    return next(parts[i + 1] for i in range(1, len(parts), 2) if int(parts[i]) == page)

def share(name, currency, amount, asset_currency, key, page, units=None, nav=None, method='财报直接披露', status='报告期有在外份额', code=None):
    return dict(share_class=name, share_currency=currency, hedged=('hedged' in name.lower() and 'unhedged' not in name.lower()) or '对冲' in name, distribution='派息' if any(t in name.lower() for t in ['mdis','distribution','dist','dis ']) else '累积', share_assets_native=amount, asset_currency=asset_currency, assets_date=DATE if amount is not None else None, method=method, units=units, nav_per_unit=nav, issued_status=status, issuance_evidence_url=source(key), issuance_evidence_pdf_page=page, issuance_evidence_date=DATE, assets_source_url=source(key) if amount is not None else None, assets_source_pdf_page=page if amount is not None else None, original_wind_code=code, mrf_status='原表内地互认份额' if code else '待确认', notes='NAV及份额数采用财报显示精度，乘积为近似份额净资产。' if '×' in method else '')

def add_fund(group_id, monthly_key, shares, report_key, notes='', total=None, total_ccy=None):
    group = GROUPS[group_id]
    original_updates = []
    for record in group['records']:
        matches = [s for s in shares if s.get('original_wind_code') == record['code']]
        if matches:
            original_updates.append(dict(code=record['code'], name=record['name'], **matches[0]))
        else:
            original_updates.append(dict(code=record['code'], name=record['name'], share_assets_native=None, asset_currency=None, assets_date=None, issued_status='630中报未列示该精确份额，不能认定为零', mrf_status='原表内地互认份额', assets_source_url=None, notes='保留原表份额，尚缺2026-06-30发行/净资产证据。'))
    item = dict(group_id=group_id, fund_name=group['names'][0], latest_monthly_date='2026-09-30', latest_monthly_url=source(monthly_key), report_date=DATE, report_url=source(report_key), share_classes=shares, original_updates=original_updates, fund_total_native=total, fund_total_currency=total_ccy, notes=notes)
    funds.append(item)
    return item

# CCB. The RMB class has no outstanding units in the interim report.
cc = [share('HKD Class','HKD',59184003,'HKD','ccb_interim',4,8065085,7.34), share('RMB Class','CNY',0,'CNY','ccb_interim',4,0,None,status='报告期无在外份额',code='968009.OF')]
f = add_fund(3,'ccb_monthly_page',cc,'ccb_interim','RMB Class在2025年底及2026-06-30均无在外份额。HKD为630唯一正份额类。',59184003,'HKD')
f['latest_monthly_date'] = '2026-10-30'

# Value Partners. The statements give units and class-currency NAV, rather than class total assets.
vp_mapping = {
 16:{'P Units RMB Hedged':'968041.OF','P Units RMB Unhedged':'968040.OF','P Units HKD':'968043.OF','P Units USD':'968042.OF'},
 22:{'Class P MDis RMB':'968065.OF','Class P MDis RMB Hedged':'968066.OF','Class P Acc RMB':'968064.OF','Class P Acc RMB Hedged':'968067.OF','Class P Acc USD':'968068.OF'},
 49:{},
}
vp_specs = [(16,'vpclassic_interim','vpclassic_monthly_sep',1166465708),(22,'vphigh_interim','vphigh_monthly',1852878525),(49,'vpasian_interim','vpasian_monthly',899898934)]
for gid,key,monthly,total in vp_specs:
    rows = json.loads((ROOT / (key + '_classes.json')).read_text())
    shares = []
    for row in rows:
        name = row['name'].lstrip('– ').strip()
        ccy = row['currency'] or 'USD'
        amount = row['units'] * row['nav'] if row['nav'] is not None else 0
        shares.append(share(name, 'CNY' if ccy == 'RMB' else ccy, amount, 'CNY' if ccy == 'RMB' else ccy, key, row['pdf_page'], row['units'], row['nav'], method='同日NAV×财报在外份额', status='报告期有在外份额' if row['units'] else '报告期无在外份额', code=vp_mapping[gid].get(name)))
    item=add_fund(gid,monthly,shares,key,'使用630财报同日NAV×在外份额计算。630后NAV表的同ISIN换币报价未重复作为独立份额。',total,'USD')
    if gid==49:
        item['notes']+=' 原表四个P类由官方内地代理发售公告证明2026-09-30开始公开销售，9月招募说明书第160页明确P类仅供内地投资者且不在香港发售，因此630不适用。'
        for update in item['original_updates']:
            update.update(issued_status='2026-06-30后发行，报告期规模不适用',launch_date='2026-09-30',issuance_evidence_url=source('vpasian_launch'),issuance_evidence_pdf_page=3,issuance_evidence_date='2026-09-24',notes='官方内地代理天弘发售公告第2页列明四个P类及代码，第3页明确2026-09-30开始销售。9月招募说明书第160页明确P类仅供内地投资者且不在香港发售。')

# ChinaAMC direct class totals from the performance tables.
def china_classes(gid,key,page,monthly,total,asset_ccy,mapping):
    text = page_text(key,page).split('As at 30 June 2026',1)[1].split('As at 31 December',1)[0]
    pattern = r'-\s*(Class.*?)\s+(USD|RMB|HKD)\s+([\d.]+)\s+(USD|RMB)\s+([\d,]+)'
    classes=[]
    for m in re.finditer(pattern,text):
        name = re.sub(r'\s+',' ',m.group(1)).strip()
        ccy = 'CNY' if m.group(2) == 'RMB' else m.group(2)
        classes.append(share(name,ccy,int(m.group(5).replace(',','')),'CNY' if m.group(4)=='RMB' else m.group(4),key,page,nav=float(m.group(3)),code=mapping.get(name)))
    item=add_fund(gid,monthly,classes,key,'财报明确列示份额净资产币种，与份额计价币种分别保存。',total,asset_ccy)
    item['class_sum_native']=sum(s['share_assets_native'] for s in classes)
    item['reconciliation_difference']=item['class_sum_native']-total

china_classes(29,'chinaamc_alloc_interim',12,'chinaamc_alloc_monthly',1772967855,'USD',{'Class R USD':'968116.OF','Class R RMB':'968114.OF','Class R RMB (Hedged)':'968115.OF'})
china_classes(44,'chinaamc_rmbig_interim',57,'chinaamc_rmbig_monthly',1706294177,'CNY',{'Class RA-ACC-RMB':'968202.OF','Class RA-ACC-USD (Hedged)':'968208.OF','Class RI-ACC-RMB':'968200.OF','Class RA-ACC-USD':'968207.OF'})

# GaoTeng. All class assets in the table are USD, including RMB share classes.
text=page_text('gaoteng_interim',13).split('Net assets attributable to unitholders (USD)',1)[1].split('Number of units',1)[0]
classes=[]
mapping={'RMB Class M (accumulation)':'968124.OF','RMB Class M - Hedged (accumulation)':'968126.OF','USD Class M (accumulation)':'968149.OF'}
for line in text.splitlines():
    m=re.match(r'\s*((?:HKD|USD|CNH|RMB) Class .+?)\s{2,}([\d,]+|-)\s+',line)
    if m:
        name=m.group(1).strip();amount=0 if m.group(2)=='-' else int(m.group(2).replace(',',''));ccy='CNH' if name.startswith('RMB') else name[:3]
        classes.append(share(name,ccy,amount,'USD','gaoteng_interim',13,status='报告期有在外份额' if amount else '报告期无在外份额',code=mapping.get(name)))
item=add_fund(32,'gaoteng_monthly',classes,'gaoteng_interim','630份额净资产表明确以USD列示。M类派息及2个原表M类分红份额未在中报份额表列示，保留缺口。',995753920,'USD')
item['class_sum_native']=sum(s['share_assets_native'] for s in classes)
item['reconciliation_difference']=item['class_sum_native']-995753920

# CISI. Total net asset value per class is reported in HKD.
text=page_text('cisi_interim',12).split('As at 30 June 2026',1)[1].split('As at 31 December',1)[0]
classes=[]
for m in re.finditer(r'(Class [A-Z] \((HKD|USD|RMB)\))\s+(?:HK|US|RMB)\$([\d.]+)\s+([\d,]+)',text):
    classes.append(share(m.group(1),'CNY' if m.group(2)=='RMB' else m.group(2),int(m.group(4).replace(',','')),'HKD','cisi_interim',12,nav=float(m.group(3)),code='968148.OF' if m.group(1)=='Class M (RMB)' else None))
item=add_fund(35,'cisi_monthly',classes,'cisi_interim','各份额净资产表统一以HKD列示。',216024920,'HKD')
item['class_sum_native']=sum(s['share_assets_native'] for s in classes)
item['reconciliation_difference']=item['class_sum_native']-216024920

# Fidelity. Only A/B/C HKD classes existed at the reporting date. R classes launched in August.
classes=[share('Class A HKD','HKD',40166.887*135.74,'HKD','fid_interim',271,40166.887,135.74,method='同日NAV×财报在外份额'),share('Class B HKD','HKD',122083851.598*15.64,'HKD','fid_interim',271,122083851.598,15.64,method='同日NAV×财报在外份额'),share('Class C HKD','HKD',3887.385*10.47,'HKD','fid_interim',271,3887.385,10.47,method='同日NAV×财报在外份额')]
item=add_fund(45,'fid_monthly',classes,'fid_interim','630中报第271页只有A/B/C港元类。官网9月R类月报第2页明确两R人民币类推出日2026-08-10。',1915806000,'HKD')
for update in item['original_updates']:
    update.update(issued_status='2026-06-30后发行，报告期规模不适用',launch_date='2026-08-10',issuance_evidence_url=source('fid_monthly'),issuance_evidence_pdf_page=2,notes='官网9月月报明确推出日，报告期尚未发行。')

# Income Partners. Note 5 gives NAV in RMB for every class, and note 4 gives matching units.
unit_text=page_text('income_interim',17)+page_text('income_interim',18)
unit_map={}
for line in unit_text.splitlines():
    m=re.match(r'\s*(Class .*?Units)\s{2,}(.*)',line)
    if m:
        numbers=re.findall(r'(?<!\w)(?:\(?[\d,]+\)?|-)(?!\w)',m.group(2))
        if len(numbers)>=4:
            last=numbers[-1];unit_map[m.group(1).strip()]=0 if last=='-' else int(last.strip('()').replace(',',''))
nav_text=page_text('income_interim',21)
classes=[]
for line in nav_text.splitlines():
    m=re.match(r'\s*(Class .*?Units)\s{2,}([\d.]+|-)\s+',line)
    if m:
        name=m.group(1).replace('(Accumulation)Units','(Accumulation) Units').strip();nav=None if m.group(2)=='-' else float(m.group(2));units=unit_map.get(name)
        if units is None:
            units=unit_map.get(name.replace('(Accumulation) Units','(Accumulation)Units'))
        ccy=next((c for c in ['USD','HKD','RMB','AUD','SGD','EUR','CNH'] if c in name),'CNY');ccy='CNH' if ccy=='CNH' else 'CNY' if ccy=='RMB' else ccy
        code={'Class 2X CNH (Accumulation) Units':'968121.OF','Class 2XB RMB (Accumulation) Units':'968122.OF'}.get(name)
        amount=round(units*nav,8) if units is not None and nav is not None else 0 if units==0 else None
        row=share(name,ccy,amount,'CNY','income_interim',21,units,nav,method='同日人民币NAV×财报在外份额',status='报告期有在外份额' if units else '报告期无在外份额',code=code)
        row['issuance_evidence_pdf_page']=17 if name in page_text('income_interim',17) else 18
        row['notes']='财报第21页为所有份额的人民币NAV，第22页另列份额币种NAV。此处采用第21页×第17-18页在外份额，结果为近似人民币净资产。'
        classes.append(row)
item=add_fund(31,'income_monthly',classes,'income_interim','采用财报同日人民币NAV和份额数计算，不把USD等份额的人民币NAV再次按外币换算。',831036603,'CNY')
item['class_sum_native']=sum(s['share_assets_native'] or 0 for s in classes)
item['reconciliation_difference']=item['class_sum_native']-831036603

# Bosera. The interim report gives rounded units/NAV. The PRC I RMB and S RMB classes are explicitly empty.
classes=[]
for name,currency,units,nav,code in [('Class A USD','USD',200,7.88,None),('Class I USD','USD',780429,8.13,None),('PRC Class A RMB','CNY',27113,0.74,'968057.OF'),('Class S USD','USD',854686,9.45,None),('PRC Class I RMB','CNY',0,None,'968059.OF'),('Class S RMB','CNY',0,None,None)]:
    row=share(name,currency,round(units*nav,8) if nav is not None else 0,currency,'bosera_interim',5 if units else 7 if name.startswith('PRC') else 8,units,nav,method='同日NAV×财报在外份额',status='报告期有在外份额' if units else '报告期无在外份额',code=code)
    classes.append(row)
add_fund(20,'bosera_monthly',classes,'bosera_interim','PRC I RMB在630份额变动表明确为零，9月月报亦明确2025年8月已全部赎回且无新增申购。PRC美元及对冲类未在630表列示，不能认定为零。',14431311,'USD')

# CSOP. The performance table expressly reports every class total in USD.
classes=[]
for name,currency,amount,units,nav,code in [
    ('Class A HKD','HKD',3148678,2071646,11.92,None),
    ('Class I HKD','HKD',7389983,4764406,12.17,None),
    ('Class AD HKD','HKD',446726,356953,9.82,None),
    ('Class A USD','USD',1195934,101768,11.75,None),
    ('Class I USD','USD',16793422,1397997,12.01,None),
    ('Class AD USD','USD',26841784,2745398,9.78,None),
    ('Class A RMB','CNY',414269,233326,12.06,None),
    ('Class I RMB','CNY',3995098,2195369,12.36,None),
    ('Class M RMB','CNY',499442890,323022934,10.50,'968153.OF'),
    ('Class AD RMB','CNY',5522,4011,9.35,None),
]:
    row=share(name,currency,amount,'USD','csop_interim',17,units,nav,code=code)
    row['distribution']='派息' if ' AD ' in name else '累积'
    row['issuance_evidence_pdf_page']=4
    row['notes']='财报第17页的总资产净值栏目明确统一为美元。第4-5页给出份额数及份额币种NAV。'
    classes.append(row)
item=add_fund(38,'csop_monthly',classes,'csop_interim','官方境内代理华泰资管提供中报原文。财报第17页所有份额总净资产均为USD，已与份额计价币种分列。',559674306,'USD')
item['class_sum_native']=sum(s['share_assets_native'] for s in classes)
item['reconciliation_difference']=item['class_sum_native']-559674306

out=dict(as_of=DATE, query_date='2026-11-09', funds=sorted(funds,key=lambda f:f['group_id']))
(WORK/'official_other.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(json.dumps([{'group_id':f['group_id'],'classes':len(f['share_classes']),'original_filled':sum(u.get('share_assets_native') is not None for u in f['original_updates']),'reconciliation_difference':f.get('reconciliation_difference')} for f in out['funds']],ensure_ascii=False))
