import subprocess,sys,zipfile
from playwright.sync_api import sync_playwright
import os;H='file://'+os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','dist','pii_masker.html'));F=sys.argv[1];OUT=sys.argv[2]
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context(accept_downloads=True,viewport={'width':1400,'height':1000});ctx.add_init_script("window.Worker=function(){throw new Error('Worker blocked')}");pg=ctx.new_page()
    errs=[];reqs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:300]));pg.on('console',lambda m:m.type=='error' and errs.append(m.text[:200]));pg.on('request',lambda r:reqs.append(r.url))
    pg.goto(H);pg.click('text=행정문서');pg.set_input_files('#fi',F);pg.wait_for_selector('text=자동 탐지',timeout=60000)
    print('src있는 글자 비율:',pg.evaluate("(()=>{let a=0,n=0;P.pages.forEach(q=>q.chars.forEach(c=>{if(c.c.trim()){a++;if(c.src)n++}}));return [n,a]})()"))
    pg.click('text=다음');pg.fill('#nm','한글테스트');pg.select_option('#pc','d');pg.fill('#pd','2026-10-16');pg.click('#nx');pg.wait_for_selector('.pg canvas');pg.wait_for_timeout(1200)
    # 선택 방지 테스트: shift+더블클릭
    bx=pg.query_selector('.bx.dd');bx.scroll_into_view_if_needed();bb=bx.bounding_box()
    pg.keyboard.down('Shift');pg.mouse.dblclick(bb['x']+bb['width']/2,bb['y']+bb['height']/2);pg.keyboard.up('Shift')
    print('shift+더블클릭 후 브라우저 선택 글자수:',pg.evaluate("getSelection().toString().length"),'| 선택항목:',pg.evaluate("P.items.filter(i=>i.on).length"))
    for i in range(pg.locator('input[data-p=tg]').count()): pg.locator('input[data-p=tg]').nth(i).check()
    pg.click('text=가공 결과 만들기');print('버튼:',pg.inner_text('button[data-p=build]'),'| 파일명:',pg.inner_text('p.sm'))
    pg.click('button[data-p=build]');pg.wait_for_selector('button[data-p=dl]',timeout=120000)
    print(pg.inner_text('#pout').replace('\n',' | ')[:900])
    with pg.expect_download() as d: pg.click('button[data-p=dl]')
    print('파일명:',d.value.suggested_filename);d.value.save_as(OUT)
    print('오류:',errs,'외부요청:',[r for r in reqs if not r.startswith(('file:','blob:','data:'))]);b.close()
z=zipfile.ZipFile(OUT);print('zip검사:',z.testzip(),[ (i.filename,i.compress_type) for i in z.infolist()][:4])
