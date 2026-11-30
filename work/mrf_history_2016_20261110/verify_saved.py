import copy
import datetime
import hashlib
import json
import math
from pathlib import Path
import zipfile
import xml.etree.ElementTree as ET

import openpyxl

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
OUTPUT = ROOT / 'outputs/MRF历史规模统计_20261110/MRF基金2016年以来规模统计_内地首售口径.xlsx'
PREVIOUS = ROOT / 'outputs/MRF历史规模统计_20261110/MRF基金2021年以来规模统计_内地首售口径.xlsx'
data = json.loads((BASE / 'canonical_mainland.json').read_text())
new = openpyxl.load_workbook(OUTPUT, data_only=True)
formulas = openpyxl.load_workbook(OUTPUT, data_only=False)
old = openpyxl.load_workbook(PREVIOUS, data_only=True)
old_formulas = openpyxl.load_workbook(PREVIOUS, data_only=False)


def close(actual, expected, label):
    if expected is None:
        assert actual in [None, 'n.a.'], (label, actual)
    else:
        assert isinstance(actual, (int, float)) and math.isclose(actual, expected, rel_tol=1e-10, abs_tol=1e-8), (label, actual, expected)


def day(actual, expected, label):
    if expected is None:
        assert actual in [None, 'n.a.'], (label, actual)
    else:
        assert isinstance(actual, (datetime.date, datetime.datetime)) and actual.strftime('%Y-%m-%d') == expected, (label, actual, expected)


assert new.sheetnames == old.sheetnames == ['基金汇总', '定报底稿', '份额底稿', '期末汇率']
assert len(data['reports']) == 550 and len(data['classes']) == 2035
assert len({record['report_id'] for record in data['reports']}) == 550
assert len({(record['report_id'], record['sec_id']) for record in data['classes']}) == 2035
old_reports = {old['定报底稿'].cell(row, 1).value: row for row in range(8, old['定报底稿'].max_row + 1)}
old_shares = {(old['份额底稿'].cell(row, 1).value, old['份额底稿'].cell(row, 4).value): row for row in range(8, old['份额底稿'].max_row + 1)}
previous_report_values = 0
previous_class_values = 0

for row, report in enumerate(data['reports'], 8):
    assert new['定报底稿'].cell(row, 1).value == report['report_id']
    day(new['基金汇总'].cell(row, 3).value, report['period_end'], f'{report["report_id"]}date')
    day(new['定报底稿'].cell(row, 33).value, report['source_report_end'], f'{report["report_id"]}source date')
    for column, key in [(4, 'total_rmb_bn'), (5, 'mrf_selected_rmb_bn'), (6, 'mrf_ratio'), (7, 'expected_count'), (8, 'amount_count'), (9, 'not_issued_count'), (10, 'unknown_count')]:
        close(new['基金汇总'].cell(row, column).value, report[key], f'{report["report_id"]}summary{column}')
    for column, key in [(6, 'total_native'), (9, 'total_rmb_bn'), (10, 'mrf_subtotal_rmb_bn'), (11, 'mrf_selected_rmb_bn'), (12, 'mrf_ratio'), (15, 'amount_count'), (16, 'not_issued_count'), (17, 'unknown_count')]:
        close(new['定报底稿'].cell(row, column).value, report[key], f'{report["report_id"]}report{column}')
    if report['year'] < 2026 and report['period_end']:
        assert int(report['period_end'][:4]) == report['year']
    if report['latest_within_year_verified'] is False:
        assert '更晚期末报告未取得' in new['基金汇总'].cell(row, 11).value
    if report['report_id'] in old_reports:
        old_row = old_reports[report['report_id']]
        for column in range(1, 11):
            assert new['基金汇总'].cell(row, column).value == old['基金汇总'].cell(old_row, column).value, ('prior summary changed', report['report_id'], column)
        for column in [1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 14, 15, 16, 17, 18, 20, 23, 24, 25, 26, 27, 28, 29, 30, 32, 33]:
            assert new['定报底稿'].cell(row, column).value == old['定报底稿'].cell(old_row, column).value, ('prior report changed', report['report_id'], column)
        previous_report_values += 1

for row, item in enumerate(data['classes'], 8):
    sheet = new['份额底稿']
    assert sheet.cell(row, 1).value == item['report_id']
    assert sheet.cell(row, 4).value == item['sec_id']
    assert sheet.cell(row, 14).value == item['status']
    for column, key in [(9, 'assets_native'), (11, 'units'), (12, 'nav'), (18, 'assets_rmb_bn'), (29, 'original_assets_native'), (31, 'original_assets_rmb_bn')]:
        close(sheet.cell(row, column).value, item[key], f'{item["report_id"]}{item["sec_id"]}col{column}')
    assert sheet.cell(row, 30).value == item['original_asset_currency']
    day(sheet.cell(row, 32).value, item['mainland_approval_date'], f'{row}approval')
    day(sheet.cell(row, 33).value, item['mainland_launch_date'], f'{row}launch')
    day(sheet.cell(row, 37).value, item['listing_evaluation_date'], f'{row}assessment')
    if item['statistical_zero']:
        assert sheet.cell(row, 9).value == 0 and sheet.cell(row, 18).value == 0
        assert sheet.cell(row, 35).value, ('zero without evidence URL', row)
    if item['year'] < 2021 and item['original_assets_native'] is not None:
        assert item['assets_date'] == item['period_end']
    key = (item['report_id'], item['sec_id'])
    if key in old_shares:
        old_row = old_shares[key]
        for column in list(range(1, 13)) + [14, 15, 16, 18, 19, 21, 22, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33]:
            assert sheet.cell(row, column).value == old['份额底稿'].cell(old_row, column).value, ('prior share changed', key, column)
        for column in list(range(1, 29)) + list(range(29, 39)):
            before = old_formulas['份额底稿'].cell(old_row, column)
            after = formulas['份额底稿'].cell(row, column)
            assert all(copy.copy(getattr(before, name)) == copy.copy(getattr(after, name)) for name in ['font', 'fill', 'border', 'alignment', 'protection']), ('prior share style changed', key, column)
            assert before.number_format == after.number_format
        previous_class_values += 1

for row, rate in enumerate(data['fx'], 8):
    close(new['期末汇率'].cell(row, 4).value, rate['rate'], f'FX {row}')
    if not rate.get('is_assumption'):
        assert rate['fx_date'] <= rate['period_end']
        close(rate['rate'], rate['raw_value_per_100'] / 100, f'100 currency FX {row}')

errors = [(sheet.title, cell.coordinate, cell.value) for sheet in new for row in sheet for cell in row if cell.data_type == 'e']
assert not errors, errors
tables = {}
for sheet in formulas:
    assert len(sheet.tables) == 1
    table = next(iter(sheet.tables.values()))
    headers = [column.name for column in table.tableColumns]
    assert len(set(headers)) == len(headers)
    assert headers == [sheet.cell(7, column + 1).value for column in range(len(headers))]
    assert sheet.freeze_panes == old_formulas[sheet.title].freeze_panes
    tables[sheet.title] = {'range': table.ref, 'columns': len(headers), 'freeze': sheet.freeze_panes}

with zipfile.ZipFile(OUTPUT) as archive:
    assert archive.testzip() is None
    for name in archive.namelist():
        if name.endswith(('.xml', '.rels')):
            ET.fromstring(archive.read(name))

new_reports = [report for report in data['reports'] if report['year'] < 2021]
new_classes = [item for item in data['classes'] if item['year'] < 2021]
result = {
    'output': str(OUTPUT), 'bytes': OUTPUT.stat().st_size,
    'sha256': hashlib.sha256(OUTPUT.read_bytes()).hexdigest(),
    'reports_verified': len(data['reports']), 'classes_verified': len(data['classes']),
    'previous_reports_preserved': previous_report_values, 'previous_class_values_preserved': previous_class_values,
    'new_mother_amounts': sum(report['total_native'] is not None for report in new_reports),
    'new_mother_pre_inception': sum(report['pre_fund'] for report in new_reports),
    'new_mother_amount_gaps': sum(report['total_native'] is None and not report['pre_fund'] for report in new_reports),
    'new_class_amount_gaps': sum(item['assets_native'] is None for item in new_classes),
    'new_partial_report_count': sum(report['uses_partial_subtotal'] for report in new_reports),
    'formula_errors': errors, 'tables': tables, 'stats': data['stats'],
}
(BASE / 'saved_file_qa.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(result, ensure_ascii=False, indent=2))
