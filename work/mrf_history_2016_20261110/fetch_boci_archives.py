exec(open('work/mrf_history_2016_20261110/fetch_amundi_older.py').read().split('urls={}')[0])
urls={}
for folder in ['Unit_Trust_Fund_Reports_E','Unit_Trust_Fund_Reports_C','Fund_FundReport_E','Fund_FundReport_C']:
 for name in ['BOCHK_IR_2019','BOCHK_IR2019','BOCHK_IR_20190930','BOCHK_AR_2017']:
  urls[folder+'_'+name]='https://www.boci-pru.com.hk/Doc/'+folder+'/'+name+'.pdf'
def one(kv):
 k,u=kv
 try:
  r=requests.get(u,timeout=20)
  if b'%PDF' in r.content[:1024]:
   p=S/(k+'.pdf');p.write_bytes(r.content);d=fitz.open(p);(S/(k+'.txt')).write_text(''.join(f'\n===PDF PAGE {i+1}===\n'+p.get_text(sort=True) for i,p in enumerate(d)));return dict(name=k,url=u,pages=len(d),title=d[0].get_text()[:150])
  return dict(name=k,url=u,status=r.status_code,bytes=len(r.content))
 except Exception as e:return dict(name=k,url=u,error=str(e))
with concurrent.futures.ThreadPoolExecutor(8) as ex:
 rr=[]
 for x in ex.map(one,urls.items()):rr.append(x);print(x,flush=True)
(S/'boci_archive_attempts.json').write_text(json.dumps(rr,ensure_ascii=False,indent=2))
