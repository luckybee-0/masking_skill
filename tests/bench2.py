import sys,time,os
from playwright.sync_api import sync_playwright
H='file://'+os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','dist','pii_masker.html'))
for N in [int(x) for x in sys.argv[1:]]:
    f=f'big{N}.pdf'
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--enable-precise-memory-info']);ctx=b.new_context(accept_downloads=True,viewport={'width':1400,'height':1000});ctx.add_init_script("window.Worker=function(){throw new Error('x')}");pg=ctx.new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]));pg.on('crash',lambda:errs.append('CRASH'))
        pg.goto(H);pg.click('text=행정문서');pg.set_input_files('#fi',f);pg.wait_for_selector('text=자동 탐지',timeout=300000)
        pg.click('text=다음');pg.fill('#nm','대용량');pg.select_option('#pc','y');pg.fill('#pd','2026');pg.click('#nx');pg.wait_for_selector('.pg canvas');pg.wait_for_timeout(1000)
        t=time.time();pg.locator('input[data-s=det]').check();sel=time.time()-t
        pg.click('text=가공 결과 만들기');t=time.time();pg.click('button[data-p=build]');pg.wait_for_selector('button[data-p=dl]',timeout=1200000);bt=time.time()-t
        print(f'PDF {N}쪽 가공 {bt:.1f}초 · 결과 {pg.evaluate("Math.round(P.out.size/1e6)")}MB · 메모리 {pg.evaluate("Math.round(performance.memory.usedJSHeapSize/1e6)")}MB · 전체선택 {sel:.1f}초 · 오류 {errs}',flush=True);b.close()
