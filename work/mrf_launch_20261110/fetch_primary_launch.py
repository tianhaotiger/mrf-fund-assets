import requests,pathlib,re,fitz,json
from bs4 import BeautifulSoup
B=pathlib.Path('work/mrf_launch_20261110/sources/amundi_bea_boc')
for label,code in [('amundi_def','968184'),('amundi_bal','968187')]:
 u=f'https://fundsresearch.investments.hsbc.com.cn/RBWM/FundDocuments.aspx?fund={code}&query=operation';h=requests.get(u,timeout=30).text;soup=BeautifulSoup(h,'html.parser');a=next(a for a in soup.find_all('a')if '发售公告'in a.get_text());url='https://fundsresearch.investments.hsbc.com.cn/RBWM/'+a['href'];h2=requests.get(url,timeout=30).text;s2=BeautifulSoup(h2,'html.parser');iframe=s2.find('iframe',id='docFrame');doc_url=iframe['src'];r=requests.get(doc_url,timeout=40);print(label,r.status_code,len(r.content),r.headers.get('Content-Type'));p=B/(label+'_hsbc_launch.pdf');p.write_bytes(r.content)
 try:
  d=fitz.open(p);txt='\n'.join(f'[[PDF PAGE {i+1}]]\n'+p.get_text(sort=True)for i,p in enumerate(d));p.with_suffix('.txt').write_text(txt);(B/(label+'_hsbc_launch_source.json')).write_text(json.dumps({'source_url':url,'document_name':a.get_text().strip(),'pages':len(d)},ensure_ascii=False,indent=2));
  for i,p in enumerate(d):
   t=re.sub(r'\s+',' ',p.get_text());z=t.find('公开销售的开始日期');
   if z>=0:print('DATE',i+1,t[z:z+65])
 except Exception as e:print('ERR',str(e))
# Redact public document service access parameter from retained HTML snapshots.
for p in B.glob('*.html'):
 t=p.read_text();t=re.sub(r'((?:[?&]|&amp;)key=)[^&\"\'\s<>]+',r'\1REDACTED',t);p.write_text(t)
p=B/'amundi_def_hsbc.pdf'
if p.exists()and p.read_bytes()[:4]!=b'%PDF':p.rename(B/'amundi_def_hsbc_resolver.html')
for name,u in [('bocim_hkfunds','https://www.bocim.com/hkfunds/')]:
 r=requests.get(u,timeout=40);r.encoding=r.apparent_encoding;(B/(name+'.html')).write_text(r.text);print(name,r.status_code,len(r.content));print('scripts',re.findall(r'<script[^>]+src=[\"\']([^\"\']+)',r.text))
