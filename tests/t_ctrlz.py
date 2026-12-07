from playwright.sync_api import sync_playwright
H='file://../release/pii_masker_사전포함_42MB.html'
T='/home/claude/masking_skill/tests/'
def run(pg,f,name):
    pg.goto(H);pg.click('text=행정문서');pg.set_input_files('#fi',(f if f.startswith('/') else T+f));pg.wait_for_selector('text=자동 탐지',timeout=90000)
    pg.click('text=다음');pg.fill('#nm','x');pg.select_option('#pc','d');pg.fill('#pd','2026-12-04');pg.click('#nx');pg.wait_for_selector('.pg canvas');pg.wait_for_timeout(1500)
    st=lambda:pg.evaluate(f"()=>{{const a=P.items.filter(i=>i.text=='{name}');return [a.length,a.filter(i=>i.on).length]}}")
    print(f,'시작',st())
    pg.locator('.li',has_text=name).first.dblclick(modifiers=['Shift']);pg.wait_for_timeout(400);print('Shift+더블클릭',st())
    pg.mouse.click(5,5);pg.keyboard.press('Control+z');pg.wait_for_timeout(300);print('Ctrl+Z',st())
    pg.keyboard.press('Control+y');pg.wait_for_timeout(300);print('Ctrl+Y',st())
    pg.keyboard.press('Control+Shift+z');pg.wait_for_timeout(300);print('Ctrl+Shift+Z(다시 실행할 것 없음)',st())
    pg.keyboard.press('Control+z');pg.wait_for_timeout(300);print('Ctrl+Z',st())
    pg.keyboard.press('Control+Shift+z');pg.wait_for_timeout(300);print('Ctrl+Shift+Z',st())
    # input: ctrl+z must not trigger app undo
    pg.fill('#pq','abc');pg.focus('#pq');n0=pg.evaluate("P.hist.length");pg.keyboard.press('Control+z');pg.wait_for_timeout(200)
    print('입력칸 Ctrl+Z: 기록 수 변화',n0,pg.evaluate("P.hist.length"))
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context(viewport={'width':1400,'height':900});pg=ctx.new_page();errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    run(pg,'hw4.hwpx','홍길동');run(pg,'/home/claude/shots/rep.pdf','홍길동');print('오류',errs);b.close()
