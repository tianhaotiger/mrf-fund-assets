from pathlib import Path
p=Path(__file__).parent/'assemble_other_history.py'
s=p.read_text()
insert='''# Full Income class vectors, copied from original tables and visually checked for scanned 2021/2022 pages.
INAMES=[('1A USD Distribution','USD'),('1A USD Accumulation','USD'),('1E USD Distribution','USD'),('2A USD Distribution','USD'),('2A USD Accumulation','USD'),('2B RMB Distribution','CNY'),('2B RMB Accumulation','CNY'),('2C USD Distribution','USD'),('2D HKD Distribution','HKD'),('2D HKD Accumulation','HKD'),('2E AUD Distribution','AUD'),('2E AUD Accumulation','AUD'),('2F AUD-Hedged Distribution','AUD'),('2F AUD-Hedged Accumulation','AUD'),('2G USD-Hedged Distribution','USD'),('2G USD-Hedged Accumulation','USD'),('2I SGD-Hedged Distribution','SGD'),('2I SGD-Hedged Accumulation','SGD'),('2K EUR-Hedged Distribution','EUR'),('2K EUR-Hedged Accumulation','EUR'),('2L HKD-Hedged Distribution','HKD'),('2L HKD-Hedged Accumulation','HKD'),('2XB RMB Accumulation','CNY'),('2XG USD-Hedged Accumulation','USD'),('4C USD-Hedged Accumulation','USD')]
IVALS={2021:[11291041,50003742,11489817,94622719,34408127,104879498,32055320,21702987,61113236,4652595,739601,56316,8045363,4486621,116358623,18701755,12986594,4855802,7907954,2987894,7168913,784364,49881068,27810884,6001334],2022:[9037632,60455379,5922568,55408279,23187137,45658908,19602915,14851689,40862393,3940652,142642,49006,5143005,3911335,82801192,12087053,9825340,4584428,5244529,465788,2824028,265926,8166698,None,3674781]}
for y,values in IVALS.items():
 r=get(31,y);p=87 if y==2021 else 86;rows=[]
 for (n,c),a in zip(INAMES,values):
  if a is None:continue
  code='968122'if n.startswith('2XB ')else'968123'if n.startswith('2XG ')else None
  rows.append(cls('Class '+n+' Units',c,a,'CNY',p,code))
 r['all_share_classes']=rows;r.pop('all_classes_coverage',None);recalc(r)
for y,p in [(2024,91),(2023,92)]:
 r=get(31,y);rows=[]
 for m in re.finditer(r'(Class .*?Units)\\s+([\\d,]+)\\s+([\\d.]+)',pt('income_annual2025',p)):
  name=re.sub(r'\\s+',' ',m[1]);cc=next(c for c in ['USD','HKD','RMB','CNH','AUD','EUR','SGD']if c in name)
  code='968122'if 'Class 2XB 'in name else'968123'if 'Class 2XG 'in name else'968121'if 'Class 2X CNH'in name else None
  row=cls(name,'CNY'if cc in['RMB','CNH']else cc,int(m[2].replace(',','')),'CNY',p,code,nav=float(m[3]));row['nav_currency']='CNY';rows.append(row)
 r['all_share_classes']=rows;r.pop('all_classes_coverage',None);recalc(r)
for y in [2021,2022,2023,2024]:
 r=get(31,y);nonmrf=[c for c in r['all_share_classes']if not c.get('code')];nonmrf_total=sum(c['assets_native']for c in nonmrf)
 assert sum(c['assets_native']for c in r['all_share_classes'])==r['total_net_assets_native'],(y,'Income full-class mismatch')
 r.update(mrf_total_net_assets_native=r['total_net_assets_native']-nonmrf_total,mrf_total_asset_currency='CNY',mrf_subtotal_status='差额法完整合计，逐类仍保留未列缺口',mrf_total_method='总净资产减完整非MRF类别直接资产',mrf_non_mrf_total_native=nonmrf_total,mrf_non_mrf_coverage='原报绩效表逐类列全部期末正余额类别，已逐一记录完整非MRF向量，类别合计精确等于母基金同口径总净资产。未列个别MRF类仍留空。',mrf_non_mrf_classes=nonmrf)
for y in range(2021,2026):
 r=get(20,y);nonmrf=[c for c in r['all_share_classes']if not c.get('code')];nonmrf_total=sum(c['assets_native']for c in nonmrf)
 assert abs(sum(c['assets_native']for c in r['all_share_classes'])-r['total_net_assets_native'])<.01,(y,'Bosera full-class mismatch')
 r.update(mrf_non_mrf_total_native=nonmrf_total,mrf_non_mrf_classes=nonmrf,mrf_non_mrf_coverage='非MRF完整向量取all_share_classes中未标所选PRC代码的普通A USD、I USD及如有S类。所有期末正余额类别已经逐一记录，合计精确等于选定交易总净资产。PRC I RMB明确零见当期原报份额附注。未列PRC A/I USD个别金额继续留空。')
'''
needle='# Final structured output'
assert needle in s
s=s.replace(needle,insert+'\n'+needle)
p.write_text(s)
