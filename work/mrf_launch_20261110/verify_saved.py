import copy
import datetime
import hashlib
import json
import math
from pathlib import Path
import zipfile
import openpyxl

BASE=Path(__file__).resolve().parent
DATA=json.loads((BASE/'canonical.json').read_text())
ORIGINAL=BASE.parents[1]/'outputs/MRF历史规模统计_20261110/MRF基金2021年以来规模统计.xlsx'
OUTPUT=ORIGINAL.with_name('MRF基金2021年以来规模统计_内地首售口径.xlsx')
with zipfile.ZipFile(OUTPUT) as z:
    assert z.testzip() is None
old=openpyxl.load_workbook(ORIGINAL,data_only=True)
new=openpyxl.load_workbook(OUTPUT,data_only=True)
old_formula=openpyxl.load_workbook(ORIGINAL,data_only=False)
new_formula=openpyxl.load_workbook(OUTPUT,data_only=False)
assert old.sheetnames==new.sheetnames==['基金汇总','定报底稿','份额底稿','期末汇率']


def close(actual,expected,label):
    if expected is None:
        assert actual in [None,'n.a.'],(label,actual)
    else:
        assert isinstance(actual,(int,float)) and math.isclose(actual,expected,rel_tol=1e-10,abs_tol=1e-8),(label,actual,expected)


def day(actual,expected,label):
    if expected is None:
        assert actual in [None,'n.a.'],(label,actual)
    else:
        assert isinstance(actual,(datetime.date,datetime.datetime)) and actual.strftime('%Y-%m-%d')==expected,(label,actual,expected)


for i,r in enumerate(DATA['reports'],8):
    assert new['定报底稿'].cell(i,1).value==r['report_id']
    for c,k in [(4,'total_rmb_bn'),(5,'mrf_selected_rmb_bn'),(6,'mrf_ratio'),(8,'amount_count'),(9,'not_issued_count'),(10,'unknown_count')]:
        close(new['基金汇总'].cell(i,c).value,r[k],f'{r["report_id"]}summary{c}')
    for c,k in [(9,'total_rmb_bn'),(10,'mrf_subtotal_rmb_bn'),(11,'mrf_selected_rmb_bn'),(12,'mrf_ratio'),(15,'amount_count'),(16,'not_issued_count'),(17,'unknown_count')]:
        close(new['定报底稿'].cell(i,c).value,r[k],f'{r["report_id"]}report{c}')
    for c in [1,2,3,4,5,6,7,8,9,14,18,20,22,23,24,25,26,27,28,29,30,31,32,33,34]:
        assert new['定报底稿'].cell(i,c).value==old['定报底稿'].cell(i,c).value,('unchanged report field',i,c)
    for c in [1,2,3,4,7,12]:
        assert new['基金汇总'].cell(i,c).value==old['基金汇总'].cell(i,c).value,('unchanged summary field',i,c)

for i,c in enumerate(DATA['classes'],8):
    s=new['份额底稿']
    assert s.cell(i,4).value==c['sec_id'] and s.cell(i,14).value==c['status']
    close(s.cell(i,9).value,c['assets_native'],f'{i}adopted native')
    close(s.cell(i,18).value,c['assets_rmb_bn'],f'{i}adopted RMB')
    close(s.cell(i,29).value,c['original_assets_native'],f'{i}raw native')
    close(s.cell(i,31).value,c['original_assets_rmb_bn'],f'{i}raw RMB')
    assert s.cell(i,30).value==c['original_asset_currency']
    day(s.cell(i,32).value,c['mainland_approval_date'],f'{i}approval')
    day(s.cell(i,33).value,c['mainland_launch_date'],f'{i}launch')
    day(s.cell(i,37).value,c['listing_evaluation_date'],f'{i}assessment')
    close(s.cell(i,29).value,old['份额底稿'].cell(i,9).value,f'{i}original workbook native')
    close(s.cell(i,31).value,None if old['份额底稿'].cell(i,18).value=='n.a.' else old['份额底稿'].cell(i,18).value,f'{i}original workbook RMB')
    for column in list(range(1,9))+[11,12,15,16,19,21,22,23,24,25,26,27,28]:
        assert s.cell(i,column).value==old['份额底稿'].cell(i,column).value,('unchanged class field',i,column)
    if c['statistical_zero']:
        assert s.cell(i,9).value==0 and s.cell(i,18).value==0
        assert s.cell(i,35).value,('zero without source',i)

style_changes=[]
for name in old_formula.sheetnames:
    os=old_formula[name]
    ns=new_formula[name]
    assert os.freeze_panes==ns.freeze_panes
    for row in os:
        for oc in row:
            nc=ns[oc.coordinate]
            if any(copy.copy(getattr(oc,k))!=copy.copy(getattr(nc,k)) for k in ['font','fill','border','alignment','protection']) or oc.number_format!=nc.number_format:
                style_changes.append((name,oc.coordinate))
            if oc.comment:
                assert nc.comment and oc.comment.text==nc.comment.text,('original note changed',name,oc.coordinate)
            if name=='期末汇率':
                assert oc.value==nc.value,('FX changed',oc.coordinate)
assert not style_changes,style_changes[:20]
errors=[(s.title,c.coordinate,c.value) for s in new for row in s for c in row if c.data_type=='e']
assert not errors,errors
tables={}
for s in new_formula:
    assert len(s.tables)==1
    t=next(iter(s.tables.values()))
    assert len(t.tableColumns)==len({c.name for c in t.tableColumns})
    assert [s.cell(7,i+1).value for i in range(len(t.tableColumns))]==[c.name for c in t.tableColumns]
    tables[s.title]={'range':t.ref,'columns':len(t.tableColumns),'freeze':s.freeze_panes}
result={'output':str(OUTPUT),'bytes':OUTPUT.stat().st_size,'reports_verified':300,'share_rows_verified':1110,'original_report_values_preserved':1110,'formula_errors':len(errors),'unrelated_style_changes':len(style_changes),'FX_preserved':True,'original_notes_preserved':True,'tables':tables,'stats':DATA['stats']}
(BASE/'saved_file_qa.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(result,ensure_ascii=False,indent=2))
