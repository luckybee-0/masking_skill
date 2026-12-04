import os,sys,json
from playwright.sync_api import sync_playwright
H='file://'+os.path.abspath('../dist/pii_masker.html')
rows=[
 ("자료: 통계청 「경제활동인구조사」, 성/","연령별"," 경제활동인구, https://kosis.kr/statHtml/statHtml.do?orgId=101&tblId=DT_1DA7012S&conn_path=I3 재구성(검색일 2025.3.5.)."),
 ("(2020) iPhone 15 Pro Max (A17) ","염도현"," 연구 결과, 2024년 3월 31일 기준 (총 1,234건)"),
 ("W/H=0.75, i.i.d. (ii) Illinois ","박민수","는 ffi 합성어를 검토함 [1] ‘인용’ “따옴표” ―대시―"),
 ("주 소 : ","대구광역시 중구 창남로 52"," (41069) 전화 053-123-4567 이메일 abc@korea.kr"),
]
V=[("",""),("letter-spacing:-0.06em",""),("letter-spacing:0.15em",""),("word-spacing:12px",""),("text-align:justify;width:360px","")]
html0="<meta charset=utf8><body style=\"font:15px 'Noto Sans CJK KR'\">"+''.join(f"<p style='margin:10px 0'>{a}<span style='color:#f00'>{t}</span>{c}</p>" for a,t,c in rows)
rows2=[];NM=["염도현","박민수","최지우","강민호","정다은"]
for st,_ in V:
    rows2.append((st,"자료: 통계청 「경제활동인구조사」, 성/",NM[len(rows2)]," 경제활동인구 조사 결과를 https://kosis.kr/a/b 에서 재구성하였으며 (검색일 2025.3.5.) 이 표는 총 1,234건을 기준으로 하였다 가나다라마바사"))
rows=[(a,t,c) for (st,a,t,c) in rows2]
html="<meta charset=utf8><body style=\"font:15px 'Noto Sans CJK KR'\">"+''.join(f"<p style='margin:10px 0;{st}'>{a}<span style='color:#f00'>{t}</span><span style=\"font-family:'Liberation Serif',serif\">Statistics</span>{c}</p>" for (st,a,t,c) in rows2)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();pg.set_content(html);pg.pdf(path='boxacc.pdf',format='A4')
    ctx=b.new_context(viewport={'width':1400,'height':1000});ctx.add_init_script("window.Worker=function(){throw new Error('x')}");pg=ctx.new_page()
    pg.goto(H);pg.click('text=행정문서');pg.set_input_files('#fi','boxacc.pdf');pg.wait_for_selector('text=자동 탐지',timeout=60000)
    res=pg.evaluate("""async(targets)=>{const out=[];const pgd=await P.doc.getPage(1),vp=pgd.getViewport({scale:3}),cv=document.createElement('canvas');cv.width=vp.width;cv.height=vp.height;const cx=cv.getContext('2d',{willReadFrequently:true});await pgd.render({canvasContext:cx,viewport:vp}).promise;const d=cx.getImageData(0,0,cv.width,cv.height).data,W=cv.width;
    const pgs=P.pages[0];
    for(const t of targets){const k=pgs.s.indexOf(t);if(k<0){out.push({t,err:'text not found'});continue}
     const rs=rectsOf(pgs,k,k+t.length);if(!rs.length){out.push({t,err:'no rect'});continue}const r=rs[0];
     // red pixels within band y
     const y0=Math.floor((r.y-4)*3),y1=Math.ceil((r.y+r.h+4)*3);let minx=1e9,maxx=-1;
     for(let y=Math.max(0,y0);y<y1;y++)for(let x=0;x<W;x++){const i=(y*W+x)*4;if(d[i]>180&&d[i+1]<110&&d[i+2]<110){if(x<minx)minx=x;if(x>maxx)maxx=x}}
     out.push({t,box:[+(r.x).toFixed(1),+(r.x+r.w).toFixed(1)],ink:[+(minx/3).toFixed(1),+((maxx+1)/3).toFixed(1)],dl:+(r.x-minx/3).toFixed(1),dr:+((r.x+r.w)-(maxx+1)/3).toFixed(1)})}
    return out}""",[r[1] for r in rows])
    for r in res:print(r)
    b.close()
