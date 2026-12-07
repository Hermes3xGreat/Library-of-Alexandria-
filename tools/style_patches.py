"""Optional library styles for a Scroll, switched on in scroll.json:  "style": ["title-list", "three-columns"]

title-list     an author's page lists only the titles of the works (no cards); tapping a title opens the work's details
three-columns  the library is three columns of simple author tiles (picture and name), slim shelf headings, and long
               shelves show five authors and a "+N" tile; Plato Scroll's wide panel stays full width where present

These are the Plato Scroll 5.26 library changes, carried into the shared engine.
"""

TITLE_OLD = 'M(s).forEach(function(l,d){e.appendChild(makeCard(l,d,!1))})}}try{renderBrowseGrid=B}'
TITLE_NEW = ('(r!=="All"&&!o&&typeof window.hvTitleList=="function"?window.hvTitleList(e,M(s)):'
             'M(s).forEach(function(l,d){e.appendChild(makeCard(l,d,!1))}))}}try{renderBrowseGrid=B}')
TITLE_BLOCK = (
    '<style id="hv-titlelist-css">#grid .hv-title-list{grid-column:1/-1;list-style:none;margin:4px 0 24px;padding:0}'
    '#grid .hv-title-list li{margin:0;padding:0;border-bottom:1px solid rgba(140,120,80,.22)}'
    '#grid .hv-title-list li:first-child{border-top:1px solid rgba(140,120,80,.22)}'
    '#grid .hv-title-list button{display:block;width:100%;text-align:left;background:none;border:0;border-radius:0;box-shadow:none;'
    'margin:0;padding:15px 6px;font:inherit;font-size:1.12rem;line-height:1.35;color:inherit;cursor:pointer;-webkit-tap-highlight-color:transparent}'
    '@media (hover:hover){#grid .hv-title-list button:hover{color:#a8822a}}#grid .hv-title-list button:focus-visible{color:#a8822a;outline:none}'
    '#grid .hv-title-list button:active{opacity:.6}'
    'body.hv-author-view #grid .hv-order-launchers{grid-column:1/-1;display:flex;flex-wrap:wrap;gap:6px 22px;margin:2px 0 10px;padding:0}'
    'body.hv-author-view #grid .hv-order-launch{background:none!important;border:0!important;box-shadow:none!important;border-radius:0!important;'
    'padding:4px 0!important;margin:0!important;min-height:0!important;width:auto!important;flex:0 0 auto!important;text-align:left;color:#a8822a!important;cursor:pointer}'
    'body.hv-author-view #grid .hv-order-launch:before,body.hv-author-view #grid .hv-order-launch:after{display:none!important}'
    'body.hv-author-view #grid .hv-order-launch .hv-launch-title{font:inherit!important;font-size:1rem!important;letter-spacing:.02em!important;'
    'text-transform:none!important;font-variant:normal!important;color:inherit!important;text-decoration:underline;text-underline-offset:3px;text-decoration-thickness:1px}'
    'body.hv-author-view #grid .hv-order-launch .hv-launch-sub{display:none!important}</style>'
    '<script id="hv-titlelist-js">window.hvTitleList=function(e,list){var ul=document.createElement("ul");ul.className="hv-title-list";'
    'list.forEach(function(b){var li=document.createElement("li"),bt=document.createElement("button");bt.type="button";'
    'bt.textContent=b.en||b.title||b.key;b.key&&bt.setAttribute("data-key",b.key);'
    'bt.addEventListener("click",function(){(window.openDetail||openDetail)(b)});li.appendChild(bt);ul.appendChild(li)});e.appendChild(ul)};</script>')

COUNT_OLD = 'var o=w;if(n.length>o+1&&!p[a])'
COUNT_NEW = 'var o=document.body.classList.contains("hv-lib3")?5:w;if(n.length>o+1&&!p[a])'
COLS_BLOCK = (
    '<style id="hv-lib3-css">body.hv-lib3 #grid{grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:10px!important}'
    'body.hv-lib3 #grid>.period-group-header,body.hv-lib3 #grid>.hv-chip-plato,body.hv-lib3 #grid>:not(.hv-author-chip):not(.hv-era-more){grid-column:1/-1}'
    'body.hv-lib3 #grid>.hv-era-more{grid-column:auto!important;min-height:0!important;margin:0!important;padding:10px 6px!important;display:flex!important;'
    'flex-direction:column;align-items:center;justify-content:center;gap:2px}'
    'body.hv-lib3 #grid>.hv-era-more .m-n{font-size:1.5rem!important;line-height:1.1}body.hv-lib3 #grid>.hv-era-more .m-t{font-size:.8rem!important}'
    'body.hv-lib3 #grid>.hv-era-more .m-s{display:none!important}'
    'body.hv-lib3 #grid .hv-author-chip:not(.hv-chip-plato){display:flex!important;flex-direction:column!important;align-items:center!important;'
    'justify-content:flex-start!important;gap:9px!important;padding:14px 6px 12px!important;min-height:0!important;height:auto!important;'
    'aspect-ratio:auto!important;text-align:center!important;grid-column:auto!important}'
    'body.hv-lib3 #grid .hv-author-chip:not(.hv-chip-plato) :is(.pc-key,.pc-gr,.hv-chip-sub,.pc-line,.hv-chip-count,.hv-chip-main .hv-chip-sub){display:none!important}'
    'body.hv-lib3 #grid .hv-author-chip:not(.hv-chip-plato) .pc-medal{display:block!important;position:static!important;inset:auto!important;transform:none!important;'
    'width:50px!important;height:50px!important;min-width:0!important;margin:0!important;flex:none!important;border-radius:50%!important;'
    'background-size:cover!important;background-position:center!important}'
    'body.hv-lib3 #grid .hv-author-chip:not(.hv-chip-plato) .pc-text{position:static!important;display:block!important;padding:0!important;margin:0!important;'
    'width:100%!important;min-width:0!important}'
    'body.hv-lib3 #grid .hv-author-chip:not(.hv-chip-plato) .hv-chip-name{display:block!important;font-size:.7rem!important;line-height:1.22!important;'
    'white-space:normal!important;overflow-wrap:break-word!important;word-break:normal!important;hyphens:auto!important;margin:0!important;'
    'letter-spacing:.02em!important;padding:0 2px!important}'
    'body.hv-lib3 #grid>.period-group-header :is(.pgh-line,.pgh-busts,.pgh-count){display:none!important}'
    'body.hv-lib3 #grid>.period-group-header:has(+ .hv-chip-plato){display:none!important}'
    'body.hv-lib3 #grid .hv-author-chip.hv-era-hidden:not(.hv-chip-plato){display:none!important}</style>'
    '<script id="hv-lib3-js">(function(){function sync(){try{var g=document.getElementById("grid");'
    'document.body.classList.toggle("hv-lib3",!!(g&&g.querySelector(":scope>.period-group-header")))}catch(e){}}'
    'if(typeof window.renderBrowseGrid=="function"){var f=window.renderBrowseGrid;window.renderBrowseGrid=function(){var r=f.apply(this,arguments);sync();return r};'
    'try{renderBrowseGrid=window.renderBrowseGrid}catch(e){}}document.readyState==="loading"?document.addEventListener("DOMContentLoaded",sync):sync();'
    'setTimeout(sync,800)})();</script>')


GLYPHS = ("bow:'<path d=\"M7 3c6 4 6 14 0 18\"/><path d=\"M7 3v18\"/><path d=\"M3 12h17M17 9l3 3-3 3\"/>',"
          "compass:'<circle cx=\"12\" cy=\"4.2\" r=\"1.7\"/><path d=\"M11.2 5.8 6 21M12.8 5.8 18 21M8 15.5h8\"/>',"
          "lectern:'<path d=\"M5 9.5 19 6v3.5L5 13z\"/><path d=\"M12 11.3V20M8 20h8\"/>',"
          "torii:'<path d=\"M2.5 5.5c6 1.3 13 1.3 19 0\"/><path d=\"M4.5 9.5h15\"/><path d=\"M7 6.8V21M17 6.8V21M12 9.5V6.9\"/>',"
          "hanok:'<path d=\"M2 10.5c4 .3 6.5-3 10-6.5 3.5 3.5 6 6.8 10 6.5\"/><path d=\"M5 10.5V20h14v-9.5\"/><path d=\"M10 20v-5h4v5\"/>',")


def apply(html, styles):
    tail = ''
    if html.count(',g={sun:') == 1 and "bow:'" not in html:
        html = html.replace(',g={sun:', ',g={' + GLYPHS + 'sun:')
    if 'title-list' in styles:
        assert html.count(TITLE_OLD) == 1, 'title-list: engine code not found'
        html = html.replace(TITLE_OLD, TITLE_NEW); tail += TITLE_BLOCK
    if 'three-columns' in styles:
        assert html.count(COUNT_OLD) == 1, 'three-columns: engine code not found'
        html = html.replace(COUNT_OLD, COUNT_NEW); tail += COLS_BLOCK
    if tail:
        i = html.rfind('</body>')
        html = html[:i] + tail + html[i:]
    return html
