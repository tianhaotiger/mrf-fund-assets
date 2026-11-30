import collections
import json
import math
import os
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
SELECTED = Path(os.environ['MRF_SELECTED_DIR']) if os.environ.get('MRF_SELECTED_DIR') else None


def read(path):
    return json.loads(path.read_text())


def first(obj, *keys):
    return next((obj[k] for k in keys if obj.get(k) is not None), None)


def prose(value):
    if value is None:
        return ''
    if isinstance(value, str):
        return ' '.join(value.split())
    if isinstance(value, list):
        return ' '.join(filter(None, (prose(x) for x in value)))
    if isinstance(value, dict):
        return json.dumps(value, ensure_ascii=False, separators=(',', ':'))
    return str(value)


def currency(value):
    return {'RMB': 'CNY', '人民币': 'CNY', 'US$': 'USD', 'HK$': 'HKD'}.get(value, value)


export = read(ROOT / 'work/mrf_rebuild/export_data.json')
records = {x['sec_id']: x for x in export['records']}
funds = {}
for item in export['records']:
    funds.setdefault(item['fund_id'], {'fund_id': item['fund_id'], 'fund_name': item['fund_name'], 'sec_ids': []})['sec_ids'].append(item['sec_id'])

reports = []
classes = []
for group in ['root', 'amundi_bea_boc', 'jpm_hsbc_schroder_pictet', 'other']:
    selected_names = {'root': 'root_selected.json', 'amundi_bea_boc': 'amundi_selected.json', 'jpm_hsbc_schroder_pictet': 'jpm_selected.json', 'other': 'other_selected.json'}
    data = read(SELECTED / selected_names[group]) if SELECTED else read(BASE / (group + '_results.json'))
    source_reports = data if isinstance(data, list) else [dict(r, fund_id=f['fund_id'], fund_name=f['fund_name']) for f in data['funds'] for r in f['reports']]
    for raw in source_reports:
        period = prose(raw.get('target_period') or first(raw, 'period_key', 'report_type'))
        period = '2025年报' if '2025' in period else '2026中报'
        fid = raw['fund_id']
        raw_status = prose(first(raw, 'report_status', 'status'))
        terminated = '终止' in raw_status and (bool(SELECTED) or period == '2026中报')
        missing = (raw.get('requested_report_obtained') is False and not SELECTED) or raw.get('total_net_assets_native') is None
        comparative = raw_status == 'comparative_column_only'
        available = not missing and not terminated
        rid = fid + '_' + ('2025A' if period == '2025年报' else '2026H')
        report = {
            'report_id': rid, 'group': group, 'fund_id': fid, 'fund_name': funds[fid]['fund_name'],
            'period': period,
            'target_period': raw.get('target_period') or ('2025-12-31' if period == '2025年报' else '2026-06-30'),
            'selection_reason': prose(raw.get('selection_reason')),
            'exact_target_date': bool(available and first(raw, 'period_end', 'report_end') == (raw.get('target_period') or ('2025-12-31' if period == '2025年报' else '2026-06-30'))),
            'period_end': first(raw, 'period_end', 'report_end') if available else None,
            'total_native': raw.get('total_net_assets_native') if available else None,
            'total_currency': currency(first(raw, 'total_net_assets_currency', 'currency', 'asset_currency', 'total_currency', 'report_currency')),
            'basis': prose(first(raw, 'basis', 'total_basis')) or '定期报告净资产口径',
            'total_page': prose(first(raw, 'total_source_page', 'total_source_pdf_page', 'total_pdf_page')),
            'source_url': prose(first(raw, 'report_url', 'source_url')),
            'report_name': prose(first(raw, 'report_title', 'report_name')),
            'source_status': '基金终止，不适用' if terminated else '目标期报告未取得' if missing else '后续报告比较列' if comparative else '原报告已取得',
            'available': available, 'terminated': terminated, 'missing': missing,
            'notes': prose(first(raw, 'notes', 'note')),
            'source_notes': prose(raw.get('source_notes')),
            'accounting_total': first(raw, 'accounting_total_net_assets_native', 'hkfrs_total_net_assets_native'),
            'accounting_currency': currency(first(raw, 'accounting_total_currency', 'accounting_asset_currency', 'total_currency')),
            'trading_total': raw.get('trading_total_net_assets_native'),
            'trading_currency': currency(raw.get('trading_asset_currency')),
            'reconciliation': first(raw, 'all_classes_reconciliation', 'all_class_reconciliation', 'reconciliation') or {},
            'reference_date': first(raw, 'period_end', 'report_end', 'latest_available_interim_date') if missing else None,
            'reference_url': prose(first(raw, 'source_url', 'latest_available_interim_url')) if missing else '',
            'source_report_end': raw.get('actual_source_report_period_end'),
            'aggregate_override_native': None, 'aggregate_override_currency': None,
            'non_mrf_native': None, 'override_method': '',
            'conditional_interval': raw.get('mrf_residual_candidate_interval'),
            'all_classes': first(raw, 'all_classes', 'all_share_classes', 'all_classes_estimates') or [],
        }
        if raw.get('basis_note'):
            report['notes'] += ' ' + raw['basis_note']
        if not report['accounting_currency']:
            report['accounting_currency'] = report['total_currency']
        if '会计' in report['basis'] and report['accounting_total'] is None:
            report['accounting_total'] = report['total_native']
        if ('trading' in report['basis'] or '招募说明书' in report['basis'] or 'Trust Deed' in report['basis']) and report['trading_total'] is None:
            report['trading_total'] = report['total_native']
            report['trading_currency'] = report['total_currency']
        if available and raw.get('mrf_aggregate_complete'):
            report['aggregate_override_native'] = raw['mrf_aggregate_override_native']
            report['aggregate_override_currency'] = currency(raw['mrf_aggregate_override_currency'])
            report['override_method'] = raw['mrf_aggregate_override_method']
            report['non_mrf_native'] = report['reconciliation'].get('non_mrf_sum')
        if available and '差额法' in prose(raw.get('mrf_subtotal_status')):
            report['aggregate_override_native'] = raw['mrf_total_net_assets_native']
            report['aggregate_override_currency'] = currency(raw['mrf_total_asset_currency'])
            report['non_mrf_native'] = raw.get('mrf_non_mrf_total_native')
            report['override_method'] = raw.get('mrf_total_method', '全部份额总NAV减全部非MRF类别NAV')
            report['notes'] += ' ' + prose(raw.get('mrf_non_mrf_coverage'))
        assert set(c['sec_id'] for c in raw['mrf_classes']) == set(funds[fid]['sec_ids']), (group, rid)
        for c in raw['mrf_classes']:
            secid = c['sec_id']
            source = records[secid]
            method = prose(c.get('method'))
            stat = prose(first(c, 'status', 'issued_status'))
            not_issued = c.get('applicable') is False or any(x in stat + method for x in ['尚未发行', '尚未发售', '报告期未发行', '报告期未发售']) or stat == 'not_issued_at_report_date'
            value = first(c, 'net_assets_native', 'assets_native')
            candidate = c.get('candidate_assets_native')
            kind = '近似测算' if ('乘' in method or '×' in method or '测算' in method or 'approximate' in method) else '直接披露'
            if terminated:
                status = '基金终止，不适用'
            elif missing:
                status = '目标期报告未取得'
            elif not_issued:
                status = '报告期未发行'
            elif value is None:
                status = '测算勾稽待核' if candidate is not None else '单类规模缺失'
            elif value == 0:
                status = '明确零余额'
                kind = '明确零余额'
            else:
                status = kind
            if missing or terminated or not_issued:
                value = None
                candidate = None
            item = {
                'report_id': rid, 'fund_id': fid, 'fund_name': report['fund_name'], 'period': period,
                'period_end': report['period_end'], 'sec_id': secid,
                'name': source['name'], 'isin': source.get('isin'), 'code': source.get('code'),
                'share_currency': currency(source.get('currency')), 'inception_date': source.get('inception_date'),
                'report_class': prose(first(c, 'report_class_name', 'matched_report_class', 'report_class')),
                'assets_native': value, 'asset_currency': currency(c.get('asset_currency')),
                'units': first(c, 'units', 'units_outstanding'), 'nav': first(c, 'nav', 'unit_nav', 'nav_per_unit'),
                'method': method, 'kind': kind, 'status': status, 'not_issued': not_issued,
                'page': prose(first(c, 'source_page', 'source_pdf_page', 'pdf_page')),
                'nav_page': prose(first(c, 'nav_pdf_page')),
                'candidate_native': candidate,
                'notes': prose(first(c, 'notes', 'note')),
                'basis': prose(first(c, 'asset_basis', 'basis')) or report['basis'],
                'source_url': prose(c.get('source_url')) or report['source_url'],
                'evidence_url': prose(first(c, 'status_evidence_url', 'match_evidence_source_url')),
                'evidence_page': prose(first(c, 'status_evidence_pdf_page', 'match_evidence_pdf_page')),
                'morningstar_url': source.get('source', ''),
                'rounding_bound_native': first(c, 'rounding_bound_native', 'nav_display_precision_bound_native'),
            }
            if not_issued:
                item['notes'] = item['notes'].replace('按报告期尚未发行列示0。', '按报告期尚未发行列为不适用，汇总贡献为0。')
            if kind == '近似测算' and value is not None and item['units'] is not None and item['nav'] is not None:
                product = item['units'] * item['nav']
                assert math.isclose(product, value, rel_tol=1e-10, abs_tol=0.0001), (rid, secid, product, value)
            classes.append(item)
        reports.append(report)

reports.sort(key=lambda r: (list(funds).index(r['fund_id']), r['period']))
classes.sort(key=lambda c: (next(i for i, r in enumerate(reports) if r['report_id'] == c['report_id']), funds[c['fund_id']]['sec_ids'].index(c['sec_id'])))
assert len(reports) == 100 and len({r['report_id'] for r in reports}) == 100
assert len(classes) == 370 and len({(c['report_id'], c['sec_id']) for c in classes}) == 370

fx_data = read(BASE / 'fx_all_periods.json')
fx_rows = fx_data.get('records', fx_data.get('rates', []))
if isinstance(fx_rows, dict):
    raise ValueError('Expected flat fx records')
fx = {(r.get('period_end', r.get('report_date')), r['currency']): r for r in fx_rows}


def convert(value, curr, date):
    if value is None:
        return None
    rate = fx[(date, curr)]['rate']
    return value * rate / 100000000


for r in reports:
    cc = [c for c in classes if c['report_id'] == r['report_id']]
    r['expected_count'] = len(cc)
    r['amount_count'] = sum(c['assets_native'] is not None for c in cc)
    r['not_issued_count'] = sum(c['status'] == '报告期未发行' for c in cc)
    r['unknown_count'] = len(cc) - r['amount_count'] - r['not_issued_count']
    r['total_rmb_bn'] = convert(r['total_native'], r['total_currency'], r['period_end'])
    for c in cc:
        c['assets_rmb_bn'] = convert(c['assets_native'], c['asset_currency'], c['period_end'])
        c['candidate_rmb_bn'] = convert(c['candidate_native'], c['asset_currency'], c['period_end'])
    complete = r['amount_count'] + r['not_issued_count'] == len(cc)
    subtotal = sum(c['assets_rmb_bn'] or 0 for c in cc)
    r['mrf_subtotal_rmb_bn'] = subtotal if r['amount_count'] else 0 if complete and r['available'] else None
    r['mrf_complete_rmb_bn'] = None
    if r['aggregate_override_native'] is not None:
        assert r['aggregate_override_currency'] == r['total_currency']
        assert r['non_mrf_native'] is not None
        assert r['total_native'] - r['non_mrf_native'] == r['aggregate_override_native']
        r['mrf_complete_rmb_bn'] = convert(r['aggregate_override_native'], r['aggregate_override_currency'], r['period_end'])
        r['coverage'] = '差额法合计完整，单类有缺口'
    elif r['terminated']:
        r['coverage'] = '基金终止，不适用'
    elif r['missing']:
        r['coverage'] = '目标期报告未取得'
    elif complete:
        r['mrf_complete_rmb_bn'] = subtotal
        r['coverage'] = '全部表内份额报告期未发行' if r['not_issued_count'] == len(cc) else '完整，含近似测算' if any(c['kind'] == '近似测算' and c['assets_native'] is not None for c in cc) else '完整，直接披露'
    else:
        r['coverage'] = f"部分可得，缺{r['unknown_count']}类" if r['amount_count'] else 'MRF规模待核或未拆分'
    if SELECTED and r['period_end'] != r['target_period'] and r['not_issued_count'] == r['expected_count']:
        r['mrf_subtotal_rmb_bn'] = None
        r['mrf_complete_rmb_bn'] = None
        r['coverage'] = '回退报告时MRF尚未发行，目标规模缺失'
    r['mrf_selected_rmb_bn'] = r['mrf_complete_rmb_bn']
    r['uses_partial_subtotal'] = False
    if SELECTED and r['mrf_selected_rmb_bn'] is None and r['amount_count']:
        r['mrf_selected_rmb_bn'] = r['mrf_subtotal_rmb_bn']
        r['uses_partial_subtotal'] = True
        r['coverage'] = f"已得{r['amount_count']}/{r['expected_count']}类小计，另{r['not_issued_count']}类未发行、{r['unknown_count']}类缺失" if r['not_issued_count'] else f"已得{r['amount_count']}/{r['expected_count']}类小计，缺{r['unknown_count']}类"
    r['mrf_ratio'] = r['mrf_selected_rmb_bn'] / r['total_rmb_bn'] if r['mrf_selected_rmb_bn'] is not None and r['total_rmb_bn'] else None
    recon_status = prose(r['reconciliation'].get('status'))
    r['cross_currency_unreconciled'] = any(x in recon_status for x in ['without_report_fx', '无法按财报内部汇率', '币种混合'])
    if r['coverage'] == '完整，含近似测算' and r['cross_currency_unreconciled']:
        r['coverage'] = '近似合计，跨币种勾稽待核'
    if r['fund_id'] == 'FS0000HK4V' and r['period'] == '2025年报':
        r['reconciliation']['relative_difference_pct'] = -2 / 1361589634 * 100
    if r['mrf_ratio'] is not None:
        assert 0 <= r['mrf_ratio'] < 1.01, r

stats = {
    'funds': len(funds), 'share_classes': len(records), 'report_slots': len(reports), 'class_slots': len(classes),
    'reports_with_total': sum(r['total_native'] is not None for r in reports),
    'reports_with_mrf_complete': sum(r['mrf_complete_rmb_bn'] is not None for r in reports),
    'reports_with_mrf_selected': sum(r['mrf_selected_rmb_bn'] is not None for r in reports),
    'reports_with_partial_subtotal': sum(r['uses_partial_subtotal'] for r in reports),
    'exact_target_reports': sum(r['period_end'] == r['target_period'] and r['available'] for r in reports),
    'fallback_reports': sum(r['period_end'] != r['target_period'] and r['available'] for r in reports),
    'class_statuses': dict(collections.Counter(c['status'] for c in classes)),
    'by_period': {p: {'total_available': sum(r['period'] == p and r['total_native'] is not None for r in reports), 'mrf_complete': sum(r['period'] == p and r['mrf_complete_rmb_bn'] is not None for r in reports), 'mrf_selected': sum(r['period'] == p and r['mrf_selected_rmb_bn'] is not None for r in reports), 'exact_target': sum(r['period'] == p and r['period_end'] == r['target_period'] and r['available'] for r in reports)} for p in ['2025年报', '2026中报']},
}
output = {'funds': list(funds.values()), 'reports': reports, 'classes': classes, 'fx': fx_rows, 'stats': stats}
((SELECTED or BASE) / 'canonical.json').write_text(json.dumps(output, ensure_ascii=False, indent=2))
print(json.dumps(stats, ensure_ascii=False, indent=2))
for r in reports:
    if r['mrf_complete_rmb_bn'] is None:
        print(r['fund_name'], r['period'], r['coverage'])
