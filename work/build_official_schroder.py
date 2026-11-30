import json,re
from pathlib import Path

SOURCE='https://www.fund001.com/webimages/upload2012/2026/03/02/173704352_542_ba5512ac-5be7-31df-bac4-4dee4c0ba6dc.pdf'
PRODUCT='https://www.fund001.com/include/360014/xgproductdtfundsy.shtml'
PROSPECTUS='https://www.fund001.com/webimages/upload2012/2026/07/24/140604954_542_8333c8d3-5a8d-3206-9cd8-f21684fd8111.pdf'
names=[
('HKD Class A Accumulation',837484.89,31),('HKD Class A Distribution',53369673.26,31),('HKD Class C Accumulation',162558.36,31),
('HKD Class C Distribution',981443.31,32),('USD Class A Accumulation',2538869.55,32),('USD Class A Distribution',64382310.13,32),
('USD Class C Accumulation',1881585.66,33),('USD Class C Distribution',2750306.50,33),('USD Class I Accumulation',26302,33),
('USD Class I Distribution',255813.16,34),('AUD Hedged Class A Distribution',33301411.31,34),('AUD Hedged Class C Distribution',203805.77,34),
('RMB Hedged Class A Distribution',23240717.36,35),('RMB Hedged Class C Distribution',1114.68,35),('RMB Class M Accumulation',123903.90,35),
('RMB Class M Distribution',634523.84,36),('RMB Hedged Class M Accumulation',1071264.41,36),('RMB Hedged Class M Distribution',92687.69,36),
('GBP Hedged Class A Accumulation',27279.19,37),('GBP Hedged Class A Distribution',2301873.71,37),('HKD Class X Accumulation',67.62,37),
('HKD Class X Distribution',6798.06,38),('USD Class X Accumulation',68.14,38),('USD Class X Distribution',73785.08,38)]
codes={'RMB Class M Accumulation':'968165.OF','RMB Class M Distribution':'968166.OF','RMB Hedged Class M Accumulation':'968013.OF','RMB Hedged Class M Distribution':'968167.OF'}
group=next(g for g in json.loads(Path('work/portfolio_groups.json').read_text()) if g['group_id']==6)
originals={r['code']:r for r in group['records']}
classes=[]
for name,units,page in names:
    code=codes.get(name)
    cur=name.split()[0]
    label=re.search(r'Class ([ACIMX])',name).group(1)
    original=originals.get(code)
    classes.append({'share_class_name':'Schroder Asian Asset Income Fund - '+name,'class_name':name,'class_label':label,'share_currency':'CNY' if cur=='RMB' else cur,'hedged':'Hedged' in name,'distribution':'累积' if 'Accumulation' in name else '每月派息','wind_code':code,'original_name':original['name'] if original else None,'morningstar_id':original.get('morningstar_id') if original else None,'mutual_recognition_status':'原表互认' if code else '待确认','mutual_recognition_evidence_url':PRODUCT if code else None,'issued_evidence_url':SOURCE,'issued_evidence_pdf_page':page,'issued_evidence_date':'2025-12-31','issue_status_at_target':'2025-12-31正份额已发行；6/30存续及单位数未披露','historical_units_outstanding':units,'assets_original':None,'asset_currency':None,'assets_date':None,'assets_source_url':None,'assets_source_pdf_page':None,'assets_method':None,'target_date_gap':'尚未取得2026-06-30年度报告或同日份额规模；2025-12-31中报仅用于发行证据，不选用其资产值','source_publisher':'Schroder Investment Management (Hong Kong) Limited','source_host':'交银施罗德基金管理有限公司内地代理人官网'})
fund={'group_id':6,'fund_name':'Schroder Asian Asset Income Fund','target_date':'2026-06-30','latest_monthly_date':'2026-09-30','latest_monthly_url':'https://api.schroders.com/document-store/HKUT-Asian-Asset-Income-Fund-A-Acc-FMR-HKEN.pdf','share_classes':classes,'inventory_count':len(classes),'target_assets_count':0,'inventory_basis':'截至2025-12-31官网中报正份额24类。新授权类别没有发行证据时不并入已发行列表。','authorized_unverified_classes':['M USD Accumulation','M USD Distribution'],'authorized_unverified_evidence_url':PROSPECTUS,'post_target_offering_classes':[{'class_name':name,'offering_start_date':'2026-07-06','issue_status_at_target':'6/30未发行，期后开售','actual_issue_status_at_query':'未取得正NAV或正份额证据，实际发行待核','source_url':'https://api.schroders.com/document-store/HKUT-Asian-Asset-Income-Fund-PKFSAPAC-HKEN.pdf','source_pdf_page':9,'printed_page':2} for name in ['V HKD Accumulation','V HKD Distribution','V USD Accumulation','V USD Distribution']],'notes':'官方内地代理人披露页/list/755/1.shtml已核查至2026-11-03公告，未检得2026年度报告。2026-07香港产品资料概要明确V类别发售期从2026-07-06起，因此6/30未发行。M美元两类在内地补充说明书出现，未见中报正份额。'}
Path('work/official_schroder.json').write_text(json.dumps({'query_date':'2026-11-09','target_date':'2026-06-30','funds':[fund],'original_updates':[]},ensure_ascii=False,indent=2))
print('classes',len(classes),'original',sum(bool(c['wind_code']) for c in classes),'target values',0)
