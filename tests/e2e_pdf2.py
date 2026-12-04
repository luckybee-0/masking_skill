from playwright.sync_api import sync_playwright
import os;H='file://'+os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','dist','pii_masker.html'))
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context(accept_downloads=True,viewport={'width':1400,'height':1000});ctx.add_init_script("window.Worker=function(){throw new Error('Worker blocked')}");pg=ctx.new_page()
    errs=[];reqs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:m.type=='error' and errs.append(m.text));pg.on('request',lambda r:reqs.append(r.url))
    pg.goto(H);pg.click('text=행정문서');pg.set_input_files('#fi','sample.pdf')
    pg.wait_for_selector('text=자동 탐지',timeout=30000);print('업로드:',pg.inner_text('.ok'));print('경고:',[x for x in pg.eval_on_selector_all('.warn','e=>e.map(x=>x.textContent)')])
    print('탐지:',pg.evaluate("P.items.map(i=>i.type+':'+i.text+'@'+(i.page+1))"))
    pg.click('text=다음');pg.fill('#nm','0000백서');pg.select_option('#pc','d');pg.fill('#pd','2026-10-16');pg.click('#nx')
    pg.wait_for_selector('.pg canvas');pg.wait_for_timeout(1500)
    # 목록 체크박스로 탐지 전부 선택 (홍길동 이름 탐지 포함) 후 하나는 더블클릭 해제 테스트
    first=pg.query_selector('.bx.dd');first.scroll_into_view_if_needed();first.dblclick();print('더블클릭 후 선택건수:',pg.evaluate("P.items.filter(i=>i.on).length"))
    pg.query_selector('.bx.on').dblclick();print('다시 더블클릭(해제):',pg.evaluate("P.items.filter(i=>i.on).length"))
    for i in range(pg.locator('input[data-p=tg]').count()): pg.locator('input[data-p=tg]').nth(i).check()
    # 검색: 홍길동
    # 직접 영역: 2쪽 계좌번호, 3쪽 이미지 영역
    def drag(pi,rect):
        pg.evaluate(f"document.getElementById('pg{pi}').scrollIntoView({{block:'start'}})");pg.wait_for_timeout(300)
        bb=pg.evaluate(f"(()=>{{const r=document.querySelector('.ov[data-pg=\"{pi}\"]').getBoundingClientRect();return [r.left,r.top,P.Z]}})()")
        x,y,w,h=rect;L,T,Z=bb
        pg.mouse.move(L+x*Z,T+y*Z);pg.mouse.down();pg.mouse.move(L+(x+w/2)*Z,T+(y+h/2)*Z);pg.mouse.move(L+(x+w)*Z,T+(y+h)*Z);pg.mouse.up()
    r=pg.evaluate("(()=>{const q=P.pages[1],i=q.s.indexOf('110-123-456789');return rectsOf(q,i,i+14)[0]})()");print('계좌 위치',r)
    drag(1,(r['x']-3,r['y']-3,r['w']+6,r['h']+6));drag(2,(12,12,330,90))
    print('직접영역:',pg.evaluate("P.items.filter(i=>i.kind=='man').map(i=>i.page+1)"),'선택 총:',pg.evaluate("P.items.filter(i=>i.on).length"))
    # 이동/크기 조절/삭제 확인
    before=pg.evaluate("JSON.stringify(P.items.filter(i=>i.kind=='man')[1].rects[0])")
    pg.evaluate("document.getElementById('pg2').scrollIntoView({block:'start'})");pg.wait_for_timeout(300)
    hd=pg.query_selector('.pg:nth-child(3) .bx.man .hd');hb=hd.bounding_box()
    pg.mouse.move(hb['x']+5,hb['y']+5);pg.mouse.down();pg.mouse.move(hb['x']+35,hb['y']+25);pg.mouse.up()
    after=pg.evaluate("JSON.stringify(P.items.filter(i=>i.kind=='man')[1].rects[0])");print('크기조절:',before,'->',after)
    mb=pg.query_selector('.pg:nth-child(3) .bx.man').bounding_box();pg.mouse.move(mb['x']+20,mb['y']+20);pg.mouse.down();pg.mouse.move(mb['x']+26,mb['y']+24);pg.mouse.up()
    print('이동:',pg.evaluate("JSON.stringify(P.items.filter(i=>i.kind=='man')[1].rects[0])"))
    pg.screenshot(path='pdf_review.png')
    # 임시 영역 삭제 테스트: 추가 후 × 클릭
    drag(0,(300,300,80,30));n1=pg.evaluate("P.items.filter(i=>i.kind=='man').length");pg.evaluate("document.getElementById('pg0').scrollIntoView({block:'start'})");pg.wait_for_timeout(200)
    pg.click('.pg:nth-child(1) .bx.man .xx');print('삭제:',n1,'->',pg.evaluate("P.items.filter(i=>i.kind=='man').length"))
    pg.click('text=실행 취소');print('실행취소 후:',pg.evaluate("P.items.filter(i=>i.kind=='man').length"));pg.click('text=다시 실행');print('다시실행 후:',pg.evaluate("P.items.filter(i=>i.kind=='man').length"))
    pg.click('text=가공 결과 만들기');print('파일명 표시:',pg.inner_text('p.sm'))
    pg.click('button[data-p=build]');pg.wait_for_selector('button[data-p=dl]',timeout=60000);print('검증문구:',pg.inner_text('#pout .ok, #pout .err')[:160]);print(pg.inner_text('#pout p.sm'))
    pg.screenshot(path='pdf_out.png',full_page=True)
    with pg.expect_download() as d: pg.click('button[data-p=dl]')
    print('파일명:',d.value.suggested_filename);d.value.save_as('out.pdf')
    print('외부요청:',[r for r in reqs if not r.startswith(('file:','blob:'))],'오류:',errs);b.close()
