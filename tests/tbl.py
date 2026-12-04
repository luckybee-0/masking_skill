import os,sys
from playwright.sync_api import sync_playwright
H='file://'+os.path.abspath('../dist/pii_masker.html')
rows=[("경기도 수원시 팔달구","대학 졸업","사무종사자","자가","없음"),("서울특별시 종로구","대학원 졸업","전문직","전세","있음"),("충청남도 천안시 서북구","고등 졸업","판매종사자","월세","없음")]
html="<meta charset=utf8><style>td,th{border:1px solid #888;padding:2px 3px;font:9px 'Noto Sans CJK KR'}table{border-collapse:collapse}</style><table><tr><th>거주지<th>학력<th>직업(비고)<th>주거형태<th>자녀유무</tr>"+''.join('<tr>'+''.join(f'<td>{c}' for c in r)+'</tr>' for r in rows)+"</table>"
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();pg.set_content(html);pg.pdf(path='tbl.pdf',format='A4')
    ctx=b.new_context(viewport={'width':1400,'height':1000});ctx.add_init_script("window.Worker=function(){throw new Error('x')}");pg=ctx.new_page()
    pg.goto(H);pg.click('text=행정문서');pg.set_input_files('#fi','tbl.pdf');pg.wait_for_selector('text=자동 탐지',timeout=60000)
    print(repr(pg.evaluate("P.pages[0].s")))
    print(pg.evaluate("P.pages[0].its.slice(0,14).map(i=>[i.str,Math.round(i.x*10)/10,Math.round(i.w*10)/10,Math.round(i.h*10)/10].join(','))"))
    print(pg.evaluate("P.items.map(i=>i.type+':'+i.text+' rects='+i.rects.length)"))
    b.close()
