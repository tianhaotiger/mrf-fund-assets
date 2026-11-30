import requests,concurrent.futures,pathlib,json,fitz
P=pathlib.Path('work/mrf_history_20261110/sources/amundi_bea_boc')
urls={
 'bea_series_annual2023':'https://www.buim.com/images/data/Fundinfo/AR/20240430_BEA_Union_Investment_Series_2023AR.pdf',
 'bea_series_annual2021a':'https://www.buim.com/images/data/Fundinfo/AR/20220429_BEA_Union_Investment_Series_2021AR.pdf',
 'bea_series_annual2021b':'https://www.buim.com/images/data/Fundinfo/AR/20220430_BEA_Union_Investment_Series_2021AR.pdf',
 'bea_capital_annual2023':'https://www.buim.com/images/data/Fundinfo/AR/20240430_BEA_Union_Investment_Capital_Growth_Fund_2023AR.pdf',
 'amundi_annual2023_mirror':'https://cms.hangseng.com/ods/0c00001sy9/odar/0c00001sy9odar1343567e_20231231.pdf',
}
h={'Referer':'https://fundf10.eastmoney.com/','User-Agent':'Mozilla/5.0'}
for code in ['968016','968156','968152','968022','968030']:urls['em_'+code]='https://api.fund.eastmoney.com/f10/JJGG?fundcode='+code+'&pageIndex=1&pageSize=1000&type=3'
def one(kv):
 k,u=kv
 try:
  r=requests.get(u,timeout=55,headers=h);out={'name':k,'url':u,'status':r.status_code,'bytes':len(r.content)}
  if r.content.startswith(b'%PDF'):
   (P/(k+'.pdf')).write_bytes(r.content);d=fitz.open(stream=r.content,filetype='pdf');out['pages']=len(d);out['title']=d[0].get_text()[:250];(P/(k+'.txt')).write_text(''.join(f'\n===PDF PAGE {i+1}===\n'+s.get_text(sort=True) for i,s in enumerate(d)))
  elif k.startswith('em_') and r.status_code==200:(P/(k+'.json')).write_text(r.text);out['count']=len(r.json().get('Data',[]));out['total_count']=r.json().get('TotalCount')
  return out
 except Exception as e:return {'name':k,'url':u,'error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
 results=[]
 for x in ex.map(one,urls.items()):print(json.dumps(x,ensure_ascii=False),flush=True);results.append(x)
(P/'initial_downloads.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
