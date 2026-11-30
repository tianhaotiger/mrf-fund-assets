import fitz,json,re
from pathlib import Path
root=Path('work/official_sources/jpm_hsbc')
doc=fitz.open(root/'jpm_semi.pdf')
names={1:'JPMorgan Asian Total Return Bond Fund',4:'JPMorgan Pacific Securities Fund',17:'JPMorgan Asia Equity Dividend Fund',18:'JPMorgan Global Bond Fund',21:'JPMorgan Pacific Technology Fund',23:'JPMorgan Asia Growth Fund',46:'JPMorgan Asia Equity High Income Fund'}
currencies={'USD','HKD','CNY','RMB','AUD','CAD','GBP','EUR','SGD','NZD'}
result=[]
for gid,fund in names.items():
    active=False
    for pi,page in enumerate(doc):
        txt=page.get_text()
        if fund not in txt or 'Net assets attributable' not in txt:
            continue
        words=page.get_text('words')
        dates=sorted([w for w in words if w[4] in ('31.3.2026','30.9.2025') and w[0]<80],key=lambda w:w[1])
        lines={}
        for w in words:
            lines.setdefault(round(w[1],1),[]).append(w)
        for y,line in sorted(lines.items()):
            for date in dates:
                if y-0.2<=date[1]<=y+0.2:
                    active=date[4]=='31.3.2026'
            currency_words=sorted([w for w in line if w[4] in currencies and w[0]>110],key=lambda w:w[0])
            if not active or not currency_words:
                continue
            headers=[w for w in words if y-26 < w[1] < y-1 and w[0]>105]
            if not any('(' in w[4] for w in headers):
                continue
            number_lines=[]
            for ny,nline in sorted(lines.items()):
                nums=sorted([w for w in nline if re.fullmatch(r'[\d,]+',w[4]) and w[0]>110],key=lambda w:w[0])
                if y+5<ny<y+45 and len(nums)==len(currency_words):
                    number_lines.append((ny,nums))
            if not number_lines:
                continue
            ny,nums=number_lines[0]
            label=' '.join(w[4] for w in words if w[0]<110 and y<w[1]<ny+1)
            if 'Net assets' not in label:
                continue
            for i,cw in enumerate(currency_words):
                prev=currency_words[i-1][2]+0.5 if i else 110
                boundary=cw[2]+0.7
                hw=sorted([w for w in headers if prev<w[2]<=boundary],key=lambda w:(round(w[1],1),w[0]))
                name=' '.join(w[4] for w in hw)
                result.append({'group_id':gid,'fund_name':fund,'class_name':name,'asset_currency':cw[4],'assets_original':int(nums[i][4].replace(',','')),'assets_date':'2026-03-31','pdf_page':pi+1,'printed_page':pi-2})
(root/'jpm_parsed_classes.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
for gid in names:
    items=[r for r in result if r['group_id']==gid]
    print(gid,len(items))
    for r in items:
        print(r['pdf_page'],r['class_name'],r['asset_currency'],r['assets_original'])
