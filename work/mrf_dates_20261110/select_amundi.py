import copy,json,pathlib,fitz
ROOT=pathlib.Path('work/mrf_dates_20261110')
OLD=json.load(open('work/mrf_reports_20261110/amundi_bea_boc_results.json'))
OLD_FUNDS={f['fund_id']:f for f in OLD['funds']}
ORIG={f['group_id']:f for f in json.load(open('work/official_amundi_bea_boc.json'))['funds']}
CHINESE_URL='https://www.bochkam.com/attachment/Annual_Report_2014_c.pdf'
CHINESE_FILE=str((ROOT/'sources/amundi_bea_boc/boc_annual2026_c.pdf').resolve())
BOCI_URL='https://www.boci-pru.com.hk/Doc/Unit_Trust_Fund_Reports_C/BOCHK_AR.pdf'
BOCI_FILE=str(pathlib.Path('work/mrf_reports_20261110/sources/amundi_bea_boc/boc_invest_annual.pdf').resolve())
FUNDS=[]

def finish(report):
    classes=report['mrf_classes']
    available=[c for c in classes if c.get('assets_native') is not None]
    totals={}
    for c in available:
        currency=c['asset_currency']
        totals[currency]=totals.get(currency,0)+c['assets_native']
    complete=len(available)==len(classes)
    one_currency=len(totals)==1
    subtotal=next(iter(totals.values())) if one_currency else None
    subtotal_currency=next(iter(totals)) if one_currency else None
    report.update({'mrf_values_available':len(available),'mrf_values_missing':len(classes)-len(available),'mrf_classes_not_applicable':0,'mrf_coverage_status':'完整' if complete else ('部分' if available else '缺失'),'mrf_sum_native_by_currency':totals,'mrf_available_subtotal_native':subtotal,'mrf_available_subtotal_currency':subtotal_currency,'mrf_sum_native':subtotal,'mrf_sum_currency':subtotal_currency,'mrf_sum_is_partial':bool(available) and not complete,'mrf_complete_sum_native':subtotal if complete else None})
    if available and not complete:
        report['mrf_sum_note']='仅已取得份额的部分小计，缺失类别金额未计入，不能视作全部MRF份额合计。'
    elif not available:
        report['mrf_sum_note']='MRF份额规模未取得，空白不代表零。'
    for c in classes:
        if c.get('assets_native') is not None:
            c['assets_date']=report['period_end']
        c['source_url']=c.get('source_url') or report.get('report_url')
        c['basis']=report.get('basis')
    report['report_period_end']=report.get('period_end')
    return report

for source in OLD['funds']:
    fid=source['fund_id']
    fund={k:copy.deepcopy(v) for k,v in source.items() if k!='reports'}
    fund['reports']=[]
    if fid not in ['FS0000CMDU','FS0000ABUM','FS0000ABUL','FSHKG05HDB','FSHKG05HDE']:
        for target,period_key in [('2025-12-31','annual_2025'),('2026-06-30','interim_2026')]:
            report=copy.deepcopy(next(r for r in source['reports'] if r['period_key']==period_key))
            assert report['period_end']==target
            report.update({'target_period':target,'selection_reason':'精确命中','original_period_key':report['period_key']})
            fund['reports'].append(finish(report))
    elif fid in ['FS0000CMDU','FS0000ABUM','FS0000ABUL']:
        report=copy.deepcopy(next(r for r in source['reports'] if r['period_end']=='2025-12-31'))
        report.update({'target_period':'2025-12-31','selection_reason':'精确命中','original_period_key':report['period_key']})
        report['selection_note']='实际期末2025-12-31的中期报告，直接作为2025年末观察，不再按报告发布年分配。'
        fund['reports'].append(finish(report))
        gid={'FS0000CMDU':37,'FS0000ABUM':5,'FS0000ABUL':13}[fid]
        total=ORIG[gid]['fund_assets_original'];currency=ORIG[gid]['fund_asset_currency']
        report={'target_period':'2026-06-30','selection_reason':'精确命中','period_key':'annual_2026','original_period_key':'annual_2026','report_name':'中银香港盈荟系列2026年度报告','actual_report_title':'年度報告 中銀香港盈薈系列 2026年6月30日','period_end':'2026-06-30','report_url':CHINESE_URL,'report_file':CHINESE_FILE,'report_currency':currency,'total_net_assets_native':total,'total_net_assets_currency':currency,'total_source_pdf_page':9,'basis':'基金定期报告净资产口径','mrf_classes':[],'notes':[]}
        direct={'968012':88428606,'968031':11525866,'968152':128900756}
        candidates={'968154':3056704882,'968155':1224532472}
        for inp in source['mrf_classes_input']:
            code=inp['code']
            c=copy.deepcopy(next(c for c in source['reports'][0]['mrf_classes'] if c['code']==code))
            c.update({'assets_date':'2026-06-30','asset_currency':'CNY','source_url':CHINESE_URL,'basis':report['basis']})
            if code in direct:
                c.update({'assets_native':direct[code],'method':'报告末尾业绩统计表直接披露逐类净资产','source_pdf_page':297,'is_approximate':False,'units':None,'unit_nav':None,'unit_nav_currency':None})
            else:
                x=next(c for c in ORIG[gid]['share_classes'] if c.get('wind_code')==code+'.OF')
                c.update({'assets_native':x['assets_original'],'method':'同日已发行单位数×财报单位NAV（近似）','source_pdf_page':151,'units':x['units_outstanding'],'unit_nav':x['nav_used'],'unit_nav_currency':'CNY','nav_precision_decimals':2,'is_approximate':True,'nav_display_precision_bound_native':x['units_outstanding']*.005,'candidate_direct_assets_native':candidates[code],'candidate_direct_asset_currency':'CNY','candidate_direct_source_pdf_page':300,'candidate_direct_source_printed_date':'2025-06-30（与下一行重复，日期存疑）','candidate_direct_used':False,'source_quality_note':'年度报告PDF300的C3/C4当前行日期印为2025，下一行也为2025。管理人中英版本一致。选定金额取PDF151明确2026-06-30的单位数与NAV，候选直接额留作复核。'})
            report['mrf_classes'].append(c)
        report['reconciliation']={'status':'直接值/同日近似值混合，逐类保留方法','reason':'A7直接值的日期明确。C3/C4尾部统计日期误注，改用同日明确单位数×两位NAV近似，不将疑义日期行作精确值。跨币种全部类别仍未硬相加。'} if gid==37 else {'status':'直接披露','reason':'总净资产及MRF类别资产均为2026-06-30原报告披露。'}
        if gid==37:
            report['notes'].append('三类MRF数据齐全，但C3/C4为近似值，尾部候选直接值因行日期错误未选用。')
        fund['reports'].append(finish(report))
    else:
        # BOCI has March31 annual and September30 interim. No exact Dec31 official class assets found.
        report={'target_period':'2025-12-31','selection_reason':'缺失','period_key':'2025_year_end_missing','period_end':None,'report_name':None,'actual_report_title':None,'report_url':None,'report_file':None,'report_currency':None,'total_net_assets_native':None,'total_net_assets_currency':None,'total_source_pdf_page':None,'basis':None,'mrf_classes':[],'notes':['未取得2025-12-31同日官方定期报告或MRF类别净资产资料。年结3月、中报9月的异期报告不用于2025年末替代。'],'reference_available_periods':['2025-09-30','2026-03-31']}
        for inp in source['mrf_classes_input']:
            report['mrf_classes'].append({'sec_id':inp['sec_id'],'isin':inp['isin'],'code':inp['code'],'morningstar_name':inp['name'],'report_class_name':inp['english_name'],'share_currency':inp['currency'],'assets_native':None,'asset_currency':None,'method':'目标2025-12-31同日MRF净资产未取得','source_pdf_page':None,'assets_date':None,'source_url':None,'basis':None,'is_approximate':None,'issued_status':'存续，但目标日单独规模未披露','applicable':True})
        fund['reports'].append(finish(report))
        global_fund=fid=='FSHKG05HDB'
        total=254892370 if global_fund else 2292285705
        currency='USD' if global_fund else 'HKD'
        page=242 if global_fund else 239
        report={'target_period':'2026-06-30','selection_reason':'最新回退','selection_note':'未取得2026-06-30同日数据。截至2026-11-10官网中报仍为2025-09-30，最新可得年度报告实际期末2026-03-31，选择该报告并保留实际日期。','period_key':'annual_2026','period_end':'2026-03-31','report_name':'中银香港投资基金截至2026年3月31日年度报告','actual_report_title':'BOCHK Investment Funds Annual Report as of 31 March 2026','report_url':BOCI_URL,'report_file':BOCI_FILE,'report_currency':currency,'total_net_assets_native':total,'total_net_assets_currency':currency,'total_source_pdf_page':page,'basis':'会计净资产口径','mrf_classes':[],'notes':[]}
        for inp in source['mrf_classes_input']:
            c={'sec_id':inp['sec_id'],'isin':inp['isin'],'code':inp['code'],'morningstar_name':inp['name'],'share_currency':inp['currency'],'issued_status':'已发行在外','source_pdf_page':page,'source_url':BOCI_URL,'basis':report['basis'],'match_basis':'原晨星SecID/ISIN、人民币及对冲属性对应官方类别定义；对冲类独立列示。'}
            if inp['code']=='968195':
                c.update({'report_class_name':'Class A (Hedged) - RMB','assets_native':2921995,'asset_currency':'USD','assets_date':'2026-03-31','method':'财务报表附注9直接披露A类（人民币对冲）净资产','units':2088031.35,'unit_nav':1.3994,'unit_nav_currency':'USD','is_approximate':False})
            else:
                c.update({'report_class_name':'Class A - RMB','assets_native':None,'asset_currency':None,'assets_date':None,'method':'财报A类按币种合并披露，人民币独立规模未取得','units':None,'unit_nav':None,'unit_nav_currency':None,'is_approximate':None,'source_quality_note':'A类总额包含其他币种，不能用其总额代表晨星表中的人民币份额。缺少完整非MRF类别资产，无法差额推算。'})
            report['mrf_classes'].append(c)
        report['report_class_a_combined_net_assets_native']=251970375 if global_fund else total
        report['report_class_a_combined_currency']=currency
        report['reconciliation']={'status':'A类对冲独立披露，非对冲币种不能拆分' if global_fund else 'A类币种不能拆分','reason':'总额同日且有直接来源。MRF可得部分列示，未知类别留空。'}
        fund['reports'].append(finish(report))
    FUNDS.append(fund)

summary={'fund_count':len(FUNDS),'input_class_count':sum(f['mrf_class_count'] for f in FUNDS),'target_slots':sum(len(f['reports']) for f in FUNDS),'exact_report_slots':sum(r['selection_reason']=='精确命中' for f in FUNDS for r in f['reports']),'fallback_report_slots':sum(r['selection_reason']=='最新回退' for f in FUNDS for r in f['reports']),'missing_report_slots':sum(r['selection_reason']=='缺失' for f in FUNDS for r in f['reports'])}
for target in ['2025-12-31','2026-06-30']:
    reports=[r for f in FUNDS for r in f['reports'] if r['target_period']==target]
    summary[target]={'fund_total_available':sum(r['total_net_assets_native'] is not None for r in reports),'mrf_classes_available':sum(r['mrf_values_available'] for r in reports),'mrf_classes_missing':sum(r['mrf_values_missing'] for r in reports),'complete_mrf_funds':sum(r['mrf_coverage_status']=='完整' for r in reports),'partial_mrf_funds':sum(r['mrf_coverage_status']=='部分' for r in reports)}
out={'query_date':'2026-11-10','selection_policy':'2025目标严格实际2025-12-31。2026优先实际2026-06-30，否则采用截至查询日最新可得官方报告，保留实际期末。','targets':['2025-12-31','2026-06-30'],'funds':FUNDS,'qa_summary':summary,'notes':['部分小计显式标mrf_sum_is_partial，不将缺失类补零。','BOCHK亚洲债2026的C3/C4统计行日期重复错印，采用明确同日units×NAV近似并保留未选用直接候选数。','原mrf_reports_20261110各组结果均未修改。']}
for f in FUNDS:
    expected={c['sec_id'] for c in f['mrf_classes_input']}
    assert len(f['reports'])==2
    for r in f['reports']:
        assert {c['sec_id'] for c in r['mrf_classes']}==expected
        if r['target_period']=='2025-12-31':assert r['period_end'] in [None,'2025-12-31']
        if r['selection_reason']=='精确命中':assert r['period_end']==r['target_period']
        for c in r['mrf_classes']:
            if c.get('assets_native') is not None:assert c['assets_date']==r['period_end']
(ROOT/'amundi_selected.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(summary,ensure_ascii=False,indent=2))
