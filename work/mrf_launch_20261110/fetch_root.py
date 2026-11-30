import concurrent.futures
import json
from pathlib import Path
import subprocess
from urllib.parse import quote
from pypdf import PdfReader

BASE=Path(__file__).resolve().parent
OUT=BASE/'sources/root'
URLS={
    'efund_equity_launch_2026':'https://pdf.dfcfw.com/pdf/H2_AN202610151830483817_1.pdf',
    'gaoteng_usd_launch_2021':'https://www.zofund.com/tempdir/minisite/20210808/8adfa8c2-af18-447d-b0a6-cfa277b86bb3_1628437121398.pdf',
    'gaoteng_launch_2021':'https://www.zofund.com/tempdir/minisite/20211022/d297e172-4d17-4d1c-a15d-71838a462861_1634903393892.pdf',
    'ubs_launch_2021':'https://pdf.dfcfw.com/pdf/H2_AN202110131522320924_1.pdf',
    'haitong_launch_2019':'https://pdf.dfcfw.com/pdf/H2_AN201908211344768652_1.pdf',
    'haitong_newclasses_2021':'https://fund.ccb.com/cn/fund/news/upload/20210326_1616750974/20210326173019470027.pdf',
}


def fetch(item):
    name,url=item
    pdf=OUT/(name+'.pdf')
    result=subprocess.run(['curl','-sSL','--fail','--max-time','50',quote(url,safe=':/?=&%'),'-o',str(pdf)],capture_output=True,text=True)
    row={'name':name,'url':url,'file':str(pdf),'exit':result.returncode}
    if not result.returncode:
        try:
            reader=PdfReader(pdf)
            texts=[p.extract_text(extraction_mode='layout') or '' for p in reader.pages]
            pdf.with_suffix('.txt').write_text('\n\n'.join(f'===PDF PAGE {i+1}===\n{t}' for i,t in enumerate(texts)))
            row['pages']=len(texts)
        except Exception as error:
            row['error']=str(error)
    else:
        row['error']=result.stderr
    print(json.dumps(row,ensure_ascii=False),flush=True)
    return row


with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
    rows=list(pool.map(fetch,URLS.items()))
(BASE/'root_sources.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
