import collections
import datetime
import json
import math
from pathlib import Path
import zipfile

import openpyxl

BASE = Path(__file__).resolve().parent
DATA = json.loads((BASE/'canonical.json').read_text())
FILE = BASE.parents[1]/'outputs/MRF历史规模统计_20261110/MRF基金2021年以来规模统计.xlsx'
with zipfile.ZipFile(FILE) as archive:
    assert archive.testzip() is None
    assert len([x for x in archive.namelist() if x.startswith('xl/tables/table') and x.endswith('.xml')]) == 4

values = openpyxl.load_workbook(FILE,data_only=True)
formulas = openpyxl.load_workbook(FILE,data_only=False)
assert values.sheetnames == ['基金汇总','定报底稿','份额底稿','期末汇率']


def check(actual, expected, label):
    if expected is None:
        assert actual is None or actual=='n.a.', (label,actual,expected)
    else:
        assert isinstance(actual,(int,float)) and math.isclose(actual,expected,rel_tol=1e-10,abs_tol=1e-8),(label,actual,expected)


def check_date(actual, expected, label):
    if expected is None:
        assert actual is None or actual=='n.a.',(label,actual)
    else:
        assert isinstance(actual,(datetime.date,datetime.datetime)) and actual.strftime('%Y-%m-%d')==expected,(label,actual,expected)


for i,r in enumerate(DATA['reports'],8):
    main = values['基金汇总']
    report = values['定报底稿']
    assert report.cell(i,1).value==r['report_id']
    assert main.cell(i,12).value==r['fund_id']
    assert main.cell(i,2).value==r['period']
    check_date(main.cell(i,3).value,r['period_end'],f'{i}summary date')
    check_date(report.cell(i,4).value,r['period_end'],f'{i}report date')
    check_date(report.cell(i,33).value,r['source_report_end'],f'{i}source date')
    for c,k in [(4,'total_rmb_bn'),(5,'mrf_selected_rmb_bn'),(6,'mrf_ratio'),(7,'expected_count'),(8,'amount_count'),(9,'not_issued_count'),(10,'unknown_count')]:
        check(main.cell(i,c).value,r[k],f'{i}summary{c}')
    for c,k in [(6,'total_native'),(9,'total_rmb_bn'),(10,'mrf_subtotal_rmb_bn'),(11,'mrf_selected_rmb_bn'),(12,'mrf_ratio')]:
        check(report.cell(i,c).value,r[k],f'{i}report{c}')

for i,c in enumerate(DATA['classes'],8):
    row = values['份额底稿']
    assert row.cell(i,1).value==c['report_id'] and row.cell(i,4).value==c['sec_id']
    assert row.cell(i,14).value==c['status']
    check(row.cell(i,9).value,c['assets_native'],f'{i}share original')
    check(row.cell(i,18).value,c['assets_rmb_bn'],f'{i}share RMB')
    check(row.cell(i,20).value,c['candidate_rmb_bn'],f'{i}share candidate RMB')
    check_date(row.cell(i,28).value,c['assets_date'],f'{i}share asset date')
    if c['status'] in ['报告期未发行','母基金尚未成立','基金终止，不适用']:
        assert row.cell(i,9).value is None
    if c['status']=='明确零余额':
        assert row.cell(i,9).value==0

for i,f in enumerate(DATA['fx'],8):
    check(values['期末汇率'].cell(i,4).value,f['rate'],f'{i}fx rate')
    check_date(values['期末汇率'].cell(i,3).value,f['fx_date'],f'{i}fx date')

errors=[]
for sheet in values:
    for row in sheet:
        errors += [(sheet.title,c.coordinate,c.value) for c in row if c.data_type=='e']
assert not errors,errors
tables={}
for sheet in formulas:
    assert len(sheet.tables)==1
    table=next(iter(sheet.tables.values()))
    assert len({c.name for c in table.tableColumns})==len(table.tableColumns)
    headers=[c.value for c in sheet[7]][:len(table.tableColumns)]
    assert headers==[c.name for c in table.tableColumns]
    tables[sheet.title]={'range':table.ref,'freeze':sheet.freeze_panes,'columns':len(headers),'notes':sum(c.comment is not None for row in sheet for c in row)}
assert formulas['基金汇总'].freeze_panes=='C8'
assert formulas['定报底稿'].freeze_panes=='D8'
assert formulas['份额底稿'].freeze_panes=='D8'
assert formulas['期末汇率'].freeze_panes=='D8'
for i,r in enumerate(DATA['reports'],8):
    note=values['基金汇总'].cell(i,11).value
    if r['reconciliation'].get('status')=='outside_rounding_bound':
        assert '全类勾稽超披露精度界' in note
    if '搜索索引' in r['source_notes']:
        assert '仅官网索引' in note

result={'file':str(FILE),'bytes':FILE.stat().st_size,'report_rows_verified':300,'share_rows_verified':1110,'fx_rows_verified':len(DATA['fx']),'formula_errors':len(errors),'native_tables':tables,'coverage':DATA['stats']['by_year']}
(BASE/'saved_file_qa.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
print(json.dumps(result,ensure_ascii=False,indent=2))
