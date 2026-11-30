#!/usr/bin/env python3
"""Refresh the public Morningstar China northbound MRF share-class screen."""
import argparse
import datetime
import json
from pathlib import Path
import urllib.request

parser = argparse.ArgumentParser()
parser.add_argument('--output', type=Path, required=True)
parser.add_argument('--previous', type=Path)
args = parser.parse_args()
args.output.mkdir(parents=True, exist_ok=True)
url = 'https://www.morningstar.cn/cn-api/es/global-fund?size=10000'
body = {'categoryTypes': 'mrf'}
request = urllib.request.Request(url, data=json.dumps(body).encode(), headers={
    'Content-Type': 'application/json',
    'Referer': 'https://www.morningstar.cn/page.html',
    'User-Agent': 'Mozilla/5.0',
}, method='POST')
with urllib.request.urlopen(request, timeout=60) as response:
    payload = json.load(response)
rows = payload.get('data')
if not isinstance(rows, list) or not rows:
    raise ValueError('晨星MRF未返回有效清单，不能把失败当空清单。')
ids = [row.get('secId') for row in rows]
if None in ids or len(ids) != len(set(ids)):
    raise ValueError('晨星MRF清单存在无SecID或重复SecID，需要核查。')
result = {
    'queried_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'screen_page': 'https://www.morningstar.cn/page.html#/wmc',
    'method': 'POST', 'url': url, 'request_body': body,
    'row_count': len(rows), 'unique_secid_count': len(set(ids)),
    'definition': '晨星中国北上互认基金标签，内地首售及当前监管有效性须另行官方核实。',
}
if args.previous:
    previous = json.loads(args.previous.read_text())
    old_rows = previous['data'] if isinstance(previous, dict) else previous
    old_ids = {row['secId'] for row in old_rows}
    result['added'] = sorted(set(ids) - old_ids)
    result['removed'] = sorted(old_ids - set(ids))
for filename, content in [('cn_mrf_response.json', payload), ('refresh_comparison.json', result)]:
    (args.output / filename).write_text(json.dumps(content, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(result, ensure_ascii=False, indent=2))
