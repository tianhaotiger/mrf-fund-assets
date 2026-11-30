import copy
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
WORK = BASE.parent
task = json.loads((WORK / 'mrf_reports_20261110/root_task.json').read_text())
old = json.loads((WORK / 'mrf_history_20261110/root_history.json').read_text())
old_funds = {fund['fund_id']: fund for fund in old['funds']}
manifest = {item['name']: item for item in json.loads((BASE / 'root_fetch_manifest.json').read_text())}
for item in json.loads((WORK / 'mrf_history_20261110/root_fetch_manifest.json').read_text()):
    manifest.setdefault(item['name'], item)

values = {
    'FS0000D17Z': {
        2016: (None, None, None, None, '2016-12-16开始运作，首个完整会计期间至2017-12-31。未取得单独2016期末定报数据，内地MRF另按2021首售前统计0。'),
        2017: (215184628, 'efund_bond_2018', 11, '2018-12-31', '2018年报财务状况表2017比较列，会计净资产。扫描原报已视觉核对。'),
        2018: (266878709, 'efund_bond_2018', 11, '2018-12-31', '2018年报财务状况表，会计净资产。扫描原报已视觉核对。'),
        2019: (660206939, 'efund_bond_2021', 14, '2021-12-31', '2021年报2020-01-01期初结转，会计净资产。'),
        2020: (1118719914, 'efund_bond_2021', 11, '2021-12-31', '2021年报2020期末比较列，会计净资产。'),
    },
    'FS0000E1M6': {
        2016: (None, 'gaoteng_2020', 16, '2020-12-31', '母基金2018-10-12成立，2018-11-02首次发行。'),
        2017: (None, 'gaoteng_2020', 16, '2020-12-31', '母基金2018-10-12成立，2018-11-02首次发行。'),
        2018: (None, 'gaoteng_2020', 11, '2020-12-31', '2020年报变动表从2018-11-02首次发行日列至2019-12-31，未单独列2018期末。未取得2018实际期末定报金额。内地MRF另按2021首售前统计0。'),
        2019: (522864035, 'gaoteng_2020', 10, '2020-12-31', '2020年报财务状况表2019比较列，会计净资产。'),
        2020: (254477059, 'gaoteng_2020', 10, '2020-12-31', '2020年报财务状况表，会计净资产。'),
    },
    'FS0000CK75': {
        2016: (123193936, 'haitong_2018', 41, '2018-12-31', '2018年报业绩表2016三类美元净资产271,164+122,268,020+654,752，全类相加。'),
        2017: (225388887, 'haitong_2018', 41, '2018-12-31', '2018年报业绩表2017两类美元净资产282,069+225,106,818，全类相加。'),
        2018: (171737803, 'haitong_2018', 41, '2018-12-31', '2018年报业绩表全类别交易净资产171,737,803。会计净资产171,722,780另列，不混用。'),
        2019: (477892890, 'haitong_2019', 42, '2019-12-31', '业绩表交易净资产153,203,283+2,813,450+333,464+321,542,693。H人民币333,464美元。'),
        2020: (567927040, 'haitong_2020', 46, '2020-12-31', '业绩表交易净资产，H人民币6,219,076美元。同日同口径。'),
    },
    'FS0000D6WK': {
        2016: (53416649, 'efund_equity_2019', 41, '2019-12-31', '2019年报2016历史类别净资产901,783+51,632,536+882,330港元相加，交易口径。扫描原报已视觉核对。'),
        2017: (79660740, 'efund_equity_2019', 11, '2019-12-31', '2019年报2018-01-01会计期初结转79,660,740港元。扫描原报已视觉核对。'),
        2018: (78328323, 'efund_equity_2019', 10, '2019-12-31', '2019年报财务状况表2018比较列，会计口径。扫描原报已视觉核对。'),
        2019: (165849020, 'efund_equity_2019', 10, '2019-12-31', '2019年报财务状况表，会计口径。扫描原报已视觉核对。'),
        2020: (539895707, 'efund_equity_2022', 13, '2022-12-31', '2022年报2021-01-01期初结转539,895,707港元。'),
    },
    'FS0000D4JG': {
        2016: (None, 'ubs_2020', 28, '2020-12-31', '母基金于2017-03-03开始运作。'),
        2017: (None, 'ubs_2020', 21, '2020-12-31', '已取得2020年报，其会计结转可补2018但未列2017期末净资产。2017原报未取得，内地MRF另按2021首售前统计0。'),
        2018: (24648806, 'ubs_2020', 21, '2020-12-31', '2020年报2019年初会计结转24,648,806美元。'),
        2019: (34564684, 'ubs_2020', 16, '2020-12-31', '2020年报财务状况表2019比较列，会计净资产。'),
        2020: (72812588, 'ubs_2020', 16, '2020-12-31', '2020年报财务状况表，会计净资产。'),
    },
}

funds = []
for fund in task:
    fid = fund['fund_id']
    reports = []
    template = old_funds[fid]['reports'][0]
    for year, (total, name, page, source_end, note) in values[fid].items():
        source = manifest.get(name, {})
        pre_fund = (fid == 'FS0000E1M6' and year < 2018) or (fid == 'FS0000D4JG' and year < 2017)
        basis = '交易净资产口径' if fid == 'FS0000CK75' or (fid == 'FS0000D6WK' and year == 2016) else '会计净资产口径'
        currency = 'HKD' if fid == 'FS0000D6WK' else 'USD'
        report = {
            'target_year': year, 'target_period': str(year),
            'period_end': f'{year}-12-31' if total is not None else None,
            'actual_source_report_period_end': source_end,
            'total_net_assets_native': total, 'currency': currency,
            'total_source_page': page, 'basis': basis,
            'report_url': source.get('url', ''), 'report_file': source.get('file', ''),
            'report_title': f'{source_end}定期报告' if source_end else '当年独立报告未取得',
            'original_report_obtained': bool(source.get('file')),
            'status': '母基金尚未成立' if pre_fund else '当年实际期末报告未取得' if total is None else 'comparative_column_only' if source_end != f'{year}-12-31' else '原报告已取得',
            'notes': note, 'selection_reason': '按实际期末归年，采用当年最晚已核实数据。后续报告比较列和结转单独标记。',
            'mrf_classes': [],
        }
        if fid == 'FS0000CK75' and year == 2018:
            report.update({'accounting_total_net_assets_native': 171722780, 'accounting_total_currency': 'USD', 'accounting_source_pdf_page': 9})
        for source_class in fund['mrf_classes']:
            old_class = next(item for item in template['mrf_classes'] if item['sec_id'] == source_class['sec_id'])
            item = {key: copy.deepcopy(old_class[key]) for key in ['sec_id', 'morningstar_name', 'isin', 'share_currency', 'report_class_name'] if key in old_class}
            item.update({'net_assets_native': None, 'asset_currency': currency, 'method': '原报告未列该类别金额，境内采用值另按内地首售日期判断',
                         'source_url': source.get('url', ''), 'source_page': page, 'notes': '', 'status': '单类规模未取得'})
            if fid == 'FS0000CK75' and source_class['code'] == '968056' and year in [2019, 2020]:
                item.update({'net_assets_native': 333464 if year == 2019 else 6219076,
                             'method': '财报业绩表直接披露，统一美元列示', 'status': '直接披露', 'source_page': 42 if year == 2019 else 46})
            report['mrf_classes'].append(item)
        reports.append(report)
    funds.append({'fund_id': fid, 'fund_name': fund['fund_name'], 'reports': reports})

output = {'query_date': '2026-11-10', 'funds': funds}
assert sum(len(fund['reports']) for fund in funds) == 25
assert sum(len(report['mrf_classes']) for fund in funds for report in fund['reports']) == 70
(BASE / 'root_history.json').write_text(json.dumps(output, ensure_ascii=False, indent=2) + '\n')

# The formal 2021 addition notice confirms H USD had yet to be offered in mainland China.
launch_path = WORK / 'mrf_launch_20261110/root_launch.json'
launch = json.loads(launch_path.read_text())
for record in launch['records']:
    if record['code'] == '968113':
        record['zero_through_date'] = '2021-03-26'
        added_note = '2021-03-26新增类别公告明确H美元具体内地发售时间另行公告，证明该公告日前尚未内地发售。2019、2020年末境内贡献为0。'
        if added_note not in record['evidence_note']:
            record['evidence_note'] += ' ' + added_note
launch_path.write_text(json.dumps(launch, ensure_ascii=False, indent=2) + '\n')
print('Saved root 25 report slots and 70 class observations')
