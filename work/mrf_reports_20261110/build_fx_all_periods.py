import bisect
import collections
import datetime
import hashlib
import json
from decimal import Decimal
from pathlib import Path
import re
import shutil
from urllib.parse import urlencode

import openpyxl
from bs4 import BeautifulSoup

ROOT=Path('work/mrf_reports_20261110')
SOURCE=ROOT/'sources/fx'
SOURCE.mkdir(parents=True,exist_ok=True)
HISTORY=Path('work/mrf_fit/fx_safe_history_1994_2025.xlsx')
QUERY=Path('work/mrf_fit/fx_safe_2026_query.html')
HISTORY_URL='https://www.safe.gov.cn/safe/file/file/20260106/0f147e5357eb4c12a6406fc575cc21e8.xlsx'
QUERY_BASE='https://www.safe.gov.cn/AppStructured/hlw/RMBQuery.do'
CURRENCY_NAMES={'USD':'美元','EUR':'欧元','JPY':'日元','HKD':'港元','GBP':'英镑','AUD':'澳元','NZD':'新西兰元','SGD':'新加坡元','CHF':'瑞士法郎','CAD':'加元'}
CURRENCIES=list(CURRENCY_NAMES)+['CNY','CNH']
INPUTS=['amundi_bea_boc_results.json','jpm_hsbc_schroder_pictet_results.json','other_results.json','root_results.json']
DATES=collections.defaultdict(list)
SNAPSHOTS=[]

def collect_dates(value,path,filename):
    if isinstance(value,dict):
        for key,item in value.items():
            period_field=('period' in key.lower() or key.lower()=='report_end' or 'reference' in key.lower() or key.lower()=='latest_available_interim_date')
            if period_field and isinstance(item,str):
                for date in re.findall(r'20\d{2}-\d{2}-\d{2}',item):
                    datetime.date.fromisoformat(date)
                    DATES[date].append({'file':filename,'json_path':path+'.'+key})
            collect_dates(item,path+'.'+key,filename)
    elif isinstance(value,list):
        for index,item in enumerate(value):
            collect_dates(item,path+f'[{index}]',filename)

for filename in INPUTS:
    raw=(ROOT/filename).read_bytes()
    SNAPSHOTS.append({'file':filename,'sha256':hashlib.sha256(raw).hexdigest()})
    collect_dates(json.loads(raw),'$',filename)

history_copy=SOURCE/HISTORY.name
query_copy=SOURCE/QUERY.name
shutil.copy2(HISTORY,history_copy)
shutil.copy2(QUERY,query_copy)
workbook=openpyxl.load_workbook(HISTORY,read_only=True,data_only=True)
sheet=workbook.active
rows=iter(sheet.values)
header=list(next(rows))
DAILY={}
for excel_row,row in enumerate(rows,2):
    raw_date=row[0]
    if not raw_date:
        continue
    date=raw_date.strftime('%Y-%m-%d') if isinstance(raw_date,(datetime.date,datetime.datetime)) else str(raw_date)[:10]
    if date[:4] not in ['2024','2025']:
        continue
    rates={}
    for currency,column_name in CURRENCY_NAMES.items():
        raw=row[header.index(column_name)]
        if raw is not None and str(raw).strip() not in ['', '-', '—', '－']:
            rates[currency]={'raw':str(raw),'raw_decimal':Decimal(str(raw))}
    DAILY[date]={'rates':rates,'source_url':HISTORY_URL,'source_file':str(history_copy.resolve()),'source_sheet':sheet.title,'source_row':excel_row}
workbook.close()

soup=BeautifulSoup(QUERY.read_text(),'html.parser')
params={element.get('name'):element.get('value') for element in soup.select('input[name]') if element.get('name') in ['startDate','endDate','queryYN']}
query_url=QUERY_BASE+'?'+urlencode(params)
html_rows=soup.select('#InfoTable tr')
html_header=[cell.get_text(' ',strip=True) for cell in html_rows[0].find_all(['th','td'])]
for html_row,tr in enumerate(html_rows[1:],2):
    row=[cell.get_text(' ',strip=True) for cell in tr.find_all('td')]
    if not row:
        continue
    date=row[0]
    rates={}
    for currency,column_name in CURRENCY_NAMES.items():
        raw=row[html_header.index(column_name)]
        if raw and raw not in ['-', '—', '－']:
            rates[currency]={'raw':raw,'raw_decimal':Decimal(raw)}
    DAILY[date]={'rates':rates,'source_url':query_url,'source_file':str(query_copy.resolve()),'source_table':'InfoTable','source_row':html_row}

available=sorted(DAILY)
records=[]
missing=[]
rolled=[]
by_date={}
for date in sorted(DATES):
    day_records={}
    for currency in CURRENCIES:
        record={'date':date,'period_end':date,'currency':currency,'rate':None,'cny_per_unit':None,'rate_decimal':None,'fx_date':None,'raw_value_per_100':None,'raw_value_text':None,'quote_unit':'100外币折人民币元','conversion':'原值 / 100','source_url':None,'url':None}
        if currency in ['CNY','CNH']:
            record.update({'rate':1.0,'cny_per_unit':1.0,'rate_decimal':'1','raw_value_per_100':100.0,'raw_value_text':'100','fx_date':None,'quote_unit':'100人民币名义金额折人民币100元','conversion':'100 / 100 = 1（名义单位假设）','method':'人民币本币名义换算' if currency=='CNY' else '离岸人民币与在岸人民币按名义金额1:1换算，系本次统一采用的名义假设','is_assumption':True,'assumption_date':date,'status':'名义假设','source_note':'CNY/CNH均按1元人民币名义金额换算。CNH=1不是该日CNH/CNY市场报价，未使用或推断市场汇率。'})
        else:
            index=bisect.bisect_right(available,date)-1
            chosen=None
            while index>=0:
                candidate=available[index]
                if currency in DAILY[candidate]['rates']:
                    chosen=candidate
                    break
                index-=1
            if chosen:
                day=DAILY[chosen]
                rate_input=day['rates'][currency]
                decimal_rate=rate_input['raw_decimal']/Decimal(100)
                lag=(datetime.date.fromisoformat(date)-datetime.date.fromisoformat(chosen)).days
                if lag>10:
                    missing.append({'date':date,'currency':currency,'reason':f'最后可用日期{chosen}距期末{lag}天，超10日门槛，留空。'})
                    record['status']='缺口'
                else:
                    record.update({'rate':float(decimal_rate),'cny_per_unit':float(decimal_rate),'rate_decimal':str(decimal_rate),'fx_date':chosen,'raw_value_per_100':float(rate_input['raw_decimal']),'raw_value_text':rate_input['raw'],'source_url':day['source_url'],'url':day['source_url'],'source_file':day['source_file'],'source_row':day['source_row'],'source_column':CURRENCY_NAMES[currency],'method':'SAFE人民币汇率中间价，取报告期末当日或此前最后公布日，原表100外币折人民币/100','is_assumption':False,'calendar_days_before_period_end':lag,'status':'当日公布' if chosen==date else '前一公布日'})
                    if 'source_sheet' in day:record['source_sheet']=day['source_sheet']
                    else:record['source_table']=day['source_table']
                    if chosen!=date:rolled.append({'date':date,'currency':currency,'fx_date':chosen,'lag_days':lag})
            else:
                record['status']='缺口'
                missing.append({'date':date,'currency':currency,'reason':'未找到期末或此前的SAFE数据。'})
        records.append(record)
        day_records[currency]=record
    by_date[date]=day_records

out={'query_date':'2026-11-10','dates':sorted(DATES),'currencies':CURRENCIES,'rate_definition':'1单位外币折人民币元。原SAFE表美元至加元十种主要货币为100外币折人民币，全部除以100。','date_policy':'以各组结果中的实际报告期末和明确参考期末为键，使用当日或此前最后公布的SAFE中间价。周末/节假日回溯，fx_date单独保留。','nominal_assumption':'CNY=1，CNH=1。CNH按人民币名义金额1:1折算，属于本次统一采用的名义假设，不代表CNH/CNY市场报价。','source_input_snapshots':SNAPSHOTS,'date_usage':dict(sorted(DATES.items())),'records':records,'by_date':by_date,'missing':missing,'rolled_dates':rolled,'sources':[{'name':'人民币汇率中间价历史数据1994-2025','url':HISTORY_URL,'local_file':str(history_copy.resolve())},{'name':'人民币汇率中间价2026查询','url':query_url,'local_file':str(query_copy.resolve()),'query_parameters':params}],'qa':{'date_count':len(DATES),'currency_count':len(CURRENCIES),'record_count':len(records),'observed_safe_rate_records':sum(not x.get('is_assumption',False) and x['rate'] is not None for x in records),'nominal_assumption_records':sum(x.get('is_assumption',False) for x in records),'missing_record_count':len(missing),'roll_back_record_count':len(rolled),'rounding':'用Decimal对源字符串除以100，未使用二进制浮点先除后存的中间结果。','report_date_note':'2025-03-13来自other_results.json中的report_end，保留输入原值。'}}
assert len(records)==len(DATES)*len(CURRENCIES)
assert len({(x['date'],x['currency']) for x in records})==len(records)
for record in records:
    if record.get('is_assumption') or record['rate'] is None:
        continue
    assert Decimal(record['raw_value_text'])/100==Decimal(record['rate_decimal'])
    assert record['fx_date']<=record['date']
(ROOT/'fx_all_periods.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(out['qa'],ensure_ascii=False,indent=2))
print('USD/HKD preview')
for date in sorted(by_date):
    print(date,by_date[date]['USD']['rate'],by_date[date]['HKD']['rate'],by_date[date]['USD']['fx_date'])
