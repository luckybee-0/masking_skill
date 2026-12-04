import os,sys,json
from playwright.sync_api import sync_playwright
H='file://'+os.path.abspath('../dist/pii_masker.html')
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context(viewport={'width':1500,'height':1000},device_scale_factor=2);ctx.add_init_script("window.Worker=function(){throw new Error('x')}");pg=ctx.new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(H);pg.click('text=행정문서');pg.set_input_files('#fi','/tmp/uh/user.hwpx');pg.wait_for_selector('text=자동 탐지',timeout=120000)
    print(pg.evaluate("({pages:P.pages.length,items:P.items.length,types:Object.fromEntries(P.items.reduce((m,i)=>m.set(i.type+(i.low?'후보':''),(m.get(i.type+(i.low?'후보':''))||0)+1),new Map()))})"))
    print([ (i['type'],i['text'],i['page']+1) for i in pg.evaluate("P.items.filter(i=>/임팩트|반영한|팩트|영한/.test(i.text)).map(i=>({type:i.type,text:i.text,page:i.page}))")][:10])
    print(errs)
    b.close()
