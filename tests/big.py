import sys,time,os
from playwright.sync_api import sync_playwright
H='file://'+os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','dist','pii_masker.html'))
N=int(sys.argv[1]) if len(sys.argv)>1 else 400
if not os.path.exists(f'big{N}.pdf'):
    rows=[]
    for i in range(N):
        body=''.join(f'<p>{i+1}쪽 {j+1}번째 문단입니다. 데이터기반행정 활성화를 위해 공유데이터 현황과 추진 방향을 정리한다. 연구 결과와 정책 제언을 포함하며 관련 통계를 인용하였다.</p>' for j in range(22))
        pii=f'<p>담당자: 김철수 연락처 010-1234-{i%10000:04d} 이메일 user{i}@korea.kr</p>' if i%7==0 else ''
        rows.append(f'<div style="page-break-after:always"><h3>제{i+1}장 정책연구</h3>{body}{pii}</div>')
    html="<meta charset=utf8><body style=\"font:13px 'Noto Sans CJK KR'\">"+''.join(rows)
    with sync_playwright() as p:
        b=p.chromium.launch();pg=b.new_page();pg.set_content(html);pg.pdf(path=f'big{N}.pdf',format='A4');b.close()
print('파일',os.path.getsize(f'big{N}.pdf')//1024,'KB')
with sync_playwright() as p:
    b=p.chromium.launch(args=['--enable-precise-memory-info']);ctx=b.new_context(accept_downloads=True,viewport={'width':1400,'height':1000});ctx.add_init_script("window.Worker=function(){throw new Error('x')}");pg=ctx.new_page()
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]));pg.on('crash',lambda:errs.append('CRASH'))
    pg.goto(H);pg.click('text=행정문서');t=time.time();pg.set_input_files('#fi',f'big{N}.pdf');pg.wait_for_selector('text=자동 탐지',timeout=300000)
    print('분석',round(time.time()-t,1),'초 | 쪽',pg.evaluate("P.pages.length"),'탐지',pg.evaluate("P.items.length"),'메모리MB',pg.evaluate("Math.round(performance.memory.usedJSHeapSize/1e6)"))
    pg.click('text=다음');pg.fill('#nm','대용량');pg.select_option('#pc','y');pg.fill('#pd','2026');pg.click('#nx');pg.wait_for_selector('.pg canvas');pg.wait_for_timeout(1500)
    t=time.time();pg.locator('input[data-s=det]').check();print('전체선택 반응',round(time.time()-t,2),'초 선택',pg.evaluate("P.items.filter(i=>i.on).length"))
    pg.click('text=가공 결과 만들기');t=time.time();pg.click('button[data-p=build]');pg.wait_for_selector('button[data-p=dl]',timeout=900000)
    print('가공',round(time.time()-t,1),'초 | 메모리MB',pg.evaluate("Math.round(performance.memory.usedJSHeapSize/1e6)"),'| 결과크기MB',pg.evaluate("Math.round(P.out.size/1e6)"))
    print(pg.inner_text('#pout').replace('\n',' ')[:200])
    with pg.expect_download() as d: pg.click('button[data-p=dl]')
    d.value.save_as(f'big{N}_out.pdf');print('오류',errs);b.close()
