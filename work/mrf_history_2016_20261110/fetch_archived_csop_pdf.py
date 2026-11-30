import urllib.request,urllib.parse,urllib.error,json,concurrent.futures
from pathlib import Path
B=Path(__file__).parent/'sources/other'
rows=json.load(open(B/'csop_archive_index.json'))[1:]
items=[]
for r in rows:
 if'us_dollar_bond'in r[2]and('audited%20reports%202017'in r[2]or any(s in r[2]for s in['_2981.pdf','_3423.pdf','_4031.pdf','_4131.pdf'])):
  k='csop_arch_'+r[2].rsplit('/',1)[-1].replace('%20','_').replace('.pdf','');items.append((k,'https://web.archive.org/web/'+r[1]+'id_/'+r[2],r[2],r[1]))
def get(k,u,original,capture):
 try:
  r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=50);d=r.read();status=r.status
 except urllib.error.HTTPError as e:d=e.read();status=e.code
 except Exception as e:return dict(key=k,error=str(e),url=u,original_url=original)
 p=B/(k+('.pdf'if d[:4]==b'%PDF'else'.html'));p.write_bytes(d);meta=dict(url=u,original_url=original,capture_time=capture,status=status,bytes=len(d),is_pdf=d[:4]==b'%PDF');(B/(k+'.meta.json')).write_text(json.dumps(meta));return dict(key=k,**meta)
with concurrent.futures.ThreadPoolExecutor(5)as ex:
 results=list(ex.map(lambda x:get(*x),items))
(B/'csop_archived_pdf_http.json').write_text(json.dumps(results,indent=2))
for r in results:print(r,flush=True)
