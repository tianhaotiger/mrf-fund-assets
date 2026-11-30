exec(open('work/mrf_history_2016_20261110/fetch_extra.py').read().split('with concurrent.futures.ThreadPoolExecutor')[0])
items=[('zeal_emlist','https://api.fund.eastmoney.com/f10/JJGG?fundcode=968006&pageIndex=1&pageSize=100&type=3'),('zeal_th_notices','https://www.thfund.com.cn/notice_list?field_notice_fund=968006'),('zeal_2016_sina','https://vip.stock.finance.sina.com.cn/fund/go.php/vAkFundInfo_JJGKXX/q/1585552.phtml')]
with concurrent.futures.ThreadPoolExecutor(3)as ex:
 for r in ex.map(lambda x:save(*x),items):print(r,flush=True)
