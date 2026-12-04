import sys,time,os
from playwright.sync_api import sync_playwright
H='file://'+os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','dist','pii_masker.html'))
def mk(N):
    f=f'big{N}.pdf'
    if os.path.exists(f):return f
    rows=[]
    for i in range(N):
        body=''.join(f'<p>{i+1}쪽 {j+1}번째 문단입니다. 데이터기반행정 활성화를 위해 공유데이터 현황과 추진 방향을 정리한다. 연구 결과와 정책 제언을 포함하며 관련 통계를 인용하였다.</p>' for j in range(12))
        pii=f'<p>담당자: 김철수 연락처 010-1234-{i%10000:04d} 이메일 user{i}@korea.kr</p>' if i%7==0 else ''
        rows.append(f'<div style="page-break-after:always"><h3>제{i+1}장 정책연구</h3>{body}{pii}</div>')
    with sync_playwright() as p:
        b=p.chromium.launch();pg=b.new_page();pg.set_content("<meta charset=utf8><body style=\"font:13px 'Noto Sans CJK KR'\">"+''.join(rows));pg.pdf(path=f,format='A4');b.close()
    return f
for N in [int(x) for x in sys.argv[1:]]:
    f=mk(N)
    with sync_playwright() as p:
        b=p.chromium.launch();ctx=b.new_context(viewport={'width':1400,'height':1000});ctx.add_init_script("window.Worker=function(){throw new Error('x')}");pg=ctx.new_page()
        pg.goto(H);pg.click('text=행정문서');t=time.time();pg.set_input_files('#fi',f);pg.wait_for_selector('text=자동 탐지',timeout=300000)
        a=time.time()-t
        print(f'PDF {N}쪽: 실제 {pg.evaluate("P.pages.length")}쪽 · 분석+탐지 {a:.1f}초 · 탐지 {pg.evaluate("P.items.length")}건',flush=True);b.close()
