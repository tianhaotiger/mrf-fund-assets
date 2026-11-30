import collections
import copy
import hashlib
import json
import math
import os
from pathlib import Path

BASE=Path(__file__).resolve().parent
ORIGINAL=Path(os.environ.get('MRF_CANONICAL_INPUT',BASE.parent/'mrf_history_20261110/canonical.json'))
OUTPUT=Path(os.environ.get('MRF_CANONICAL_OUTPUT',BASE/'canonical.json'))
data=json.loads(ORIGINAL.read_text())
original=copy.deepcopy(data)
launch={}
for group in ['root','amundi','jpm','other']:
    payload=json.loads((BASE/f'{group}_launch.json').read_text())
    for record in payload['records']:
        assert record['sec_id'] not in launch,record['sec_id']
        launch[record['sec_id']]=record
assert set(launch)=={c['sec_id'] for c in data['classes']}


def prose(value):
    if value is None:
        return ''
    if isinstance(value,list):
        return ' '.join(prose(v) for v in value)
    if isinstance(value,dict):
        return json.dumps(value,ensure_ascii=False)
    return str(value)


def first(item,*keys):
    return next((item[k] for k in keys if item.get(k) is not None),None)


report_map={r['report_id']:r for r in data['reports']}
changes=[]
unresolved=[]
for c in data['classes']:
    r=report_map[c['report_id']]
    evidence=launch[c['sec_id']]
    assert evidence['fund_id']==c['fund_id']
    c['original_assets_native']=c['assets_native']
    c['original_asset_currency']=c['asset_currency']
    c['original_assets_rmb_bn']=c['assets_rmb_bn']
    c['original_status']=c['status']
    c['original_method']=c['method']
    c['original_kind']=c['kind']
    c['original_basis']=c['basis']
    c['mainland_evidence']=evidence
    c['mainland_approval_date']=evidence.get('approval_date')
    c['mainland_launch_date']=evidence.get('mainland_launch_date')
    c['listing_evaluation_date']=c['period_end'] or (f"{c['year']}-12-31" if c['year']<2026 else '2026-06-30')
    c['statistical_zero']=False
    c['pre_mainland_zero']=False
    c['zero_reason']=''
    day=c['listing_evaluation_date']
    yearly=evidence.get('year_overrides',{}).get(str(c['year']),{})
    exact=evidence.get('mainland_launch_date')
    before=evidence.get('zero_before_date')
    approval=evidence.get('approval_date')
    zero_through=first(evidence,'zero_through_date','not_selling_through_date','not_yet_selling_as_of')
    bound=evidence.get('latest_launch_bound')
    if c['status']=='母基金尚未成立':
        c['zero_reason']='母基金尚未成立，内地统计0'
        c['pre_mainland_zero']=True
    elif exact and day<exact:
        c['zero_reason']='内地首售前，统计0'
        c['pre_mainland_zero']=True
    elif approval and day<approval:
        c['zero_reason']='内地获批前，统计0'
        c['pre_mainland_zero']=True
    elif before and day<before:
        c['zero_reason']='内地尚未发售，统计0'
        c['pre_mainland_zero']=True
    elif zero_through and day<=zero_through:
        c['zero_reason']='公告确认尚未内地发售，统计0'
        c['pre_mainland_zero']=True
    elif yearly.get('zero_balance_confirmed'):
        c['zero_reason']='报告确认无在外份额，统计0'
    if c['zero_reason']:
        c['statistical_zero']=True
        c['assets_native']=0
        c['asset_currency']='CNY'
        c['assets_rmb_bn']=0
        c['status']=c['zero_reason']
        c['kind']='内地统计零'
        c['method']='按内地获批/首售及报告余额证据判定0'
        c['not_issued']=c['pre_mainland_zero']
        c['basis']='内地互认份额统计口径'
        c['listing_assessment']=c['zero_reason']
    elif yearly.get('force_missing') or c['original_status']=='报告期未发行':
        c['assets_native']=None
        c['asset_currency']=c['original_asset_currency']
        c['assets_rmb_bn']=None
        c['status']='已内地发售，报告金额待核' if (exact and day>=exact) or (bound and day>=bound) else '上市时点或报告金额待核'
        c['method']='未取得期末单类金额或明确零余额证据'
        c['not_issued']=False
        c['listing_assessment']=c['status']
    else:
        c['listing_assessment']='已到内地首售日' if exact and day>=exact else '已在内地销售的证据上界已到' if bound and day>=bound else '内地首售精确日待核'
        if c['assets_native'] is not None and c['assets_native']>0 and c['listing_assessment']=='内地首售精确日待核':
            unresolved.append({'report_id':c['report_id'],'sec_id':c['sec_id'],'code':c['code'],'day':day,'evidence':evidence})
    c['listing_note']=' '.join(filter(None,[
        c['listing_assessment'],f'判定时点{day}',
        f'内地获批{approval}' if approval else '',
        f'内地首售{exact}' if exact else '',
        f'不晚于{bound}已在内地销售' if bound else '',
        prose(evidence.get('evidence_note')),prose(yearly.get('note')),
        f"审批来源PDF{first(evidence,'approval_source_page') or ''} {evidence['approval_source_url']}" if evidence.get('approval_source_url') else '',
        f"已售上界来源PDF{evidence.get('bound_page','')} {evidence['bound_source_url']}" if evidence.get('bound_source_url') else '',
    ]))
    c['listing_source_url']=prose(first(yearly,'source_url') or first(evidence,'source_url','launch_source_url','approval_source_url'))
    c['listing_source_page']=prose(first(yearly,'page','source_page') or first(evidence,'page','source_page'))
    c['notes']=' '.join(filter(None,[c['notes'],c['listing_note']]))
    if c['assets_native']!=c['original_assets_native'] or c['status']!=c['original_status']:
        changes.append({'report_id':c['report_id'],'fund_name':c['fund_name'],'sec_id':c['sec_id'],'code':c['code'],
                        'old_native':c['original_assets_native'],'old_currency':c['original_asset_currency'],
                        'new_native':c['assets_native'],'new_currency':c['asset_currency'],'old_status':c['original_status'],'new_status':c['status'],
                        'original_rmb_bn':c['original_assets_rmb_bn'],'new_rmb_bn':c['assets_rmb_bn']})

fx={(f['period_end'],f['currency']):f['rate'] for f in data['fx']}
for r in data['reports']:
    cc=[c for c in data['classes'] if c['report_id']==r['report_id']]
    original_r=next(x for x in original['reports'] if x['report_id']==r['report_id'])
    r['original_aggregate_override_native']=original_r['aggregate_override_native']
    r['original_mrf_selected_rmb_bn']=original_r['mrf_selected_rmb_bn']
    r['aggregate_deduction_native']=0
    r['amount_count']=sum(c['assets_native'] is not None for c in cc)
    r['not_issued_count']=sum(c['pre_mainland_zero'] for c in cc)
    r['statistical_zero_count']=sum(c['statistical_zero'] for c in cc)
    r['not_applicable_count']=sum(c['status']=='基金终止，不适用' for c in cc)
    r['unknown_count']=len(cc)-r['amount_count']-r['not_applicable_count']
    r['all_statistical_zero']=r['statistical_zero_count']==len(cc)
    r['all_pre_mainland_zero']=r['not_issued_count']==len(cc)
    r['fallback_no_issued']=False
    subtotal=sum(c['assets_rmb_bn'] or 0 for c in cc)
    r['mrf_subtotal_rmb_bn']=subtotal if r['amount_count'] else None
    r['aggregate_override_native']=None
    r['mrf_complete_rmb_bn']=None
    original_override=original_r['aggregate_override_native']
    pre=[c for c in cc if c['pre_mainland_zero']]
    rejected_old_not_issued=[c for c in cc if c['original_status']=='报告期未发行' and not c['statistical_zero']]
    if r['all_statistical_zero']:
        r['mrf_complete_rmb_bn']=0
        r['coverage']='母基金未成立，境内统计0' if r['pre_fund'] else '全部内地首售前，统计0' if r['all_pre_mainland_zero'] else '报告和首售证据确认各类统计0'
    elif r['terminated']:
        r['coverage']='基金已终止，本期不适用'
    elif original_override is not None and not rejected_old_not_issued:
        rate=fx[(r['period_end'],original_r['aggregate_override_currency'])]
        original_known=sum(c['original_assets_rmb_bn'] or 0 for c in cc)
        original_complete=original_override*rate/100000000
        unresolved_remainder=original_complete-original_known
        assert unresolved_remainder>=-1e-6,(r['report_id'],unresolved_remainder)
        any_unknown_pre=any(c['original_assets_native'] is None for c in pre)
        if not any_unknown_pre or abs(unresolved_remainder)<1e-7:
            removed_rmb=sum(c['original_assets_rmb_bn'] or 0 for c in pre)
            deduction=removed_rmb*100000000/rate
            adopted=original_override-deduction
            assert adopted>=-0.01,(r['report_id'],adopted)
            r['aggregate_deduction_native']=deduction
            r['aggregate_override_native']=max(adopted,0)
            r['mrf_complete_rmb_bn']=max(adopted,0)*rate/100000000
            r['coverage']='差额法合计完整，已按内地首售调整'
        else:
            r['coverage']='原差额法含首售前未知类别，采用已得小计'
    if r['mrf_complete_rmb_bn'] is None and not r['terminated']:
        if r['unknown_count']==0 and r['amount_count']:
            r['mrf_complete_rmb_bn']=subtotal
            approximate=any(c['kind']=='近似测算' and c['assets_native'] is not None for c in cc)
            r['coverage']='完整，含首售前0及近似测算' if r['not_issued_count'] and approximate else '完整，含首售前统计0' if r['not_issued_count'] else '完整，含近似测算' if approximate else '完整，直接披露或报告零余额'
        elif r['amount_count']:
            r['coverage']=f"已得{r['amount_count']}/{len(cc)}类统计值，含{r['not_issued_count']}类首售前0，另{r['unknown_count']}类待核"
        else:
            r['coverage']='内地已首售或日期待核，规模未取得'
    r['uses_partial_subtotal']=r['mrf_complete_rmb_bn'] is None and r['amount_count']>0
    r['mrf_selected_rmb_bn']=r['mrf_subtotal_rmb_bn'] if r['uses_partial_subtotal'] else r['mrf_complete_rmb_bn']
    r['mrf_ratio']=r['mrf_selected_rmb_bn']/r['total_rmb_bn'] if r['mrf_selected_rmb_bn'] is not None and r['total_rmb_bn'] else None
    if r['mrf_ratio'] is not None:
        assert 0<=r['mrf_ratio']<1.01,(r['report_id'],r['mrf_ratio'])
    r['notes']+=' 按内地获批与各份额首售日判断境内统计。首售前采用0，原报告类别净资产保留在份额底稿右侧。'

data['mainland_date_revision']=True
data['stats']={
    'funds':len(data['funds']),'share_classes':len(launch),'report_slots':len(data['reports']),'class_slots':len(data['classes']),
    'mainland_date_records':len(launch),
    'class_statuses':dict(collections.Counter(c['status'] for c in data['classes'])),
    'class_changes':len(changes),
    'previous_missing_to_zero':sum(x['old_native'] is None and x['new_native']==0 for x in changes),
    'previous_positive_to_zero':sum((x['old_native'] or 0)>0 and x['new_native']==0 for x in changes),
    'unresolved_listing_with_positive_assets':len(unresolved),
    'by_year':{str(y):{
        'total_available':sum(r['year']==y and r['total_native'] is not None for r in data['reports']),
        'mrf_selected':sum(r['year']==y and r['mrf_selected_rmb_bn'] is not None for r in data['reports']),
        'mrf_positive':sum(r['year']==y and (r['mrf_selected_rmb_bn'] or 0)>0 for r in data['reports']),
        'partial':sum(r['year']==y and r['uses_partial_subtotal'] for r in data['reports']),
        'not_issued':sum(r['year']==y and r['all_pre_mainland_zero'] for r in data['reports']),
        'fund_not_applicable':sum(r['year']==y and (r['pre_fund'] or r['terminated']) for r in data['reports']),
    } for y in sorted({r['year'] for r in data['reports']})},
}
data['original_canonical_sha256']=hashlib.sha256(ORIGINAL.read_bytes()).hexdigest()
OUTPUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
(OUTPUT.parent/'changes.json').write_text(json.dumps({'changes':changes,'unresolved_listing_with_positive_assets':unresolved},ensure_ascii=False,indent=2)+'\n')
print(json.dumps(data['stats'],ensure_ascii=False,indent=2))
