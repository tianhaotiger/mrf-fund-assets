import requests,re,json,concurrent.futures
from pathlib import Path
B=Path('work/mrf_history_20261110/sources/jpm');inv=json.loads((B/'hsbc_document_inventory.json').read_text())
def fetch(i):
 code=i['code'];year=re.search(r'20\d{2}',i['title']).group();name=f'hsbc_cas_{code}_{year}.pdf';p=B/name
 if p.exists():return dict(**i,path=str(p),status='cached')
 try:
  s=requests.Session();r=s.get(i['url'],timeout=45);u=re.search(r'<iframe src="([^"]+)',r.text).group(1);r=s.get(u,timeout=60)
  if r.content[:4]!=b'%PDF':return dict(**i,status='nonpdf',http_status=r.status_code,size=len(r.content))
  p.write_bytes(r.content);return dict(**i,path=str(p),status='downloaded',size=len(r.content))
 except Exception as e:return dict(**i,status='error',error=str(e)[:300])
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
 out=[]
 for r in pool.map(fetch,inv):out.append(r);print(r['code'],r['title'],r['status'],flush=True)
(B/'hsbc_cas_downloads.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
