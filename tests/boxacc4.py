import os,sys,json
from playwright.sync_api import sync_playwright
H='file://'+os.path.abspath(os.environ.get('APP','../dist/pii_masker.html'))
T=['임팩트','반영한']
JS="""async(targets)=>{const out=[];const pgd=await P.doc.getPage(1),vp=pgd.getViewport({scale:3}),cv=document.createElement('canvas');cv.width=vp.width;cv.height=vp.height;const cx=cv.getContext('2d',{willReadFrequently:true});await pgd.render({canvasContext:cx,viewport:vp}).promise;const d=cx.getImageData(0,0,cv.width,cv.height).data,W=cv.width;const pgs=P.pages[0];
 for(const t of targets){let tt=t,k=-1;{const mm=new RegExp([...t].join('[ \\t]?')).exec(pgs.s);if(mm){k=mm.index;tt=mm[0]}}if(k<0){out.push({t,err:'text not found'});continue}
  const rs=rectsOf(pgs,k,k+tt.length);if(!rs.length){out.push({t,err:'no rect'});continue}const r=rs[0];
  const y0=Math.floor((r.y-2)*3),y1=Math.ceil((r.y+r.h+2)*3);let minx=1e9,maxx=-1;
  for(let y=Math.max(0,y0);y<y1;y++)for(let x=0;x<W;x++){const i=(y*W+x)*4;if(d[i]>170&&d[i+1]<120&&d[i+2]<120){if(x<minx)minx=x;if(x>maxx)maxx=x}}
  out.push({t,dl:+(r.x-minx/3).toFixed(1),dr:+((r.x+r.w)-(maxx+1)/3).toFixed(1),w:+r.w.toFixed(1)})}
 return out}"""
for f in sys.argv[1:]:
    with sync_playwright() as p:
        b=p.chromium.launch();ctx=b.new_context(viewport={'width':1400,'height':1000});ctx.add_init_script("window.Worker=function(){throw new Error('x')}");pg=ctx.new_page()
        pg.goto(H);pg.click('text=행정문서');pg.set_input_files('#fi',f);pg.wait_for_selector('text=자동 탐지',timeout=60000)
        print(f)
        for r in pg.evaluate(JS,T):print('  ',r)
        b.close()
