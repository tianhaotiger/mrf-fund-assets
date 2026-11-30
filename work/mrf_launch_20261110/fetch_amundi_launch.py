import json,pathlib,requests,concurrent.futures
BASE=pathlib.Path('work/mrf_launch_20261110/sources/amundi_bea_boc');BASE.mkdir(exist_ok=True,parents=True)
x=json.load(open('work/mrf_history_20261110/amundi_history.json'))
codes=[c['code']for f in x['funds']for c in f['mrf_classes_input']]
def fetch(code):
 out=[]
 for page in range(1,7):
  p=BASE/f'em_{code}_{page}.json'
  if p.exists():d=json.load(open(p))
  else:
   u=f'https://api.fund.eastmoney.com/f10/JJGG?fundcode={code}&pageIndex={page}&pageSize=100&type=0'
   try:r=requests.get(u,headers={'Referer':f'https://fundf10.eastmoney.com/jjgg_{code}.html'},timeout=40);r.raise_for_status();d=r.json();p.write_text(json.dumps(d,ensure_ascii=False,indent=2))
   except Exception as e:return code,str(e)
  rows=d.get('Data') or [];out.extend(rows)
  if len(rows)<100:break
 rows=[{'code':code,**r}for r in out if any(z in r.get('TITLE','')for z in ['发售','首次','获准','获批','注册','新增','增加基金份额','人民币份额','中国证监会'])]
 return code,rows
allrows=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=12)as ex:
 for code,rows in ex.map(fetch,codes):
  if isinstance(rows,str):print(code,'ERROR',rows,flush=True)
  else:allrows.extend(rows);print(code,len(rows),flush=True)
(BASE/'launch_candidates.json').write_text(json.dumps(allrows,ensure_ascii=False,indent=2))
for r in allrows:print(r['code'],r['PUBLISHDATEDesc'],r['TITLE'],r['ID'])
