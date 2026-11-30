exec(open('work/mrf_history_2016_20261110/fetch_extra.py').read().split('with concurrent.futures.ThreadPoolExecutor')[0])
items=[]
for r in json.load(open('work/official_sources/other/chinaamc_HKSFIAF_docs.json'))['result']:
 if r['ssLanguage']=='EN'and r['ssSubject']in['Annual Report 2018','Annual Report 2019','Annual Report 2020']:
  y=r['ssSubject'][-4:];items.append(('chinaamc_alloc_'+y,'https://www.chinaamc.com.hk/jeecg-boot/sys/common/static/'+r['ssFileFormat']))
for r in json.load(open('work/official_sources/other/cisi_docs.json'))['data']:
 if r['title']in ['2020年度审计报告','2019年审计报告']:
  items.append(('cisi_'+r['title'][:4],json.loads(r['cols'])['fileList'][0]['file_path']))
items+=[('hang_index_2017','https://uk1.ccb.com/cn/fund/news/upload/20180726_1532571887/20180726102434996961.pdf'),('hang_page','https://fundsresearch.investments.hsbc.com.cn/RBWM/FundDocuments.aspx?code=&fund=968007&query=fixed'),('hang_product_page','https://www.hangsenginvestment.com/zh-cn/individual-investor/our-products/fund-details/?FundClass=A&FundUnit=NA&TrustNo=H01801')]
for y in[2017,2019,2020]:items.append((f'income_{y}',f'https://www.incomepartners.com/system/files/IP_Managed_Volatility_High_Yield_Bond_Fund_Annual%20Report%20{y}.pdf'))
items+=[('zeal_2017_simplified','https://cdn-thweb.tianhongjijin.com.cn/fundnotice/行健宏扬中国基金2017年年报.pdf')]
with concurrent.futures.ThreadPoolExecutor(8)as ex:
 for r in ex.map(lambda x:save(*x),items):print(r,flush=True)
