#!/usr/bin/env python3
"""One-off (2026-12-07): move the North American Native works from Americas Scroll into Liberty Scroll.
Books, manifest entries, shelves, shelf decor, author covers and illustration settings move; Americas keeps
Mesoamerica, the Andes, the Conquest and the Inuit."""
import os, re, json, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(ROOT, 'tools')
WOODLANDS = ['iroquois-book-of-rites', 'cherokee-myths', 'cherokee-sacred-formulas', 'algonquin-legends', 'midewiwin',
             'schoolcraft-hiawatha', 'lenape-walam-olum']
WEST = ['sioux-myths', 'old-indian-legends', 'navaho-legends', 'hopi-unwritten-literature', 'zuni-creation-myths',
        'zuni-folk-tales', 'tlingit-myths']
SEC_W, SEC_P = 'The Eastern Woodlands', 'The Plains & the West'
DECOR = {SEC_W: {"id": "woodlands", "glyph": "chain", "era": "Iroquois, Cherokee, Algonquin, Ojibwa, Lenape",
                 "line": "Now to-day I have been greatly startled by your voice coming through the forest."},
         SEC_P: {"id": "plains", "glyph": "star", "era": "Sioux, Navaho, Hopi, Zuñi, Tlingit", "line": "In beauty may I walk."}}


def rd(sc, n):
    s = open(f'{ROOT}/scrolls/{sc}/slots/{n}', encoding='utf-8').read(); i = s.index('>') + 1; j = s.rindex('</')
    return s[:i], json.loads(s[i:j]), s[j:]


def wr(sc, n, h, o, t):
    open(f'{ROOT}/scrolls/{sc}/slots/{n}', 'w', encoding='utf-8').write(h + json.dumps(o, ensure_ascii=False, separators=(',', ': ')) + t)


def covers(sc):
    t = open(f'{ROOT}/scrolls/{sc}/text/covers.txt', encoding='utf-8').read()
    var = re.match(r'window\.(\w+)=', t).group(1)
    data = json.loads(t[t.index('=') + 1:t.index('};try{') + 1])
    amap = dict(re.findall(r'"([^"]+)":' + var + r'\["(a\d+)"\]', t))
    return var, data, amap


def write_covers(sc, var, data, amap):
    m = ','.join(json.dumps(a, ensure_ascii=False) + ':' + var + '[' + json.dumps(k) + ']' for a, k in amap.items())
    open(f'{ROOT}/scrolls/{sc}/text/covers.txt', 'w', encoding='utf-8').write(
        f'window.{var}=' + json.dumps(data) + ';try{Object.assign(BUSTS_BY_AUTHOR,{' + m + '});Object.assign(WORK_COVERS,{})}catch(e){};')


def main():
    _, m, _ = rd('americas', 'hermes-manifest.html')
    authors = {b['meta']['key']: b['meta'].get('author') for b in m['books']}
    for keys, sec in ((WOODLANDS, SEC_W), (WEST, SEC_P)):
        for k in keys:
            subprocess.run([sys.executable, f'{T}/add_book.py', 'liberty', '--copy-from', 'americas', '--key', k, '--section', sec], check=True)
    # shelves first in Liberty (they come before Colonial America)
    h, a, t = rd('liberty', 'hv-authors.html')
    new = [s for s in a['sections'] if s['name'] in (SEC_W, SEC_P)]
    a['sections'] = sorted(new, key=lambda s: [SEC_W, SEC_P].index(s['name'])) + [s for s in a['sections'] if s['name'] not in (SEC_W, SEC_P)]
    wr('liberty', 'hv-authors.html', h, a, t)
    h, d, t = rd('liberty', 'hv-section-decor.html')
    d = {**DECOR, **{k: v for k, v in d.items() if k not in DECOR}}
    wr('liberty', 'hv-section-decor.html', h, d, t)
    # author covers
    moved = {authors[k] for k in WOODLANDS + WEST if authors.get(k)}
    va, da, ma = covers('americas'); vl, dl, ml = covers('liberty')
    n = max(int(k[1:]) for k in dl) + 1
    for au in sorted(moved):
        if au in ma and au not in ml:
            dl[f'a{n}'] = da[ma[au]]; ml[au] = f'a{n}'; n += 1
    write_covers('liberty', vl, dl, ml)
    subprocess.run([sys.executable, f'{T}/remove_books.py', 'americas', *WOODLANDS, *WEST], check=True)
    _, m2, _ = rd('americas', 'hermes-manifest.html')
    left = {b['meta'].get('author') for b in m2['books']}
    keep = {au: k for au, k in ma.items() if au in left}
    write_covers('americas', va, {k: da[k] for k in keep.values()}, keep)
    # illustration settings follow the books
    p = f'{T}/illustrations.json'; il = json.load(open(p, encoding='utf-8'))
    for k in WOODLANDS + WEST:
        if k in il and il[k].get('scroll') == 'americas':
            il[k]['scroll'] = 'liberty'
    json.dump(il, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('moved covers for', sorted(moved))


if __name__ == '__main__':
    main()
