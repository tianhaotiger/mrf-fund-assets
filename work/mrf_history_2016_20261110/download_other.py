from pathlib import Path
import urllib.request,urllib.parse,json,concurrent.futures,subprocess
B=Path(__file__).parent/'sources/other'
urls=[]
for key,s in [('vpclassic','vpaf'),('vphigh','vphy'),('vpasian','vaif')]:
 for y in [2017,2019,2020]:urls.append((f'{key}_{y}',f'https://www.valuepartners-group.com/ftp/files/reports/{s}/004_annual_report/eng/{s}_annual_report_{y}-12-31_en.pdf'))
for y in range(2016,2021):urls.append((f'zeal_{y}',f'https://cdn-thweb.tianhongjijin.com.cn/fundnotice/行健宏扬中国基金{y}年年度报告.pdf'))
def get(item):
 k,u=item;p=B/(k+'.pdf')
 try:
  if not p.exists():
   req=urllib.request.Request(urllib.parse.quote(u,safe=':/?=&%'),headers={'User-Agent':'Mozilla/5.0'})
   data=urllib.request.urlopen(req,timeout=50).read()
   if data[:4]!=b'%PDF':return(k,'not pdf',len(data))
   p.write_bytes(data)
  import fitz
  d=fitz.open(p); (B/(k+'.txt')).write_text('\n'.join(f'\n---PDF PAGE {i+1}---\n'+x.get_text(sort=True)for i,x in enumerate(d)))
  (B/(k+'.meta.json')).write_text(json.dumps(dict(url=u,bytes=p.stat().st_size,pages=len(d))))
  return(k,'ok',len(d))
 except Exception as e:return(k,str(e))
with concurrent.futures.ThreadPoolExecutor(max_workers=8)as ex:
 for r in ex.map(get,urls):print(r,flush=True)
