import csv
import json
from pathlib import Path

import openpyxl
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
HIST = 'https://www.safe.gov.cn/safe/file/file/20260106/0f147e5357eb4c12a6406fc575cc21e8.xlsx'
QUERY = 'https://www.safe.gov.cn/AppStructured/hlw/RMBQuery.do?startDate=2026-01-01&endDate=2026-09-30&queryYN=true'
names = {'USD': '美元', 'EUR': '欧元', 'HKD': '港元', 'AUD': '澳元', 'CAD': '加元'}
daily = []
sheet = openpyxl.load_workbook(ROOT / 'fx_safe_history_1994_2025.xlsx', read_only=True, data_only=True).active
values = iter(sheet.values)
header = next(values)
for row in values:
    d = row[0]
    if d and '2024-01-01' <= str(d) <= '2025-12-31':
        daily.append({'date': str(d), 'rates': {c: float(row[header.index(n)]) / 100 for c, n in names.items()}, 'source_url': HIST})
soup = BeautifulSoup((ROOT / 'fx_safe_2026_query.html').read_text(), 'html.parser')
rows = soup.select('#InfoTable tr')
header = [cell.get_text(' ', strip=True) for cell in rows[0].find_all('th')]
for tr in rows[1:]:
    row = [cell.get_text(' ', strip=True) for cell in tr.find_all('td')]
    if row:
        daily.append({'date': row[0], 'rates': {c: float(row[header.index(n)]) / 100 for c, n in names.items()}, 'source_url': QUERY})
daily.sort(key=lambda r: r['date'])
latest = {}
for row in daily:
    if '2024-01' <= row['date'][:7] <= '2026-09':
        latest[row['date'][:7]] = row
assert len(latest) == 33
records = []
for month, row in sorted(latest.items()):
    for currency, value in row['rates'].items():
        records.append({'month': month, 'currency': currency, 'cny_per_unit': value, 'fx_date': row['date'], 'method': 'SAFE月末最后公布日人民币汇率中间价，原表100外币折人民币/100', 'source_url': row['source_url']})
    records.append({'month': month, 'currency': 'CNY', 'cny_per_unit': 1.0, 'fx_date': None, 'method': '人民币本币', 'source_url': None})
    records.append({'month': month, 'currency': 'CNH', 'cny_per_unit': None, 'fx_date': None, 'method': '待取得CNH/CNY或CNH/USD有来源历史汇率，未强制1:1', 'source_url': None})
(ROOT / 'fx_monthly.json').write_text(json.dumps(records, ensure_ascii=False, indent=2))
(ROOT / 'fx_safe_daily.json').write_text(json.dumps(daily, ensure_ascii=False, indent=2))
with (ROOT / 'fx_monthly.csv').open('w', encoding='utf-8-sig', newline='') as file:
    writer = csv.DictWriter(file, fieldnames=list(records[0]))
    writer.writeheader()
    writer.writerows(records)
print(json.dumps({'daily_rows': len(daily), 'months': len(latest), 'records': len(records), 'available': sum(r['cny_per_unit'] is not None for r in records), 'cnH_missing': 33, 'sample_latest': records[-7:]}, ensure_ascii=False))
