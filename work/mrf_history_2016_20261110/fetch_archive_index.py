import urllib.request,urllib.parse,json,concurrent.futures
from pathlib import Path
B=Path(__file__).parent/'sources/other'
urls=[('fidelity_archive_index','https://web.archive.org/cdx/search/cdx?url=www.fidelityinternational.com/legal/documents/FGIF/HK-en/ar.fgif.HK-en.HK.pdf&output=json&filter=statuscode:200&collapse=timestamp:4&to=2023'),('csop_archive_index','https://web.archive.org/cdx/search/cdx?url=csopasset.com/*&output=json&filter=urlkey:.*[Bb]ond.*&filter=mimetype:application/pdf&filter=statuscode:200&collapse=urlkey&to=2022')]
def get(k,u):
 try:
  req=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'});r=urllib.request.urlopen(req,timeout=35);d=r.read();status=r.status
 except urllib.error.HTTPError as e:d=e.read();status=e.code
 except Exception as e:return dict(key=k,url=u,error=str(e))
 (B/(k+'.json')).write_bytes(d);return dict(key=k,url=u,status=status,bytes=len(d),excerpt=d[:100].decode(errors='replace'))
with concurrent.futures.ThreadPoolExecutor(2)as ex:
 results=list(ex.map(lambda x:get(*x),urls))
(B/'targeted_archive_results.json').write_text(json.dumps(results,indent=2))
for r in results:print(r)
