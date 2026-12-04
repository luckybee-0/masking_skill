from playwright.sync_api import sync_playwright
import os;H='file://'+os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','dist','pii_masker.html'))
html="""<meta charset=utf8><body style="font:16px 'Noto Sans CJK KR'"><table border=1 cellpadding=6><tr><td rowspan=3>학 력</td><td>학사</td><td>전공</td></tr><tr><td>석사</td><td>전공</td></tr><tr><td>박사</td><td>전공</td></tr></table>
<p>3. 제안서 평가를 위해 구성됨 위원회와 관련하여 평가방법을 정한다.</p>
<p>전남·광주지역의 인구·공간·생활권 통계 분석 등. 주소는 광주 인구 통계와 무관하다.</p>
<p>정확한 주소: 경기도 수원시 영통구 월드컵로 206, 서울특별시 중구 세종대로 110, 경상북도 포항시 남구 시청로 1, 세종특별자치시 한누리대로 2130, 대전 서구 둔산로 100</p></body>"""
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context();pg0=c.new_page();pg0.set_content(html);pg0.pdf(path='t13.pdf',format='A4')
    ctx=b.new_context(viewport={'width':1400,'height':1000});ctx.add_init_script("window.Worker=function(){throw new Error('x')}");pg=ctx.new_page()
    pg.goto(H);pg.click('text=행정문서');pg.set_input_files('#fi','t13.pdf');pg.wait_for_selector('text=자동 탐지',timeout=30000)
    print(pg.evaluate("P.items.map(i=>(i.low?'후보':'확정')+'/'+i.type+':'+i.text)"));b.close()
