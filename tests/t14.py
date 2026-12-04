import sys
from playwright.sync_api import sync_playwright
H='file:///home/claude/w/src/dist/pii_masker.html'
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context(viewport={'width':1500,'height':1000});ctx.add_init_script("window.Worker=function(){throw new Error('x')}");pg=ctx.new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(H);pg.click('text=행정문서');pg.set_input_files('#fi','/home/claude/w/in/new.hwpx');pg.wait_for_selector('text=자동 탐지',timeout=120000)
    pg.click('text=다음');pg.fill('#nm','x');pg.select_option('#pc','d');pg.fill('#pd','2026-10-16');pg.click('#nx');pg.wait_for_timeout(2500)
    sec=lambda i:'hit' if i.get('kind')=='hit' else 'x'
    print('이름 있는 구역:',pg.evaluate("(()=>{const o={};P.items.filter(i=>i.low==1).forEach(i=>{const k=i.ev===0?'근거없음':'근거있음';(o[k]=o[k]||[]).push(i.text)});return {근거있음:o['근거있음'],근거없음수:(o['근거없음']||[]).length}})()"))
    print('전체선택 체크박스:',pg.evaluate("[...document.querySelectorAll('input[data-p=all]')].map(e=>e.dataset.s)"))
    if pg.locator('input[data-p=all][data-s=cand0]').count()==0:
        print('근거없음 구역 없음(형태소 사전이 후보를 모두 분류함) - 구역별 전체선택은 근거있음만 확인');pg.locator('input[data-p=all][data-s=cand]').check();pg.wait_for_timeout(400);print('근거있음 전체선택 후 선택된 수:',pg.evaluate('P.items.filter(i=>i.on).length'));b.close();raise SystemExit
    pg.locator('input[data-p=all][data-s=cand0]').check();pg.wait_for_timeout(500)
    print('근거없음 전체선택 후 선택된 수:',pg.evaluate("P.items.filter(i=>i.on).length"),'| 그 중 근거있음:',pg.evaluate("P.items.filter(i=>i.on&&i.low==1&&i.ev!==0).length"))
    pg.locator('input[data-p=all][data-s=cand0]').uncheck();pg.wait_for_timeout(300)
    pg.locator('input[data-p=all][data-s=cand]').check();pg.wait_for_timeout(500)
    print('근거있음 전체선택 후 선택된 수:',pg.evaluate("P.items.filter(i=>i.on).length"),'| 그 중 근거없음:',pg.evaluate("P.items.filter(i=>i.on&&i.low==1&&i.ev===0).length"))
    pg.screenshot(path='/home/claude/w/sec.png');print('오류:',errs);b.close()
