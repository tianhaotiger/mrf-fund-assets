import requests,json,fitz
from pathlib import Path
B=Path('work/mrf_launch_20261110/sources/other')
s=requests.Session()
base='https://www.htscamc.com/htsc/apiv2/assetManagementUal/commonRequest'
h={'User-Agent':'Mozilla/5.0','Origin':'https://www.htscamc.com','Referer':'https://www.htscamc.com/htscamc/announceDetail/968153/4884/T0002'}
j=s.post(base,data={'path':'/fundController/queryLawsInfoDetail','id':4884,'action':'61450','taskid':'0017'},headers=h,timeout=25).json()
print('API',j.get('code'),j.get('msg'))
files=j.get('resultData',{}).get('fileList',[])
if files:
  u=files[0]['annexUrl']
  r=s.get(u,headers={'User-Agent':'Mozilla/5.0','Referer':'https://www.htscamc.com/'},timeout=35)
  print('download',r.status_code,len(r.content))
  if r.status_code==200 and r.content[:4]==b'%PDF':
    p=B/'csop_launch_original.pdf';p.write_bytes(r.content)
    d=fitz.open(p);p.with_suffix('.txt').write_text('\n'.join(f'=== PDF PAGE {i+1} ===\n'+page.get_text(sort=True) for i,page in enumerate(d)))
    p.with_suffix('.meta.json').write_text(json.dumps({'url':'https://www.htscamc.com/htscamc/announceDetail/968153/4884/T0002','status':r.status_code,'pages':len(d),'bytes':len(r.content),'retrieval':'公开详情API获取附件并即时下载。保留稳定公告链接，未保留临时签名下载地址'},ensure_ascii=False))
