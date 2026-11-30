import concurrent.futures
import csv
import datetime as dt
import json
import time
from pathlib import Path

import requests

ROOT = Path('/Users/tianhaotiger/Documents/Codex/2026-11-09/zai')
OUT = ROOT / 'work/mrf_fit'
RAW = OUT / 'morningstar_sizes'
RAW.mkdir(parents=True, exist_ok=True)
records = json.loads((ROOT / 'work/mrf_rebuild/export_data.json').read_text())['records']


def collect(record):
    sid = record['sec_id']
    url = f'https://www.morningstar.cn/cn-api/v2/funds/{sid}/sizes'
    destination = RAW / f'{sid}.json'
    old = ROOT / f'work/mrf_rebuild/cn_{sid}_sizes.json'
    if destination.exists():
        return sid, json.loads(destination.read_text()), 'existing', None
    if old.exists():
        data = json.loads(old.read_text())
        destination.write_text(json.dumps(data, ensure_ascii=False))
        return sid, data, 'same_day_prior_query', None
    last_error = None
    for attempt in range(3):
        try:
            response = requests.get(url, timeout=35, headers={'User-Agent': 'Mozilla/5.0', 'Referer': f'https://www.morningstar.cn/fund/{sid}.html'})
            response.raise_for_status()
            data = response.json()
            if not isinstance(data.get('data'), dict):
                raise ValueError(str(data)[:250])
            destination.write_text(json.dumps(data, ensure_ascii=False))
            return sid, data, 'fresh_query', None
        except Exception as exc:
            last_error = str(exc)
            time.sleep(1 + attempt * 2)
    return sid, None, 'failed', last_error


manifest = []
responses = {}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    futures = [pool.submit(collect, record) for record in records]
    for future in concurrent.futures.as_completed(futures):
        sid, data, mode, error = future.result()
        responses[sid] = data
        manifest.append({'sec_id': sid, 'source_url': f'https://www.morningstar.cn/cn-api/v2/funds/{sid}/sizes', 'retrieval_mode': mode, 'error': error})
        if len(manifest) % 20 == 0 or error:
            print(json.dumps({'done': len(manifest), 'total': len(records), 'error': error}), flush=True)

(OUT / 'history_retrieval_manifest.json').write_text(json.dumps({'fetched_at_utc': dt.datetime.now(dt.timezone.utc).isoformat(), 'records': manifest}, ensure_ascii=False, indent=2))

observations = []
coverage = []
for record in records:
    sid = record['sec_id']
    data = (responses.get(sid) or {}).get('data', {})
    share_points = data.get('fundClassSizes') or []
    fund_points = data.get('fundSizes') or []
    seen = set()
    duplicate_dates = []
    for kind, series in [('share_class_net_assets', share_points), ('whole_fund_assets', fund_points)]:
        for point in series:
            date = point.get('k')
            value = point.get('v')
            if date is None or value is None:
                continue
            key = (kind, date)
            if key in seen:
                duplicate_dates.append(key)
            seen.add(key)
            observations.append({
                'sec_id': sid,
                'fund_id': record['fund_id'],
                'fund_name': record['fund_name'],
                'share_name': record['name'],
                'status': record['status'],
                'status_raw': record['status_raw'],
                'inception_date': record['inception_date'],
                'currency': record['currency'],
                'date': date,
                'month': date[:7],
                'is_calendar_month_end': date == (dt.date.fromisoformat(date).replace(day=28) + dt.timedelta(days=4)).replace(day=1).__sub__(dt.timedelta(days=1)).isoformat(),
                'metric': kind,
                'amount_native_100m': float(value),
                'amount_native': float(value) * 100000000,
                'source_url': f'https://www.morningstar.cn/cn-api/v2/funds/{sid}/sizes',
            })
    share_valid = [p for p in share_points if p.get('v') is not None and p.get('k')]
    recent = [p for p in share_valid if p['k'] >= '2024-01-01']
    coverage.append({
        'sec_id': sid,
        'fund_id': record['fund_id'],
        'fund_name': record['fund_name'],
        'name': record['name'],
        'status': record['status'],
        'status_raw': record['status_raw'],
        'currency': record['currency'],
        'inception_date': record['inception_date'],
        'share_observations': len(share_valid),
        'first_share_date': min((p['k'] for p in share_valid), default=None),
        'last_share_date': max((p['k'] for p in share_valid), default=None),
        'share_observations_since_2024': len(recent),
        'fund_observations': len(fund_points),
        'first_fund_date': min((p['k'] for p in fund_points), default=None),
        'last_fund_date': max((p['k'] for p in fund_points), default=None),
        'duplicate_dates': duplicate_dates,
        'source_url': f'https://www.morningstar.cn/cn-api/v2/funds/{sid}/sizes',
    })

observations.sort(key=lambda r: (r['sec_id'], r['metric'], r['date']))
(OUT / 'morningstar_history_long.json').write_text(json.dumps(observations, ensure_ascii=False, indent=2))
with (OUT / 'morningstar_history_long.csv').open('w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=list(observations[0]))
    writer.writeheader()
    writer.writerows(observations)
(OUT / 'morningstar_history_coverage.json').write_text(json.dumps(coverage, ensure_ascii=False, indent=2))
with (OUT / 'morningstar_history_coverage.csv').open('w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=list(coverage[0]))
    writer.writeheader()
    writer.writerows(coverage)
print(json.dumps({'done': len(records), 'observations': len(observations), 'share_obs': sum(r['metric'] == 'share_class_net_assets' for r in observations), 'failures': sum(r['error'] is not None for r in manifest)}, ensure_ascii=False), flush=True)
