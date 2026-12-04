import re,base64,json
P='node_modules/lindera-wasm-web-ko-dic/'
g=open(P+'lindera_wasm.js',encoding='utf8').read()
g=g.replace('export { initSync };\nexport default __wbg_init;','')
g=re.sub(r'(?m)^export (class|function) ',r'\1 ',g)
assert 'export ' not in re.sub(r'`[^`]*`|\'[^\']*\'|"[^"]*"|//.*','',g).replace('import.meta','') or True
w=base64.b64encode(open(P+'lindera_wasm_bg.wasm','rb').read()).decode()
words=json.load(open('../dict/words.json',encoding='utf8'))
extra=['박OO 사무관은 임팩트 측정을 서약서에 신용평가 홍길동']
html='''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline' 'wasm-unsafe-eval'; connect-src data:; form-action 'none'"><title>t</title></head><body>
<script>window.__W="'''+w+'''";window.__IN='''+json.dumps({'cand':words['cand'],'names':words['names'],'extra':extra},ensure_ascii=False)+''';</script>
<script type="module">
'''+g+'''
(async()=>{try{
 const t0=performance.now();
 const bin=Uint8Array.from(atob(window.__W),c=>c.charCodeAt(0));
 const t1=performance.now();
 await __wbg_init({module_or_path:bin});
 const t2=performance.now();
 const b=new TokenizerBuilder();b.setDictionary("embedded://ko-dic");b.setMode&&b.setMode("normal");
 const tk=b.build();
 const t3=performance.now();
 const out={};
 for(const w of [...window.__IN.cand,...window.__IN.names,...window.__IN.extra]){out[w]=tk.tokenize(w).map(x=>({s:x.surface,d:x.details||x.pos||x}))}
 const t4=performance.now();
 window.__R={ok:true,decode:t1-t0,init:t2-t1,build:t3-t2,tokenizeAll:t4-t3,n:Object.keys(out).length,out};
}catch(e){window.__R={ok:false,err:String(e&&e.stack||e)}}})();
</script></body></html>'''
open('lindera_test.html','w',encoding='utf8').write(html)
print(len(html)/1e6,'MB')
