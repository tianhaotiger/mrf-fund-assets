exec(open('work/mrf_history_2016_20261110/fetch_amundi_older.py').read().split('urls={}')[0])
import html,re
out=[]
for code in ['968012','968031','968033','968014','968078','968022','968030']:
 u='https://fundsresearch.investments.hsbc.com.cn/RBWM/FundDocuments.aspx?code=&fund='+code+'&query=fixed'
 r=requests.get(u,timeout=40);(S/f'hsbc_{code}.html').write_text(r.text)
 for tr in re.findall(r'<tr[^>]*>(.*?)</tr>',r.text,re.S):
  t=re.sub('<[^>]+>',' ',tr);t=html.unescape(re.sub(r'\s+',' ',t)).strip()
  if any(str(y) in t for y in range(2016,2022)) and any(s in t for s in ['年度报告','中期报告','年报','半年度','年度經','年度经']):
   m=re.search(r'href="(Casdocument[^"]+)"',tr)
   if m:out.append({'code':code,'title':t,'url':'https://fundsresearch.investments.hsbc.com.cn/RBWM/'+html.unescape(m[1])})
 print(code,len([x for x in out if x['code']==code]),flush=True)
(S/'hsbc_inventory.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
def fetch(x):
 try:
  r=requests.get(x['url'],timeout=45);m=re.search(r'<iframe src="([^"]+)',r.text)
  if m:r=requests.get(html.unescape(m[1]),timeout=70)
  k='hsbc_'+x['code']+'_'+re.search(r'documentid=(\d+)',x['url'])[1];p=S/(k+'.pdf')
  if r.content.startswith(b'%PDF'):
   p.write_bytes(r.content);d=fitz.open(p);(S/(k+'.txt')).write_text(''.join(f'\n===PDF PAGE {i+1}===\n'+p.get_text(sort=True) for i,p in enumerate(d)));return dict(**x,name=k,pages=len(d),file=str(p),title_actual=d[0].get_text()[:150])
  return dict(**x,error='nonpdf')
 except Exception as e:return dict(**x,error=str(e))
with concurrent.futures.ThreadPoolExecutor(8) as ex:
 rr=[]
 for x in ex.map(fetch,out):rr.append(x);print(x,flush=True)
(S/'hsbc_manifest.json').write_text(json.dumps(rr,ensure_ascii=False,indent=2))
