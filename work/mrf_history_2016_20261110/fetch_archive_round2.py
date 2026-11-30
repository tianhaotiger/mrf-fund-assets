exec(open('work/mrf_history_2016_20261110/fetch_archive_index.py').read().split('urls=')[0])
urls=[('csop_annual_archive','https://web.archive.org/cdx/search/cdx?url=csopasset.com/*&output=json&filter=urlkey:.*annual.*&filter=mimetype:application/pdf&filter=statuscode:200&collapse=urlkey&to=2023'),('csop_usdb_archive','https://web.archive.org/cdx/search/cdx?url=csopasset.com/assets/pdf/resources/us_dollar_bond/*&output=json&filter=statuscode:200&collapse=urlkey&to=2023'),('fidelity_fgif_archive','https://web.archive.org/cdx/search/cdx?url=*.fidelityinternational.com/legal/documents/FGIF/*&output=json&filter=statuscode:200&collapse=urlkey&to=2023'),('fidelity_hk_annual_archive','https://web.archive.org/cdx/search/cdx?url=*.fidelity.com.hk/*&output=json&filter=urlkey:.*fgif.*&filter=statuscode:200&collapse=urlkey&to=2023')]
def get(k,u):
 try:
  req=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'});r=urllib.request.urlopen(req,timeout=60);d=r.read();status=r.status
 except urllib.error.HTTPError as e:d=e.read();status=e.code
 except Exception as e:return dict(key=k,url=u,error=str(e))
 (B/(k+'.json')).write_bytes(d);return dict(key=k,url=u,status=status,bytes=len(d),excerpt=d[:100].decode(errors='replace'))
with concurrent.futures.ThreadPoolExecutor(4)as ex:
 results=list(ex.map(lambda x:get(*x),urls))
(B/'targeted_archive_round2_results.json').write_text(json.dumps(results,indent=2))
for r in results:print(r,flush=True)
