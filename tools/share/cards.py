"""Render 1200x630 link cards for every work in the Scrolls.
usage: cards.py OUTDIR [sid:key ...]   (no keys = every work)"""
import asyncio, base64, json, os, sys, html
from playwright.async_api import async_playwright

S = '/home/claude/scrollshare'
NAMES = {'eastern': 'Eastern Scroll', 'northern': 'Northern Scroll', 'crescent': 'Crescent Scroll', 'liberty': 'Liberty Scroll'}


def uri(path):
    if not path or not os.path.exists(path): return ''
    ext = 'png' if path.endswith('.png') else 'jpeg'
    return f'data:image/{ext};base64,' + base64.b64encode(open(path, 'rb').read()).decode()


TPL = '''<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=EB+Garamond:ital,wght@0,500;1,400;1,500&family=Noto+Serif+JP:wght@500&family=Noto+Serif+KR:wght@500&family=Noto+Serif+SC:wght@500&display=block" rel="stylesheet">
<style>
html,body{margin:0;width:1200px;height:630px;overflow:hidden;background:#222}
#c{position:relative;width:1200px;height:630px;overflow:hidden;font-family:'EB Garamond',serif}
#bg{position:absolute;inset:0;background-size:cover;background-position:center}
#tint{position:absolute;inset:0}
#txt{position:absolute;left:64px;top:0;bottom:0;width:640px;display:flex;flex-direction:column;justify-content:center}
#brand{display:flex;align-items:center;gap:14px;margin-bottom:26px}
#brand img{width:54px;height:54px;border-radius:12px;box-shadow:0 2px 10px rgba(0,0,0,.4)}
#brand span{font:700 22px Cinzel,serif;letter-spacing:.18em;color:#e9cf8c;text-shadow:0 1px 6px rgba(0,0,0,.6)}
#gr{font:500 30px 'Noto Serif JP','Noto Serif KR','Noto Serif SC','EB Garamond',serif;color:#f1dfae;opacity:.92;margin-bottom:8px;letter-spacing:.06em;text-shadow:0 1px 6px rgba(0,0,0,.6)}
#t{font:700 62px/1.08 Cinzel,serif;color:#f6e3a8;letter-spacing:.02em;text-shadow:0 2px 14px rgba(0,0,0,.7);margin:0}
#rule{width:120px;height:2px;background:linear-gradient(90deg,#e9cf8c,transparent);margin:22px 0 18px}
#a{font:italic 500 34px 'EB Garamond',serif;color:#fff;text-shadow:0 1px 8px rgba(0,0,0,.7)}
#tr{font:italic 400 24px 'EB Garamond',serif;color:#eadfca;margin-top:6px;text-shadow:0 1px 8px rgba(0,0,0,.7)}
#foot{position:absolute;left:64px;bottom:34px;font:500 21px 'EB Garamond',serif;letter-spacing:.06em;color:#eadfca;text-shadow:0 1px 6px rgba(0,0,0,.7)}
#pic{position:absolute;right:70px;top:50%;transform:translateY(-50%);width:330px;height:482px;border-radius:16px;background-size:cover;background-position:center top;
     border:3px solid #d9b968;box-shadow:0 14px 40px rgba(0,0,0,.55),0 0 0 8px rgba(0,0,0,.18)}
#medal{position:absolute;right:95px;top:50%;transform:translateY(-50%);width:290px;height:290px;border-radius:50%;
     background:radial-gradient(circle at 35% 30%,#f6e3a0,#c9a24a 55%,#8f6b22);border:4px solid #f1dc98;box-shadow:0 14px 40px rgba(0,0,0,.5),inset 0 0 0 10px rgba(120,84,20,.35);
     display:flex;align-items:center;justify-content:center;text-align:center}
#medal span{font:700 34px/1.15 Cinzel,serif;color:#5a3e0e;padding:0 34px;text-shadow:0 1px 0 rgba(255,240,200,.6)}
#scroll{position:absolute;right:66px;top:22px;width:336px;height:600px}
#scroll svg{position:absolute;left:0;top:0;width:336px;height:110px}
#scroll img{position:absolute;left:0;top:46px;width:336px;filter:drop-shadow(0 16px 30px rgba(0,0,0,.55))}
#scroll .nm{position:absolute;left:59px;width:220px;top:165px;height:61px;display:flex;align-items:center;justify-content:center;text-align:center;
     font:700 34px/1.05 Cinzel,serif;color:#3b2a12;letter-spacing:.02em}
</style></head><body><div id="c"><div id="bg"></div><div id="tint"></div>
<div id="txt"><div id="brand"><img id="icon"><span id="sname"></span></div><div id="gr"></div><h1 id="t"></h1><div id="rule"></div><div id="a"></div><div id="tr"></div></div>
<div id="foot"></div><div id="pic"></div><div id="medal"><span></span></div><div id="scroll"><svg viewBox="0 0 336 110"><path d="M26 86 L168 4 L310 86" fill="none" stroke="#5e4220" stroke-width="2.4"/><circle cx="168" cy="5" r="4" fill="#5e4220"/></svg><img src="SCROLLSRC"><div class="nm"></div></div></div></body></html>'''

SET = '''([d,bg,icon])=>{
 const $=s=>document.querySelector(s);
 $('#bg').style.backgroundImage=`url(${bg})`;
 $('#tint').style.background=`linear-gradient(90deg, ${d.color}f2 0%, ${d.color}d9 38%, ${d.color}66 62%, rgba(0,0,0,.05) 100%), linear-gradient(0deg, rgba(0,0,0,.35), rgba(0,0,0,0) 40%)`;
 $('#icon').src=icon; $('#sname').textContent=d.sname;
 $('#gr').textContent=d.gr||''; $('#gr').style.display=d.gr?'':'none';
 const t=$('#t'); t.textContent=d.title.replace(/ (\S{1,4})$/,'\u00a0$1'); let fs=62; t.style.fontSize=fs+'px';
 while((t.scrollHeight>230||t.scrollWidth>640)&&fs>34){fs-=2;t.style.fontSize=fs+'px'}
 $('#a').textContent=d.author; $('#tr').textContent=d.tr||''; $('#tr').style.display=d.tr?'':'none';
 $('#foot').textContent='Read free · plato-scroll.com/scrolls/'+d.sid;
 $('#medal').style.display='none';
 if(d.cover){$('#pic').style.display='';$('#pic').style.backgroundImage=`url(${d.cover})`;$('#scroll').style.display='none'}
 else{$('#pic').style.display='none';$('#scroll').style.display='';const n=$('#scroll .nm');n.textContent=d.author.replace(/^The /,'').toUpperCase();let f=34;n.style.fontSize=f+'px';
  while((n.scrollHeight>61||n.scrollWidth>220)&&f>16){f-=1;n.style.fontSize=f+'px'}}
 return document.fonts.ready.then(()=>true)}'''


def short_title(en):
    return en


async def main():
    out = sys.argv[1]; want = set(sys.argv[2:])
    os.makedirs(out, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1200, 'height': 630})
        import base64 as _b64
        await pg.set_content(TPL.replace('SCROLLSRC','data:image/png;base64,'+_b64.b64encode(open(f'{S}/scroll_blank.png','rb').read()).decode())); await pg.wait_for_timeout(2500)
        n = 0
        for sid in NAMES:
            data = json.load(open(f'{S}/{sid}/data.json'))
            bg = uri(f'{S}/bg_{sid}.png'); icon = uri(f'/home/claude/library-of-alexandria-/scrolls/{sid}/icon.png')
            covers = {}
            for bk in data['books']:
                if want and f'{sid}:{bk["key"]}' not in want: continue
                cv = bk.get('cover')
                if cv and cv not in covers: covers[cv] = uri(cv)
                tr = bk['translator']
                import re as _re
                if tr and not _re.search(r'(?i)^(trans|written|the original|english|original|anonymous)|\btext\b|\bversion\b|\bed\.|compiled|edited', tr): tr = 'Translated by ' + tr
                d = {'sid': sid, 'sname': NAMES[sid].upper(), 'gr': bk['gr'] if bk['gr'] and bk['gr'] != bk['en'] else '',
                     'title': bk['en'], 'author': bk['author'], 'tr': tr, 'color': bk['color'] if len(bk['color']) == 7 else '#444444',
                     'cover': covers.get(cv, '')}
                await pg.evaluate(SET, [d, bg, icon])
                await pg.wait_for_timeout(60)
                await pg.screenshot(path=f'{out}/{sid}__{bk["key"]}.jpg', type='jpeg', quality=84)
                n += 1
        await b.close()
    print('cards', n)

asyncio.run(main())
