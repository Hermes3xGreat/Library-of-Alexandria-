"""Make plato-scroll.com/scrolls/ (hub) and /scrolls/<id>/ (one page per Scroll) from the site's own page template."""
import json, re, html, os, shutil

H = '/home/claude/scrollsite'
OUT = f'{H}/www/scrolls'
S = json.load(open(f'{H}/scrolls.json'))
VER = {'eastern': '1.9', 'northern': '1.3', 'crescent': '0.8', 'liberty': '1.2'}
APK = {k: v['name'].replace(' ', '') + '.apk' for k, v in S.items()}
COUNT = {}
for k in S:
    m = json.loads(re.search(r'<script id="hermes-manifest"[^>]*>(.*?)</script>',
                             open(f'{OUT}/{k}/read/index.html', encoding='utf-8').read(), re.S).group(1))
    vis = [b for b in m['books'] if not b['meta'].get('hidden')]
    COUNT[k] = (len({re.sub(r'-(b|e|c|gr|[a-h])$', '', b['meta']['key']) for b in vis}), len({b['meta'].get('author') for b in vis}))
CARD = {k: ('card-2.jpg' if os.path.exists(f'{H}/card_{k}-2.jpg') else 'card.jpg') for k in S}
EXE = {k: v['name'].replace(' ', '') for k, v in S.items()}
PCS = {k: {'exe': os.path.getsize(f'/home/claude/scrolldesk/out/{k}/{EXE[k]}-Setup.exe')} for k in S}
SIZE = {k: os.path.getsize(f'/home/claude/scrollapks/{k}/{S[k]["name"].replace(" ", "")}-{VER[k]}.apk') for k in S}

tpl = open(f'{H}/support.html', encoding='utf-8').read()
STRIP_OLD = '<a href="/game/" class="game">Smack Down</a>'
STRIP_NEW = STRIP_OLD + '<a href="/scrolls/">Scrolls</a>'
assert tpl.count(STRIP_OLD) == 1
tpl = tpl.replace(STRIP_OLD, STRIP_NEW)
head_end = tpl.find('</head>')
EXTRA_CSS = '''<style>
.sc-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:18px;margin:8px 0 34px}
.sc-card{display:block;border-radius:14px;overflow:hidden;background:#fff;border:1px solid rgba(168,120,0,.25);box-shadow:0 2px 10px rgba(0,0,0,.08);color:inherit;text-decoration:none;transition:transform .15s,box-shadow .15s}
.sc-card:hover{transform:translateY(-2px);box-shadow:0 6px 18px rgba(0,0,0,.14)}
.sc-card img{display:block;width:100%;aspect-ratio:1200/630;object-fit:cover}
.sc-card .tx{display:block;padding:12px 16px 16px}.sc-card b{font-family:Cinzel,serif;font-size:1.05rem;letter-spacing:.06em}
.sc-card small{display:block;margin-top:4px;color:#6b6457;font-size:.95rem;line-height:1.35}
.sc-hero{display:block;width:100%;border-radius:14px;margin:6px 0 22px;box-shadow:0 4px 18px rgba(0,0,0,.15)}
.sc-meta{color:#6b6457;font-style:italic;margin:-6px 0 22px}
.sc-note{font-size:.95rem;color:#6b6457}
.btnrow{display:flex;flex-wrap:wrap;gap:12px;align-items:flex-start}
.sc-inst{position:relative;display:inline-block}
.sc-inst summary{list-style:none;display:inline-flex;align-items:center;gap:8px;min-height:46px;padding:0 22px;border-radius:999px;background:#a87800;color:#fff;font:600 .82rem Cinzel,serif;letter-spacing:.09em;text-transform:uppercase;cursor:pointer;user-select:none}
.sc-inst summary::-webkit-details-marker{display:none}
.sc-inst[open] summary{background:#8a6300}
.sc-inst .menu{position:absolute;left:0;top:54px;width:300px;background:#fffdf8;border:1px solid rgba(155,118,30,.5);border-radius:14px;box-shadow:0 14px 40px rgba(0,0,0,.3);padding:8px;z-index:40}
.sc-inst .menu a{display:flex;flex-direction:column;padding:10px 11px;border-radius:10px;color:#1a1a1a;text-decoration:none;line-height:1.25}
.sc-inst .menu a:hover{background:rgba(201,168,106,.14)}
.sc-inst .menu a b{font-weight:600;font-size:1rem}.sc-inst .menu a small{font-size:.8rem;opacity:.65}
.sc-inst .menu p{margin:6px 4px 2px;font-size:.78rem;opacity:.6;font-style:italic;text-align:center}
</style>'''


def install_items(k):
    n = S[k]['name']
    return (f"<a href='/download/scrolls/{APK[k]}'><b>Android</b><small>APK · install directly</small></a>"
            f"<a href='/download/scrolls/{EXE[k]}-Setup.exe'><b>Windows</b><small>.exe installer (64-bit)</small></a>"
            f"<a href='/download/scrolls/{EXE[k]}.deb'><b>Linux</b><small>.deb package</small></a>"
            f"<a href='/download/scrolls/{EXE[k]}.tar.gz'><b>Linux</b><small>.tar.gz portable</small></a>"
            f"<a href='/scrolls/{k}/read/'><b>Read on the web</b><small>any browser · iPhone, iPad, Mac</small></a>"
            "<p>The web version needs no install — it works offline once loaded.</p>")


def install_menu(k, cls='sc-inst'):
    ico = ('<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
           'stroke-linejoin="round" aria-hidden="true"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg>')
    return f'<details class="{cls}"><summary>{ico}Install {html.escape(S[k]["name"])}</summary><div class="menu">{install_items(k)}</div></details>'


def page(path_url, title, desc, image, body, sid=None):
    t = tpl
    if sid:
        t = re.sub(r"(<details><summary>.*?</svg>)Install the app(</summary><div class=\"menu\">).*?(</div></details>)",
                   lambda m: m.group(1) + 'Install ' + S[sid]['name'] + m.group(2) + install_items(sid) + m.group(3), t, count=1, flags=re.S)
        t = t.replace("<a class='open' href='/plato-scroll'>Open the reader</a>", f"<a class='open' href='/scrolls/{sid}/read/'>Open {S[sid]['name']}</a>", 1)
    def meta(prop, val, attr='property'):
        nonlocal t
        t = re.sub(r'(<meta ' + attr + r'="' + re.escape(prop) + r'" content=")[^"]*(")', lambda m: m.group(1) + html.escape(val) + m.group(2), t, count=1)
    t = re.sub(r'<title>[^<]*</title>', '<title>' + html.escape(title) + '</title>', t, count=1)
    t = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + path_url, t, count=1)
    meta('description', desc, 'name')
    for p in ('og:title', 'og:image:alt'): meta(p, title)
    meta('og:description', desc); meta('og:url', path_url)
    for p in ('og:image', 'og:image:secure_url'): meta(p, image)
    meta('twitter:title', title, 'name'); meta('twitter:description', desc, 'name'); meta('twitter:image', image, 'name'); meta('twitter:image:alt', title, 'name')
    t = t.replace('<body class="p-support">', '<body class="p-scrolls">', 1)
    i = t.find('<main>'); j = t.find('</main>')
    t = t[:i] + '<main><div class="wrap">' + body + '</div>' + t[j:]
    k = t.find('</head>')
    return t[:k] + EXTRA_CSS + t[k:]


def mb(n): return f'{n / 1048576:.0f} MB'


# hub
cards = ''.join(
    f'<a class="sc-card" href="/scrolls/{k}/"><img src="/scrolls/{k}/{CARD[k]}" alt="{html.escape(v["name"])}" loading="lazy">'
    f'<span class="tx"><b>{html.escape(v["name"])}</b><small>{html.escape(v["blurb"])}</small></span></a>' for k, v in S.items())
hub = page('https://plato-scroll.com/scrolls/', 'The Scrolls — libraries from the same hand as Plato Scroll',
           'Eastern, Northern, Crescent and Liberty Scroll: free, offline reading libraries of the East, the North, the Near East and American history, built on the Plato Scroll reader.',
           f'https://plato-scroll.com/scrolls/eastern/{CARD["eastern"]}',
           '<h1>The Scrolls</h1><p class="lede">Plato Scroll has sister libraries. Each is the same reader — free, offline, ad-free, with the original languages beside the English where we have them — filled with a different part of the world\'s books.</p>'
           f'<div class="sc-grid">{cards}</div>'
           '<p class="sc-note">Read any Scroll in your browser, or install it on Android. On a computer or an iPhone you can add the web version to your home screen or dock; it keeps working offline.</p>')
os.makedirs(OUT, exist_ok=True)
open(f'{OUT}/index.html', 'w', encoding='utf-8').write(hub)

# one page per Scroll
for k, v in S.items():
    n, a = COUNT[k]
    body = (f'<h1>{html.escape(v["name"])}</h1><p class="lede">{html.escape(v["blurb"])}</p>'
            f'<img class="sc-hero" src="/scrolls/{k}/{CARD[k]}" alt="{html.escape(v["name"])}">'
            f'<p class="sc-meta">{n} works by {a} authors · version {VER[k]}</p>'
            f'<div class="btnrow" id="get"><a class="btn" href="/scrolls/{k}/read/">Read online</a>{install_menu(k)}</div>'
            '<p class="sc-note">The Android app is a direct download (allow installs from your browser when asked). '
            'The Windows installer puts the library in your Start menu and on your desktop; it opens in your usual browser and works without an internet connection. '
            'The web version works in any browser and stays available offline once opened; on an iPhone, add it to your home screen to use it like an app.</p>'
            '<p class="sc-note"><a href="/scrolls/">All the Scrolls</a> · <a href="/plato-scroll">Plato Scroll</a></p>')
    t = page(f'https://plato-scroll.com/scrolls/{k}/', f'{v["name"]} — {v["tag"].split(" · ")[0]}', v['blurb'],
             f'https://plato-scroll.com/scrolls/{k}/{CARD[k]}', body, sid=k)
    os.makedirs(f'{OUT}/{k}', exist_ok=True)
    open(f'{OUT}/{k}/index.html', 'w', encoding='utf-8').write(t)
    shutil.copy(f'{H}/card_{k}.jpg', f'{OUT}/{k}/card.jpg')
    if CARD[k] != 'card.jpg': shutil.copy(f'{H}/card_{k}-2.jpg', f'{OUT}/{k}/{CARD[k]}')
print(COUNT, {k: mb(x) for k, x in SIZE.items()})
