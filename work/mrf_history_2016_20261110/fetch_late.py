exec(open('work/mrf_history_2016_20261110/fetch_extra.py').read().split('with concurrent.futures.ThreadPoolExecutor')[0])
items=[('zeal_hsbc_page','https://fundsresearch.investments.hsbc.com.cn/RBWM/FundDocuments.aspx?code=&fund=968006&query=fixed'),('vpasian_2018','https://www.valuepartners-group.com/ftp/files/reports/vaif/004_annual_report/eng/vaif_annual_report_2018-12-31_en.pdf'),('csop_2020','https://www.csopasset.com/en/products/selected-usd-bond/documents'),('zeal_th_page','https://www.thfund.com.cn/fund/968006/notice')]
with concurrent.futures.ThreadPoolExecutor(4)as ex:
 for r in ex.map(lambda x:save(*x),items):print(r,flush=True)
