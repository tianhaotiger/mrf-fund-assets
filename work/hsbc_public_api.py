import requests,re,json
from pathlib import Path

BASE='https://www.assetmanagement.hsbc.com.hk'
ROOT=Path('work/official_sources/jpm_hsbc')

def config(html):
    marker='window.HSBC.dpas = '
    text=html[html.find(marker)+len(marker):]
    text=text[:text.find('};')+1]
    text=re.sub(r"'([^']*)'",lambda m:json.dumps(m.group(1)),text)
    text=re.sub(r'([,{]\s*)([A-Za-z_][A-Za-z_0-9]*)\s*:',r'\1"\2":',text)
    text=re.sub(r',\s*([}\]])',r'\1',text)
    return json.loads(text)['pageInformation']

def post(info,url,component,payload):
    session=requests.Session()
    token=session.post(BASE+'/api/v1/token/issue',headers={'X-Country':info['country'],'X-Language':info['language'],'X-Component':component},timeout=30).text
    response=session.post(BASE+url,json={**payload,'pageInformation':info},headers={'Authorization':'Bearer '+token},timeout=45)
    response.raise_for_status()
    return response.json()

if __name__=='__main__':
    info=config((ROOT/'hsbc_fund.html').read_text())
    endpoint=info['presentationUrl']
    data=post(info,endpoint['url'],endpoint['id'],{})
    (ROOT/'hsbc_detail_presentation.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
    print(list(data.keys()))
    print(json.dumps(data,ensure_ascii=False)[:6000])
