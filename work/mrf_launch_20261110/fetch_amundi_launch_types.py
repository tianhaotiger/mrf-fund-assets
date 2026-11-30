import json,pathlib,requests,concurrent.futures
B=pathlib.Path('work/mrf_launch_20261110/sources/amundi_bea_boc');x=json.load(open('work/mrf_history_20261110/amundi_history.json'));codes=[c['code']for f in x['funds']for c in f['mrf_classes_input']]
def fetch(args):
 code,typ=args;rows=[]
 for pg in range(1,5):
  p=B/f'em_{code}_type{typ}_{pg}.json'
  if p.exists():d=json.load(open(p))
  else:
   u=f'https://api.fund.eastmoney.com/f10/JJGG?fundcode={code}&pageIndex={pg}&pageSize=100&type={typ}'
   try:d=requests.get(u,headers={'Referer':f'https://fundf10.eastmoney.com/jjgg_{code}.html'},timeout=40).json();p.write_text(json.dumps(d,ensure_ascii=False,indent=2))
   except:return []
  a=d.get('Data')or[];rows.extend({'code':code,'type':typ,**r}for r in a)
  if len(a)<100:break
 return rows
rows=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=15)as ex:
 for rs in ex.map(fetch,[(c,t)for c in codes for t in [1,6]]):rows.extend(rs)
(B/'all_type1_6.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
sel=[r for r in rows if any(w in r.get('TITLE','')for w in ['发售','首次','增加在内地','增加基金份额','新增基金份额'])]
(B/'launch_candidates_1_6.json').write_text(json.dumps(sel,ensure_ascii=False,indent=2))
seen=set()
for r in sel:
 if r['ID']not in seen:print(r['code'],r['PUBLISHDATEDesc'],r['TITLE'],r['ID']);seen.add(r['ID'])
# Download selected issuer-original announcements plus one current prospectus per fund.
selected={r['ID']:r for r in sel}
for f in x['funds']:
 cc=f['mrf_classes_input'][0]['code'];rs=[r for r in rows if r['code']==cc and '招募说明书' in r['TITLE']]
 if rs:selected[rs[0]['ID']]=rs[0]
def pdf(r):
 id=r['ID'];p=B/(id+'.pdf');u=f'https://pdf.dfcfw.com/pdf/H2_{id}_1.pdf'
 try:
  if not p.exists():res=requests.get(u,timeout=60);res.raise_for_status();p.write_bytes(res.content)
  import fitz
  d=fitz.open(p);t='\n'.join(f'\n[[PDF PAGE {i+1}]]\n'+p.get_text(sort=True)for i,p in enumerate(d));p.with_suffix('.txt').write_text(t)
  return {**r,'url':u,'file':str(p.resolve()),'pages':len(d),'text_length':len(t)}
 except Exception as e:return {**r,'url':u,'error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=12)as ex:man=list(ex.map(pdf,selected.values()))
(B/'downloads_manifest.json').write_text(json.dumps(man,ensure_ascii=False,indent=2))
print('PDFS',len(man))
