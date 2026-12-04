import re,os
R=os.path.dirname(os.path.abspath(__file__))
h=open(os.path.join(R,'src','base_v1.html'),encoding='utf8').read()
def rep(a,b):
    global h
    assert h.count(a)==1,a[:40]; h=h.replace(a,b)
rep("const fileName=(n,p)=>'행정안전부_'+n.trim()+'('+p+')_가공완료.csv';","const fileName=(n,p,e='csv')=>'행정안전부_'+n.trim()+'('+p+')_가공완료.'+e;")
rep("fn:pr.length?'':fileName(S.name,p)}","fn:pr.length?'':fileName(S.name,p,S.kind=='pdf'?(P.hw?'hwpx':'pdf'):'csv')}")
rep("<button class=card data-a=go data-n=1>정형데이터 (CSV)","<button class=card data-a=go data-n=1 data-k=csv>정형데이터 (CSV)")
rep('<div class="card off">비정형 문서<small>PDF·HWPX 업로드 → 가공된 PDF 다운로드<br>1차 버전에서는 아직 지원하지 않습니다.</small></div>',"<button class=card data-a=go data-n=1 data-k=pdf>비정형 문서<small>PDF·HWPX 업로드 → 같은 형식(PDF는 PDF, HWPX는 HWPX)으로 다운로드<br>HWP(구형)·DOCX·TXT는 지원하지 않습니다.</small></button>")
rep("[V0,V1,V2,V3,V4][S.step]()","(S.kind=='pdf'?[V0,PV1,V2,PV3,PV4]:[V0,V1,V2,V3,V4])[S.step]()")
rep("if(S.step==1)bindDz();","if(S.step==1)bindDz();$('main').style.maxWidth=S.kind=='pdf'&&S.step==3?'1700px':'';if(S.kind=='pdf'&&S.step==3)pvMount();")
rep("f.files[0]&&load(f.files[0])","f.files[0]&&(S.kind=='pdf'?pload:load)(f.files[0])")
rep("g&&load(g)","g&&(S.kind=='pdf'?pload:load)(g)")
rep("if(a=='go'){S.step=+t.dataset.n;","if(a=='go'){const gn=+t.dataset.n;if(gn==0&&(S.rows||P.doc)){askOk('처음 화면으로 돌아가면 올린 파일과 선택 내용이 모두 초기화됩니다. 돌아갈까요?',()=>{resetAll();S.step=0;S.outErr='';render()});return}if(t.dataset.k)S.kind=t.dataset.k;S.step=gn;")
rep("const S={step:0,","const S={kind:'csv',step:0,")
rep("@media(max-width:700px)",".pvg{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:16px}.pvw{overflow:auto;max-height:75vh;background:#e5e8eb;padding:10px;border-radius:12px}.pg{position:relative;margin:0 auto 12px;background:#fff}.pg canvas{position:absolute;left:0;top:0}.ov{position:absolute;inset:0;cursor:crosshair;touch-action:none}.pn{position:absolute;left:4px;top:2px;font-size:11px;color:#8b95a1;pointer-events:none}.bx{position:absolute}.bx.dd{border:2px dashed #e03050}.bx.dd.h{border-color:#3182f6}.bx.on{background:#000}.bx.man{background:#000;cursor:move}.bx.tmp{background:rgba(0,0,0,.35);pointer-events:none}.hd{position:absolute;right:0;bottom:0;width:10px;height:10px;background:#3182f6;cursor:nwse-resize}.xx{position:absolute;right:0;top:-16px;background:#d22;color:#fff;font-size:12px;line-height:16px;padding:0 5px;cursor:pointer;border-radius:4px}.pvl{max-height:50vh;overflow:auto}.li{border-bottom:1px solid #e5e8eb;padding:6px 2px;font-size:14px;cursor:pointer;word-break:break-all}@media(max-width:900px){.pvg{grid-template-columns:1fr}}@media(max-width:700px)")
rep('</style>','.pvg{grid-template-columns:minmax(0,1fr) 10px var(--pw,280px);gap:0}.spl{cursor:col-resize;touch-action:none;background:linear-gradient(#c5cbd3,#c5cbd3) center/2px 100% no-repeat}.spl:hover,.spl.on{background-color:#cfe3ff}.pvw{max-height:82vh}.pvr{position:sticky;top:8px;align-self:start;max-height:92vh;display:flex;flex-direction:column;padding-left:8px;min-width:0}.pvl{flex:1;overflow:auto;max-height:none;min-height:120px}.li{display:flex;gap:6px;align-items:center;white-space:nowrap;padding:5px 4px;word-break:normal;border-radius:8px}.li.act{background:#fff6b8}.li .tg{background:#f2f4f6;border-radius:6px;padding:0 7px;font-size:12px;font-weight:700;flex:none}.li .wd{flex:1;overflow:hidden;text-overflow:ellipsis;min-width:0}.li .pn2{flex:none;color:#6b7684;font-size:13px}.sa{display:block;font-weight:700;font-size:14px;padding:6px 2px;border-bottom:2px solid #e5e8eb}.bx.dd.act{background:rgba(255,226,0,.5)}.bx.on.act{outline:3px solid #f5c400}.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.st{background:#f2f4f6;border-radius:14px;padding:10px 6px;text-align:center}.st b{display:block;font-size:30px;line-height:1.15;color:#191f28}.st span{font-size:13px;color:#6b7684}.st.sel{background:#e8f3ff}.st.sel b{color:#1b64da}.lft{max-height:340px;overflow:auto;background:#fff;border-radius:10px;padding:4px 8px}.lf{display:flex;gap:8px;align-items:center;padding:6px 0;border-bottom:1px solid #eee;font-size:14px}.lf .tg{flex:none;background:#ffe0b2;border-radius:6px;padding:0 7px;font-size:12px;font-weight:700}.lf.no .tg{background:#eceff3}.lf .cx{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:#6b7684}.bx.mk{border:3px solid #3182f6;background:rgba(255,226,0,.45);box-shadow:0 0 0 4px rgba(49,130,246,.25);pointer-events:none;animation:pl 1s ease-in-out infinite alternate}@keyframes pl{to{box-shadow:0 0 0 10px rgba(49,130,246,.08)}}.sr{display:flex;gap:6px;margin:10px 0 4px}.sr input{flex:1;min-width:0;width:auto}@media(max-width:900px){.pvg{grid-template-columns:1fr}.spl{display:none}.pvr{position:static;max-height:none}}</style>')
rep("script-src 'unsafe-inline';","script-src 'unsafe-inline' 'wasm-unsafe-eval';")
rep("connect-src 'none';","connect-src data:;")
lib=open(os.path.join(R,'node_modules','pdfjs-dist','build','pdf.min.js'),encoding='utf8').read()
rep("""$('#st').innerHTML=LB.map((l,i)=>`<span class="${i==S.step?'on':''}">${i+1}. ${l}</span>`).join('');""","""$('#st').innerHTML=LB.map((l,i)=>`<span class="${i==S.step?'on':''}" ${i<S.step?`data-a=go data-n=${i} title="이 단계로 돌아가기"`:''}>${i+1}. ${l}</span>`).join('');""")
rep("if(S.step==2)updPr();","if(S.step>0){const bx=$('#app .box');bx&&bx.insertAdjacentHTML('afterbegin',`<div class=navtop><button class=\"btn g s\" data-a=go data-n=${S.step-1}>← 이전</button></div>`)}if(S.step==2)updPr();")
rep("<p>올린 원본은 바뀌지 않고, 가공본이 따로 만들어집니다.</p>","<p>올린 원본은 바뀌지 않습니다.</p>")
rep("정형데이터 (CSV)<small>CSV 업로드 → 가공된 CSV 다운로드</small>","정형데이터<small><span class=ext>지원 확장자: CSV</span></small>")
rep("비정형 문서<small>PDF·HWPX 업로드 → 같은 형식(PDF는 PDF, HWPX는 HWPX)으로 다운로드<br>HWP(구형)·DOCX·TXT는 지원하지 않습니다.</small>","행정문서<small><span class=ext>지원 확장자: PDF, HWPX</span></small>")
rep("<p>노란 칸은 개인정보로 의심되는 값입니다. 칸을 누르면 마스킹 대상으로 선택되며(파란 칸), 다시 누르면 해제됩니다. 열 위의 유형은 직접 바꿀 수 있습니다.</p><div class=warn>자동 탐지는 검토를 돕는 기능입니다. 개인정보를 모두 찾아냈다는 뜻이 아니므로 표 전체를 직접 확인해 주세요. 유형이 없는 열의 값은 마스킹되지 않습니다.</div>","<p class=sm>노란 칸 = 의심 값 · 누르면 선택(파란 칸)·해제 · 열 위의 유형은 바꿀 수 있습니다.</p><div class=warn>자동 탐지는 검토 보조입니다. 표 전체를 직접 확인해 주세요. 유형이 없는 열은 마스킹되지 않습니다.</div>")
rep("<p class=sm>등록 시스템의 정확한 기준을 몰라 임시 기준으로 표시합니다. 항목을 켜고 꺼서 맞춰 주세요. 마스킹으로 생긴 *는 제외됩니다. 값은 바뀌지 않고 표시만 합니다.</p>","<p class=sm>임시 기준입니다. 항목을 켜고 꺼서 맞춰 주세요. 값은 바뀌지 않고 표시만 하며, 마스킹으로 생긴 *는 제외됩니다.</p>")
rep('</style>','.steps span[data-a]{cursor:pointer}.steps span[data-a]:hover{background:#cfd5dc}.navtop{margin:-4px 0 12px}.li{user-select:none}.ext{display:block;font-weight:700;color:#3182f6}.stats{grid-template-columns:repeat(4,1fr)!important}.sec{display:flex;align-items:center;gap:6px;font-weight:700;font-size:14px;padding:8px 4px 4px;margin-top:6px;border-bottom:2px solid #e5e8eb;position:sticky;top:0;background:#fff;z-index:1}.sec small{font-weight:400;color:#6b7684;font-size:12px}.nv{display:flex;gap:6px;align-items:center;margin:8px 0 2px}details{margin-top:4px;font-size:13px}summary{cursor:pointer;color:#6b7684}.mdl{position:fixed;inset:0;background:#0006;display:flex;align-items:center;justify-content:center;z-index:99}.mdl>div{background:#fff;padding:20px;border-radius:14px;max-width:380px;box-shadow:0 8px 30px #0003}</style>')
h=re.sub(r'<button class="btn g" data-a=go data-n=\d>이전</button> ?','',h)
rep("한국어 옛 방식(CP949)</option></select>${S.outErr?","한국어 옛 방식(CP949)</option></select><p class=sm style=\"margin:6px 0\">원본 방식: ${S.enc=='utf-8'?(S.bom?'UTF-8 (BOM 포함)':'UTF-8 (BOM 없음)'):'한국어 옛 방식(CP949)'}</p>${S.outErr?")
wk=open(os.path.join(R,'node_modules','pdfjs-dist','build','pdf.worker.min.js'),encoding='utf8').read()
mod=open(os.path.join(R,'src','pdfmod.js'),encoding='utf8').read()+'\n'+open(os.path.join(R,'src','hwpx.js'),encoding='utf8').read()
import base64
B=lambda p:base64.b64encode(open(p,'rb').read()).decode()
N=os.path.join(R,'node_modules')+'/'
ocr='<script type="text/plain" id="ocrcore">'+open(N+'tesseract.js-core/tesseract-core-simd-lstm.wasm.js',encoding='utf8').read()+'</script>\n<script type="text/plain" id="ocrkor">'+B(N+'@tesseract.js-data/kor/4.0.0_best_int/kor.traineddata.gz')+'</script>\n<script type="text/plain" id="ocreng">'+B(N+'@tesseract.js-data/eng/4.0.0_best_int/eng.traineddata.gz')+'</script>\n'
assert '</script' not in ocr.replace('</script>','')
LP=N+'lindera-wasm-web-ko-dic/'
mg=open(LP+'lindera_wasm.js',encoding='utf8').read()
mg=mg.replace('export { initSync };\nexport default __wbg_init;','')
mg=re.sub(r'(?m)^export (class|function) ',r'\1 ',mg)
assert mg.count('import.meta.url')==1;mg=mg.replace('import.meta.url',"'http://localhost/'")
assert not re.search(r'(?m)^\s*(export|import) ',mg)
morph='<script>window.MORPH=(function(){'+mg+'\nreturn {init:__wbg_init,TokenizerBuilder:TokenizerBuilder}})();</script>\n<script type="text/plain" id="morphwasm">'+B(LP+'lindera_wasm_bg.wasm')+'</script>\n'
for s in (lib,wk,mod,mg): assert '</script' not in s
tail="</script></main></body></html>"
assert h.rstrip().endswith(tail)
h=h.rstrip()[:-len(tail)]+"</script>\n<script>"+lib+"</script>\n<script>"+wk+"\nwindow.pdfjsWorker=window['pdfjs-dist/build/pdf.worker'];</script>\n"+ocr+morph+"<script>"+mod+"</script></main></body></html>\n"
import datetime
STAMP=(datetime.datetime.utcnow()+datetime.timedelta(hours=9)).strftime('%m%d-%H%M')
h=h.replace('__BUILD__',STAMP).replace('외부로 전송되지 않습니다.</p>','외부로 전송되지 않습니다. <span style="color:#8b95a1;font-size:11px">빌드 '+STAMP+'</span></p>',1)
os.makedirs(os.path.join(R,'dist'),exist_ok=True);open(os.path.join(R,'dist','pii_masker.html'),'w',encoding='utf8').write(h);print(len(h))
