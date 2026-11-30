import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'deps'))
import pymupdf as fitz
p=Path(__file__).parent/'other_history.json';d=json.load(open(p));problems=[]
for f in d['funds']:
 assert len(f['reports'])==5
 ids=None
 for r in f['reports']:
  cur={x['sec_id']for x in r['mrf_classes']}
  assert len(cur)==f['mrf_class_count']
  if ids is None:ids=cur
  assert ids==cur
  if r['total_net_assets_native']is not None:
   doc=fitz.open(r['local_pdf']);pg=r['total_pdf_page'];text=doc[pg-1].get_text()
   total=f"{r['total_net_assets_native']:,}"
   if total not in text and not r.get('source_is_issuer_report_mirror')and 'bosera'not in r['local_pdf']and 'cisi_2020'not in r['local_pdf']:
    problems.append((f['fund_name'],r['target_year'],pg,total,'mother total not on page'))
  for c in r['mrf_classes']:
   if c.get('units')is not None and c.get('nav')is not None and c.get('assets_native')is not None:
    assert abs(c['assets_native']-c['units']*c['nav'])<.01
print('PAGE QA',problems)
print('mother available',sum(r['total_net_assets_native']is not None for f in d['funds']for r in f['reports']))
for f in d['funds']:
 if f['fund_id']=='FSUSA0B1PF':print('zeal',[(r['target_year'],r['mrf_classes'][0]['assets_native'],r['mrf_classes'][0]['asset_currency'])for r in f['reports']])
