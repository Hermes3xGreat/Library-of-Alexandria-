import re,sys
sys.path.insert(0,'/home/claude/conf'); from txt2 import *
sys.path.insert(0,'/home/claude/jptools'); from gut import unroman, roman, title
# ---- Filial Duty (Ivan Chen) + Chinese
s=gut_body('raw/75878.txt'); s=cut(s,r'^CHAPTER I$',r'^THE TWENTY-FOUR EXAMPLES\s*$',nth=0)
N=Notes(); s=N.harvest(s)
BL=[unwrap(b).strip() for b in blocks(s)]
nmap={}
for t in BL:
    m=re.match(r'^\[(\d+)\]\s+(.*)',t)
    if m: nmap[m.group(1)]=tidy(m.group(2))
notes=[]
def nrep(m):
    if m.group(1) in nmap: notes.append({'n':len(notes)+1,'t':nmap[m.group(1)]}); return str(len(notes)).translate(SUP)
    return m.group(0)
out=[]; ch=0; p=0; pend=False
for t in BL:
    if re.match(r'^\[(\d+)\]\s+',t): continue
    t=re.sub(r'\[(\d+)\]',nrep,t)
    m=re.fullmatch(r'CHAPTER ([IVXL]+)',t)
    if m: ch=unroman(m.group(1)); p=0; out.append({'sp':'HDR','t':f'{m.group(1)}.'}); pend=True; continue
    if pend and t.isupper(): out[-1]['t']+=' '+title(t); pend=False; continue
    pend=False
    if re.fullmatch(r'[\*\s]+',t): continue
    p+=1; out.append({'st':f'{ch}.{p}','t':tidy(t)})
print('filial',write('out/hsiao-king-c.js','hsiao-king-c',out,notes),[e['t'] for e in out if e.get('sp')][:4],out[-1]['t'][:80])
c=gut_body('raw/24232.txt')
zh=[]; ch=0
for line in c.split('\n'):
    l=line.strip()
    if not l: continue
    m=re.match(r'^(\S+章)第([一二三四五六七八九十]+)$',l)
    if m:
        ch+=1; zh.append({'sp':'HDR','t':l}); zh.append({'st':f'{ch}.1','t':''}); continue
    if zh and 'st' in zh[-1]: zh[-1]['t']+=l.replace(' ','')
zh=[e for e in zh if e.get('t')]
print('filial zh',write('out/hsiao-king-b.js','hsiao-king-b',zh,[]),zh[0],zh[1]['t'][:30],ch)
