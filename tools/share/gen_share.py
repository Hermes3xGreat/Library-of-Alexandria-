"""Share pages for every Scroll work: /scrolls/<id>/s/<key>/index.html (+ card at /scrolls/<id>/og/<key>.jpg),
a library list on each /scrolls/<id>/ page, and the sitemap entries.
usage: gen_share.py OUTROOT   (OUTROOT = folder that holds scrolls/)"""
import json, re, html, os, sys, shutil, unicodedata

SS = '/home/claude/scrollshare'
SITE = '/home/claude/scrollsite'
src = open(f'{SITE}/make_pages.py', encoding='utf-8').read()
exec(src[:src.index('# hub')])          # tpl, page(), S (names/blurbs), VER, APK, SIZE
OUT = sys.argv[1]
BASE = 'https://plato-scroll.com'
SUP = re.compile(r'[⁰¹²³⁴⁵⁶⁷⁸⁹]+')

PAGE_CSS = '''<style>
.sw-kicker{font:600 1rem 'EB Garamond',serif;letter-spacing:.08em;color:#8a6300;margin:0 0 4px}
.sw-by{font-size:1.15rem;margin:0 0 14px;color:#4a443a}.sw-by a{color:inherit}
.sw-blurb{font-size:1.18rem;margin:0 0 20px}
.sw-cover{float:right;width:150px;margin:4px 0 14px 22px;border-radius:10px;box-shadow:0 3px 12px rgba(0,0,0,.18)}
.sw-ex p{margin:0 0 12px}.sw-ex{border-left:3px solid rgba(168,120,0,.35);padding-left:18px;color:#2d2a25}
.sw-toc{columns:2 260px;font-size:1rem}.sw-toc li{break-inside:avoid}
.sw-crumb{font-size:.95rem;color:#7c766c;margin:0 0 18px}.sw-crumb a{color:inherit}
.sc-lib h3{margin-top:22px}.sc-lib ul{columns:2 280px;font-size:1.02rem}.sc-lib li{break-inside:avoid}
@media(max-width:560px){.sw-cover{width:110px}}
</style>'''


def slug(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def load_book(path):
    s = open(path, encoding='utf-8').read()
    i = s.index('__hermes_register_book(') + 23
    dec = json.JSONDecoder()
    _, n = dec.raw_decode(s, i)
    n = s.index('[', n)
    e, n = dec.raw_decode(s, n)
    return e


def clean(t):
    t = SUP.sub('', t)
    t = re.sub(r'<br\s*/?>', '\n', t)
    t = re.sub(r'<(?!/?(i|b|em)>)[^>]+>', '', t)
    return t.strip()


def excerpt(entries, limit=1500):
    out, n = [], 0
    for e in entries:
        if e.get('sp') == 'HDR' or not e.get('t'): continue
        t = clean(e['t'])
        if not t or t.startswith('<figure'): continue
        if len(re.sub(r'<[^>]+>', '', t)) < 3: continue
        out.append(t); n += len(t)
        if n >= limit: break
    return out


def toc(entries, cap=60):
    h = [clean(e['t']) for e in entries if e.get('sp') == 'HDR' and e.get('t')]
    h = [re.sub(r'<[^>]+>', '', x) for x in h if x]
    return h[:cap], len(h)


def tr_line(tr):
    if not tr: return ''
    if re.search(r'(?i)^(trans|written|the original|english|original|anonymous)|\btext\b|\bversion\b|\bed\.|compiled|edited', tr): return tr
    return 'translated by ' + tr


def esc(s): return html.escape(s, quote=True)


sitemap = []
for sid, info in S.items():
    d = json.load(open(f'{SS}/{sid}/data.json'))
    books = d['books']
    name = info['name']
    reader = f'/scrolls/{sid}/read/'
    by_author = {}
    for b in books: by_author.setdefault(b['author'], []).append(b)
    os.makedirs(f'{OUT}/scrolls/{sid}/og', exist_ok=True)
    for b in books:
        key = b['key']
        url = f'{BASE}/scrolls/{sid}/s/{key}/'
        _v = max([n for n in range(2, 10) if os.path.exists(f'{SITE}/www/scrolls/{sid}/og/{key}-{n}.jpg')] or [0])
        img = f'{BASE}/scrolls/{sid}/og/{key}-{_v}.jpg' if _v else f'{BASE}/scrolls/{sid}/og/{key}.jpg'
        try: entries = load_book(f'{SITE}/www/scrolls/{sid}/read/books/{key}.js')
        except Exception as ex: print('  no book file', sid, key, ex); entries = []
        ex = excerpt(entries); heads, nh = toc(entries)
        tr = tr_line(b['translator'])
        title = f"{b['en']} — {b['author']}"
        desc = (b['blurb'] or f"{b['en']} by {b['author']}.").strip()
        if len(desc) > 300: desc = desc[:297].rsplit(' ', 1)[0] + '…'
        desc_full = desc + f' Read free and offline in {name}.'
        alink = f'/scrolls/{sid}/#a-{slug(b["author"])}'
        body = [f'<p class="sw-crumb"><a href="/">Plato Scroll</a> › <a href="/scrolls/">Scrolls</a> › <a href="/scrolls/{sid}/">{esc(name)}</a> › <a href="{alink}">{esc(b["author"])}</a></p>']
        if b['gr'] and b['gr'] != b['en']: body.append(f'<p class="sw-kicker">{esc(b["gr"])}</p>')
        body.append(f'<h1>{esc(b["en"])}</h1>')
        body.append(f'<p class="sw-by"><a href="{alink}">{esc(b["author"])}</a>' + (f' · {esc(tr)}' if tr else '') + '</p>')
        if b['blurb']: body.append(f'<p class="sw-blurb">{esc(b["blurb"])}</p>')
        if b.get('pair'): body.append(f'<p class="sc-note">With the {esc(b["pair"])} text beside the English.</p>')
        body.append(f'<div class="btnrow"><a class="btn" href="{reader}#/read/{key}">Read in {esc(name)} →</a>'
                    f'{install_menu(sid)}</div>')
        if ex:
            body.append('<h2>From the opening</h2><div class="sw-ex">' + ''.join('<p>' + x.replace('\n', '<br>') + '</p>' for x in ex) + '</div>')
            body.append(f'<p class="sc-note"><a href="{reader}#/read/{key}">Continue reading →</a></p>')
        if nh > 1:
            body.append('<h2>Contents</h2><ul class="sw-toc">' + ''.join(f'<li>{esc(h)}</li>' for h in heads) + '</ul>'
                        + (f'<p class="sc-note">… and {nh - len(heads)} more.</p>' if nh > len(heads) else ''))
        more = [x for x in by_author[b['author']] if x['key'] != key]
        if more:
            body.append(f'<h2>More by {esc(b["author"])}</h2><ul>' + ''.join(f'<li><a href="/scrolls/{sid}/s/{x["key"]}/">{esc(x["en"])}</a></li>' for x in more) + '</ul>')
        body.append(f'<p class="sc-note"><a href="/scrolls/{sid}/">{esc(name)}</a> · <a href="/scrolls/">All the Scrolls</a> · <a href="/plato-scroll">Plato Scroll</a></p>')
        ld = {'@context': 'https://schema.org', '@type': 'Book', 'name': b['en'], 'url': url, 'image': img,
              'author': {'@type': 'Person' if not b['author'].startswith('The ') else 'Organization', 'name': b['author']},
              'description': desc, 'isAccessibleForFree': True, 'bookFormat': 'https://schema.org/EBook', 'inLanguage': 'en',
              'isPartOf': {'@type': 'WebSite', 'name': name, 'url': f'{BASE}/scrolls/{sid}/'},
              'potentialAction': {'@type': 'ReadAction', 'target': f'{BASE}{reader}#/read/{key}'}}
        if b['translator'] and tr.startswith('translated by'): ld['translator'] = {'@type': 'Person', 'name': re.sub(r'\s*\(.*', '', b['translator'])}
        if b['gr'] and b['gr'] != b['en']: ld['alternateName'] = b['gr']
        t = page(url, title, desc_full, img, ''.join(body), sid=sid)
        t = t.replace('<meta property="og:type" content="website">', '<meta property="og:type" content="book">')
        k = t.find('</head>')
        t = t[:k] + PAGE_CSS + '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace('</', '<\\/') + '</script>' + t[k:]
        os.makedirs(f'{OUT}/scrolls/{sid}/s/{key}', exist_ok=True)
        open(f'{OUT}/scrolls/{sid}/s/{key}/index.html', 'w', encoding='utf-8').write(t)
        sitemap.append(url)
    # library list for the Scroll page
    lib = ['<section class="sc-lib"><h2>The library</h2>']
    seen = set()
    for sec in d['sections']:
        auths = [a for a in sec['authors'] if a in by_author]
        if not auths: continue
        lib.append(f'<h3>{esc(sec["name"])}</h3><ul>')
        for a in auths:
            seen.add(a)
            for i, b in enumerate(by_author[a]):
                anchor = f' id="a-{slug(a)}"' if i == 0 else ''
                lib.append(f'<li{anchor}><a href="/scrolls/{sid}/s/{b["key"]}/">{esc(b["en"])}</a> — <i>{esc(a)}</i></li>')
        lib.append('</ul>')
    rest = [a for a in by_author if a not in seen]
    if rest:
        lib.append('<h3>Other</h3><ul>' + ''.join(f'<li id="a-{slug(a)}"><a href="/scrolls/{sid}/s/{b["key"]}/">{esc(b["en"])}</a> — <i>{esc(a)}</i></li>' for a in rest for b in by_author[a]) + '</ul>')
    lib.append('</section>')
    p = f'{OUT}/scrolls/{sid}/index.html'
    s = open(p, encoding='utf-8').read()
    if 'sc-shelves' in s:
        sitemap += [f'{BASE}/scrolls/{sid}/']; print(sid, len(books), 'pages'); continue
    s = re.sub(r'<section class="sc-lib">.*?</section>', '', s, flags=re.S)
    s = s.replace('<p class="sc-note"><a href="/scrolls/">All the Scrolls</a>', ''.join(lib) + '<p class="sc-note"><a href="/scrolls/">All the Scrolls</a>', 1)
    if '.sc-lib h3' not in s:
        k = s.find('</head>'); s = s[:k] + PAGE_CSS + s[k:]
    open(p, 'w', encoding='utf-8').write(s)
    sitemap += [f'{BASE}/scrolls/{sid}/']
    print(sid, len(books), 'pages')
sitemap.append(f'{BASE}/scrolls/')
json.dump(sitemap, open(f'{SS}/sitemap_urls.json', 'w'), indent=0)
print('urls', len(sitemap))
