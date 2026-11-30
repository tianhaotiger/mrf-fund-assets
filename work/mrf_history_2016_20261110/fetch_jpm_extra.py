import concurrent.futures,html,json,re,subprocess
from pathlib import Path
B=Path('work/mrf_history_2016_20261110/sources/jpm');B.mkdir(exist_ok=True,parents=True)
def get(url):return subprocess.check_output(['curl','-L','-s','--max-time','75',url])
def listing(code):
 p=B/f'list_{code}.html';data=get('https://fundsresearch.investments.hsbc.com.cn/RBWM/FundDocuments.aspx?code=&fund='+code+'&query=fixed');p.write_bytes(data);txt=data.decode('utf8',errors='replace');out=[]
 for href,title in re.findall(r'href="(Casdocument[^"<>]+)">([^<>]+)</a>',txt):
  if any(str(y) in title for y in range(2016,2022)) and ('年度报告' in title or '中期报告' in title or '年报' in title or '年度未经' in title):
   out.append(dict(code=code,title=html.unescape(title.strip()),url='https://fundsresearch.investments.hsbc.com.cn/RBWM/'+html.unescape(href)))
 return out
codes=['968166','968001','968046','968050','968062','968073','968010','968084','968110']
with concurrent.futures.ThreadPoolExecutor(8) as ex:rows=[r for a in ex.map(listing,codes) for r in a]
(B/'inventory_extra.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
for r in rows:print(r['code'],r['title'],r['url'],flush=True)
def fetch(r):
 try:
  year=re.search('20\\d{2}',r['title']).group();kind='interim' if ('中期' in r['title'] or '半' in r['title']) else 'annual';p=B/f"{r['code']}_{year}_{kind}.pdf"
  data=get(r['url']);m=re.search(r'<iframe src="([^"]+)',data.decode('utf8',errors='replace'))
  if m:data=get(html.unescape(m.group(1)))
  if data.startswith(b'%PDF'):p.write_bytes(data);return dict(**r,path=str(p),bytes=len(data))
  return dict(**r,error='nonpdf '+str(len(data)))
 except Exception as e:return dict(**r,error=str(e))
with concurrent.futures.ThreadPoolExecutor(8) as ex:
 out=[]
 for r in ex.map(fetch,rows):out.append(r);print(r.get('path'),r.get('bytes'),r.get('error'),flush=True)
(B/'downloads_extra.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
