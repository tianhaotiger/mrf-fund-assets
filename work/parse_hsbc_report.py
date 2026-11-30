import fitz,re,json
from pathlib import Path
root=Path('work/official_sources/jpm_hsbc')
doc=fitz.open(root/'hsbc_cit_annual.pdf')
spec={15:{'fund_name':'HSBC Asia Pacific ex Japan Equity Volatility Focused Fund','units_pages':[12,13],'nav_pages':[18,19],'index':4},26:{'fund_name':'HSBC Asia High Income Bond Fund','units_pages':[12,13],'nav_pages':[18,19],'index':8},41:{'fund_name':'HSBC Asia Multi-Asset High Income Fund','units_pages':[14,15],'nav_pages':[20,21],'index':0}}
def read_rows(pages,index):
    out={}
    for pi in pages:
        page=doc[pi-1]
        words=page.get_text('words')
        years=sorted([w for w in words if w[4] in ('2026','2025') and 150<w[1]<200],key=lambda w:w[0])
        right=years[index][2]
        target=[w for w in words if re.fullmatch(r'[\d,.]+|-',w[4]) and abs(w[2]-right)<1 and w[1]>190]
        for num in target:
            label=sorted([w for w in words if w[2]<180 and abs(w[1]-num[1])<1],key=lambda w:w[0])
            text=' '.join(w[4] for w in label)
            if 'Class' not in text:
                continue
            text=text[text.index('Class'):].strip()
            out[text]={'value':float(num[4].replace(',','')) if num[4]!='-' else 0,'page':pi}
    return out
result=[]
for gid,s in spec.items():
    units=read_rows(s['units_pages'],s['index'])
    nav=read_rows(s['nav_pages'],s['index'])
    for cls,uv in units.items():
        if uv['value']<=0:
            continue
        n=nav.get(cls,{})
        result.append({'group_id':gid,'fund_name':s['fund_name'],'class_name':cls,'share_currency':cls.split('–')[-1].strip(),'asset_currency':'USD','assets_original':uv['value']*n['value'] if n.get('value') else None,'assets_date':'2026-03-31','units_outstanding':uv['value'],'nav_per_unit_presentation_currency':n.get('value'),'units_pdf_page':uv['page'],'nav_pdf_page':n.get('page'),'assets_method':'同日已发行份额数×财报所列基金本位币USD的每份额净资产；披露NAV仅3位小数，计算结果为近似值'})
    print(gid,len([r for r in result if r['group_id']==gid]),'units rows',len(units),'nav rows',len(nav))
    print([(r['class_name'],r['assets_original']) for r in result if r['group_id']==gid])
(root/'hsbc_cit_parsed_classes.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
