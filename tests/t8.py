from playwright.sync_api import sync_playwright
import os;H='file://'+os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','dist','pii_masker.html'))
html="""<meta charset=utf8><body style="font:16px 'Noto Sans CJK KR'"><h2>사업 안내</h2>
<p>담당자: 홍길동 / TEL: 02-2100-4000 / 031-123-4567 / 대표 1588-1234 / 휴대폰 010-1234-5678</p>
<p>이메일 test@korea.kr 번호 900101-9234567 문서번호 2026-0316-1234 (일반문장) 김민수 과장이 참석했다.</p></body>"""
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':1400,'height':900});pg0=c.new_page();pg0.set_content(html);pg0.pdf(path='tel.pdf',format='A4');
    ctx=b.new_context(accept_downloads=True,viewport={'width':1400,'height':1000});ctx.add_init_script("window.Worker=function(){throw new Error('x')}");pg=ctx.new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:300]));pg.on('console',lambda m:m.type=='error' and errs.append(m.text[:200]))
    pg.goto(H);print('1단계 카드:',pg.inner_text('.cards').replace('\n',' | '))
    pg.click('text=행정문서');pg.set_input_files('#fi','tel.pdf');pg.wait_for_selector('text=자동 탐지',timeout=30000)
    print('이전 버튼(2단계):',pg.query_selector('.navtop button') is not None)
    print('탐지:',pg.evaluate("P.items.map(i=>(i.low?'후보':'확정')+'/'+i.type+':'+i.text)"))
    pg.click('text=다음');pg.fill('#nm','a');pg.select_option('#pc','y');pg.fill('#pd','2026');pg.click('#nx');pg.wait_for_selector('.pg canvas');pg.wait_for_timeout(800)
    print('구역:',pg.eval_on_selector_all('.sec','e=>e.map(x=>x.innerText.replace(/\\n/g," "))'),'| 통계:',pg.inner_text('.stats').replace('\n',' '))
    pg.click('button[data-p=nxt]');print('▼ 1회:',pg.evaluate("P.order.indexOf(P.act)+1"),pg.inner_text('.nv .sm'))
    pg.click('button[data-p=nxt]');pg.click('button[data-p=nxt]');print('▼ 3회:',pg.inner_text('.nv .sm'),'act 강조 수:',pg.locator('.li.act').count(),pg.locator('.bx.act').count())
    pg.keyboard.press('ArrowUp');print('↑ 키:',pg.inner_text('.nv .sm'))
    pg.locator('input[data-s=cand]').check();print('후보 전체선택 -> 선택:',pg.evaluate("P.items.filter(i=>i.on).length"),'후보수',pg.evaluate("P.items.filter(i=>i.low).length"),'det 선택',pg.evaluate("P.items.filter(i=>i.on&&!i.low).length"))
    pg.click('text=2. 파일 올리기'); print('단계바 클릭 후 step:',pg.evaluate("S.step"))
    pg.click('.navtop button');print('확인창:',pg.query_selector('.mdl') is not None,pg.evaluate("S.step"))
    pg.click('.mdl button[data-x=n]');print('취소 후 step:',pg.evaluate("S.step"),'doc유지',pg.evaluate("!!P.doc"))
    pg.click('.navtop button');pg.click('.mdl button[data-x=y]');print('확인 후 step:',pg.evaluate("S.step"),'doc',pg.evaluate("!!P.doc"),'|',pg.inner_text('.cards').replace('\n',' | ')[:60])
    pg.click('text=정형데이터');print('CSV 상단 이전:',pg.query_selector('.navtop button') is not None, '하단 이전 중복 없음:',pg.locator('button:has-text("이전")').count())
    pg.screenshot(path='t8.png');print('오류:',errs);b.close()
