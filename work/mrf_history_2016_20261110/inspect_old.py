import sys,json
from pathlib import Path
for k in ['chinaamc_HKSFIAF_docs.json','cisi_docs.json','fidreports.json']:
 p=Path('work/official_sources/other')/k
 d=json.load(open(p));print('\n',k,str(d)[:500] if k=='fidreports.json'else '')
 rows=d.get('result',d.get('data',[]))
 if isinstance(rows,dict):print(str(rows)[:1000]);continue
 for r in rows:
  if any(str(y)in str(r.get('title','')+r.get('ssSubject',''))for y in range(2016,2021)):print(str(r)[:800])
