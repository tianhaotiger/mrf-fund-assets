import requests,fitz,json,re,concurrent.futures,bs4
from pathlib import Path
B=Path('work/mrf_launch_20261110');S=B/'sources';inv=json.loads((B/'inventories.json').read_text());items=[]
wanted=['290364927','515752785','654396988','612232571','554628653','619894616','551413736','450597077','559152314','559152311','559152295','559152300','559152309','559152318','558937939','558937935','558938143','558937937']
seen=set()
for group in inv:
 for d in group.get('documents',[]):
  id=re.search(r'documentid=(\d+)',d['url']).group(1)
  if id in wanted and id not in seen:items.append(dict(**d,id=id));seen.add(id)
items += [dict(id='hsbc_high_initial2020',title='汇丰亚洲高收益债券基金2020份额发售公告',url='https://pdf.dfcfw.com/pdf/H2_AN202007091390505532_1.pdf'),dict(id='aehi_notice2026',title='摩根亚洲股票高息更新基金文件',url='https://www.cifm.com/fund/968213/announce/202604/P020260429662862765199.pdf'),dict(id='sar_initial2024_official',title='摩根宜安香港发售公告202412',url='https://www.cifm.com/fund/968159/announce/202412/P020241212309798332674.pdf'),dict(id='schroder_notice2026',title='施罗德基金修改文件公告2026',url='https://www.fund001.com/webimages/upload2012/2026/03/23/174636881_542_69be7cba-6189-372d-aa69-96537a9c7143.pdf')]
def fetch(item):
 p=S/(item['id']+'.pdf')
 try:
  if not p.exists():
   ses=requests.Session();r=ses.get(item['url'],timeout=40)
   if 'Casdocument' in item['url']:
    q=re.search(r'<iframe src="([^"]+)',r.text);r=ses.get(q.group(1),timeout=60)
   if r.content[:4]!=b'%PDF':return dict(**item,status='nonpdf',size=len(r.content))
   p.write_bytes(r.content)
  d=fitz.open(p);(S/(item['id']+'.txt')).write_text('\n\f\n'.join(pg.get_text() for pg in d));return dict(**item,status='downloaded',path=str(p),pages=len(d))
 except Exception as e:return dict(**item,status='error',error=str(e)[:200])
with concurrent.futures.ThreadPoolExecutor(max_workers=7) as pool:out=list(pool.map(fetch,items))
(B/'source_manifest.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
for r in out:print(r['id'],r['status'],r.get('pages'),flush=True)
# Official mainland agent product pages and their expressly labelled issue date.
tasks=json.loads(Path('work/mrf_reports_20261110/jpm_hsbc_schroder_pictet_task.json').read_text());codes=[c['code'] for f in tasks if f['english_name'].startswith('JPMorgan') for c in f['mrf_classes']]
def home(code):
 u=f'https://www.cifm.com/fund/{code}/'
 try:
  r=requests.get(u,timeout=35);r.encoding='utf-8';soup=bs4.BeautifulSoup(r.text,'html.parser');txt=soup.get_text(' ',strip=True);(S/f'cifm_{code}.txt').write_text(txt);(S/f'cifm_{code}.html').write_text(r.text);m=re.search(r'(?:发行日期|成立日期)\s*(20\d{2}[-年.]\d{1,2}[-月.]\d{1,2}日?)',txt);return dict(code=code,url=u,date=m.group(1) if m else None,snippet=txt[max(0,m.start()-140):m.end()+150] if m else txt[:100])
 except Exception as e:return dict(code=code,url=u,error=str(e)[:200])
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:homes=list(pool.map(home,codes))
(B/'cifm_homes.json').write_text(json.dumps(homes,ensure_ascii=False,indent=2));print('HOMES',[(a['code'],a.get('date')) for a in homes],flush=True)
