import os,sys
from playwright.sync_api import sync_playwright
H='file://'+os.path.abspath('../dist/pii_masker.html')
names="김철수 이영희 박민수 최지우 정다은 홍길동 강민호 윤서연 장현우 오세진 한지민 서준호".split()
pages=[]
for i in range(30):
    pages.append('<div style="page-break-after:always"><h3>제%d장</h3>'%(i+1)+''.join('<p>%s는 의견을 제시하였다 %d</p>'%(n,i) for n in names)+'</div>')
pages.append('<div><p>참고문헌</p><p>구본석, 마재원(2020). 데이터 정책. 행정연구원.</p><p>노수빈, 방지훈, 소은서 (2021). 공유 체계.</p></div>')
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();pg.set_content("<meta charset=utf8><body style=\"font:15px 'Noto Sans CJK KR'\">"+''.join(pages));pg.pdf(path='refs2.pdf',format='A4')
    ctx=b.new_context(viewport={'width':1400,'height':1000});ctx.add_init_script("window.Worker=function(){throw new Error('x')}");pg=ctx.new_page()
    pg.goto(H);pg.click('text=행정문서');pg.set_input_files('#fi','refs2.pdf');pg.wait_for_selector('text=자동 탐지',timeout=60000)
    print(pg.evaluate("({n:P.pages.length,names:P.items.filter(i=>i.type=='name').length,last:P.items.filter(i=>i.type=='name'&&i.page==P.pages.length-1).map(i=>i.text)})"))
    b.close()
