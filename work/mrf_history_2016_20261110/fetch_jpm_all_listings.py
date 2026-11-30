import concurrent.futures,html,json,re,subprocess
from pathlib import Path
B=Path('work/mrf_history_2016_20261110/sources/jpm')
def get(url):return subprocess.check_output(['curl','-L','-s','--retry','2','--max-time','90',url])
def listing(code):
 p=B/f'list_{code}.html'
 data=p.read_bytes() if p.exists() else get('https://fundsresearch.investments.hsbc.com.cn/RBWM/FundDocuments.aspx?code=&fund='+code+'&query=fixed')
 p.write_bytes(data);txt=data.decode('utf8',errors='replace');out=[]
 for tr in re.findall(r'<tr[^>]*>(.*?)</tr>',txt,re.S):
  m=re.search(r'href="(Casdocument[^"<>]+)">([^<>]+)</a>',tr);dt=re.findall(r'20\d{2}-\d{2}-\d{2}',tr)
  if not m or not dt:continue
  date=dt[-1];title=html.unescape(m.group(2).strip())
  if '2016'<=date[:4]<='2020' and any(v in title for v in ['年度报告','中期报告','年报','年度未经','半年报','半年度报告','年度未經']):out.append(dict(code=code,title=title,date=date,url='https://fundsresearch.investments.hsbc.com.cn/RBWM/'+html.unescape(m.group(1))))
 return out
codes=['968166','968001','968046','968050','968062','968073','968010','968084','968110','968075','968034','968090','968079','968159']
with concurrent.futures.ThreadPoolExecutor(6) as ex:rows=[r for a in ex.map(listing,codes) for r in a]
(B/'inventory_all.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
for r in rows:print(r,flush=True)
def fetch(r):
 try:
  p=B/f"{r['code']}_{r['date']}.pdf"
  if p.exists():return dict(**r,path=str(p),bytes=p.stat().st_size)
  data=get(r['url']);m=re.search(r'<iframe src="([^"]+)',data.decode('utf8',errors='replace'))
  if m:data=get(html.unescape(m.group(1)))
  if data.startswith(b'%PDF'):p.write_bytes(data);return dict(**r,path=str(p),bytes=len(data))
  return dict(**r,error='nonpdf '+str(len(data)))
 except Exception as e:return dict(**r,error=str(e))
with concurrent.futures.ThreadPoolExecutor(6) as ex:
 out=[]
 for r in ex.map(fetch,rows):out.append(r);print(r.get('path'),r.get('bytes'),r.get('error'),flush=True)
(B/'downloads_all.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
