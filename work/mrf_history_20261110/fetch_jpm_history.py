import requests,fitz,json,concurrent.futures
from pathlib import Path
B=Path('work/mrf_history_20261110/sources/jpm');B.mkdir(exist_ok=True,parents=True)
urls={
'jpm_ut_2023':'https://www.twfhclife.com.tw/wp-content/uploads/摩根東協基金-財務報告書.pdf',
'jpm_ut_2022':'https://am.jpmorgan.com/content/dam/jpm-am-aem/emea/lu/en/regulatory/annual-report/jpmf-unit-trust-range-annual-report-ce-en.pdf',
'jpm_sar_2024':'https://am.jpmorgan.com/content/dam/jpm-am-aem/asiapacific/hk/zh/regulatory/semi-annual-report/sfin_jfsarhkf.pdf',
'pictet_2023':'https://pdf.dfcfw.com/pdf/H2_AN202401311619774875_1.pdf',
'hsbc_ift_high2023':'https://pdf.dfcfw.com/pdf/H2_AN202311301613036268_1.pdf',
'hsbc_cit_high2023':'https://pdf.dfcfw.com/pdf/H2_AN202311301613036153_1.pdf',
'hsbc_cit_2023_cninfo':'https://static.cninfo.com.cn/finalpage/2023-11-30/1218487650.PDF',
'hsbc_cit_2024_a':'https://dataclouds.cninfo.com.cn/sjother2/fund/2025/20250923/b8942fa08eb44dfd909ff2a0aba065c6.pdf',
'hsbc_cit_2024_b':'https://dataclouds.cninfo.com.cn/sjother2/fund/2025/20250923/91e04b7d596045aeba51ea0acbe72706.pdf',
}
def fetch(kv):
 name,url=kv;p=B/(name+'.pdf');meta=dict(name=name,url=url)
 try:
  if p.exists() and p.read_bytes().startswith(b'%PDF'):data=p.read_bytes()
  else:
   r=requests.get(url,timeout=100);data=r.content;meta['http_status']=r.status_code
   if data.startswith(b'%PDF'):p.write_bytes(data)
  if data.startswith(b'%PDF'):
   d=fitz.open(stream=data,filetype='pdf');meta.update(pages=len(d),bytes=len(data),source_pdf=str(p),head='\n'.join(x.get_text()for x in list(d)[:2])[:1200]);p.with_suffix('.txt').write_text('\n'.join(f'=== PDF PAGE {i+1} ===\n'+x.get_text(sort=True)for i,x in enumerate(d)));print(name,len(d),meta['head'][:140].replace('\n',' '),flush=True)
  else:print(name,meta.get('http_status'),len(data),'notpdf',flush=True)
 except Exception as e:meta['error']=str(e);print(name,'ERROR',type(e).__name__,flush=True)
 return meta
with concurrent.futures.ThreadPoolExecutor(max_workers=5)as ex:out=list(ex.map(fetch,urls.items()))
(B/'initial_downloads.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
