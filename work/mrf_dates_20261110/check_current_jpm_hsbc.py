import requests,fitz,json,concurrent.futures
from pathlib import Path
B=Path('work/mrf_dates_20261110/sources')
urls={
'jpm_unit_annual_current':'https://am.jpmorgan.com/content/dam/jpm-am-aem/asiapacific/hk/en/regulatory/annual-report/afin_jf.pdf',
'jpm_unit_semi_current':'https://am.jpmorgan.com/content/dam/jpm-am-aem/asiapacific/hk/en/regulatory/semi-annual-report/sfin_jf.pdf',
'jpm_sar_annual_current':'https://am.jpmorgan.com/content/dam/jpm-am-aem/asiapacific/hk/en/regulatory/annual-report/afin_jfsarhkf.pdf',
'hsbc_ift_annual_current':'https://www.assetmanagement.hsbc.com.hk/api/v1/download/document/hk0000349503/hk/en/annual%20report',
'hsbc_ift_semi_current':'https://www.assetmanagement.hsbc.com.hk/api/v1/download/document/hk0000349503/hk/en/semi%20annual%20report',
'hsbc_cit_annual_current':'https://www.assetmanagement.hsbc.com.hk/api/v1/download/document/hk0000886041/hk/en/annual%20report',
'hsbc_cit_semi_current':'https://www.assetmanagement.hsbc.com.hk/api/v1/download/document/hk0000317518/hk/en/semi%20annual%20report',
}
def fetch(kv):
 name,url=kv
 try:
  r=requests.get(url,timeout=90);record=dict(name=name,url=url,status=r.status_code,bytes=len(r.content))
  if r.content.startswith(b'%PDF'):
   p=B/(name+'.pdf');p.write_bytes(r.content);d=fitz.open(p);record.update(pages=len(d),first_text='\n'.join(d[i].get_text() for i in range(min(3,len(d))))[:2500],source_pdf=str(p));p.with_suffix('.txt').write_text('\n'.join(p.get_text(sort=True)for p in d))
  print(name,record.get('pages'),record.get('first_text','')[:350].replace('\n',' '),flush=True)
  return record
 except Exception as e:return dict(name=name,url=url,error=str(e))
with concurrent.futures.ThreadPoolExecutor(max_workers=4)as ex:out=list(ex.map(fetch,urls.items()))
Path('work/mrf_dates_20261110/current_jpm_hsbc_checks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
