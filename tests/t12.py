from playwright.sync_api import sync_playwright
import os;H='file://'+os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','dist','pii_masker.html'))
html="""<meta charset=utf8><body style="font:16px 'Noto Sans CJK KR'"><p>사업 대리인은 서류를 제출한다.</p>
<table border=1 cellpadding=6 style="border-collapse:collapse"><tr><td rowspan=2>책임연구원</td><td>성명</td><td></td></tr>
<tr><td>주민등록번호<br>(앞자리만 기재)</td><td></td></tr></table></body>"""
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context();pg0=c.new_page();pg0.set_content(html);pg0.pdf(path='t12.pdf',format='A4')
    ctx=b.new_context(viewport={'width':1400,'height':1000});ctx.add_init_script("window.Worker=function(){throw new Error('x')}");pg=ctx.new_page()
    pg.goto(H);pg.click('text=행정문서');pg.set_input_files('#fi','t12.pdf');pg.wait_for_selector('text=자동 탐지',timeout=30000)
    print(repr(pg.evaluate("P.pages[0].s")))
    print(pg.evaluate("P.items.filter(i=>i.type=='name').map(i=>(i.low?'후보':'확정')+':'+i.text)"));b.close()
