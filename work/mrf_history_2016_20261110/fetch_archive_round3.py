exec(open('work/mrf_history_2016_20261110/fetch_archive_index.py').read().split('urls=')[0])
urls=[('csop_all_pdf_archive','https://web.archive.org/cdx/search/cdx?url=csopasset.com/*&output=json&filter=mimetype:application/pdf&filter=statuscode:200&collapse=urlkey&to=2023'),('fidelity_hk_pdf_archive','https://web.archive.org/cdx/search/cdx?url=www.fidelity.com.hk/static/hongkong/media/pdf/*&output=json&filter=urlkey:.*fgif.*&filter=statuscode:200&collapse=urlkey&to=2023'),('fidelity_hk_static_archive','https://web.archive.org/cdx/search/cdx?url=www.fidelity.com.hk/static/*&output=json&filter=urlkey:.*fgif.*&filter=statuscode:200&collapse=urlkey&to=2023')]
def get(k,u):
 try:
  req=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'});r=urllib.request.urlopen(req,timeout=90);d=r.read();status=r.status
 except urllib.error.HTTPError as e:d=e.read();status=e.code
 except Exception as e:return dict(key=k,url=u,error=str(e))
 (B/(k+'.json')).write_bytes(d);return dict(key=k,url=u,status=status,bytes=len(d),excerpt=d[:100].decode(errors='replace'))
with concurrent.futures.ThreadPoolExecutor(3)as ex:results=list(ex.map(lambda x:get(*x),urls))
(B/'targeted_archive_round3_results.json').write_text(json.dumps(results,indent=2))
for r in results:print(r,flush=True)
