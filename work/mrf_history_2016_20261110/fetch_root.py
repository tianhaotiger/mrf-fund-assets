import concurrent.futures
import json
from pathlib import Path
import subprocess
from urllib.parse import quote
from pypdf import PdfReader

BASE = Path(__file__).resolve().parent
OUT = BASE / 'sources/root'
OUT.mkdir(parents=True, exist_ok=True)
SOURCES = {
    'efund_bond_2018': 'https://www.efunds.com.hk/uploadfiles/file/20190430152636_7332.pdf',
    'efund_bond_2017semi': 'https://www.efunds.com.hk/uploadfiles/file/20170830221021_3924.pdf',
    'efund_bond_2020semi': 'https://www.efunds.com.hk/uploadfiles/file/20210409134922_3868.pdf',
    'efund_equity_2019': 'https://www.efunds.com.hk/uploadfiles/file/20200501014137_1531.pdf',
    'efund_equity_2020semi': 'https://www.efunds.com.hk/uploadfiles/file/20200831113442_5927.pdf',
    'gaoteng_2020': 'https://www.zofund.com/tempdir/minisite/20211022/8c350fd1-8931-4879-bf20-7b0ba0d212c0_1634903355110.pdf',
    'haitong_2019': 'https://fund.ccb.com/cn/fund/news/upload/20200429_1588153874/20200429175151917609.pdf',
    'haitong_2020': 'https://fund.ccb.com/cn/fund/news/upload/20210429_1619686634/20210429165745520328.pdf',
    'haitong_2018': 'https://fund.ccb.com/cn/fund/news/upload/20190820_1566265142/20190820094053034491.pdf',
    'ubs_2019': 'https://cdn-thweb.tianhongjijin.com.cn/fundnotice/瑞银（香港）基金系列2019年年度报告.pdf',
    'ubs_2020': 'https://cdn-thweb.tianhongjijin.com.cn/fundnotice/瑞银（香港）基金系列2020年年度报告.pdf',
}


def fetch(entry):
    name, url = entry
    pdf = OUT / (name + '.pdf')
    if not pdf.exists():
        result = subprocess.run(['curl', '-sSL', '--fail', '--max-time', '65', quote(url, safe=':/?=&%'), '-o', str(pdf)], capture_output=True, text=True)
        if result.returncode:
            return {'name': name, 'url': url, 'error': result.stderr}
    try:
        reader = PdfReader(pdf)
        pages = [p.extract_text(extraction_mode='layout') or '' for p in reader.pages]
        pdf.with_suffix('.txt').write_text('\n\n'.join(f'===PDF PAGE {i+1}===\n{t}' for i, t in enumerate(pages)))
        item = {'name': name, 'url': url, 'file': str(pdf), 'pages': len(pages), 'first_page': pages[0][:200]}
    except Exception as error:
        item = {'name': name, 'url': url, 'error': str(error)}
    print(json.dumps(item, ensure_ascii=False), flush=True)
    return item


with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
    records = list(pool.map(fetch, SOURCES.items()))
(BASE / 'root_fetch_manifest.json').write_text(json.dumps(records, ensure_ascii=False, indent=2))
