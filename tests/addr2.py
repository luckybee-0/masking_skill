import os,sys
from playwright.sync_api import sync_playwright
H='file://'+os.path.abspath('../dist/pii_masker.html')
html="<meta charset=utf8><body style=\"font:16px 'Noto Sans CJK KR'\"><p>주 소 : 대구광역시 중구 창남로 52 (41069)</p><p>전 화 : 053-123-4567</p><p>주소 서울특별시 종로구 세종대로 209 (03171)</p><p>세종특별자치시 도움6로 11</p>"
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();pg.set_content(html);pg.pdf(path='addr2.pdf',format='A4');
    ctx=b.new_context(viewport={'width':1400,'height':1000});ctx.add_init_script("window.Worker=function(){throw new Error('x')}");pg=ctx.new_page()
    pg.goto(H);pg.click('text=행정문서');pg.set_input_files('#fi','addr2.pdf');pg.wait_for_selector('text=자동 탐지',timeout=60000)
    for it in pg.evaluate("P.items.map(i=>({t:i.t,k:i.k||i.type,s:i.s,txt:i.txt||i.text||'',pg:i.p,r:i.r||i.box||null,cand:i.cand}))"):print(it)
    b.close()
