import sys,time,os
from playwright.sync_api import sync_playwright
from hwpx import HwpxDocument
H='file://'+os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','dist','pii_masker.html'))
def mk(N):
    f=f'hbig{N}.hwpx'
    if os.path.exists(f):return f
    d=HwpxDocument.new()
    for i in range(N*13):
        d.add_paragraph(f'{i+1}번째 문단입니다. 데이터기반행정 활성화를 위해 공유데이터 현황과 추진 방향을 정리한다. 연구 결과와 정책 제언을 포함하며 관련 통계를 인용하였다. 담당자 김철수 연락처 010-1234-{i%10000:04d} 이메일 user{i}@korea.kr' if i%9==0 else f'{i+1}번째 문단입니다. 데이터기반행정 활성화를 위해 공유데이터 현황과 추진 방향을 정리한다. 연구 결과와 정책 제언을 포함하며 관련 통계를 인용하였고 세부 내용은 별도로 서술한다.')
    d.save_to_path(f);return f
for N in [int(x) for x in sys.argv[1:]]:
    f=mk(N)
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--enable-precise-memory-info']);ctx=b.new_context(accept_downloads=True,viewport={'width':1400,'height':1000});ctx.add_init_script("window.Worker=function(){throw new Error('x')}");pg=ctx.new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
        pg.goto(H);pg.click('text=행정문서');t=time.time();pg.set_input_files('#fi',f);pg.wait_for_selector('text=자동 탐지',timeout=300000);a=time.time()-t
        n=pg.evaluate("P.pages.length");print(f'HWPX 목표 {N}쪽 → 실제 {n}쪽 · 읽기+배치+탐지 {a:.1f}초 · 탐지 {pg.evaluate("P.items.length")}건',flush=True)
        pg.click('text=다음');pg.fill('#nm','a');pg.select_option('#pc','y');pg.fill('#pd','2026');pg.click('#nx');pg.wait_for_selector('.pg canvas');pg.wait_for_timeout(500)
        pg.locator('input[data-s=det]').check();pg.click('text=가공 결과 만들기');t=time.time();pg.click('button[data-p=build]');pg.wait_for_selector('button[data-p=dl]',timeout=300000)
        print(f'   가공(HWPX 만들기) {time.time()-t:.1f}초 · 결과 {pg.evaluate("Math.round(P.out.size/1e3)")}KB · 메모리 {pg.evaluate("Math.round(performance.memory.usedJSHeapSize/1e6)")}MB · 오류 {errs}',flush=True);b.close()
