import requests,pathlib,fitz,concurrent.futures,json
B=pathlib.Path('work/mrf_launch_20261110/sources/amundi_bea_boc')
ids=['AN202501101641880395','AN202412241641411234','AN202409121639845127','AN202409061639768582','AN202406031635239574','AN202501021641505437']
def f(id):
 p=B/(id+'.pdf');u=f'https://pdf.dfcfw.com/pdf/H2_{id}_1.pdf'
 try:
  if not p.exists():r=requests.get(u,timeout=40);r.raise_for_status();p.write_bytes(r.content)
  d=fitz.open(p);t='\n'.join(f'[[PDF PAGE {i+1}]]\n'+p.get_text(sort=True)for i,p in enumerate(d));p.with_suffix('.txt').write_text(t);return id,len(d),t[:3500]if len(d)<5 else ''
 except Exception as e:return id,str(e)
with concurrent.futures.ThreadPoolExecutor(max_workers=8)as ex:
 for r in ex.map(f,ids):print(r)
