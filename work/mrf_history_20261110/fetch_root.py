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
    'efund_bond_2024': 'https://cdn.efunds.com.cn/owch/data/bulletin/20250430/易方达（香港）精选债券基金2024年年度报告.pdf',
    'efund_bond_2023': 'https://cdn.efunds.com.cn/owch/data/bulletin/20240430/易方达（香港）精选债券基金2023年年度报告.pdf',
    'efund_bond_2021': 'https://cdn.efunds.com.cn/owch/data/bulletin/20220429/易方达（香港）精选债券基金2021年年度报告.pdf',
    'efund_equity_2022': 'https://www.efunds.com.hk/uploadfiles/file/20230428181835_7189.pdf',
    'ubs_2024': 'https://pdf.dfcfw.com/pdf/H2_AN202504301664928884_1.pdf',
    'ubs_2023': 'https://pdf.dfcfw.com/pdf/H2_AN202404301632048624_1.pdf',
    'ubs_2022_candidate': 'https://cdn-thweb.tianhongjijin.com.cn/fundnotice/瑞银（香港）基金系列2022年年度报告.pdf',
    'ubs_2021': 'https://cdn-thweb.tianhongjijin.com.cn/fundnotice/瑞银（香港）基金系列2021年年度报告.pdf',
    'gaoteng_2023': 'https://www.zofund.com/upload2010/2024/04/30/053007485_375_04b81709-a3a4-3636-aa14-4144ffe02732.pdf',
    'gaoteng_2022': 'https://www.zofund.com/tempdir/minisite/20230428/ef945dfd-2df6-4144-a452-af7906aad553_1682648958419.pdf',
}


def fetch(entry):
    name, url = entry
    pdf = OUT / (name + '.pdf')
    encoded = quote(url, safe=':/?=&%')
    result = subprocess.run(['curl', '-sS', '-L', '--fail', '--max-time', '65', encoded, '-o', str(pdf)], capture_output=True, text=True)
    item = {'name': name, 'url': url, 'file': str(pdf), 'exit': result.returncode, 'error': result.stderr.strip()}
    if result.returncode == 0:
        try:
            reader = PdfReader(pdf)
            item['pages'] = len(reader.pages)
            pages = [p.extract_text(extraction_mode='layout') or '' for p in reader.pages]
            (OUT / (name + '.txt')).write_text('\n\n'.join(f'===PDF PAGE {i+1}===\n{t}' for i, t in enumerate(pages)))
            item['first_page'] = pages[0][:300]
        except Exception as error:
            item['parse_error'] = str(error)
    print(json.dumps(item, ensure_ascii=False), flush=True)
    return item


with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
    records = list(pool.map(fetch, SOURCES.items()))
(BASE / 'root_fetch_manifest.json').write_text(json.dumps(records, ensure_ascii=False, indent=2))
