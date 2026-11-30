import concurrent.futures
import html
import json
from pathlib import Path
import re
import subprocess
from pypdf import PdfReader

BASE = Path(__file__).resolve().parent
OUT = BASE / 'sources/root'


def get(url):
    return subprocess.check_output(['curl', '-sSL', '--fail', '--max-time', '65', url])


def listing(code):
    url = f'https://fundsresearch.investments.hsbc.com.cn/RBWM/FundDocuments.aspx?code=&fund={code}&query=fixed'
    content = get(url)
    (OUT / f'hsbc_list_{code}.html').write_bytes(content)
    reports = []
    for row in re.findall(r'<tr[^>]*>(.*?)</tr>', content.decode('utf8'), re.S):
        link = re.search(r'href="(Casdocument[^"<>]+)">([^<>]+)</a>', row)
        dates = re.findall(r'20\d{2}-\d{2}-\d{2}', row)
        if link and dates and '2016' <= dates[-1][:4] <= '2020':
            reports.append({'code': code, 'title': html.unescape(link.group(2)), 'date': dates[-1], 'url': 'https://fundsresearch.investments.hsbc.com.cn/RBWM/' + html.unescape(link.group(1))})
    return reports


def fetch(report):
    try:
        content = get(report['url'])
        iframe = re.search(r'<iframe src="([^"]+)', content.decode('utf8', errors='replace'))
        if iframe:
            report['pdf_url'] = html.unescape(iframe.group(1))
            content = get(report['pdf_url'])
        if not content.startswith(b'%PDF'):
            raise ValueError('not PDF')
        name = f"{report['code']}_{report['date']}"
        path = OUT / (name + '.pdf')
        path.write_bytes(content)
        reader = PdfReader(path)
        texts = [page.extract_text(extraction_mode='layout') or '' for page in reader.pages]
        path.with_suffix('.txt').write_text('\n\n'.join(f'===PDF PAGE {i+1}===\n{text}' for i, text in enumerate(texts)))
        report.update({'file': str(path), 'pages': len(texts)})
    except Exception as error:
        report['error'] = str(error)
    print(json.dumps(report, ensure_ascii=False), flush=True)
    return report


with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    listings = list(pool.map(listing, ['968151', '968117', '968056']))
rows = [row for listing_rows in listings for row in listing_rows]
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    results = list(pool.map(fetch, rows))
(BASE / 'root_hsbc_manifest.json').write_text(json.dumps(results, ensure_ascii=False, indent=2))
