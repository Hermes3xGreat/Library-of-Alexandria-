import asyncio, json, base64, os, sys
from playwright.async_api import async_playwright
IDS=['eastern','northern','crescent','liberty']
OUT='/home/claude/scrollshare'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--allow-file-access-from-files"])
        for sid in IDS:
            ctx=await b.new_context(service_workers='block')
            pg=await ctx.new_page()
            await pg.goto(f"http://127.0.0.1:8766/{sid}/read/index.html",timeout=180000); await pg.wait_for_timeout(4000)
            d=await pg.evaluate("""()=>{
              var m=JSON.parse(document.getElementById('hermes-manifest').textContent);
              var au=JSON.parse(document.getElementById('hv-authors').textContent);
              var B=window.BUSTS_BY_AUTHOR||{}, W=window.WORK_COVERS||{};
              var out=[];
              m.books.forEach(function(b){var me=b.meta,t=b.text||{}; if(me.hidden) return;
                var pair=null; if(me.transPair){var o=m.books.find(x=>x.meta.key===me.transPair.b); if(o&&o.meta.key!==me.key) pair=(o.text||{}).langName||null}
                var cv=W[me.key]||B[me.author]||null; if(cv&&typeof cv!=='string') cv=null; if(cv&&cv.indexOf('data:image/svg')===0) cv=null;
                out.push({key:me.key,en:me.en,gr:me.gr||'',author:me.author,blurb:me.blurb||'',color:me.color||'#555',form:me.form||'',kind:me.kind||'',
                  translator:t.translator||'',lang:t.lang||'',pair:pair,cover:cv});});
              return {books:out,sections:au.sections}}""")
            os.makedirs(f'{OUT}/{sid}/covers',exist_ok=True)
            seen={}
            for bk in d['books']:
                cv=bk.pop('cover')
                if cv and cv.startswith('data:image'):
                    h=str(abs(hash(cv)))
                    if h not in seen:
                        ext='png' if 'png' in cv[:20] else 'jpg'
                        fn=f'{OUT}/{sid}/covers/c{len(seen)}.{ext}'
                        open(fn,'wb').write(base64.b64decode(cv.split(',',1)[1])); seen[h]=fn
                    bk['cover']=seen[h]
                else: bk['cover']=None
            json.dump(d,open(f'{OUT}/{sid}/data.json','w'),ensure_ascii=False,indent=0)
            print(sid,len(d['books']),'books',sum(1 for x in d['books'] if x['cover']),'with cover',len(seen),'images')
            await ctx.close()
        await b.close()
asyncio.run(main())
