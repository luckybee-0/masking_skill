import os,sys
from playwright.sync_api import sync_playwright
H='file://'+os.path.abspath('../dist/pii_masker.html');F=sys.argv[1]
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context(viewport={'width':1500,'height':1000});ctx.add_init_script("window.Worker=function(){throw new Error('x')}");pg=ctx.new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(H);pg.click('text=행정문서');pg.set_input_files('#fi',F);pg.wait_for_selector('text=자동 탐지',timeout=120000)
    pg.click('text=다음');pg.fill('#nm','x');pg.select_option('#pc','d');pg.fill('#pd','2026-10-16');pg.click('#nx');pg.wait_for_timeout(2500)
    print('구역:',pg.evaluate("[...document.querySelectorAll('#pvl .sec')].map(e=>e.innerText.trim().replace(/\\s+/g,' '))"))
    print('통계:',pg.evaluate("[...document.querySelectorAll('.stats .st')].map(e=>e.innerText.replace(/\\s+/g,' '))"))
    print('접힘 상태 목록 행 수:',pg.evaluate("document.querySelectorAll('#pvl .li').length"),'| 문서 위 박스 수:',pg.evaluate("document.querySelectorAll('.bx').length"),'| 낮은 확신 항목 총:',pg.evaluate("P.items.filter(i=>i.low==2).length"))
    pg.screenshot(path='/tmp/t09_a.png')
    pg.click('button[data-p=wk]');pg.wait_for_timeout(600)
    rows=pg.evaluate("[...document.querySelectorAll('#pvl .li')].map(e=>e.innerText.replace(/\\s+/g,' '))")
    print('펼친 뒤 목록 행 수:',len(rows),'| 김OO 포함:',any('김OO' in r for r in rows),'| 박OO 포함:',any('박OO' in r for r in rows))
    # 김OO 더블클릭으로 선택
    ids=pg.evaluate("P.items.filter(i=>i.text=='김OO').map(i=>[i.id,i.low])");print('김OO 항목:',ids)
    if ids:
        pg.locator(f'.li[data-id="{ids[0][0]}"]').dblclick();pg.wait_for_timeout(400);print('더블클릭 후 선택:',pg.evaluate("P.items.filter(i=>i.on).map(i=>i.text)"))
    pg.screenshot(path='/tmp/t09_b.png')
    print('오류:',errs);b.close()
