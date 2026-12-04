from playwright.sync_api import sync_playwright
import os;H='file://'+os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','dist','pii_masker.html'))
html="""<meta charset=utf8><body style="font:16px 'Noto Sans CJK KR'"><h2>사업 안내</h2>
<table border=1 cellpadding=6 style="border-collapse:collapse"><tr><td style="letter-spacing:1em">과장</td><td>김철수</td><td>TEL 02-2100-4000</td></tr>
<tr><td style="letter-spacing:1em">팀장</td><td>이영희</td><td>-</td></tr><tr><td>주무관</td><td>박민수</td><td>-</td></tr></table>
<p>정책 담당 홍길동이 작성했고, 사무관 최민아와 정수민 과장이 검토했다. 정책 지원 사업을 시행한다.</p></body>"""
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context();pg0=c.new_page();pg0.set_content(html);pg0.pdf(path='title.pdf',format='A4')
    ctx=b.new_context(viewport={'width':1400,'height':1000});ctx.add_init_script("window.Worker=function(){throw new Error('x')}");pg=ctx.new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    pg.goto(H);print('카드:',pg.inner_text('.cards').replace('\n',' | '))
    pg.click('text=행정문서');pg.set_input_files('#fi','title.pdf');pg.wait_for_selector('text=자동 탐지',timeout=30000)
    print('탐지:',pg.evaluate("P.items.filter(i=>i.type=='name').map(i=>(i.low?'후보':'확정')+':'+i.text)"))
    pg.click('text=다음');pg.fill('#nm','a');pg.select_option('#pc','y');pg.fill('#pd','2026');pg.click('#nx');pg.wait_for_selector('.pg canvas');pg.wait_for_timeout(800)
    print('안내문:',pg.inner_text('.box .warn').replace('\n',' ')[:160],'| details 수:',pg.locator('details summary').all_inner_texts())
    print('구역 제목:',pg.eval_on_selector_all('.sec','e=>e.map(x=>x.innerText)'))
    li=pg.locator('.li').nth(1);y0=pg.evaluate("$('#pvw').scrollTop");li.click();print('한 번 클릭 -> act',pg.evaluate("P.act"),'선택수',pg.evaluate("P.items.filter(i=>i.on).length"))
    li=pg.locator('.li').nth(1);li.dblclick();print('더블클릭 -> 선택수',pg.evaluate("P.items.filter(i=>i.on).length"),'| 선택된 글자:',pg.evaluate("getSelection().toString().length"))
    pg.locator('.li').nth(1).dblclick();print('다시 더블클릭 -> 선택수',pg.evaluate("P.items.filter(i=>i.on).length"))
    print('오류:',errs);b.close()
