import asyncio,base64,sys
from playwright.async_api import async_playwright
sid,name,tag,out=sys.argv[1:5]
u=lambda p:'data:image/png;base64,'+base64.b64encode(open(p,'rb').read()).decode()
H=f'''<html><head><link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=EB+Garamond:ital,wght@1,400&display=block" rel="stylesheet">
<style>body{{margin:0;width:1200px;height:630px;overflow:hidden}}#c{{position:relative;width:1200px;height:630px;background:linear-gradient(rgba(40,32,24,.30),rgba(30,24,20,.42)),url({u(f"/home/claude/scrollshare/bg_{sid}.png")}) center/cover;
display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}}
img{{width:132px;height:132px;border-radius:28px;box-shadow:0 0 0 3px rgba(240,200,110,.85),0 0 34px rgba(255,190,80,.6)}}
h1{{font:700 92px Cinzel,serif;letter-spacing:.08em;color:#f3ead6;margin:34px 0 0;text-shadow:0 3px 18px rgba(0,0,0,.55)}}
.r{{width:360px;height:6px;border-top:2px solid #d8be7a;border-bottom:2px solid #d8be7a;margin:14px 0 26px}}
p{{font:italic 400 32px 'EB Garamond',serif;color:#f6efe0;margin:0;text-shadow:0 2px 10px rgba(0,0,0,.6)}}</style></head>
<body><div id="c"><img src="{u(f"/home/claude/library-of-alexandria-/scrolls/{sid}/icon.png")}"><h1>{name.upper()}</h1><div class="r"></div><p>{tag}</p></div></body></html>'''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=await b.new_page(viewport={'width':1200,'height':630})
        await pg.set_content(H); await pg.wait_for_timeout(2500); await pg.screenshot(path=out,type='jpeg',quality=88); await b.close()
asyncio.run(main())
