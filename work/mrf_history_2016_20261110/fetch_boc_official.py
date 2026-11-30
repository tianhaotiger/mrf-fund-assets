exec(open('work/mrf_history_2016_20261110/fetch_amundi_older.py').read().split('urls={}')[0])
urls={f'boc_official_{y}':f'https://www.bochkam.com/attachment/Interim_Report_{y}.pdf' for y in range(2016,2021)}
urls['amundi_growth2017']='https://fundsresearch.investments.hsbc.com.cn/RBWM/Casdocument.aspx?documentid=196800694'
for y in [2020,2018,2016]:urls['amundi_api_'+str(y)]='https://rbwm-api.hsbc.com.hk/pws-hk-hase-fsm-papi-prod-proxy/v1/Documents?file=%2FODSRevamp%2F0C00001SY9%2FODAR%2F0C00001SY9ODAR1343567E_'+str(y)+'1231.PDF'
def fetch(kv):
 k,u=kv
 try:
  r=requests.get(u,timeout=65,headers=H)
  if 'Casdocument' in u:
   import re,html
   m=re.search(r'<iframe src="([^"]+)',r.text)
   if m:r=requests.get(html.unescape(m[1]),timeout=60)
  if r.content.startswith(b'%PDF'):
   p=S/(k+'.pdf');p.write_bytes(r.content);d=fitz.open(p);(S/(k+'.txt')).write_text(''.join(f'\n===PDF PAGE {i+1}===\n'+p.get_text(sort=True) for i,p in enumerate(d)));return {'name':k,'url':u,'pages':len(d),'title':d[0].get_text()[:150]}
  return {'name':k,'url':u,'error':r.status_code,'bytes':len(r.content)}
 except Exception as e:return {'name':k,'url':u,'error':str(e)}
with concurrent.futures.ThreadPoolExecutor(8) as ex:
 rr=[]
 for x in ex.map(fetch,urls.items()):rr.append(x);print(x,flush=True)
(S/'boc_official_manifest.json').write_text(json.dumps(rr,ensure_ascii=False,indent=2))
