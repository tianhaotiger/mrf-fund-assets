exec(open('work/mrf_history_2016_20261110/fetch_extra.py').read().split('with concurrent.futures.ThreadPoolExecutor')[0])
items=[('zeal_2017','https://pdf.dfcfw.com/pdf/H2_AN201804271132229265_1.pdf'),('zeal_2018','https://pdf.dfcfw.com/pdf/H2_AN202007091390506308_1.pdf')]
with concurrent.futures.ThreadPoolExecutor(2)as ex:
 for r in ex.map(lambda x:save(*x),items):print(r,flush=True)
