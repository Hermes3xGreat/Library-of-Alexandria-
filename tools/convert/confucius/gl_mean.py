import re,sys
from bs4 import BeautifulSoup
sys.path.insert(0,'/home/claude/conf'); from txt2 import write, curly
CJK=re.compile(r'[㐀-鿿]')
for key,f in [('great-learning','raw/ws_The_Great_Learning.html'),('doctrine-of-the-mean','raw/ws_The_Doctrine_of_the_Mean.html')]:
    b=BeautifulSoup(open(f).read(),'html.parser'); c=b.select_one('.mw-parser-output')
    for t in c.select('style,.ws-header,.ws-noexport,.licenseContainer'): t.decompose()
    ps=[re.sub(r'\s+',' ',p.get_text(' ')).strip() for p in c.find_all('p')]
    ps=[p for p in ps if p][2:]
    en=[];zh=[];pend=None
    for p in ps:
        if 'translation and has a separate copyright' in p: break
        if CJK.search(p) and len(CJK.findall(p))>len(p)*0.3: pend=p; continue
        n=len(en)+1
        en.append({'st':str(n),'t':curly(p)}); zh.append({'st':str(n),'t':(pend or '').replace(' ','')}); pend=None
    print(key,write(f'out/{key}.js',key,en,[]),write(f'out/{key}-b.js',key+'-b',zh,[]),en[-1]['t'][:60],'|',zh[-1]['t'][:20])
