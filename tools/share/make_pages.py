"""Make plato-scroll.com/scrolls/ (hub) and /scrolls/<id>/ (one page per Scroll) from the site's own page template."""
import json, re, html, os, shutil

H = '/home/claude/scrollsite'
OUT = f'{H}/www/scrolls'
S = json.load(open(f'{H}/scrolls.json'))
VER = {'eastern': '2.0', 'northern': '1.3', 'crescent': '0.8', 'liberty': '1.2'}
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
.sc-inst .menu p{margin:6px 4px 2px;font-size:.8rem;color:#6f685d;font-style:italic;text-align:center}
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


THEME = {'eastern': '#9e2f23', 'northern': '#2d5a35', 'crescent': '#5b3577', 'liberty': '#2a4170'}
ADS = re.search(r'<script id="hv-ads-head"[^>]*></script>', tpl)
ADS = ADS.group(0) if ADS else ''
SHELL_CSS = """<style>
:root{--gold:#a87800;--gold-ink:#8a6300;--gold-lt:#e6c77a;--fg:#1a1a1a;--muted:#6f685d;--paper:#faf8f4;--rule:rgba(0,0,0,.1);--th:#2a4170}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--fg);font:400 1.14rem/1.6 'EB Garamond',Georgia,serif}
a{color:var(--gold-ink)}img{max-width:100%}
.wrap{max-width:900px;margin:0 auto;padding:0 22px}
h1{font-family:Cinzel,serif;font-weight:700;letter-spacing:.04em;line-height:1.15;font-size:clamp(1.9rem,6vw,2.8rem);margin:0 0 8px}
h2{font-family:Cinzel,serif;font-weight:600;letter-spacing:.07em;font-size:1.2rem;color:var(--gold-ink);margin:38px 0 12px}
h3{font-family:Cinzel,serif;font-weight:600;letter-spacing:.05em;font-size:1rem;margin:22px 0 8px}
.lede{color:var(--muted);font-style:italic;font-size:1.2rem}
.sc-note{font-size:.98rem;color:var(--muted)}
.btnrow{display:flex;flex-wrap:wrap;gap:12px;align-items:flex-start;margin:6px 0 10px}
.btn{display:inline-flex;align-items:center;gap:8px;min-height:48px;padding:0 24px;border-radius:999px;background:var(--th);color:#fff;text-decoration:none;font:600 .8rem Cinzel,serif;letter-spacing:.1em;text-transform:uppercase}
/* top bar */
.sbar{position:sticky;top:0;z-index:50;background:#14110d;color:#e9dfc8}
.sbar .wrap{display:flex;align-items:center;gap:14px;height:52px}
.sbar a{color:inherit;text-decoration:none}
.sbar .brand{font:700 .86rem Cinzel,serif;letter-spacing:.14em;white-space:nowrap}
.sbar .brand img{width:24px;height:24px;border-radius:6px;vertical-align:-6px;margin-right:9px}
.sbar nav{margin-left:auto;display:flex;gap:4px;overflow-x:auto;scrollbar-width:none}
.sbar nav::-webkit-scrollbar{display:none}
.sbar nav a{font:600 .7rem Cinzel,serif;letter-spacing:.1em;text-transform:uppercase;padding:7px 10px;border-radius:999px;white-space:nowrap;opacity:.78}
.sbar nav a.on{opacity:1;background:rgba(230,199,122,.16);color:var(--gold-lt)}
@media(max-width:620px){.sbar nav a:not(.on):not(.all){display:none}}
/* hero */
.shero{position:relative;z-index:45;color:#f4ecd8;background:var(--th) center/cover no-repeat}
.shero:before{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,8,6,.35),rgba(10,8,6,.78))}
.shero .wrap{position:relative;padding-top:54px;padding-bottom:40px}
.shero .tag{font:600 .74rem Cinzel,serif;letter-spacing:.2em;text-transform:uppercase;color:var(--gold-lt);margin:0 0 12px}
.shero h1{color:#f6e7bf;font-size:clamp(2.4rem,9vw,4rem);text-shadow:0 2px 18px rgba(0,0,0,.45)}
.shero .blurb{font-size:1.2rem;line-height:1.5;font-style:italic;max-width:680px;color:#efe5cf;margin:10px 0 18px}
.shero .stats{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 24px;padding:0;list-style:none}
.shero .stats li{font:600 .72rem Cinzel,serif;letter-spacing:.1em;text-transform:uppercase;padding:6px 12px;border:1px solid rgba(230,199,122,.45);border-radius:999px;color:var(--gold-lt)}
.shero .btn{background:#f1d68f;color:#1d160a}
.shero .sc-inst summary{background:transparent;border:1.5px solid rgba(241,214,143,.8);color:#f6e7bf}
/* install menu */
.sc-inst{position:relative;display:inline-block}
.sc-inst summary{list-style:none;display:inline-flex;align-items:center;gap:8px;min-height:48px;padding:0 22px;border-radius:999px;background:var(--gold);color:#fff;font:600 .8rem Cinzel,serif;letter-spacing:.1em;text-transform:uppercase;cursor:pointer;user-select:none}
.sc-inst summary::-webkit-details-marker{display:none}
.sc-inst .menu{position:absolute;left:0;top:56px;width:min(300px,86vw);background:#fffdf8;border:1px solid rgba(155,118,30,.5);border-radius:14px;box-shadow:0 14px 40px rgba(0,0,0,.35);padding:8px;z-index:60}
.sc-inst .menu a{display:flex;flex-direction:column;padding:10px 11px;border-radius:10px;color:#1a1a1a;text-decoration:none;line-height:1.25}
.sc-inst .menu a:hover{background:rgba(201,168,106,.14)}
.sc-inst .menu a b{font-weight:600;font-size:1rem}.sc-inst .menu a small{font-size:.8rem;opacity:.65}
.sc-inst .menu p{margin:6px 4px 2px;font-size:.8rem;color:#6f685d;font-style:italic;text-align:center}
/* shelf chips */
.chips{position:sticky;top:52px;z-index:40;background:rgba(250,248,244,.96);backdrop-filter:blur(6px);border-bottom:1px solid var(--rule)}
.chips .wrap{display:flex;gap:8px;overflow-x:auto;padding-top:10px;padding-bottom:10px;scrollbar-width:none}
.chips .wrap::-webkit-scrollbar{display:none}
.chips a{flex:none;font:600 .7rem Cinzel,serif;letter-spacing:.08em;text-transform:uppercase;text-decoration:none;color:var(--fg);padding:8px 13px;border:1px solid var(--rule);border-radius:999px;background:#fff}
/* shelves */
.shelf{scroll-margin-top:110px;padding-top:6px}
.shelf>h2{display:flex;align-items:center;gap:12px}
.shelf>h2:after{content:"";flex:1;height:1px;background:linear-gradient(90deg,rgba(168,120,0,.45),transparent)}
.auth{display:grid;grid-template-columns:60px 1fr;gap:14px;padding:14px 0;border-top:1px solid var(--rule);scroll-margin-top:110px}
.shelf .auth:first-of-type{border-top:0}
.auth .pic{width:60px;height:60px;border-radius:50%;object-fit:cover;box-shadow:0 0 0 2px #fff,0 0 0 3.5px rgba(168,120,0,.55)}
.auth .medal{width:60px;height:60px;border-radius:50%;display:flex;align-items:center;justify-content:center;text-align:center;background:radial-gradient(circle at 35% 30%,#f6dd96,#b88a1e 70%,#7d5b0c);color:#3b2a05;font:700 .62rem/1.05 Cinzel,serif;letter-spacing:.03em;padding:6px;box-shadow:0 0 0 2px #fff,0 0 0 3.5px rgba(168,120,0,.55)}
.auth h3{margin:2px 0 6px;font-size:1.02rem}
.auth ul{list-style:none;margin:0;padding:0}
.auth li{margin:0 0 6px;line-height:1.3}
.auth li a{color:var(--fg);text-decoration:none;font-size:1.12rem;font-weight:500}
.auth li a:hover{color:var(--gold-ink)}
.auth li .gr{color:var(--gold-ink);font-size:.98rem;margin-left:6px}
.auth li small{display:block;color:var(--muted);font-size:.9rem;font-style:italic}
/* other scrolls */
.sc-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:16px;margin:8px 0 30px}
.sc-card{display:block;border-radius:14px;overflow:hidden;background:#fff;border:1px solid rgba(168,120,0,.25);box-shadow:0 2px 10px rgba(0,0,0,.07);color:inherit;text-decoration:none}
.sc-card img{display:block;width:100%;aspect-ratio:1200/630;object-fit:cover}
.sc-card .tx{display:block;padding:12px 16px 16px}.sc-card b{font-family:Cinzel,serif;letter-spacing:.06em}
.sc-card small{display:block;margin-top:4px;color:var(--muted);font-size:.95rem;line-height:1.35}
.sgetit{margin:40px 0 0;padding:22px;border-radius:16px;background:#fff;border:1px solid rgba(168,120,0,.25)}
.sgetit h2{margin-top:0}
footer.sfoot{margin-top:46px;padding:26px 0 40px;border-top:1px solid var(--rule);font-size:.95rem;color:var(--muted)}
footer.sfoot .links{display:flex;flex-wrap:wrap;gap:6px 16px;margin-bottom:8px}
footer.sfoot a{color:inherit}
main.plain{padding:30px 0 0}
@media(min-width:860px){.shelf{display:grid;grid-template-columns:1fr 1fr;column-gap:34px}.shelf>h2{grid-column:1/-1}.shelf .auth:nth-of-type(2){border-top:0}}
</style>"""


def shell(path_url, title, desc, image, body, sid=None, hero=None):
    th = THEME.get(sid, '#2a4170')
    nav = ''.join(f'<a href="/scrolls/{k}/"' + (' class="on"' if k == sid else '') + f'>{html.escape(v["name"].split()[0])}</a>' for k, v in S.items())
    nav += '<a class="all" href="/scrolls/">All Scrolls</a>'
    e = lambda x: html.escape(x, quote=True)
    head = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            f'<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{path_url}">'
            f'<meta name="theme-color" content="{th}"><link rel="icon" href="/img/icon-192.png">'
            f'<meta property="og:type" content="website"><meta property="og:site_name" content="Plato Scroll">'
            f'<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{path_url}">'
            f'<meta property="og:image" content="{image}"><meta property="og:image:secure_url" content="{image}"><meta property="og:image:type" content="image/jpeg">'
            f'<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{e(title)}">'
            f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:site" content="@Hermes_3xGreat"><meta name="twitter:title" content="{e(title)}">'
            f'<meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{image}"><meta name="twitter:image:alt" content="{e(title)}">'
            '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
            '<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600;700&family=EB+Garamond:ital,wght@0,400;0,500;0,600;1,400&display=swap" rel="stylesheet">'
            + ADS + SHELL_CSS.replace('--th:#2a4170', '--th:' + th) + '</head>')
    bar = (f'<header class="sbar"><div class="wrap"><a class="brand" href="/"><img src="/img/icon-192.png" alt="">Plato Scroll</a><nav aria-label="Scrolls">{nav}</nav></div></header>')
    foot = ('<footer class="sfoot"><div class="wrap"><div class="links"><a href="/">Plato Scroll</a><a href="/scrolls/">The Scrolls</a>'
            "<a href='/attribution'>Texts &amp; Licences</a><a href='/support'>Support</a><a href='/privacy'>Privacy</a>"
            '<a href="https://x.com/Hermes_3xGreat" target="_blank" rel="noopener">@Hermes_3xGreat</a></div>'
            '<p>Free to read, offline, on every device. Translations drawn from the public domain.</p></div></footer>'
            '<script>document.addEventListener("click",function(e){document.querySelectorAll("details.sc-inst[open]").forEach(function(d){if(!d.contains(e.target))d.removeAttribute("open")})})</script>')
    main = (hero or '') + (f'<main class="plain"><div class="wrap">{body}</div></main>' if body else '')
    return head + '<body class="p-scrolls">' + bar + main + foot + '</body></html>'


def page(path_url, title, desc, image, body, sid=None):
    return shell(path_url, title, desc, image, body, sid=sid)


def mb(n): return f'{n / 1048576:.0f} MB'


# hub
import unicodedata
from PIL import Image
def slug(x):
    x = unicodedata.normalize('NFKD', x).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', x.lower()).strip('-')
def esc(x): return html.escape(x or '', quote=True)
def card(k, v): return (f'<a class="sc-card" href="/scrolls/{k}/"><img src="/scrolls/{k}/{CARD[k]}" alt="{esc(v["name"])}" loading="lazy">'
                       f'<span class="tx"><b>{esc(v["name"])}</b><small>{esc(v["tag"].split(" · ")[0])}</small></span></a>')

hub_hero = ('<section class="shero" style="background-image:url(/scrolls/eastern/hero.jpg)"><div class="wrap"><p class="tag">Sister libraries of Plato Scroll</p>'
            '<h1>The Scrolls</h1><p class="blurb">The same reader — free, offline, ad-free, with the original languages beside the English — '
            'filled with a different part of the world&#8217;s books.</p></div></section>')
hub_body = (f'<div class="sc-grid">{"".join(card(k, v) for k, v in S.items())}</div>'
            '<p class="sc-note">Read any Scroll in your browser, or install it on Android, Windows or Linux. On an iPhone or a Mac, add the web version to your home screen or dock; it keeps working offline.</p>')
os.makedirs(OUT, exist_ok=True)
open(f'{OUT}/index.html', 'w', encoding='utf-8').write(
    shell('https://plato-scroll.com/scrolls/', 'The Scrolls — libraries from the same hand as Plato Scroll',
          'Eastern, Northern, Crescent and Liberty Scroll: free, offline reading libraries of the East, the North, the Near East and American history, built on the Plato Scroll reader.',
          f'https://plato-scroll.com/scrolls/eastern/{CARD["eastern"]}', hub_body, hero=hub_hero))


def medal(name):
    words = re.sub(r'^The ', '', name)
    return f'<span class="medal" aria-hidden="true">{esc(words)}</span>'


for k, v in S.items():
    n, a = COUNT[k]
    os.makedirs(f'{OUT}/{k}/t', exist_ok=True)
    Image.open(f'/home/claude/scrollshare/bg_{k}.png').convert('RGB').save(f'{OUT}/{k}/hero.jpg', quality=82, optimize=True)
    d = json.load(open(f'/home/claude/scrollshare/{k}/data.json'))
    by = {}
    for b in d['books']: by.setdefault(b['author'], []).append(b)
    thumbs = {}
    for b in d['books']:
        cv = b.get('cover')
        if cv and cv not in thumbs:
            fn = os.path.splitext(os.path.basename(cv))[0] + '.jpg'
            im = Image.open(cv).convert('RGB'); w, h = im.size; m = min(w, h)
            im = im.crop(((w - m) // 2, 0 if h > w else (h - m) // 2, (w - m) // 2 + m, (0 if h > w else (h - m) // 2) + m)).resize((132, 132), Image.LANCZOS)
            im.save(f'{OUT}/{k}/t/{fn}', quality=84, optimize=True); thumbs[cv] = f'/scrolls/{k}/t/{fn}'
    secs = [(sec['name'], [x for x in sec['authors'] if x in by]) for sec in d['sections']]
    seen = {x for _, au in secs for x in au}
    rest = [x for x in by if x not in seen]
    secs = [(nm, au) for nm, au in secs if au] + ([('More', rest)] if rest else [])
    chips = ''.join(f'<a href="#s-{slug(nm)}">{esc(nm)}</a>' for nm, _ in secs)
    shelves = []
    for nm, au in secs:
        shelves.append(f'<section class="shelf" id="s-{slug(nm)}"><h2>{esc(nm)}</h2>')
        for au_name in au:
            bs = by[au_name]
            cv = next((thumbs[b['cover']] for b in bs if b.get('cover')), None)
            pic = f'<img class="pic" src="{cv}" alt="{esc(au_name)}" loading="lazy" width="60" height="60">' if cv else medal(au_name)
            items = ''.join(
                f'<li><a href="/scrolls/{k}/s/{b["key"]}/">{esc(b["en"])}</a>'
                + (f'<span class="gr" lang="und">{esc(b["gr"])}</span>' if b['gr'] and b['gr'] != b['en'] else '')
                + (f'<small>{esc(b["translator"])}</small>' if b['translator'] else '') + '</li>' for b in bs)
            shelves.append(f'<div class="auth" id="a-{slug(au_name)}">{pic}<div><h3>{esc(au_name)}</h3><ul>{items}</ul></div></div>')
        shelves.append('</section>')
    tag = v['tag'].split(' · ')[0]
    hero = (f'<section class="shero" style="background-image:url(/scrolls/{k}/hero.jpg)"><div class="wrap">'
            f'<p class="tag">{esc(tag)}</p><h1>{esc(v["name"])}</h1><p class="blurb">{esc(v["blurb"])}</p>'
            f'<ul class="stats"><li>{n} works</li><li>{a} authors</li><li>Free · offline</li></ul>'
            f'<div class="btnrow" id="get"><a class="btn" href="/scrolls/{k}/read/">Start reading</a>{install_menu(k)}</div></div></section>'
            f'<nav class="chips" aria-label="Shelves"><div class="wrap">{chips}</div></nav>')
    others = ''.join(card(o, S[o]) for o in S if o != k)
    body = (''.join(shelves) +
            f'<div class="sgetit"><h2>Get {esc(v["name"])}</h2><div class="btnrow"><a class="btn" href="/scrolls/{k}/read/">Read online</a>{install_menu(k)}</div>'
            '<p class="sc-note">Android installs directly from the download (allow installs from your browser when asked). '
            'Windows and Linux put the library on your computer; it opens in your usual browser and needs no internet connection. '
            'On an iPhone or a Mac, open the web version and add it to your home screen or dock.</p></div>'
            f'<h2>The other Scrolls</h2><div class="sc-grid">{others}</div>')
    t = shell(f'https://plato-scroll.com/scrolls/{k}/', f'{v["name"]} — {tag}', v['blurb'],
              f'https://plato-scroll.com/scrolls/{k}/{CARD[k]}', body, sid=k, hero=hero)
    t = t.replace('<main class="plain">', '<main class="plain sc-shelves">', 1)
    open(f'{OUT}/{k}/index.html', 'w', encoding='utf-8').write(t)
    shutil.copy(f'{H}/card_{k}.jpg', f'{OUT}/{k}/card.jpg')
    if CARD[k] != 'card.jpg': shutil.copy(f'{H}/card_{k}-2.jpg', f'{OUT}/{k}/{CARD[k]}')
print(COUNT)
