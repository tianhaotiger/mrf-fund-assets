import fitz,json
from pathlib import Path
B=Path('work/mrf_history_2016_20261110/sources/jpm');out=[]
for code in ['968001','968046','968050','968062','968073','968010']:
 p=B/f'{code}_2020-09-30.pdf';d=fitz.open(p)
 for pi,pg in enumerate(d):
  t=pg.get_text()
  if '⣦ߥ'in t[:300]and 'ਟ䍾എ'in t and pi>2:
   dest=B/f'{code}_2020_financial_{pi+1}.png';pg.get_pixmap(matrix=fitz.Matrix(2.5,2.5)).save(dest);out.append(dict(code=code,pdf=str(p),pdf_page=pi+1,image=str(dest)));break
(B/'ocr_pages.json').write_text(json.dumps(out,indent=2));print(' '.join(x['image']for x in out))
