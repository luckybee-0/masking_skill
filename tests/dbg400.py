import time,os
from playwright.sync_api import sync_playwright
H='file://'+os.path.abspath('../dist/pii_masker.html')
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context(viewport={'width':1400,'height':1000});ctx.add_init_script("window.Worker=function(){throw new Error('x')}");pg=ctx.new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
    pg.goto(H);pg.click('text=행정문서');pg.set_input_files('#fi','big400.pdf')
    for i in range(12):
        time.sleep(5)
        try: print(i*5+5,'초: 처리된 쪽',pg.evaluate("[P.pages.length,P.busy,P.err,P.items.length]"),errs,flush=True)
        except Exception as e: print('평가 실패',str(e)[:100],flush=True);break
    b.close()
