import re,sys
sys.path.insert(0,'/home/claude/conf'); from txt2 import *
sys.path.insert(0,'/home/claude/jptools'); from gut import roman, unroman
# --- Lyall
s=gut_body('raw/24055.txt'); s=cut(s,r'^\s*BOOK\s+I\s*$',r'^INDEX\s*$',nth=1)
N=Notes(); s=N.harvest(s)
out=[]; book=0
for b in blocks(s):
    t=unwrap(b).strip()
    m=re.fullmatch(r'BOOK\s+([IVXL]+)(\[\d+\])?',t)
    if m: book=unroman(m.group(1)); out.append({'sp':'HDR','t':f'Book {m.group(1)}'}); continue
    if re.fullmatch(r'[\*\s]+',t): continue
    t=curly(tidy(N.mark(t)))
    m=re.match(r'^(\d+)\.\s+(.*)',t)
    if m: out.append({'st':f'{book}.{m.group(1)}','t':m.group(2)})
    elif out and 'st' in out[-1]: out[-1]['t']+='<br>'+t
print('lyall',write('out/analects-c.js','analects-c',out,N.notes),out[1],len([e for e in out if e.get('sp')]))
# --- Jennings
s=gut_body('raw/33815.txt').replace("[']",'’'); s=cut(s,r'^BOOK I\s*$',r'^THE SAYINGS OF MENCIUS\s*$',nth=0)
N=Notes(); s=N.harvest(s)
out=[]; book=0; para=0
for b in blocks(s):
    t=unwrap(b).strip()
    m=re.fullmatch(r'BOOK\s+([IVXL]+)',t)
    if m: book=unroman(m.group(1)); para=0; hdr={'sp':'HDR','t':f'Book {m.group(1)}'}; out.append(hdr); continue
    if re.fullmatch(r'_[^_]+_',t) and out and out[-1].get('sp')=='HDR': out[-1]['t']+=': '+t.strip('_').rstrip('.').replace('--','—'); continue
    if re.fullmatch(r'[\*\s]+',t): continue
    t=curly(tidy(N.mark(t))); para+=1
    out.append({'st':f'{book}.{para}','t':t})
print('jennings',write('out/analects-f.js','analects-f',out,N.notes),out[0],out[1]['t'][:80],len([e for e in out if e.get('sp')]))
# --- Giles (topical selection)
s=gut_body('raw/46389.txt'); s=cut(s,r'^GOVERNMENT AND PUBLIC AFFAIRS\s*$',r'^\s*(\*\*\*|End of (the )?Project|THE END)',nth=1)
secs=re.split(r"\n(?=[A-Z][A-Z' ]{6,}\n)",s)
out=[]; notes=[]; ch=0
for sec in secs:
    bl=blocks(sec)
    if not bl: continue
    title=unwrap(bl[0]).strip()
    body=[unwrap(b).strip() for b in bl[1:]]
    nmap={}
    for t in body:
        m=re.match(r'^\[(\d+)\]\s+(.*)',t)
        if m: nmap[m.group(1)]=curly(tidy(m.group(2)))
    ch+=1; para=0
    out.append({'sp':'HDR','t':title.title().replace(' Of ',' of ').replace(' And ',' and ').replace(' By ',' by ').replace(' On ',' on ').replace(' As ',' as ').replace("'S","'s").replace(" The "," the ")})
    for t in body:
        if re.match(r'^\[(\d+)\]\s+',t) or re.fullmatch(r'[\*\s]+',t): continue
        def rep(m):
            if m.group(1) in nmap:
                notes.append({'n':len(notes)+1,'t':nmap[m.group(1)]}); return str(len(notes)).translate(SUP)
            return m.group(0)
        t=re.sub(r'\[(\d+)\]',rep,t)
        para+=1; out.append({'st':f'{ch}.{para}','t':curly(tidy(t))})
print('giles',write('out/analects-d.js','analects-d',out,notes),[e['t'] for e in out if e.get('sp')],out[-1]['t'][:100])
