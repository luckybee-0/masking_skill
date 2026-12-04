import time,os
from playwright.sync_api import sync_playwright
H='file://'+os.path.abspath('../dist/pii_masker.html')
with sync_playwright() as p:
    b=p.chromium.launch(args=['--enable-precise-memory-info']);ctx=b.new_context(viewport={'width':1400,'height':1000});ctx.add_init_script("window.Worker=function(){throw new Error('x')}");pg=ctx.new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]));pg.on('crash',lambda:errs.append('CRASH'))
    pg.goto(H);pg.click('text=행정문서');pg.set_input_files('#fi','big500.pdf');pg.wait_for_selector('text=자동 탐지',timeout=300000)
    pg.click('text=다음');pg.fill('#nm','a');pg.select_option('#pc','y');pg.fill('#pd','2026');pg.click('#nx');pg.wait_for_selector('.pg canvas');pg.wait_for_timeout(1000)
    pg.locator('input[data-s=det]').check();pg.click('text=가공 결과 만들기');pg.click('button[data-p=build]');t=time.time()
    for i in range(40):
        time.sleep(15)
        try:
            print(int(time.time()-t),'초',pg.inner_text('#p4s')[:40].replace('\n',' '),'|',pg.evaluate("Math.round(performance.memory.usedJSHeapSize/1e6)"),'MB |',bool(pg.query_selector('button[data-p=dl]')),errs,flush=True)
            if pg.query_selector('button[data-p=dl]'):break
        except Exception as e: print('실패',str(e)[:80],flush=True);break
    b.close()
