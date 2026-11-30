import concurrent.futures
import json
import sys
from pathlib import Path
from urllib.parse import urljoin

import bs4
import fitz
import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
root = Path(__file__).parent
items = json.loads(Path(sys.argv[1]).read_text())

def fetch(item):
    key, url = item['key'], item['url']
    try:
        r = requests.get(url, timeout=45, verify=False)
        out = {'key': key, 'url': url, 'final_url': r.url, 'status': r.status_code}
        if r.content[:4] == b'%PDF':
            (root / (key + '.pdf')).write_bytes(r.content)
            doc = fitz.open(stream=r.content, filetype='pdf')
            text = '\n\n'.join(f'=== PDF PAGE {i+1} ===\n' + p.get_text(sort=True) for i,p in enumerate(doc))
            (root / (key + '.txt')).write_text(text)
            out['pages'] = len(doc)
        else:
            (root / (key + '.html')).write_text(r.text)
            soup = bs4.BeautifulSoup(r.text, 'html.parser')
            (root / (key + '.txt')).write_text(soup.get_text('\n', strip=True))
            out['links'] = [{'text': a.get_text(' ',strip=True), 'url': urljoin(r.url,a['href'])} for a in soup.find_all('a',href=True)]
            out['scripts'] = [urljoin(r.url,s['src']) for s in soup.find_all('script',src=True)]
        (root / (key + '.meta.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2))
        return {'key':key,'status':r.status_code,'pages':out.get('pages'),'link_count':len(out.get('links',[]))}
    except Exception as e:
        return {'key':key,'error':str(e)}

with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
    for result in pool.map(fetch, items):
        print(json.dumps(result,ensure_ascii=False),flush=True)
