import requests,fitz,json,concurrent.futures,re,bs4
from pathlib import Path
B=Path('work/mrf_launch_20261110');S=B/'sources'
items=[
('jpm_div_old','https://www.cifm.com/fund/968048/announce/202204/P020220429350909548926.pdf'),
('jpm_atrb_old','https://www.cifm.com/fund/968000/announce/202501/P020250120544944061338.pdf'),
('jpm_bond_old','https://static.cninfo.com.cn/finalpage/2025-03-18/1222826308.PDF'),
('jpm_tech_old','https://www.cifm.com/fund/968062/announce/202507/P020250711641879467749.pdf'),
('jpm_growth_old','https://www.cifm.com/fund/968073/announce/202507/P020250711644016067303.pdf'),
('jpm_pacific_old','https://www.cifm.com/fund/968010/announce/202507/P020250711642620515164.pdf'),
('jpm_pacific_new2024','https://static.cninfo.com.cn/finalpage/2024-10-29/1221547933.PDF'),
('jpm_atrb_icn','https://www.cifm.com/fund/968000/announce/202604/P020260421694871306112.pdf'),
('jpm_bond_icn','https://www.cifm.com/fund/968052/announce/202604/P020260421697935526100.pdf'),
('jpm_div_icn','https://pdf.dfcfw.com/pdf/H2_AN202604221821413646_1.pdf'),
('jpm_aehi_icn','https://www.cifm.com/fund/968213/announce/202606/P020260611312014320216.pdf'),
('schroder_new2024','https://pdf.dfcfw.com/pdf/H2_AN202411251641045353_1.pdf'),
('pictet_new2025jan','https://pdf.dfcfw.com/pdf/H2_AN202501101641878500_1.pdf'),
('pictet_new2025jul','https://pdf.dfcfw.com/pdf/H2_AN202506271698406432_1.pdf'),
('hsbc_highincome_initial','https://pdf.dfcfw.com/pdf/H2_AN202007091390505829_1.pdf'),
('hsbc_wave_notice','https://pdf.dfcfw.com/pdf/H2_AN202505281680692462_1.pdf')]
def fetch(job):
 id,u=job;p=S/(id+'.pdf')
 try:
  if not p.exists():
   r=requests.get(u,timeout=45)
   if r.content[:4]!=b'%PDF':return dict(id=id,url=u,status=r.status_code,size=len(r.content))
   p.write_bytes(r.content)
  d=fitz.open(p);(S/(id+'.txt')).write_text('\n\f\n'.join(pg.get_text() for pg in d));return dict(id=id,url=u,status='downloaded',path=str(p),pages=len(d))
 except Exception as e:return dict(id=id,url=u,error=str(e)[:200])
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:out=list(pool.map(fetch,items))
(B/'more_manifest.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
for r in out:print(r['id'],r.get('status'),r.get('pages'),flush=True)
