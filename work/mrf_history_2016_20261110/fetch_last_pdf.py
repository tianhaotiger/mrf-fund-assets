exec(open('work/mrf_history_2016_20261110/fetch_extra.py').read().split('with concurrent.futures.ThreadPoolExecutor')[0])
items=[('income_2020_em','https://pdf.dfcfw.com/pdf/H2_AN202107011501076205_1.pdf'),('bosera_2018_em','https://pdf.dfcfw.com/pdf/H2_AN202007091390505746_1.pdf')]
with concurrent.futures.ThreadPoolExecutor(2)as ex:
 for r in ex.map(lambda x:save(*x),items):print(r,flush=True)
