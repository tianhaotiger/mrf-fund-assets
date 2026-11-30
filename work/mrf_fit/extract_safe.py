import calendar
import csv
import json
import re
from decimal import Decimal
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parent
PAGE_URL = 'https://www.safe.gov.cn/safe/2018/0424/8884.html'
PDF_URL = 'https://www.safe.gov.cn/safe/file/file/20261106/b3074d026ed04701975a5cc7a8562d33.pdf'
document = fitz.open(ROOT / 'safe_202609.pdf')
pattern = re.compile(r'(20\d{2})\.(\d{2})\.(\d{2})\s+([\d,]+\.\d+)\s+([\d,]+(?:\.\d+)?)\s+([\d,]+\.\d+)')
records = []
raw_errors = []
for page_number, page in enumerate(document, 1):
    text = page.get_text(sort=True)
    for match in pattern.finditer(text):
        year, month, day = map(int, match.group(1, 2, 3))
        outflow, inflow, net = [Decimal(match.group(i).replace(',', '')) for i in [4, 5, 6]]
        difference = outflow - inflow - net
        if difference:
            raw_errors.append({'month': f'{year:04d}-{month:02d}', 'outflow_minus_inflow_minus_reported_net_wan': str(difference)})
        records.append({
            'month': f'{year:04d}-{month:02d}',
            'month_end': f'{year:04d}-{month:02d}-{calendar.monthrange(year, month)[1]:02d}',
            'reported_as_of_date': f'{year:04d}-{month:02d}-{day:02d}',
            'target_cny_100m': float(net / Decimal(10000)),
            'cumulative_outflow_cny_100m': float(outflow / Decimal(10000)),
            'cumulative_inflow_cny_100m': float(inflow / Decimal(10000)),
            'target_raw_wan_cny': str(net),
            'outflow_raw_wan_cny': str(outflow),
            'inflow_raw_wan_cny': str(inflow),
            'pdf_page': page_number,
            'source_url': PDF_URL,
        })
records.sort(key=lambda row: row['month'])
months = [row['month'] for row in records]
assert len(months) == len(set(months))
expected = [f'{year:04d}-{month:02d}' for year in range(2016, 2027) for month in range(1, 13) if '2016-01' <= f'{year:04d}-{month:02d}' <= '2026-09']
assert months == expected
assert max(abs(Decimal(row['outflow_minus_inflow_minus_reported_net_wan'])) for row in raw_errors) <= Decimal('.01')
with (ROOT / 'safe_monthly.csv').open('w', encoding='utf-8-sig', newline='') as file:
    writer = csv.DictWriter(file, fieldnames=list(records[0]))
    writer.writeheader()
    writer.writerows(records)
(ROOT / 'safe_monthly.json').write_text(json.dumps(records, ensure_ascii=False, indent=2))

definitions = {
    'metric_name': '香港基金内地发行销售累计净汇出金额',
    'direction': '北上互认基金。内地投资者资金从内地汇至香港为汇出，从香港汇回内地为汇入。',
    'identity': '累计净汇出金额 = 累计汇出金额 - 累计汇入金额。使用原表公布净额，不以另行计算覆盖0.01万元舍入差异。',
    'raw_unit': '万元人民币',
    'output_unit': '人民币亿元',
    'conversion': '原表万元人民币 / 10000',
    'not_asset_valuation': '该表为跨境资金收付累计净额。基金净资产同时受投资损益、汇率、分红及跨境收付时点等影响，因此拟合时只能作为用户指定的规模代理目标，不能据此确认内地持有净资产或真实份额归属。',
    'capital_and_income': '操作指引第十一条明确通过募集专户汇出或汇入申购及赎回资金。公开统计表未单列本金、收益或分红，不能进一步断言其仅为本金，亦不能量化收益影响。附2列明募集专户可从基金香港相关账户收款或向该账户划款，并含利息、税费等账户范围。',
    'source_page': PAGE_URL,
    'source_pdf': PDF_URL,
    'page_publication_date': '2026-10-30',
    'observed_date': '2026-11-09',
    'guideline_page': 'https://www.safe.gov.cn/safe/2015/1109/21969.html',
    'guideline_document': 'https://www.safe.gov.cn/safe/file/file/20170726/ad03063cf4fe4b55bff3817e8d28d9aa.doc',
    'statistical_system': 'https://www.stats.gov.cn/fw/bmdcxmsp/bmzd/202404/t20240423_1948663.html',
    'policy_2025': 'https://www.safe.gov.cn/safe/2025/0110/25637.html',
}
(ROOT / 'safe_definitions.json').write_text(json.dumps(definitions, ensure_ascii=False, indent=2))
qa = {
    'rows': len(records),
    'first_month': months[0],
    'last_month': months[-1],
    'latest': records[-1],
    'missing_months': [],
    'duplicate_months': [],
    'page_count': len(document),
    'raw_net_arithmetic_differences': raw_errors,
    'max_raw_net_arithmetic_difference_wan_cny': float(max(abs(Decimal(row['outflow_minus_inflow_minus_reported_net_wan'])) for row in raw_errors)),
    'non_calendar_month_end_rows': [r for r in records if r['month_end'] != r['reported_as_of_date']],
    'jump_2025_01': {
        'prior_cny_100m': next(r['target_cny_100m'] for r in records if r['month'] == '2024-12'),
        'current_cny_100m': next(r['target_cny_100m'] for r in records if r['month'] == '2025-01'),
        'difference_cny_100m': next(r['target_cny_100m'] for r in records if r['month'] == '2025-01') - next(r['target_cny_100m'] for r in records if r['month'] == '2024-12'),
        'verified_in_visual': 'safe_page_1.png',
        'independent_official_snapshot': 'https://www.safe.gov.cn/shenzhen/file/file/20251113/88ee019bfb494e518c87196ec5afe169.pdf',
        'explanation': '当前PDF原文确有跳变，未发现单位、列序、跨页、年份解析问题，且历史官方附件亦有同值。未查到口径修订说明。',
    },
}
(ROOT / 'safe_qa.json').write_text(json.dumps(qa, ensure_ascii=False, indent=2))
print(json.dumps(qa, ensure_ascii=False, indent=2))
