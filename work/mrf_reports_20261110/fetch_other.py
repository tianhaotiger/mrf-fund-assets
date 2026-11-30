from pathlib import Path
import requests,json,fitz,concurrent.futures,urllib3
urllib3.disable_warnings()
B=Path(__file__).parent/'sources'/'other';B.mkdir(exist_ok=True,parents=True)
S=[
 ('chinaamc_alloc_annual2025','https://www.chinaamc.com.hk/jeecg-boot/sys/common/static/chinaamc/resources/EN-25FIAF-AFS(clean)_cover.pdf'),
 ('chinaamc_rmbig_annual2025','https://www.chinaamc.com.hk/jeecg-boot/sys/common/static/chinaamc/resources/E-25RIGIF-AFS_cover.pdf'),
 ('vpclassic_annual2025','https://www.valuepartners-group.com/ftp/files/reports/vpaf/004_annual_report/eng/vpaf_annual_report_2025-12-31_en.pdf'),
 ('vphigh_annual2025','https://www.valuepartners-group.com/ftp/files/reports/vphy/004_annual_report/eng/vphy_annual_report_2025-12-31_en.pdf'),
 ('vpasian_annual2025','https://www.valuepartners-group.com/ftp/files/reports/vaif/004_annual_report/eng/vaif_annual_report_2025-12-31_en.pdf'),
 ('income_annual2025','https://www.incomepartners.com/system/files/IP_Managed_Volatility_High_Yield_Bond_Fund_Annual_Report_2025_2.pdf'),
 ('cisi_annual2025','https://ossfile.xyzq.com.hk/rc-upload-1777454054751-85CCAF-2025AnnualReport.pdf'),
 ('bosera_annual2025','https://www.bosera.com.hk/api/infobase/downloadattfile.do?attachmentId=4E57622F4966553544417352744436564C674E4C7830576555476B31466F706432325744366364793635544A'),
 ('ccb_annual2025','https://www.ccbintl.com.hk/English/down.html?id=33683&type=1'),
 ('hangseng_annual2025','https://www.hangsenginvestment.com/cms/ivp/hsvm/document/HSIS_ar_e.pdf'),
]
def save(k,u):
 try:
  r=requests.get(u,timeout=60,verify='ccbintl' not in u);meta={'url':u,'status':r.status_code,'title':k};(B/(k+'.meta.json')).write_text(json.dumps(meta,ensure_ascii=False))
  if r.content[:4]==b'%PDF':
   (B/(k+'.pdf')).write_bytes(r.content);d=fitz.open(stream=r.content,filetype='pdf');(B/(k+'.txt')).write_text('\n'.join('=== PDF PAGE %s ===\n%s'%(i+1,p.get_text(sort=True)) for i,p in enumerate(d)));return k,r.status_code,len(d)
  (B/(k+'.html')).write_text(r.text);return k,r.status_code,len(r.content)
 except Exception as e:return k,str(e)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(8)as ex:print(list(ex.map(lambda x:save(*x),S)))
