import requests,bs4,re,json,concurrent.futures
from pathlib import Path
B=Path('work/mrf_launch_20261110');S=B/'sources';S.mkdir(exist_ok=True)
codes=['968075','968076','968168','968175','968176','968213','968223','968044','968220','968013','968165','968000','968163','968219','968050','968221','968061','968101','968110','968111','968072','968010','968162','968090','968099','968100','968079','968177','968159','968160','968034']
def inventory(code):
 url=f'https://fundsresearch.investments.hsbc.com.cn/RBWM/FundDocuments.aspx?fund={code}&query=operation'
 try:
  r=requests.get(url,timeout=35);s=bs4.BeautifulSoup(r.text,'html.parser');out=[]
  for a in s.find_all('a',href=True):
   t=a.get_text(' ',strip=True)
   if any(v in t for v in ['发售公告','招募说明','补充说明','增加在内地','新增份额','份额类别']):
    tr=a.find_parent('tr');out.append({'code':code,'title':t,'url':requests.compat.urljoin(url,a['href']),'row_text':tr.get_text(' ',strip=True) if tr else None})
  return {'code':code,'listing_url':url,'documents':out,'tail':s.get_text(' ',strip=True)[-1600:]}
 except Exception as e:return {'code':code,'error':str(e)[:200]}
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
 out=list(pool.map(inventory,codes))
(B/'inventories.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
for x in out:
 print(x['code'],len(x.get('documents',[])))
 for d in x.get('documents',[]):print(' ',d['title'],d['url'])
