import concurrent.futures,json,pathlib,requests,fitz,shutil
old=pathlib.Path('work/official_sources/amundi_bea_boc')
out=pathlib.Path('work/mrf_reports_20261110/sources/amundi_bea_boc');out.mkdir(parents=True,exist_ok=True)
manifest=json.load(open(old/'source_manifest.json'))
urls={k:manifest[k] for k in ['amundi_annual','bea_series_interim','bea_capital_interim','boc_aw_interim','boc_aw_annual','boc_invest_annual']}
urls['amundi_interim']='https://www.amundi.com.hk/dl/doc/periodic-report/HK0000319415/ENG/HKG/RETAIL/20260831'
urls.update({
 'bea_series_annual2025':'https://www.buim.com/images/data/Fundinfo/AR/20260430_BEA_Union_Investment_Series_2025AR.pdf?m=1777516091',
 'bea_capital_annual2025':'https://www.buim.com/images/data/Fundinfo/AR/20260430_BEA_Union_Investment_Capital_Growth_Fund_2025AR.pdf?m=1777515488',
 'boc_invest_interim':'https://www.boci-pru.com.hk/Doc/Unit_Trust_Fund_Reports_C/BOCHK_IR.pdf',
})
def fetch(item):
 name,url=item;target=out/(name+'.pdf')
 if (old/(name+'.pdf')).exists():shutil.copy2(old/(name+'.pdf'),target)
 elif not target.exists():
  r=requests.get(url,timeout=80);r.raise_for_status();assert r.content[:4]==b'%PDF';target.write_bytes(r.content)
 doc=fitz.open(target)
 pages={str(i+1):p.get_text(sort=True) for i,p in enumerate(doc)}
 (out/(name+'.txt')).write_text(''.join(f'\n===PDF PAGE {k}===\n{v}' for k,v in pages.items()))
 (out/(name+'_pages.json')).write_text(json.dumps(pages,ensure_ascii=False))
 return name,len(doc),pages['1'][:350]
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
 for result in pool.map(fetch,urls.items()):print(result,flush=True)
(out/'manifest.json').write_text(json.dumps(urls,ensure_ascii=False,indent=2))
