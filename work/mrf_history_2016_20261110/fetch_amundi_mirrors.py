exec(open('work/mrf_history_2016_20261110/fetch_amundi_older.py').read().split('urls={}')[0])
urls={f'amundi_full_{y}':f'https://cms.hangseng.com/ods/0c00001sy9/odar/0c00001sy9odar1343567e_{y}1231.pdf' for y in range(2016,2023)}
urls.update({'boc_web':'https://www.bochkam.com/cn/funds/bochk-all-weather-china-high-yield-bond-fund.html'})
def fetch(kv):
 k,u=kv
 try:
  r=requests.get(u,timeout=45);p=S/(k+'.pdf')
  if r.content.startswith(b'%PDF'):
   p.write_bytes(r.content);d=fitz.open(p);(S/(k+'.txt')).write_text(''.join(f'\n===PDF PAGE {i+1}===\n'+p.get_text(sort=True) for i,p in enumerate(d)));return {'name':k,'url':u,'pages':len(d),'title':d[0].get_text()[:150]}
  else:return {'name':k,'url':u,'error':r.status_code,'bytes':len(r.content)}
 except Exception as e:return {'name':k,'url':u,'error':str(e)}
with concurrent.futures.ThreadPoolExecutor(7) as ex:
 out=[]
 for x in ex.map(fetch,urls.items()):out.append(x);print(x,flush=True)
(S/'mirror_manifest.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
