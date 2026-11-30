exec(open('work/mrf_history_2016_20261110/fetch_extra.py').read().split('with concurrent.futures.ThreadPoolExecutor')[0])
items=[]
for p in B.glob('hang_cei_*.html'):
 h=p.read_text();m=re.search(r'<iframe src="(.*?)"',h)
 if m:items.append((p.stem,m[1]))
h=(B/'hang_index_page.html').read_text()
for y in[2018,2019,2020]:
 blocks=re.findall(r'<tr class="TableTitle">(.*?)</tr>',h,re.S)
 for block in blocks:
  if str(y)+'-12-31'in block:
   doc=re.search(r'documentid=(\d+)',block).group(1)
   html=raw('https://fundsresearch.investments.hsbc.com.cn/RBWM/Casdocument.aspx?documentid='+doc).decode();m=re.search(r'<iframe src="(.*?)"',html)
   if m:items.append(('hang_index_'+str(y),m[1]));break
with concurrent.futures.ThreadPoolExecutor(8)as ex:
 for r in ex.map(lambda x:save(*x),items):print(r[0],r[1].get('is_pdf')if isinstance(r[1],dict)else r[1],flush=True)
