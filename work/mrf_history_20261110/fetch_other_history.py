from pathlib import Path
import concurrent.futures,json,requests,fitz,urllib3
urllib3.disable_warnings()
B=Path(__file__).parent/'sources'/'other';B.mkdir(parents=True,exist_ok=True)
def fetch(key,url):
 try:
  r=requests.get(url,timeout=55,verify='ccbintl'not in url);meta={'url':url,'status':r.status_code,'bytes':len(r.content)}
  if r.content[:4]==b'%PDF':
   (B/(key+'.pdf')).write_bytes(r.content);d=fitz.open(stream=r.content,filetype='pdf');meta['pages']=len(d);(B/(key+'.txt')).write_text('\n'.join('=== PDF PAGE %s ===\n%s'%(i+1,p.get_text(sort=True))for i,p in enumerate(d)))
  else:(B/(key+'.html')).write_text(r.text)
  (B/(key+'.meta.json')).write_text(json.dumps(meta,ensure_ascii=False));return key,meta['status'],meta.get('pages'),meta['bytes']
 except Exception as e:return key,str(e)
def batch(items):
 with concurrent.futures.ThreadPoolExecutor(8)as ex:print(list(ex.map(lambda x:fetch(*x),items)))
if __name__=='__main__':
 items=[]
 for k,fid in [('vpclassic','vpaf'),('vphigh','vphy'),('vpasian','vaif')]:
  for y in [2023,2021]:items.append((f'{k}_{y}',f'https://www.valuepartners-group.com/ftp/files/reports/{fid}/004_annual_report/eng/{fid}_annual_report_{y}-12-31_en.pdf'))
 for k,fid in [('chinaamc_alloc','HKSFIAF'),('chinaamc_rmbig','HKSRIGIF')]:
  for r in json.load(open(Path('work/official_sources/other')/f'chinaamc_{fid}_docs.json'))['result']:
   for y in [2023,2022]:
    if r['ssLanguage']=='EN'and str(y)in r['ssSubject']and 'Annual Report'in r['ssSubject']and'Announcement'not in r['ssSubject']and 'Semi'not in r['ssSubject']:items.append((f'{k}_{y}','https://www.chinaamc.com.hk/jeecg-boot/sys/common/static/'+r['ssFileFormat']))
 # CISI original metadata gives annual report URLs by year.
 for r in json.load(open('work/official_sources/other/cisi_docs.json'))['data']:
  if any(str(y)in r['title']for y in[2021,2023])and any(t in r['title']for t in ['年度','年报']):
   row=json.loads(r['cols']);y=next(y for y in [2021,2023]if str(y)in r['title']);items.append((f'cisi_{y}',row['fileList'][0]['file_path']))
 batch(items)
