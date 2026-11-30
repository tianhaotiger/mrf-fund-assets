import json
from decimal import Decimal
from pathlib import Path

source=json.load(open('work/official_root.json'))
checks=[]
for fund in source['funds']:
    group=fund['group_id']
    if group==24:
        checks.append({
            'group_id':group,'fund_name':fund['fund_name'],'classes_reviewed':19,
            'status':'pass_with_date_gap',
            'assets_selected_policy':'All 19 June-30 asset values remain null.',
            'issued_evidence_date':'2026-03-31',
            'issued_evidence_pdf_pages':[15,16,17,18],
            'issued_evidence_printed_pages':[13,14,15,16],
            'source':'work/official_sources/root/pictet_semiannual_mirror.pdf',
            'finding':'All 19 classes have positive March-31 units. This proves March issuance only, with June-30 existence and assets unverified. No March asset value may fill June.',
            'page_fix':'issued_source_page14-17 should read PDF15-18, or printed13-16. Z HKD/USD appear on PDF18.'
        })
        continue
    classes=fund['share_classes']
    amount=sum(Decimal(str(c['assets_native'])) for c in classes if c.get('assets_native') is not None)
    total=Decimal(str(fund['reported_fund_assets_native']))
    item={
        'group_id':group,'fund_name':fund['fund_name'],'classes_reviewed':len(classes),
        'reference_date':'2026-06-30','asset_currency':fund['reported_fund_assets_currency'],
        'candidate_class_assets_sum':float(amount),'reported_fund_assets':float(total),
        'class_sum_minus_fund':float(amount-total),
        'relative_difference_pct':float((amount-total)/total*100),
    }
    if group in [30,48]:
        item.update({
            'status':'pass_direct_assets','method':'Direct class net assets in the changes-in-net-assets statement.',
            'source_pdf_pages':[7,8] if group==30 else [6,7],
            'source':f'work/official_sources/root/efund{16 if group==30 else 11}_semiannual.pdf',
            'reconciliation':'Class sums exactly match reported fund net assets.',
            'unit_nav_currency_rule':'unit_nav is in share_currency, while direct class assets use the financial-report currency.',
            'metadata_fix':'All classes have positive June-30 units. issued_date should be June-30, rather than the November current-NAV observation date.'
        })
    else:
        bound=Decimal('0')
        for c in classes:
            if c.get('units') is None or c.get('unit_nav') is None:continue
            prec=3 if group==36 else 4 if (group in [2,11] and ('Class D' in c['class_name'] or 'Class M' in c['class_name'] or 'USD' in c['class_name'])) or (group==19 and 'Class H' in c['class_name']) else 2
            bound+=Decimal(str(c['units']))*Decimal(10)**(-prec)/2
        item['half_last_displayed_decimal_nav_rounding_bound']=float(bound)
        item['unit_nav_currency_rule']='unit_nav is in asset_currency, even when share_currency is different.'
        if group==36:
            item.update({
                'status':'hold_unverified_estimates','selected_assets_policy':'All four selected asset amounts must be null. Preserve original units, NAV and candidate products in the audit data.',
                'source':'work/official_sources/jpm_hsbc/ubs_china_630.pdf',
                'source_url':'https://cdn-thweb.tianhongjijin.com.cn/fundnotice/瑞银（香港）中国机会股票基金（美元）2026年半年度报告.pdf',
                'source_pdf_pages':[7,8,9,11],'source_printed_pages':[6,7,8,10],
                'finding':'Official PDF confirms all extracted values. The USD37464.77 gap exceeds the USD1533.43 rounding bound by 24.4x. No report note explains a different accounting/valuation basis. Do not attribute this gap solely to display precision or allocate the residual.',
                'source_origin_fix':'Use Tianhong official original PDF. Sina text is only the discovery path.',
            })
        elif group in [2,11]:
            item.update({
                'status':'pass_approximate_assets','method':'Same-day reported units times same-day reported financial-currency NAV.',
                'source':'work/official_sources/root/hangseng_interim.pdf',
                'source_pdf_pages':[206] if group==2 else [209],
                'total_source_pdf_pages':[199] if group==2 else [203],
                'finding':'Residual falls within the bound from displayed NAV precision. All seven positive outstanding classes are represented.',
                'basis_note':'PDF206 contains a general warning that published-price principles may differ from HKFRS financial-reporting assets. Retain approximate-value label and disclose this basis limitation. Do not scale class products to force fund-level reconciliation.',
            })
        elif group==19:
            item.update({
                'status':'pass_approximate_assets','method':'Same-day units times financial-table NAV. Both tables use USD for all classes.',
                'source':'work/official_sources/root/haitong_semiannual.pdf',
                'source_pdf_pages':[5,6,9],
                'finding':'Ten positive classes are complete. Residual is within displayed-NAV rounding bounds. H USD has zero beginning and ending units in PDF9, so zero class assets are supported and unit NAV remains null.',
                'mother_assets_basis':'USD610597667 is explicitly the prospectus-basis net assets.',
            })
    checks.append(item)

u=[Decimal('40166.887'),Decimal('122083851.598'),Decimal('3887.385')]
n=[Decimal('135.74'),Decimal('15.64'),Decimal('10.47')]
subtotal=sum(x*y for x,y in zip(u,n)); total=Decimal('1915806000')
fidelity={
    'group_id':45,'classes_reviewed':3,'fund_name':'Fidelity Global Investment Fund - Hong Kong Bond Fund',
    'reference_date':'2026-06-30','asset_currency':'HKD',
    'candidate_class_assets_sum':float(subtotal),'reported_fund_assets':float(total),
    'reported_fund_minus_class_sum':float(total-subtotal),
    'relative_gap_pct':float((total-subtotal)/total*100),
    'half_cent_nav_rounding_bound':float(sum(u)*Decimal('.005')),
    'one_cent_nav_truncation_bound':float(sum(u)*Decimal('.01')),
    'status':'pass_with_explicit_truncation_assumption',
    'assets_source':'work/official_sources/other/fid_interim.pdf','assets_source_pdf_page':271,'assets_source_printed_page':270,
    'precision_policy_source':'work/official_sources/other/fid_hkbond_prospectus_qa.pdf',
    'precision_policy_source_url':'https://www.fidelity.com.cn/media/Fund_Report/MRF/fgif-hk-bond-zhao-mu-shuo-ming-shu-mrf.pdf',
    'precision_policy_pdf_pages':[123,124],'precision_policy_printed_pages':[59,60],
    'finding':'NAV-times-units products are below the fund by HKD921606.84495. This exceeds half-cent rounding but is within one-cent downward truncation. The official prospectus explicitly sets subscription/redemption prices equal to class NAV truncated to two decimals, except money-market funds. The report shows two-decimal NAVs. The reporting table does not separately state its own truncation policy.',
    'selection_recommendation':'The three products can remain approximate June-30 class assets with the contractual truncation assumption stated. Keep them distinct from directly disclosed exact class assets. Never force reconciliation by allocating residual.',
    'not_applicable_original_rows':[
        {'code':'968209.OF','launch_date':'2026-08-10','june_assets':None},
        {'code':'968212.OF','launch_date':'2026-08-10','june_assets':None},
    ],
}

mappings={
    '968119.OF':'E Fund Bond M USD', '968117.OF':'E Fund Bond M RMB', '968118.OF':'E Fund Bond M RMB Hedged',
    '968008.OF':'Hang Seng China Enterprises A HKD Accumulation','968007.OF':'Hang Seng China Enterprises M RMB Hedged Accumulation',
    '968029.OF':'Hang Seng Index M RMB Hedged Accumulation',
    '968056.OF':'Haitong H RMB Distribution','968112.OF':'Haitong H RMB Hedged Distribution','968113.OF':'Haitong H USD Distribution, zero units',
    '968151.OF':'UBS M RMB acc',
    '968168.OF':'Pictet M RMB','968076.OF':'Pictet M USD','968175.OF':'Pictet M dm RMB','968075.OF':'Pictet HM RMB','968176.OF':'Pictet HM dm RMB',
}
result={
    'review_date':'2026-11-09','assets_reference_date':'2026-06-30','review_scope':'Read-only independent source, arithmetic, currency and original-code QA.',
    'root_classes_reviewed':68,'root_funds_reviewed':7,'additional_fidelity_classes_reviewed':3,
    'summary':{'direct_verified_root_classes':20,'approximate_verified_root_positive_classes':24,'verified_zero_root_classes':1,'june_assets_missing_pictet_classes':19,'ubs_candidate_assets_withheld_classes':4,'additional_fidelity_approximate_classes':3},
    'fund_checks':checks,'additional_fidelity_check':fidelity,'original_code_mappings_checked':mappings,
    'taiping_correction':{
        'group_id':47,'status':'prior_conflict_retracted_after_visual_review',
        'visual_source':'work/official_sources/taiping/taiping_p5_qa.png',
        'assets_20260630_hkd':423758508,'assets_20251231_hkd':452583054,
        'june_total_assets_hkd':425115434,'june_liabilities_hkd':1356926,
        'june_class_b_units':4673875,'june_class_b_nav_hkd':90.67,
        'finding':'Image confirms left column is June30 and right is December31. Earlier unsorted-text extraction reversed their association. Only B units are shown, so June fund net assets are also B-class net assets. Prior conflict should not be retained.'
    },
    'source_mutations':'None. Corrections are communicated to the parent for integration.',
}
Path('work/official_root_qa.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('Wrote work/official_root_qa.json')
print(json.dumps(result['summary'],ensure_ascii=False))
