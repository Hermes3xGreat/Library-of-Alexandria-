import re, sys, statistics
sys.path.insert(0, '/home/claude/conf'); from ocr import join, tidy, known
from txt2 import write
sys.path.insert(0, '/home/claude/jptools'); from gut import unroman, roman


def blocks_of(lines):
    bl, cur = [], []
    for l in lines:
        l = re.sub(r'\s+', ' ', l).strip()
        if not l:
            if cur: bl.append(cur); cur = []
        else: cur.append(l)
    if cur: bl.append(cur)
    return bl


WFIX = {'Tue': 'The', 'Bis': 'His', 'tbe': 'the', 'tlie': 'the', 'aud': 'and', 'bis': 'his', 'liis': 'his', 'Tlie': 'The'}
def qfix(t):
    t = re.sub(r'[A-Za-z]+', lambda m: WFIX.get(m.group(0), m.group(0)), t)
    t = re.sub(r'(\w)’(\w)', lambda m: m.group(0), t)
    t = re.sub(r'(^|\s)(44|"")\s?(?=[A-Z])', r'\1"', t)
    t = re.sub(r'(^|\s)u\s(?=[A-Z])', r'\1"', t)
    t = re.sub(r'(?<=[a-z,.!?])(\s?)(\d)\s*(?=[,.;:]|\s)', lambda m: m.group(1) if m.group(2) in '12' else m.group(0), t)
    out = []; dq = 0
    for ch in t:
        if ch == '"': out.append('“' if dq % 2 == 0 else '”'); dq += 1
        else: out.append(ch)
    t = ''.join(out)
    t = re.sub(r'“\s+', '“', t); t = re.sub(r'\s+”', '”', t)
    t = re.sub(r"(^|[\s(\[—“])'\s*", r'\1‘', t); t = t.replace("'", '’')
    return t


def ku_analects():
    raw = open('/home/claude/conf/raw/ia_TheDiscoursesAndSayingsOfConfucius.txt', errors='ignore').read().split('\n')
    a = next(i for i, l in enumerate(raw) if re.match(r'\s*CHAPTER I\.\s*$', l))
    out = []; ch = 0; inote = False
    for b in blocks_of(raw[a:]):
        t = ' '.join(b)
        if re.search(r'Digitized by|Google$|DISCOURSES AND SAYINGS', t) and len(t) < 80: continue
        if re.fullmatch(r'[\d•.\s]+', t): continue
        m = re.fullmatch(r'CHAPTER ([IVXL]+)[.L]?', t)
        if m:
            ch += 1; out.append({'sp': 'HDR', 't': f'Book {roman(ch)}'}); inote = False; continue
        if re.match(r'^[\*•†‡§]\s', t): inote = True; continue
        med = statistics.median(len(x) for x in (b[:-1] or b))
        if med >= 68: inote = True; continue
        txt = ''
        for x in b: txt = join(txt, x) if txt else x
        m = re.match(r'^(\d{1,2})\.\s+(.*)', txt)
        if m and ch:
            n = int(m.group(1))
            last = next((int(e['st'].split('.')[1]) for e in reversed(out) if 'st' in e), 0)
            if n == 1 and last > 3 and out and out[-1].get('sp') != 'HDR':
                ch += 1; out.append({'sp': 'HDR', 't': f'Book {roman(ch)}'})
            out.append({'st': f'{ch}.{n}', 't': m.group(2)}); inote = False
        elif out and 'st' in out[-1] and not inote:
            if out[-1]['t'].endswith('-') or re.match(r'^[a-z]', txt): out[-1]['t'] = join(out[-1]['t'], txt)
            else: out[-1]['t'] += ('<br>' if re.match(r'^["“u4]', txt) else ' ') + txt
    fixed = []; bk = 0
    for k, e in enumerate(out):
        if e.get('sp') == 'HDR' and k + 1 < len(out) and out[k + 1].get('st', '').split('.')[-1] not in ('1', '2'):
            continue
        if e.get('sp') == 'HDR': bk += 1; e = {'sp': 'HDR', 't': f'Book {roman(bk)}'}
        elif 'st' in e: e = dict(e, st=f"{bk}.{e['st'].split('.')[1]}")
        fixed.append(e)
    out = fixed
    for e in out:
        if 'st' in e: e['t'] = qfix(tidy(e['t'].replace('<br>', '   '))).replace('   ', '<br>').replace(' ', '<br>')
    return out


def ku_mean():
    raw = open('/home/claude/conf/raw/ia_conductoflife0000kuhu.txt', errors='ignore').read().split('\n')
    a = next(i for i, l in enumerate(raw) if re.match(r'^\s*I\s*$', l) and i > 100)
    out = []; ch = 0
    for b in blocks_of(raw[a:]):
        t = ' '.join(b)
        if re.search(r'THE CONDUCT OF LIFE|^\d+$', t) and len(t) < 60: continue
        if re.fullmatch(r'[\d\s.]+', t): continue
        m = re.fullmatch(r'([IVXLl1]{1,7})\.?', t)
        if m:
            ch += 1; out.append({'sp': 'HDR', 't': roman(ch) + '.'}); continue
        if re.match(r'^(PRINTED|THE WISDOM OF THE EAST|WISDOM OF THE EAST|Printed in)', t): break
        txt = ''
        for x in b: txt = join(txt, x) if txt else x
        if not ch: continue
        out.append({'st': f'{ch}.{sum(1 for e in out if e.get("st","").startswith(f"{ch}.")) + 1}', 't': txt})
    for e in out:
        if 'st' in e: e['t'] = qfix(tidy(e['t']))
    return out


A = ku_analects()
print('ku analects', write('/home/claude/conf/out/analects-g.js', 'analects-g', A, []), len([e for e in A if e.get('sp')]))
for e in A[1:4]: print('  ', e)
M = ku_mean()
print('ku mean', write('/home/claude/conf/out/doctrine-of-the-mean-c.js', 'doctrine-of-the-mean-c', M, []), len([e for e in M if e.get('sp')]))
for e in M[1:3] + M[-2:]: print('  ', e)
