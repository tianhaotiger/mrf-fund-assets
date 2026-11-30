exec(open('work/mrf_history_2016_20261110/fetch_extra.py').read().split('with concurrent.futures.ThreadPoolExecutor')[0])
items=[('hang_cei_'+str(y),'https://fundsresearch.investments.hsbc.com.cn/RBWM/Casdocument.aspx?documentid='+str(i))for y,i in[(2016,132550117),(2017,170621167),(2018,220251185),(2019,276511078),(2020,334319784)]]
items+=[('hang_index_page','https://fundsresearch.investments.hsbc.com.cn/RBWM/FundDocuments.aspx?code=&fund=968029&query=fixed')]
with concurrent.futures.ThreadPoolExecutor(6)as ex:
 for r in ex.map(lambda x:save(*x),items):print(r,flush=True)
