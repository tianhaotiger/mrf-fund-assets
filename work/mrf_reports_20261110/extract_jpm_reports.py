import fitz,json,re,shutil
from pathlib import Path

BASE=Path('work/mrf_reports_20261110')
SOURCES=BASE/'sources'
TASKS=json.loads((BASE/'jpm_hsbc_schroder_pictet_task.json').read_text())
NAMES={f['fund_id']:f['english_name'] for f in TASKS if f['english_name'].startswith('JPMorgan') and 'SAR' not in f['english_name']}
ISO={'USD','HKD','CNY','RMB','AUD','CAD','GBP','EUR','SGD','NZD'}

def signature(name):
    name=name.replace('RMBH','RMB Hedged').replace('RMB H','RMB Hedged').replace('CNY','RMB').replace('CNH','RMB')
    name=name.replace('acc)RMB','acc) RMB').replace('mth)RMB','mth) RMB')
    cur=re.findall(r'\b(AUD|CAD|GBP|HKD|NZD|RMB|USD|EUR|SGD)\b',name)
    if not cur:
        return None
    distributions=re.findall(r'\b(acc|mth|icn|icp|san|div)\b',name,re.I)
    dist=distributions[-1].lower() if distributions else 'acc'
    cls='PRC' if 'PRC' in name else ''
    if not cls:
        m=re.search(r'Class (X|C|I2|Digital)\b',name)
        cls=m.group(1) if m else ''
    return cls,cur[-1],('hedged' in name.lower()),dist

def extract(path,end):
    doc=fitz.open(path)
    results={}
    compact=end[8:10].lstrip('0')+'.'+end[5:7].lstrip('0')+'.'+end[:4]
    for fid,fund in NAMES.items():
        active=False
        values=[]
        total=None
        total_page=None
        for pi,page in enumerate(doc):
            txt=page.get_text()
            if fund not in txt:
                continue
            if 0<=txt.find('Statement of Financial Position')<300:
                m=re.search(r'Net assets attributable to\s+holders of redeemable\s+units\s*(?:\[[^\]]+\])?\s*([\d,]+)',txt)
                if m:
                    total=int(m.group(1).replace(',',''))
                    total_page=pi+1
            if 'Net assets attributable' not in txt:
                continue
            words=page.get_text('words')
            dates=sorted([w for w in words if (re.fullmatch(r'\d{1,2}\.\d{1,2}\.20\d{2}',w[4]) or (end.endswith('09-30') and w[4] in ['2025','2024'])) and w[0]<80 and w[1]>35],key=lambda w:w[1])
            lines={}
            for w in words:
                lines.setdefault(round(w[1],1),[]).append(w)
            for y,line in sorted(lines.items()):
                for date in dates:
                    if y-.2<=date[1]<=y+.2:
                        active=date[4] in [compact,end[:4]]
                currency_words=sorted([w for w in line if w[4] in ISO and w[0]>110],key=lambda w:w[0])
                if not active or not currency_words:
                    continue
                header_end=y
                if end.endswith('09-30'):
                    unit_lines=[uy for uy,uw in lines.items() if y-200<uy<y-10 and len([w for w in uw if w[4]=='Units' and w[0]>110])==len(currency_words)]
                    if unit_lines:
                        header_end=max(unit_lines)
                headers=[w for w in words if header_end-28<w[1]<header_end-1 and w[0]>105]
                if not any('(' in w[4] for w in headers):
                    continue
                choices=[]
                for ny,nline in sorted(lines.items()):
                    nums=sorted([w for w in nline if re.fullmatch(r'[\d,]+(?:\.\d+)?|-',w[4]) and w[0]>110],key=lambda w:w[0])
                    if y+5<ny<y+46 and len(nums)==len(currency_words):
                        choices.append((ny,nums))
                if not choices:
                    continue
                ny,nums=choices[0]
                label=' '.join(w[4] for w in words if w[0]<125 and y<w[1]<ny+1)
                if 'Net assets' not in label:
                    continue
                for i,cw in enumerate(currency_words):
                    left=nums[i-1][2]+3.0 if i else 110
                    right=nums[i][2]+3.0
                    hw=sorted([w for w in headers if left<w[2]<=right],key=lambda w:(round(w[1],1),w[0]))
                    name=' '.join(w[4] for w in hw)
                    values.append({'class_name':name,'asset_currency':cw[4],'assets':0 if nums[i][4]=='-' else float(nums[i][4].replace(',','')),'pdf_page':pi+1,'method':'direct','signature':signature(name)})
        results[fid]={'total_net_assets_native':total,'total_currency':'USD','total_pdf_page':total_page,'all_classes':values}
    return results

reports=[]
for report_type,end,filename,origin,url,pub in [
 ('2026_interim','2026-03-31','jpm_unittrust_interim2026.pdf','work/official_sources/jpm_hsbc/jpm_semi.pdf','https://am.jpmorgan.com/content/dam/jpm-am-aem/asiapacific/hk/en/regulatory/semi-annual-report/sfin_jf.pdf','2026-05-28'),
 ('2025_annual','2025-09-30','jpm_unittrust_annual2025.pdf','work/official_sources/jpm_hsbc/jpm_annual.pdf','https://am.jpmorgan.com/content/dam/jpm-am-aem/asiapacific/hk/en/regulatory/annual-report/afin_jf.pdf','2026-01-29')]:
    if not (SOURCES/filename).exists():
        shutil.copy2(origin,SOURCES/filename)
    found=extract(SOURCES/filename,end)
    for fid,metrics in found.items():
        task=next(t for t in TASKS if t['fund_id']==fid)
        matched=[]
        totals={}
        for cls in task['mrf_classes']:
            sig=signature(cls['english_name'])
            hits=[r for r in metrics['all_classes'] if tuple(r['signature'] or ())==tuple(sig or ())]
            record={'sec_id':cls['sec_id'],'isin':cls['isin'],'code':cls['code'],'mrf_name':cls['name'],'mrf_english_name':cls['english_name'],'share_currency':cls['currency'],'inception_date_morningstar':cls['inception_date'],'matched_report_class':None,'assets_native':None,'asset_currency':None,'method':None,'pdf_page':None}
            if cls['inception_date']>end:
                record.update({'status':'not_issued_at_report_date','note':'晨星份额成立日为'+cls['inception_date']+'，晚于报告期末，报告未列此PRC类别；聚合贡献不适用，不将单份额规模写成0。'})
            elif len(hits)==1:
                hit=hits[0]
                record.update({'status':'available','matched_report_class':hit['class_name'],'assets_native':hit['assets'],'asset_currency':hit['asset_currency'],'method':'direct','pdf_page':hit['pdf_page'],'note':'按PRC法律类别、币种、对冲及累积/派息严格匹配。'})
                totals[hit['asset_currency']]=totals.get(hit['asset_currency'],0)+hit['assets']
            else:
                record.update({'status':'unmatched','note':'报告类别匹配数'+str(len(hits))+'，需人工核对，未代入其他币种或非PRC份额。','signature':sig,'candidates':[h['class_name'] for h in hits]})
            matched.append(record)
        report={'fund_id':fid,'fund_name':task['fund_name'],'english_name':task['english_name'],'report_type':report_type,'report_name':('JPMorgan Funds Unit Trust Range Semi-annual report' if report_type=='2026_interim' else 'JPMorgan Funds Unit Trust Range Audited annual report'),'period_end':end,'publication_date':pub,'source_url':url,'source_pdf':str(SOURCES/filename),**metrics,'mrf_classes':matched,'mrf_net_assets_by_currency':totals,'mrf_complete':not any(c['status']=='unmatched' for c in matched),'all_class_reconciliation':{'status':'not_testable_without_report_fx','note':'逐类资产按各份额币种直接披露，母基金以USD列报；未找到报告折算汇率，不能跨币种直接相加作精确勾稽。'}}
        reports.append(report)
(BASE/'jpm_unittrust_extracted.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2))
for r in reports:
    print(r['report_type'],r['fund_name'],'total',r['total_net_assets_native'],'totalpage',r['total_pdf_page'],'classes',len(r['all_classes']),'MRF',[(c['code'],c['status'],c['matched_report_class']) for c in r['mrf_classes']])
