import sys,pathlib,json,concurrent.futures,time
sys.path.insert(0,'work/mrf_history_2016_20261110/.python_lib')
import requests,fitz
S=pathlib.Path('work/mrf_history_2016_20261110/sources/amundi_bea_boc');S.mkdir(exist_ok=True,parents=True)
H={'Referer':'https://fundf10.eastmoney.com/','User-Agent':'Mozilla/5.0'}
def getanns(code):
 out=[]
 for p in range(1,9):
  u=f'https://api.fund.eastmoney.com/f10/JJGG?fundcode={code}&pageIndex={p}&pageSize=100&type=3'
  d=requests.get(u,headers=H,timeout=50).json();out+=d.get('Data') or []
  if not d.get('Data') or len(out)>=d.get('TotalCount',0):break
 (S/f'em_{code}.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
 return code,out
urls={}
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
 for code,ann in ex.map(getanns,['968012','968016','968022','968030','968033','968014','968078','968031']):
  print('ANN',code,len(ann),flush=True)
  for a in ann:
   y=int(a['PUBLISHDATEDesc'][:4]);title=a['TITLE']
   if y<=2021 and any(s in title for s in ['年度报告','年度報告','中期报告','中期報告','年报','年報']):
    k=code+'_'+a['PUBLISHDATEDesc'].replace('-','')+'_'+a['ID']
    urls[k]='https://pdf.dfcfw.com/pdf/H2_'+a['ID']+'_1.pdf'
    print(k,title,flush=True)
# Known BEA conventions, every year annual direct official.
for y in range(2016,2021):
 for name,file in [('bea_series',f'Annual_Report_{y}_BEA_Union_Investment_Series.pdf'),('bea_capital',f'Annual_Report_{y}_BEA_Union_Investment_Capital_Growth_Fund.pdf')]:urls[f'{name}_{y}']='https://www.buim.com/images/data/Fundinfo/AR/'+file

def fetch(kv):
 k,u=kv;p=S/(k+'.pdf')
 try:
  if not p.exists():
   r=requests.get(u,headers=H,timeout=70)
   if b'%PDF' not in r.content[:1024]:return {'name':k,'url':u,'error':f'nonpdf {r.status_code}'}
   p.write_bytes(r.content)
  d=fitz.open(p);(S/(k+'.txt')).write_text(''.join(f'\n===PDF PAGE {i+1}===\n'+p.get_text(sort=True) for i,p in enumerate(d)))
  return {'name':k,'url':u,'pages':len(d),'title':d[0].get_text()[:200]}
 except Exception as e:return {'name':k,'url':u,'error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=9) as ex:
 out=[]
 for x in ex.map(fetch,urls.items()):out.append(x);print(json.dumps(x,ensure_ascii=False),flush=True)
(S/'manifest.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
