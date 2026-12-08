"""I Ching (Yi King): Legge's Text (SBE 16, 1882) from the archive.org scan, notes removed by line width;
Chinese companion (Text only: judgment + line statements) from Gutenberg 25501."""
import re, sys, statistics
sys.path.insert(0, '/home/claude/conf')
from ocr import join, tidy
from txt2 import write

NAMES = ['Khien', 'Khwan', 'Kun', 'Mang', 'Hsu', 'Sung', 'Sze', 'Pi', 'Hsiao Khu', 'Li', 'Thai', 'Phi', 'Thung Zan', 'Ta Yu',
         'Khien', 'Yu', 'Sui', 'Ku', 'Lin', 'Kwan', 'Shih Ho', 'Pi', 'Po', 'Fu', 'Wu Wang', 'Ta Khu', 'I', 'Ta Kwo', 'Khan', 'Li',
         'Hsien', 'Hang', 'Thun', 'Ta Kwang', 'Zin', 'Ming I', 'Kia Zan', 'Khwei', 'Kien', 'Kieh', 'Sun', 'Yi', 'Kwai', 'Kau',
         'Zhui', 'Shang', 'Khwan', 'Zing', 'Ko', 'Ting', 'Kan', 'Kan', 'Kien', 'Kwei Mei', 'Fang', 'Lu', 'Sun', 'Tui', 'Hwan',
         'Kieh', 'Kung Fu', 'Hsiao Kwo', 'Ki Zi', 'Wei Zi']
GLYPH = [chr(0x4DC0 + i) for i in range(64)]
ROM = lambda n: ''.join(s * c for s, c in zip('M CM D CD C XC L XL X IX V IV I'.split(), [0]) ) if False else None


def roman(n):
    out = ''
    for v, s in ((50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        while n >= v: out += s; n -= v
    return out


WFIX = {'tbe': 'the', 'tlie': 'the', 'aud': 'and', 'bis': 'his', 'liis': 'his', 'Tlie': 'The', 'tbat': 'that', 'witb': 'with',
        'wbat': 'what', 'wben': 'when', 'tbis': 'this', 'bim': 'him', 'Wben': 'When', 'sub¬': 'sub-'}

TRI = {'乾': ('111', 'Heaven'), '兌': ('110', 'Lake'), '離': ('101', 'Fire'), '震': ('100', 'Thunder'),
       '巽': ('011', 'Wind'), '坎': ('010', 'Water'), '艮': ('001', 'Mountain'), '坤': ('000', 'Earth')}
# King Wen order: (upper, lower)
KW = ('乾乾 坤坤 坎震 艮坎 坎乾 乾坎 坤坎 坎坤 巽乾 乾兌 坤乾 乾坤 乾離 離乾 坤艮 震坤 兌震 艮巽 坤兌 巽坤 離震 艮離 艮坤 坤震 乾震 艮乾 艮震 兌巽 '
      '坎坎 離離 兌艮 震巽 乾艮 震乾 離坤 坤離 巽離 離兌 坎艮 震坎 艮兌 巽震 兌乾 乾巽 兌坤 坤巽 兌坎 坎巽 兌離 離巽 震震 艮艮 巽艮 震兌 震離 離艮 巽巽 兌兌 巽坎 坎兌 巽兌 震艮 坎離 離坎').split()
assert len(KW) == 64


def figure(i):
    up, lo = KW[i]
    lines = TRI[lo][0] + TRI[up][0]          # bottom to top
    bars = ''
    for k, b in enumerate(reversed(lines)):  # draw from the top
        y = 2 + k * 14
        bars += (f'<rect x="0" y="{y}" width="76" height="8" rx="1.5"/>' if b == '1'
                 else f'<rect x="0" y="{y}" width="32" height="8" rx="1.5"/><rect x="44" y="{y}" width="32" height="8" rx="1.5"/>')
    svg = (f'<svg class="hx-fig" viewBox="0 0 76 84" width="76" height="84" role="img" aria-label="Hexagram {i + 1}" '
           f'style="display:block;margin:6px auto 8px;fill:currentColor;opacity:.85">{bars}</svg>')
    return svg, up, lo


def fig_block(i, chinese=False):
    svg, up, lo = figure(i)
    cap = f'{up}上{lo}下' if chinese else f'{TRI[up][1]} over {TRI[lo][1]}'
    return (f'<span style="display:block;text-align:center">{svg}'
            f'<span style="display:block;font-size:.82em;letter-spacing:.08em;opacity:.7;margin-bottom:10px">{cap}</span></span>')


def fix(t):
    t = re.sub(r"\s?(?:SECT\.?,?\s*[IVX1l]+\.?\s*)?THE [A-Za-z0-9’'/\\ .]{1,22} H\s?EXAGRAM\.?\s*[\dIJl]{0,3}\s?[JI]?\s", ' ', t)
    t = re.sub(r'\s\[\s?\d+\s?\]\s?[A-Z]?(?=\s)', '', t)
    t = re.sub(r'\s(?:I\s?\d{2}|\d{2,3}|iog|I\s\d\s?\d)(?=\s|$)', '', t)
    t = re.sub(r'(?<=[a-z])-\s+(?=[a-z])', '', t)
    t = re.sub(r'\b3 ?(?=[a-z])', 'Z', t)
    t = t.replace('¬ ', '').replace('¬', '')
    t = re.sub(r'[A-Za-z¬]+', lambda m: WFIX.get(m.group(0), m.group(0)), t)
    t = re.sub(r'\s+([,.;:?!])', r'\1', t)
    t = re.sub(r'\(\s+', '(', t); t = re.sub(r'\s+\)', ')', t)
    t = re.sub(r"(^|[\s(\[—])[‘']\s*", r'\1‘', t); t = re.sub(r"\s*[’']", '’', t)
    t = re.sub(r'(^|[\s(\[—])"\s*', r'\1“', t); t = t.replace('"', '”')
    return re.sub(r'\s{2,}', ' ', t).strip()


HEADER = re.compile(r'^(\d{1,3}|[0-9oO]{1,3}|.{0,8}THE .{0,3}K[I1l]NG\.?|TEXT\.?|SECT\.?\s*[IVX1l]+\.?|THE .{1,22} HEXAGRAM\.?|.{0,12}The .{1,16} Hexagram\.?|Explanation of .{0,60})$')
TERM = re.compile(r'[.!?’”)]$')


def english():
    raw = open('/home/claude/conf/raw/ia_wg916.txt', errors='ignore').read().split('\n')
    a = 5619; z = 13958
    blocks, cur = [], []
    for l in raw[a:z]:
        l = re.sub(r'\s+', ' ', l).strip()
        if not l:
            if cur: blocks.append(cur); cur = []
        else: cur.append(l)
    split = []
    for b in blocks:
        cur = []
        for k, x in enumerate(b):
            wide = len(x) >= 58
            if cur and wide and all(len(y) <= 56 for y in cur):
                split.append(cur); cur = []
            elif cur and re.match(r'^[1-7]\s?\.\s', x) and len(x) <= 56 and all(len(y) <= 56 for y in cur):
                split.append(cur); cur = []
            cur.append(x)
        if cur: split.append(cur)
    blocks = split
    hexes = []; pend = []; last = 99
    for b in blocks:
        t = ' '.join(b)
        if HEADER.match(t): continue
        w = [len(x) for x in (b[:-1] or b)]
        if not (statistics.median(w) <= 55 and max(w) <= 58): continue
        txt = ''
        for x in b: txt = join(txt, x) if txt else x
        m = re.match(r'^([1-7Il])\s?\.\s+(.*)', txt)
        if not m: pend.append(txt); continue
        n = 1 if m.group(1) in 'Il' else int(m.group(1)); body = m.group(2)
        if n <= last:  # a new hexagram
            # leading pend paragraphs that continue the previous line
            while hexes and pend and (not TERM.search(hexes[-1][-1][1]) or re.match(r'^[a-z(]', pend[0])):
                hexes[-1][-1][1] = join(hexes[-1][-1][1], pend.pop(0))
            j = ''
            for p in pend: j = (j + (' ' if j and not TERM.search(j) else '<br>' if j else '')) + p
            hexes.append([[0, j]])
        else:
            for p in pend: hexes[-1][-1][1] = join(hexes[-1][-1][1], p)
        pend = []; hexes[-1].append([n, body]); last = n
    for p in pend: hexes[-1][-1][1] = join(hexes[-1][-1][1], p)
    for h in hexes:
        if len(h) > 1 and h[1][0] == 2:
            j = h[0][1]
            m = re.search(r'(?:<br>|\s)\S{0,3}\s?\.?\s*((?:In )?[Tt]he first (?:\(or lowest\) )?line,.*)$', j)
            if m: h[0][1] = j[:m.start()].strip(); h.insert(1, [1, m.group(1)])
    return hexes


def english2():
    raw = open('/home/claude/conf/raw/ia_wg916.txt', errors='ignore').read().split('\n')
    heads = [i for i, l in enumerate(raw[:13958]) if i >= 5600 and len(l.strip()) < 42
             and re.search(r'H\s?EXAGRAM\.?$|Hexagram\.?$', l.strip()) and not re.match(r'^THE ', l.strip())]
    assert len(heads) == 64
    heads.append(13958)
    out = []; dropped = []
    for hi in range(64):
        blocks, cur = [], []
        for l in raw[heads[hi] + 1:heads[hi + 1]]:
            l = re.sub(r'\s+', ' ', l).strip()
            if not l:
                if cur: blocks.append(cur); cur = []
            else: cur.append(l)
        if cur: blocks.append(cur)
        split = []
        for b in blocks:
            cur = []
            for x in b:
                if cur and len(x) >= 58 and all(len(y) <= 56 for y in cur): split.append(cur); cur = []
                elif cur and re.match(r'^[1-7Il]\s?\.\s', x) and len(x) <= 56 and all(len(y) <= 56 for y in cur): split.append(cur); cur = []
                cur.append(x)
            if cur: split.append(cur)
        paras = []
        for b in split:
            t = ' '.join(b)
            if HEADER.match(t): paras.append(None); continue
            w = [len(x) for x in (b[:-1] or b)]
            if not (statistics.median(w) <= 55 and max(w) <= 58): paras.append(False); continue
            txt = ''
            for x in b: txt = join(txt, x) if txt else x
            paras.append(txt)
        items = [[0, '']]; last = 0; prev = None
        for p in paras:
            if p is None or p is False: prev = p; continue
            m = re.match(r'^([1-7Il])\s?\.\s+(.*)', p)
            if m:
                n = 1 if m.group(1) in 'Il' else int(m.group(1))
                if n > last: items.append([n, m.group(2)]); last = n; prev = 'n'; continue
            cur = items[-1]
            if not cur[1]: cur[1] = p
            elif not TERM.search(cur[1]) or re.match(r'^[a-z(]', p): cur[1] = join(cur[1], p)
            elif len(p) >= 60 and cur[0] > 0 and not re.match(r'^[IVXL]+\.', p) and 'hexagram' not in p.lower(): cur[1] = cur[1] + ' ' + p
            else: dropped.append((hi + 1, cur[0], p[:100]))
            prev = 't'
        if len(items) > 1 and items[1][0] == 2:
            j = items[0][1]
            m = re.search(r'\s\S{0,3}\s?\.?\s*((?:In )?[Tt]he first (?:\\(or lowest\\) )?line,.*)$', j)
            if m: items[0][1] = j[:m.start()].strip(); items.insert(1, [1, m.group(1)])
        out.append(items)
    return out, dropped


def chinese():
    s = open('/home/claude/conf/raw/25501.txt', encoding='utf-8').read().replace('\r', '')
    parts = re.split(r'\n第\s*[一二三四五六七八九十]+\s*卦\s*\n', s)[1:]
    out = []
    for p in parts[:64]:
        L = [l.strip() for l in p.strip().split('\n') if l.strip()]
        name = L[0]
        judg = L[1]
        lines = [l for l in L[2:] if re.match(r'^(初[六九]|[六九][二三四五]|上[六九]|用[六九])[：:]', l)][:7]
        out.append((name, judg, lines))
    return out


NAMEFIX = {1: ('Khi&n', 'Khien'), 3: ('Kww (Indicates', 'Kun (indicates'), 9: ('Hsiao Kim', 'Hsiao Khu'), 14: ('Ta Yfi', 'Ta Yu'),
           15: ('KAien', 'Khien'), 16: ('Yii', 'Yu'), 18: ('Kfi', 'Ku'), 20: ('Kw 4 n', 'Kwan'), 24: ('FA', 'Fu'), 25: ('Wft Wang', 'Wu Wang'),
           26: ('Ta Khh', 'Ta Khu'), 34: ('T& Afwang', 'Ta Kwang'), 35: ('In 3 in', 'In Zin'), 36: ('Ming t', 'Ming I'), 37: ('Kik Z an', 'Kia Zan'),
           39: ('K ien', 'Kien'), 40: ('An eh', 'Kieh'), 43: ('Kw&i', 'Kwai'), 44: ('Kiu', 'Kau'), 45: ('3 hui', 'Zhui'), 48: ('Bing', 'Zing'),
           51: ("A'an", 'Kan'), 53: ('Afien', 'Kien'), 56: ('Lii', 'Lu'), 58: ('T u i', 'Tui'), 59: ('HwAn', 'Hwan'), 60: ('K ieh', 'Kieh'),
           61: ("A'ung Fft", 'Kung Fu'), 62: ('HsiAo Kwo', 'Hsiao Kwo'), 63: ('Ki 3 i', 'Ki Zi'), 64: ('Wei 3*', 'Wei Zi')}
CN_NUM = '一二三四五六七八九十'
def cnum(n):
    if n <= 10: return CN_NUM[n - 1]
    t, u = divmod(n, 10)
    return (CN_NUM[t - 1] if t > 1 else '') + '十' + (CN_NUM[u - 1] if u else '')

H, DROP = english2()
C = chinese()
assert len(C) == 64
want = lambda i: list(range(0, 8 if i < 2 else 7))
for i, h in enumerate(H):
    got = [n for n, _ in h]
    if got != want(i): print('MISSING', i + 1, got)
    if i + 1 in NAMEFIX:
        a, b = NAMEFIX[i + 1]
        if a in h[0][1][:60]: h[0][1] = h[0][1].replace(a, b, 1)
        else: print('namefix miss', i + 1, h[0][1][:50])
    if len(C[i][2]) != len(h) - 1: print('CN lines', i + 1, len(C[i][2]), len(h) - 1)
for d in DROP:
    if len(d[2]) > 40: print('DROP', d)
E, Z = [], []
for i, h in enumerate(H):
    n = i + 1
    E.append({'sp': 'HDR', 't': f'{roman(n)}. {NAMES[i]}'})
    for k, t in h: E.append({'st': f'{n}' if k == 0 else f'{n}.{k}', 't': fix(t)})
    nm, jd, lines = C[i]
    Z.append({'sp': 'HDR', 't': f'第{cnum(n)}卦 {nm}'})
    Z.append({'st': f'{n}', 't': fig_block(i, True) + jd})
    for k, l in enumerate(lines, 1): Z.append({'st': f'{n}.{k}', 't': l})
PATCH = [('11.6', ' here, there appears that of Kwei Mei, the 54th in order', ''),
         ('24', ' From line 4 the danger is imminent. The couch has been', ''), ('51', 'hundred 11,', 'hundred li,')]
for e in E:
    if 'st' not in e: continue
    for st, a, b in PATCH:
        if e['st'] == st: e['t'] = e['t'].replace(a, b)
    e['t'] = re.sub(r'\s?THE \S{1,3} KING\. TEXT\.', '', e['t'])
    e['t'] = re.sub(r'\s[iTI]\d{2}(?=\s|$)', '', e['t'])
    e['t'] = e['t'].replace('c ivided', 'divided').strip()
for e2 in E:
    pass
FIGS = True
_hdr = -1
for e2 in E:
    if e2.get('sp') == 'HDR': _hdr += 1
    elif e2.get('st') == str(_hdr + 1): e2['t'] = fig_block(_hdr) + e2['t']
print('yi-king', write('/home/claude/conf/out/yi-king.js', 'yi-king', E, []))
print('yi-king-b', write('/home/claude/conf/out/yi-king-b.js', 'yi-king-b', Z, []))
from ocr import known
bad = {}
for e in E:
    for w in re.findall(r"[A-Za-z]+", e.get('t', '')):
        if len(w) > 2 and not known(w) and w[0].islower(): bad[w] = bad.get(w, 0) + 1
print(len(bad), sorted(bad.items(), key=lambda x: -x[1])[:80])
