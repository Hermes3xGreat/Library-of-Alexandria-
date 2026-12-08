import re,sys
sys.path.insert(0,'/home/claude/conf'); from txt2 import *
sys.path.insert(0,'/home/claude/jptools'); from gut import unroman, roman, title
t=gut_body('raw/33815.txt').replace("[']",'’')
NAMES = ['', 'King Hwuy of Leang', 'Kung-sun Ch’ow', 'T’ang Wăn Kung', 'Le Low', 'Wan Chang', 'Kaou-tsze', 'Tsin Sin']
# ---- Shi King, Legge metrical
s=cut(t,r'^_PART I\.--LESSONS FROM THE STATES_\s*$')
N=Notes(); s=N.harvest(s)
out=[]; part=''; book=0; ode=0; cur=None
for b in blocks(s):
    raw=b; tt=unwrap(b).strip()
    m=re.fullmatch(r'_PART ([IV]+)\.--(.*?)_',tt)
    if m: part=title(m.group(2)); continue
    m=re.fullmatch(r'BOOK ([IVXL]+)',tt)
    if m: book+=1; ode=0; out.append({'sp':'HDR','t':f'{part} · Book {m.group(1)}'}); continue
    if re.fullmatch(r'_[^_]+_',tt) and out and out[-1].get('sp')=='HDR': out[-1]['t']+=': '+tt.strip('_').replace('--','—'); continue
    if re.fullmatch(r"[A-Z][A-Z ,.'\-;:!?]{3,}",tt) and not raw.startswith('    '):
        ode+=1; cur={'st':f'{book}.{ode}','t':'<b>'+curly(title(tt).replace("'S","'s"))+'</b>'}; out.append(cur); continue
    if re.fullmatch(r'\[_.*_\]',tt): continue
    if cur is None: continue
    verse='<br>'.join(l.strip() for l in b.split('\n') if l.strip())
    cur['t']+='<br>'+('<br>' if cur['t'].count('<br>') else '')+curly(tidy(N.mark(verse)).replace(' <br>','<br>').replace('<br> ','<br>'))
for e in out:
    if 'st' in e: e['t']=e['t'].replace('<br><br><br>','<br><br>')
print('shi metrical',write('out/shi-king.js','shi-king',out,N.notes),[e['t'] for e in out if e.get('sp')][:3],out[1]['t'][:160])
# ---- Mencius, Legge (selection)
s=cut(t,r'^BOOK I\s*$',r'^THE SHI-KING\s*$',nth=1)
N=Notes(); s=N.harvest(s)
out=[]; book=0; partn=0; p=0
for b in blocks(s):
    tt=unwrap(b).strip()
    m=re.fullmatch(r'BOOK ([IVXL]+)',tt)
    if m: book=unroman(m.group(1)); continue
    if re.fullmatch(r'_[^_]+_',tt) and len(tt)<40: continue
    m=re.fullmatch(r'PART ([IV]+)',tt)
    if m: partn=unroman(m.group(1)); p=0; out.append({'sp':'HDR','t':f'Book {roman(book)}, Part {partn}: {NAMES[book]}'}); continue
    if re.fullmatch(r'[\*\s]+',tt): continue
    p+=1; out.append({'st':f'{book}{"AB"[partn-1] if partn else ""}.{p}','t':curly(tidy(N.mark(tt)))})
# drop book headers immediately followed by a part header
clean=[]
for i,e in enumerate(out):
    if e.get('sp')=='HDR' and i+1<len(out) and out[i+1].get('sp')=='HDR': continue
    clean.append(e)
print('mencius sel',write('out/mencius-c.js','mencius-c',clean,N.notes),[e['t'] for e in clean if e.get('sp')][:6],len([e for e in clean if e.get('sp')]))
# ---- Chinese Shi King
c=gut_body('raw/23873.txt')
zh=[]; sec=''; book=0; ode=0; cur=None
for blk in blocks(c):
    lines=[l.strip() for l in blk.split('\n') if l.strip()]
    if not lines: continue
    if len(lines)==1 and re.fullmatch(r'[一-鿿]{1,6}',lines[0]):
        if lines[0] in ('國風','小雅','大雅','頌','周頌','魯頌','商頌'): sec=lines[0]
        book+=1; ode=0; zh.append({'sp':'HDR','t':(sec+' · ' if sec and sec!=lines[0] else '')+lines[0]}); continue
    m=re.match(r'^(\d+)\.\s*(.*)$',lines[0])
    if m:
        ode+=1; cur={'st':f'{book}.{ode}','t':'<b>'+m.group(2).replace(' ','')+'</b><br>'+'<br>'.join(lines[1:])}; zh.append(cur); continue
    if cur: cur['t']+='<br><br>'+'<br>'.join(lines)
zh=[e for i,e in enumerate(zh) if not (e.get('sp')=='HDR' and i+1<len(zh) and zh[i+1].get('sp')=='HDR')]
print('shi zh',write('out/shi-king-b.js','shi-king-b',zh,[]),len([e for e in zh if 'st' in e]),[e['t'] for e in zh if e.get('sp')][:5])
# ---- Chinese Mencius
c=gut_body('raw/24178.txt'); c=c[c.find('卷之一'):]
zh=[]; bk=0; pt=''; ch=0
for line in c.split('\n'):
    l=line.strip().replace('　','')
    if not l: continue
    m=re.match(r'^卷之([一二三四五六七])(.*?)([上下])$',l)
    if m:
        bk='一二三四五六七'.index(m.group(1))+1; pt='A' if m.group(3)=='上' else 'B'; ch=0
        zh.append({'sp':'HDR','t':m.group(2)+m.group(3)}); continue
    if re.fullmatch(r'[一二三四五六七八九十]+',l): ch+=1; zh.append({'st':f'{bk}{pt}.{ch}','t':''}); continue
    if zh and 'st' in zh[-1]: zh[-1]['t']+=l
zh=[e for e in zh if e.get('t')]
print('mencius zh',write('out/mencius-b.js','mencius-b',zh,[]),len([e for e in zh if 'st' in e]),zh[1]['t'][:40])
