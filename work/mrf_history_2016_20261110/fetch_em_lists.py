import urllib.request,urllib.parse,json,concurrent.futures
from pathlib import Path
B=Path(__file__).parent/'sources/other'
def get(k,code):
 try:
  u=f'https://api.fund.eastmoney.com/f10/JJGG?fundcode={code}&pageIndex=1&pageSize=1000&type=3';d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0','Referer':'https://fundf10.eastmoney.com/'}),timeout=40).read();(B/(k+'_emlist.json')).write_bytes(d);r=json.loads(d);rows=[(x['TITLE'],x['ID'])for x in r['Data']if any(y in x['TITLE']for y in['2016','2017','2018','2019','2020','2021'])and any(s in x['TITLE']for s in['年度','年报'])];return(k,len(r['Data']),r.get('TotalCount'),rows)
 except Exception as e:return(k,str(e))
with concurrent.futures.ThreadPoolExecutor(4)as ex:
 for r in ex.map(lambda x:get(*x),[('income','968121'),('csop','968153'),('bosera','968057'),('fidelity','968209')]):print(r,flush=True)
