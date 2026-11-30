import urllib.request,urllib.parse,json,concurrent.futures
from pathlib import Path
B=Path(__file__).parent/'sources/other';results=[]
items=[('csop_en_home','https://www.csopasset.com/en/home'),('csop_en_product','https://www.csopasset.com/en/products/selected-usd-bond'),('fidelity_en_report','https://www.fidelityinternational.com/legal/documents/FGIF/HK-en/ar.fgif.HK-en.HK.pdf'),('fidelity_hk_reports','https://www.fidelity.com.hk/en/our-funds/other-funds/fidelity-global-investment-fund'),('fidelity_en_report2','https://www.fidelity.com.hk/static/hongkong/media/pdf/reports/fgif-ar-en.pdf')]
def get(item):
 k,u=item
 try:
  req=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0','Referer':'https://www.fidelity.com.hk/'if'fidelity'in u else'https://www.csopasset.com/'})
  r=urllib.request.urlopen(req,timeout=35);d=r.read();status=r.status
 except urllib.error.HTTPError as e:d=e.read();status=e.code
 except Exception as e:return dict(key=k,url=u,error=str(e))
 p=B/(k+('.pdf'if d[:4]==b'%PDF'else'.html'));p.write_bytes(d);m=dict(key=k,url=u,status=status,bytes=len(d),is_pdf=d[:4]==b'%PDF');(B/(k+'.meta.json')).write_text(json.dumps(m));return m
with concurrent.futures.ThreadPoolExecutor(5)as ex:
 for r in ex.map(get,items):results.append(r);print(r,flush=True)
(B/'targeted_english_http_results.json').write_text(json.dumps(results,indent=2))
