import json,sys
from playwright.sync_api import sync_playwright
reqs=[]
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context();ctx.set_offline(True)
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append('console:'+m.text) if m.type in('error','warning') else None)
    pg.on('request',lambda r:reqs.append(r.url[:80]))
    pg.goto('file:///home/claude/w/lt/lindera_test.html')
    pg.wait_for_function('window.__R',timeout=180000)
    R=pg.evaluate('window.__R');json.dump(R,open('lt_result.json','w'),ensure_ascii=False)
    print({k:(round(v) if isinstance(v,float) else v) for k,v in R.items() if k!='out'})
    print('요청:',[r for r in reqs if not r.startswith('file:')][:5],'| 오류:',errs[:3])
    b.close()
