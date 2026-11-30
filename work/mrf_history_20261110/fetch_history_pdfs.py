import json,pathlib,requests,fitz,concurrent.futures
P=pathlib.Path('work/mrf_history_20261110/sources/amundi_bea_boc')
urls={
'bea_series_2023':'https://www.buim.com/images/data/Fundinfo/AR/Annual_Report_2023_BU_Investment_Series.pdf',
'bea_series_2021':'https://pdf.dfcfw.com/pdf/H2_AN202204301562446201_1.pdf',
'bea_capital_2023':'https://www.buim.com/images/data/Fundinfo/AR/Annual_Report_2023_BEA-Union-Investment-Capital-Growth-Fund.pdf',
'bea_capital_2021':'https://www.buim.com/images/data/Fundinfo/AR/Annual-Report-2021_Capital-Growth-Fund.pdf',
'boc_aw_2024':'https://pdf.dfcfw.com/pdf/H2_AN202503031644005927_1.pdf',
'boc_aw_2023':'https://pdf.dfcfw.com/pdf/H2_AN202402291624093421_1.pdf',
'boc_aw_2022':'https://pdf.dfcfw.com/pdf/H2_AN202302281583852458_1.pdf',
'boc_aw_2021':'https://pdf.dfcfw.com/pdf/H2_AN202203011549897380_1.pdf',
}
for code,n in [('968022','boci_global'),('968030','boci_hk')]:
 q=json.load(open(P/('em_'+code+'.json')))
 for y in range(2021,2025):
  ann=next(x for x in q['Data'] if x['PUBLISHDATEDesc'][:4]==str(y) and '中期报告' in x['TITLE'])
  urls[n+'_'+str(y)]='https://pdf.dfcfw.com/pdf/H2_'+ann['ID']+'_1.pdf'

def one(kv):
 k,u=kv
 try:
  r=requests.get(u,timeout=75);x={'name':k,'url':u,'status':r.status_code,'bytes':len(r.content)}
  if r.content.startswith(b'%PDF'):
   (P/(k+'.pdf')).write_bytes(r.content);d=fitz.open(stream=r.content,filetype='pdf');x['pages']=len(d);x['title']=d[0].get_text()[:250];(P/(k+'.txt')).write_text(''.join(f'\n===PDF PAGE {i+1}===\n'+s.get_text(sort=True) for i,s in enumerate(d)))
  return x
 except Exception as e:return {'name':k,'url':u,'error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=7) as ex:
 out=[]
 for x in ex.map(one,urls.items()):print(json.dumps(x,ensure_ascii=False),flush=True);out.append(x)
(P/'history_downloads.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
