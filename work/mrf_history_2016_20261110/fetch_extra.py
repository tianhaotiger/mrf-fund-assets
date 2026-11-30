import urllib.request,urllib.parse,ssl,json,re,concurrent.futures
from pathlib import Path
B=Path(__file__).parent/'sources/other'
CTX=ssl._create_unverified_context()
def raw(url):return urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(url,safe=':/?=&%'),headers={'User-Agent':'Mozilla/5.0'}),timeout=50,context=CTX).read()
def save(k,u):
 try:
  d=raw(u);p=B/(k+('.pdf'if d[:4]==b'%PDF'else'.html'));p.write_bytes(d);meta={'url':u,'bytes':len(d),'is_pdf':d[:4]==b'%PDF'};(B/(k+'.meta.json')).write_text(json.dumps(meta));return k,meta
 except Exception as e:return k,str(e)
def ccb(y):
 try:
  u=f'https://www.ccbintl.com.hk/English/drivenfundreport.html?year={y}';html=raw(u).decode();(B/f'ccb_page{y}.html').write_text(html)
  blocks=re.findall(r'<li><a href="(.*?)">\s*<h1>(.*?)</h1>',html)
  urls=[('ccb_'+str(y),'https://www.ccbintl.com.hk'+link)for link,title in blocks if 'Annual Report' in title]
  return [save(*v)for v in urls]
 except Exception as e:return(y,str(e))
def bosera(y,i):
 try:
  u=f'https://www.bosera.com/column/infoDetail.do?infoid={i}&classid=0002000200030005&fundCode=968057';h=raw(u).decode();(B/f'bosera_detail_{i}.html').write_text(h)
  f=re.findall(r'(/common/downloadFile.do\?fileId=[A-Za-z0-9]+)',h)
  return [save('bosera_'+str(y),'https://www.bosera.com'+f[0])]if f else(y,'no link')
 except Exception as e:return(y,str(e))
with concurrent.futures.ThreadPoolExecutor(8)as ex:
 fs=[ex.submit(ccb,y)for y in[2017,2019,2020]]+[ex.submit(bosera,y,i)for y,i in[(2020,2686538),(2019,2678321),(2018,2677595)]]
 for f in concurrent.futures.as_completed(fs):print(f.result(),flush=True)
