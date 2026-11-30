import json
from pathlib import Path
from bs4 import BeautifulSoup

root = Path('/Users/tianhaotiger/Documents/Codex/2026-11-09/zai/work')
source_dir = root / 'official_sources/root'
funds = []

for product_id, group_id, fund_name, report_currency, entries, total in [
    (16, 30, '易方达（香港）精选债券基金', 'USD', [
        ('Class A (Acc) HKD', 'HKD', 12315815, 879672.44, 109.79, 7, None),
        ('Class A (Dis) HKD', 'HKD', 1423482, 121750.20, 91.68, 7, None),
        ('Class A (Acc) USD', 'USD', 9838613, 768014.65, 12.81, 7, None),
        ('Class A (Dis) USD', 'USD', 5935958, 642704.31, 9.23, 7, None),
        ('Class A (Acc) RMB', 'CNY', 5329133, 315251.30, 114.75, 7, None),
        ('Class A (Dis) RMB', 'CNY', 1654189, 121650.65, 92.31, 7, None),
        ('Class I (Acc) USD', 'USD', 341274839, 29883290.33, 11.42, 8, None),
        ('Class I2 (Dis) USD', 'USD', 30303169, 2303136.48, 13.15, 8, None),
        ('Class MRF M USD', 'USD', 42357218, 4219013.01, 10.03, 8, '968119.OF'),
        ('Class MRF M RMB', 'CNY', 814507143, 48201088.08, 114.71, 8, '968117.OF'),
        ('Class MRF M RMB Hedged', 'CNY', 1075337603, 67169481.86, 108.68, 8, '968118.OF'),
        ('Class X (Acc) USD', 'USD', 100768, 9772.46, 10.31, 8, None),
    ], 2340377930),
    (11, 48, '易方达（香港）中国股票股息基金', 'HKD', [
        ('Class A (Dis) HKD', 'HKD', 42309105, 329572.51, 128.37, 6, None),
        ('Class A (Acc) HKD', 'HKD', 129003901, 908993.03, 141.91, 6, None),
        ('Class A (Acc) USD', 'USD', 164095829, 1663360.04, 12.58, 6, None),
        ('Class A (Acc) RMB', 'CNY', 30422770, 225503.52, 116.79, 6, None),
        ('Class A (Dis) RMB', 'CNY', 2107095, 16679.21, 109.36, 6, None),
        ('Class I (Dis) HKD', 'HKD', 5207029, 39552.72, 131.64, 7, None),
        ('Class X (Acc) HKD', 'HKD', 1470674, 17250.91, 85.25, 7, None),
        ('Class X (Acc) USD', 'USD', 44374820, 398759.00, 14.19, 7, None),
    ], 418991223),
]:
    assert sum(entry[2] for entry in entries) == total
    info_url = f'https://www.efunds.com.hk/products/{product_id}/info/'
    docs_url = f'https://www.efunds.com.hk/products/{product_id}/documents/'
    soup = BeautifulSoup((source_dir / f'efund{product_id}_documents.html').read_text(), 'html.parser')
    documents = {}
    for li in soup.select('li'):
        option = li.find('option')
        if not option:
            continue
        label = li.get_text(' ', strip=True)
        key = 'monthly' if 'Monthly' in label else 'semiannual' if 'Semi Annual' in label else 'prospectus' if 'Explanatory' in label else None
        if key:
            documents[key] = 'https://www.efunds.com.hk' + option['value']
    info = BeautifulSoup((source_dir / f'efund{product_id}_info.html').read_text(), 'html.parser').select_one('.mktInfo')
    columns = json.loads(info['data-array'])
    listing = json.loads(info['data-scls'])
    public_classes = {row['name']: columns[int(row['pos'])] for row in listing.values()}
    classes = []
    for name, currency, assets, units, nav, page, code in entries:
        public = public_classes.get(name)
        classes.append({
            'class_name': name, 'share_currency': currency, 'asset_currency': report_currency,
            'assets_native': assets, 'assets_date': '2026-06-30',
            'assets_method': '中报直接披露各份额持有人应占净资产（HKFRS口径）',
            'assets_source_url': documents['semiannual'], 'assets_source_page': page,
            'units': units, 'unit_nav': nav, 'unit_nav_currency': currency, 'units_date': '2026-06-30',
            'isin': public[11] if public else None,
            'wind_code': code,
            'mrf_status': '已确认互认' if code else '非互认份额（A/I/X类）',
            'mrf_source_url': documents['prospectus'],
            'issued_status': '2026-06-30有在外份额',
            'issued_date': '2026-06-30',
            'issued_source_url': documents['semiannual'],
            'issued_source_page': page,
            'current_nav_source_url': info_url if public else None,
            'notes': '财报资产金额统一按' + report_currency + '列示，与份额计价币种区分。' + ('X类不在香港公开零售月报清单，但中报有正份额。' if 'Class X' in name else ''),
        })
    funds.append({
        'group_id': group_id, 'fund_name': fund_name, 'manager': '易方达资产管理（香港）有限公司',
        'latest_monthly_date': '2026-09-30', 'latest_monthly_url': documents['monthly'],
        'share_classes': classes, 'registry_source_url': info_url,
        'latest_share_assets_date': '2026-06-30', 'latest_share_assets_url': documents['semiannual'],
        'reported_fund_assets_native': total, 'reported_fund_assets_currency': report_currency,
        'reported_fund_assets_date': '2026-06-30', 'share_assets_sum_native': total,
        'registry_coverage': '官网当前净值清单与最新中报正份额并集，另补内地M类发行资料',
        'notes': '9月月报仅披露全基金规模，未披露各份额净资产。份额规模来自6月30日中报，可加总与同日全基金净资产一致。',
    })

hangseng_url = 'https://cms.hangseng.com/cms/ivp/hsvm/document/e_HSIS_ir.pdf'
for group_id, fund_name, page, entries, total in [
    (2, '恒生中国企业指数基金', 206, [
        ('Class A HKD Income', 'HKD', 256804, 25.91, None),
        ('Class A HKD Accumulation', 'HKD', 3808127, 36.47, '968008.OF'),
        ('Class A1 HKD Accumulation', 'HKD', 7405500, 8.95, None),
        ('Class D HKD Accumulation', 'HKD', 6467505, 0.9222, None),
        ('Class A AUD Hedged Accumulation', 'AUD', 162412, 48.20, None),
        ('Class A RMB Hedged Accumulation', 'CNY', 536432, 12.26, None),
        ('Class M RMB Hedged Accumulation', 'CNY', 78770250, 1.4114, '968007.OF'),
    ], 343307025),
    (11, '恒生指数基金', 209, [
        ('Class A1 HKD Accumulation', 'HKD', 18890763, 10.41, None),
        ('Class A HKD Income', 'HKD', 95119080, 27.37, None),
        ('Class D HKD Accumulation', 'HKD', 11221822, 1.0804, None),
        ('Class A AUD Hedged Accumulation', 'AUD', 519047, 64.30, None),
        ('Class A RMB Hedged Accumulation', 'CNY', 2233484, 16.57, None),
        ('Class M RMB Hedged Accumulation', 'CNY', 350601791, 1.0299, '968029.OF'),
        ('Class A USD Accumulation', 'USD', 561958, 75.4974, None),
    ], 3286129881),
]:
    classes = []
    for name, currency, units, nav, code in entries:
        classes.append({
            'class_name': name, 'share_currency': currency, 'assets_native': units * nav,
            'asset_currency': 'HKD', 'assets_date': '2026-06-30',
            'assets_method': '同日财报NAV×期末流通份额近似测算，NAV按财报显示精度',
            'assets_source_url': hangseng_url, 'assets_source_page': page,
            'units': units, 'unit_nav': nav, 'wind_code': code,
            'issued_status': '2026-06-30有在外份额', 'issued_date': '2026-06-30',
            'issued_source_url': hangseng_url, 'issued_source_page': page,
            'mrf_status': '原表内地互认份额' if code else '待确认',
            'notes': '财报NAV统一以HKD列示，份额币种另列。测算受NAV显示精度影响。',
        })
    funds.append({
        'group_id': group_id, 'fund_name': fund_name,
        'share_classes': classes, 'latest_share_assets_date': '2026-06-30',
        'latest_share_assets_url': hangseng_url,
        'latest_monthly_date': '2026-09-30',
        'latest_monthly_url': 'https://cms.hangseng.com/cms/ivp/hsvm/document/' + ('op_china_h_idx_en.pdf' if group_id == 2 else 'op_hsif_en.pdf'),
        'reported_fund_assets_native': total, 'reported_fund_assets_currency': 'HKD',
        'reported_fund_assets_date': '2026-06-30',
        'share_assets_sum_native': sum(item['assets_native'] for item in classes),
        'registry_coverage': '中报期末正流通份额清单',
        'notes': '全部份额NAV与单位数同为2026-06-30。',
    })

haitong_url = 'https://fund2.ccb.com/chn/attachDir/2026/08/2026082816252233480.pdf'
haitong_entries = [
    ('Class A USD Distribution', 'USD', 1713, 64.46, None),
    ('Class A HKD Distribution', 'HKD', 71754, 8.27, None),
    ('Class A RMB Distribution', 'CNY', 100, 9.88, None),
    ('Class A RMB Hedged Distribution', 'CNY', 100, 8.67, None),
    ('Class D USD Distribution', 'USD', 146768, 41.33, None),
    ('Class D HKD Distribution', 'HKD', 5329, 56.47, None),
    ('Class H RMB Distribution', 'CNY', 23523170, 9.5362, '968056.OF'),
    ('Class H RMB Hedged Distribution', 'CNY', 25358784, 8.1078, '968112.OF'),
    ('Class I USD Distribution', 'USD', 3015162, 48.61, None),
    ('Class I HKD Distribution', 'HKD', 2040432, 13.24, None),
    ('Class H USD Distribution', 'USD', 0, None, '968113.OF'),
]
haitong_classes = []
for name, currency, units, nav, code in haitong_entries:
    haitong_classes.append({
        'class_name': name, 'share_currency': currency, 'assets_native': units * nav if units else 0,
        'asset_currency': 'USD', 'assets_date': '2026-06-30',
        'assets_method': '期末流通份额明确为零' if units == 0 else '同日财报NAV×期末流通份额近似测算',
        'units': units, 'unit_nav': nav, 'wind_code': code,
        'assets_source_url': haitong_url, 'assets_source_page': '5-6、9' if units == 0 else '5-6',
        'issued_status': '报告期零流通份额' if units == 0 else '2026-06-30有在外份额',
        'issued_date': '2026-06-30', 'issued_source_url': haitong_url, 'issued_source_page': 9 if units == 0 else 5,
        'mrf_status': '原表内地互认份额' if code else '待确认',
        'notes': '管理人正式中报原文，由建设银行披露页面托管。报表NAV统一以USD列示。',
    })
funds.append({
    'group_id': 19, 'fund_name': '海通亚洲总收益债券基金', 'share_classes': haitong_classes,
    'latest_share_assets_date': '2026-06-30', 'latest_share_assets_url': haitong_url,
    'latest_monthly_date': '2026-09-30',
    'latest_monthly_url': 'https://gthtam.com.hk/hti_content/images/funds/Haitong_Asian_High_Yield_Bond/FundDocument/46/en-US/Haitong%20Asian%20Total%20Return%20Bond%20Fund%20-%20Fund%20Factsheet.pdf',
    'reported_fund_assets_native': 610597667, 'reported_fund_assets_currency': 'USD',
    'reported_fund_assets_date': '2026-06-30',
    'share_assets_sum_native': sum(item['assets_native'] for item in haitong_classes),
    'registry_coverage': '中报期末10个正流通份额，另列原表H美元零流通份额',
    'notes': '份额规模由同日数据近似测算，H美元份额期末数量明确为零。',
})

pictet_url = 'https://www.citibank.com.hk/global_docs/english/investments/semi_ann/pic_hk_sar_e.pdf'
pictet_names = ['I acc USD','I dm USD','M RMB','M USD','M dm RMB','P acc USD','P dm HKD','P dm USD','HI acc SGD','HI dm SGD','HM RMB','HM dm RMB','HP dm AUD','HP dm CHF','HP dm EUR','HP dm JPY','HP dm RMB','Z acc HKD','Z acc USD']
pictet_codes = {'HM RMB': '968075.OF', 'M USD': '968076.OF', 'M RMB': '968168.OF', 'M dm RMB': '968175.OF', 'HM dm RMB': '968176.OF'}
funds.append({
    'group_id': 24, 'fund_name': '百达策略收益基金', 'share_classes': [{
        'class_name': name, 'share_currency': name.split()[-1].replace('RMB', 'CNY'),
        'assets_native': None, 'assets_date': None, 'asset_currency': None,
        'assets_method': None, 'wind_code': pictet_codes.get(name),
        'issued_status': '此前财报有正份额，6/30存续待核', 'issued_date': '2026-03-31',
        'issued_source_url': pictet_url, 'issued_source_page': '15-18',
        'mrf_status': '原表内地互认份额' if name in pictet_codes else '待确认',
        'notes': '最新可取得财报截止3/31。无6/30各类份额数或单独资产。管理人官网受访问限制，发行证据采用花旗银行托管的管理人原文。',
    } for name in pictet_names],
    'latest_monthly_date': None, 'latest_monthly_url': None,
    'latest_share_assets_url': None, 'latest_share_assets_date': None,
    'registry_coverage': '3/31财报正份额清单，6/30份额存续及规模存在缺口',
    'notes': '财年9/30、中报3/31，未找到6/30逐类净资产或同日份额数。',
})

ubs_url = 'https://cdn-thweb.tianhongjijin.com.cn/fundnotice/瑞银（香港）中国机会股票基金（美元）2026年半年度报告.pdf'
ubs_entries = [
    ('Class A HKD acc', 'HKD', 192463.496, 14.540, None),
    ('Class A USD acc', 'USD', 57982.329, 136.943, None),
    ('Class I-P HKD acc', 'HKD', 2807086.649, 12.167, None),
    ('Class M RMB acc', 'CNY', 9327.100, 11.338, '968151.OF'),
]
ubs_classes = [{
    'class_name': name, 'share_currency': currency, 'assets_native': units * nav,
    'asset_currency': 'USD', 'assets_date': '2026-06-30',
    'assets_method': '同日财报NAV（统一USD）×期末流通份额待核验测算',
    'units': units, 'unit_nav': nav, 'wind_code': code,
    'assets_source_url': ubs_url, 'assets_source_page': 'PDF7-9，印刷6-8页',
    'issued_status': '2026-06-30有在外份额', 'issued_date': '2026-06-30',
    'issued_source_url': ubs_url, 'issued_source_page': 'PDF8-9，印刷7-8页',
    'mrf_status': '原表内地互认份额' if code else '待确认',
    'quality_status': '勾稽差异待核，选定规模留空',
    'notes': '天弘官方代理披露的原PDF。四类测算加总比母基金少USD37,464.77（0.0832%），超过NAV三位小数舍入上限USD1,533.43，报告未解释差异。候选测算保留，选定规模留空。',
} for name, currency, units, nav, code in ubs_entries]
funds.append({
    'group_id': 36, 'fund_name': '瑞银（香港）中国机会股票基金（美元）',
    'share_classes': ubs_classes, 'latest_share_assets_date': '2026-06-30',
    'latest_share_assets_url': ubs_url, 'reported_fund_assets_native': 45035732,
    'reported_fund_assets_currency': 'USD', 'reported_fund_assets_date': '2026-06-30',
    'share_assets_sum_native': sum(item['assets_native'] for item in ubs_classes),
    'registry_coverage': '正式6/30半年度报告原文列出4个正流通份额',
    'notes': '已取得天弘官方原PDF。四类同日测算加总差USD37,464.77（0.0832%），超舍入上限且原因未核实，选定规模留空。',
})

taiping_url = 'https://tgt.xyyh.com.cn/custody/introduct'
funds.append({
    'group_id': 47, 'fund_name': '太平大中华新动力股票基金',
    'share_classes': [{
        'class_name': 'Class B HKD', 'share_currency': 'HKD', 'assets_native': 423758508,
        'asset_currency': 'HKD', 'assets_date': '2026-06-30',
        'assets_method': '财报直接披露B类别净资产，唯一正流通类别',
        'units': 4673875, 'unit_nav': 90.67,
        'assets_source_url': taiping_url, 'assets_source_page': 'PDF5、12',
        'issued_status': '2026-06-30有在外份额', 'issued_date': '2026-06-30',
        'issued_source_url': taiping_url, 'issued_source_page': 'PDF5',
        'mrf_status': '待确认',
        'notes': '兴业银行官方托管披露入口，选择香港互认公告、定期财务报告、2026-08-31太平2026年中报。PDF5左栏为2026-06-30、右栏为2025-12-31，与PDF12一致。',
    }],
    'latest_share_assets_date': '2026-06-30', 'latest_share_assets_url': taiping_url,
    'reported_fund_assets_native': 423758508, 'reported_fund_assets_currency': 'HKD',
    'reported_fund_assets_date': '2026-06-30', 'share_assets_sum_native': 423758508,
    'registry_coverage': '中报期末只有B类正流通份额。原表R类尚无6/30发行证据。',
    'notes': 'B类直接资产与母基金一致。原表968222的登记日期2026-08-18晚于参考日，单列待核。',
})

(root / 'official_root.json').write_text(json.dumps({'funds': funds}, ensure_ascii=False, indent=2))
print([(fund['group_id'], len(fund['share_classes'])) for fund in funds])
