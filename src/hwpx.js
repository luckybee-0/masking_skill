/* ===== HWPX 읽기·배치·그리기 (브라우저 안에서만 처리) ===== */
const HW={FAM:'"Malgun Gothic","맑은 고딕","Apple SD Gothic Neo","Noto Sans CJK KR","Noto Sans KR",sans-serif'};
class HwErr extends Error{}
async function hwInflate(bytes){return new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer())}
async function hwUnzip(buf){const u=new Uint8Array(buf),dv=new DataView(buf);if(u.length<22||u[0]!=0x50||u[1]!=0x4b)throw new HwErr('HWPX(zip) 형식이 아닙니다. 구형 HWP 파일이거나 손상된 파일일 수 있습니다. 한글에서 HWPX 또는 PDF로 다시 저장해 올려 주세요.');
 let e=-1;for(let i=u.length-22;i>=Math.max(0,u.length-70000);i--){if(dv.getUint32(i,true)==0x06054b50){e=i;break}}if(e<0)throw new HwErr('파일이 손상되었습니다(압축 목록을 찾지 못했습니다).');
 const n=dv.getUint16(e+10,true);let p=dv.getUint32(e+16,true);const files=new Map();let total=0;
 for(let k=0;k<n;k++){if(dv.getUint32(p,true)!=0x02014b50)throw new HwErr('파일이 손상되었습니다(압축 목록 오류).');const fl=dv.getUint16(p+8,true),me=dv.getUint16(p+10,true),cs=dv.getUint32(p+20,true),us=dv.getUint32(p+24,true),nl=dv.getUint16(p+28,true),el=dv.getUint16(p+30,true),cl=dv.getUint16(p+32,true),lo=dv.getUint32(p+42,true),name=new TextDecoder().decode(u.subarray(p+46,p+46+nl));p+=46+nl+el+cl;
  total+=us;if(total>400*1048576)throw new HwErr('압축을 풀면 용량이 너무 큰 파일입니다.');files.set(name,{fl,me,cs,us,lo})}
 return{names:[...files.keys()],async get(name){const f=files.get(name);if(!f)return null;if(f.fl&1)throw new HwErr('암호가 걸린 HWPX는 처리할 수 없습니다. 암호를 해제한 파일을 올려 주세요.');const o=f.lo+30+dv.getUint16(f.lo+26,true)+dv.getUint16(f.lo+28,true),raw=u.subarray(o,o+f.cs);if(f.me==0)return raw.slice();if(f.me==8)return await hwInflate(raw);throw new HwErr('지원하지 않는 압축 방식입니다.')}}}
const hwXml=(str,name)=>{const d=new DOMParser().parseFromString(str,'application/xml');if(d.getElementsByTagName('parsererror').length)throw new HwErr('문서 내용('+name+')을 읽지 못했습니다. 배포용(보호) 문서이거나 손상된 파일일 수 있습니다.');return d};
const hln=e=>e.localName,hch=e=>Array.from(e.children),hkid=(e,n)=>hch(e).filter(c=>hln(c)==n),hf1=(e,n)=>e.getElementsByTagNameNS('*',n)[0]||null,hnum=(e,a,d=0)=>{const v=e&&e.getAttribute(a);return v==null||v===''||isNaN(+v)?d:+v};
function hwHeader(doc){const cp={},pp={},bf={};
 for(const e of doc.getElementsByTagNameNS('*','charPr')){const col=e.getAttribute('textColor');cp[e.getAttribute('id')]={h:Math.max(4,hnum(e,'height',1000)/100),bold:!!hf1(e,'bold'),col:/^#[0-9a-fA-F]{6}$/.test(col||'')?col:'#000'}}
 for(const e of doc.getElementsByTagNameNS('*','paraPr')){const al=hf1(e,'align'),m=hf1(e,'margin'),ls=hf1(e,'lineSpacing'),v=n=>{const x=m&&m.getElementsByTagNameNS('*',n)[0];return x?hnum(x,'value')/100:0};
  pp[e.getAttribute('id')]={align:al?al.getAttribute('horizontal'):'LEFT',ls:ls?(ls.getAttribute('type')=='PERCENT'?hnum(ls,'value',160):0):160,lsFix:ls&&ls.getAttribute('type')!='PERCENT'?hnum(ls,'value')/100:0,left:Math.max(0,v('left')),prev:Math.max(0,v('prev')),next:Math.max(0,v('next'))}}
 for(const e of doc.getElementsByTagNameNS('*','borderFill')){const t=n=>{const x=hkid(e,n)[0];return !!x&&x.getAttribute('type')!='NONE'&&x.getAttribute('type')!=null},wb=hf1(e,'winBrush'),fc=wb?wb.getAttribute('faceColor'):null;bf[e.getAttribute('id')]={l:t('leftBorder'),r:t('rightBorder'),t:t('topBorder'),b:t('bottomBorder'),bg:fc&&/^#[0-9a-fA-F]{6}$/.test(fc)&&fc.toLowerCase()!='#ffffff'?fc:null}}
 return{cp,pp,bf}}
function hwText(t,sg){let s='';const w=n=>{for(const c of n.childNodes){if(c.nodeType==3){if(sg)sg.push({n:c,o:s.length,l:c.nodeValue.length});s+=c.nodeValue}else if(c.nodeType==1){const k=hln(c);if(k=='lineBreak')s+='\n';else if(k=='tab')s+='\t';else if(k=='nbSpace'||k=='fwSpace')s+=' ';else if(k=='hyphen')s+='-';else w(c)}}};w(t);return s}
const HWP_SKIP=new Set(['rect','ellipse','line','arc','polygon','curve','connectLine','equation','ole','chart','video','textart','compose','dutmal','btn','radioBtn','checkBtn','comboBox','edit','listBox','scrollBar','unknownObject']);
function hwParas(el,H,N){const out=[];for(const p of hch(el)){if(hln(p)=='p')hwPara(p,H,N,out)}return out}
function hwPara(p,H,N,out){const pr=H.pp[p.getAttribute('paraPrIDRef')]||{align:'LEFT',ls:160,left:0,prev:0,next:0,lsFix:0};let runs=[],obj=false,any=false,pend=p.getAttribute('pageBreak')=='1',fh=null;
 const push=b=>{if(pend){b.pb=true;pend=false}out.push(b);any=true};
 const flush=()=>{if(runs.some(r=>r.text.length)){push({k:'p',runs,pr});}runs=[]};
 const pic=c=>{const im=hf1(c,'img'),sz=hkid(c,'sz')[0]||hkid(c,'curSz')[0];if(!im)return false;push({k:'img',id:im.getAttribute('binaryItemIDRef'),w:hnum(sz,'width',8000)/100,h:hnum(sz,'height',8000)/100,pr});return true};
 const object=c=>{let done=false;for(const x of c.getElementsByTagNameNS('*','pic')){if(pic(x))done=true}
  for(const d of c.getElementsByTagNameNS('*','drawText')){const sl=hkid(d,'subList')[0];if(sl){const b=hwParas(sl,H,N);if(b.length){b.forEach(push);done=true}}}
  if(!done)N.shapes++};
 for(const run of hch(p)){if(hln(run)!='run')continue;const cpr=H.cp[run.getAttribute('charPrIDRef')]||{h:10,bold:false,col:'#000'};if(!fh)fh=cpr;
  for(const c of hch(run)){const n=hln(c);
   if(n=='t'){const sg=[];runs.push({text:hwText(c,sg),segs:sg,h:cpr.h,bold:cpr.bold,col:cpr.col})}
   else if(n=='tbl'){flush();obj=true;push(hwTable(c,H,N,pr))}
   else if(n=='pic'){flush();obj=true;if(!pic(c))N.shapes++}
   else if(n=='ctrl'){for(const x of hch(c)){const k=hln(x);if(k=='header'||k=='footer'||k=='footNote'||k=='endNote')N.hf++}}
   else if(HWP_SKIP.has(n)||n=='container'){flush();obj=true;object(c)}}}
 flush();if(!any&&!obj){const f=fh||{h:10,bold:false,col:'#000'};push({k:'p',runs:[{text:'',h:f.h,bold:f.bold,col:f.col}],pr})}}
function hwTable(t,H,N,pr){const cells=[],sz=hkid(t,'sz')[0],inm=hkid(t,'inMargin')[0];
 for(const tr of hkid(t,'tr'))for(const tc of hkid(tr,'tc')){const sl=hkid(tc,'subList')[0],ad=hkid(tc,'cellAddr')[0],sp=hkid(tc,'cellSpan')[0],cz=hkid(tc,'cellSz')[0],cm=hkid(tc,'cellMargin')[0]||inm;
  cells.push({c:hnum(ad,'colAddr'),r:hnum(ad,'rowAddr'),cs:Math.max(1,hnum(sp,'colSpan',1)),rs:Math.max(1,hnum(sp,'rowSpan',1)),w:hnum(cz,'width')/100,h:hnum(cz,'height')/100,m:{l:hnum(cm,'left',510)/100,r:hnum(cm,'right',510)/100,t:hnum(cm,'top',141)/100,b:hnum(cm,'bottom',141)/100},va:sl?sl.getAttribute('vertAlign')||'TOP':'TOP',bf:H.bf[tc.getAttribute('borderFillIDRef')]||H.bf[t.getAttribute('borderFillIDRef')]||null,blocks:sl?hwParas(sl,H,N):[]})}
 return{k:'tbl',cells,w:hnum(sz,'width')/100,pr}}
/* ---- 글자 폭 측정/배치 ---- */
const HWC=document.createElement('canvas').getContext('2d'),HWW=new Map();
function hwcw(c,h,bold){if(c=='\t')return h*2;const k=c+'|'+h+'|'+(bold?1:0);let v=HWW.get(k);if(v==null){HWC.font=`${bold?'bold ':''}${h}px ${HW.FAM}`;v=HWC.measureText(c).width;HWW.set(k,v)}return v}
let HWL=0;
function hwLayPara(b,w){const pr=b.pr||{},avail=Math.max(20,w-(pr.left||0)),cs=[];
 for(const r of b.runs){let fi=0,si=0;const sg=r.segs||[];for(const c of r.text){while(si<sg.length&&fi>=sg[si].o+sg[si].l)si++;const g=sg[si],src=g&&fi>=g.o?{n:g.n,o:fi-g.o,l:c.length}:null;fi+=c.length;cs.push(c=='\n'?{br:1,h:r.h}:{c,h:r.h,bold:r.bold,col:r.col,w:hwcw(c,r.h,r.bold),src})}}
 const dh=b.runs[0]?b.runs[0].h:10,lines=[];let cur=[],cw=0,i=0;
 const endLine=()=>{lines.push(cur);cur=[];cw=0};
 while(i<cs.length){const c=cs[i];if(c.br){endLine();i++;continue}
  if(c.c==' '||c.c=='\t'){cur.push(c);cw+=c.w;i++;continue}
  let j=i,ww=0;while(j<cs.length&&!cs[j].br&&cs[j].c!=' '&&cs[j].c!='\t'){ww+=cs[j].w;j++}
  if(cw+ww<=avail){for(let k=i;k<j;k++)cur.push(cs[k]);cw+=ww;i=j}
  else if(cur.some(x=>x.c!=' '&&x.c!='\t')){endLine()}
  else{for(let k=i;k<j;k++){if(cw+cs[k].w>avail&&cur.length)endLine();cur.push(cs[k]);cw+=cs[k].w}i=j}}
 endLine();
 const items=[];lines.forEach((ln,li)=>{const id=++HWL,mh=ln.reduce((m,c)=>Math.max(m,c.h),0)||dh;let lh=pr.lsFix?Math.max(pr.lsFix,mh):mh*(pr.ls||160)/100;const lw=ln.reduce((s,c)=>s+c.w,0);
  let tl=ln.length;while(tl>0&&(ln[tl-1].c==' '||ln[tl-1].c=='\t'))tl--;const vis=ln.slice(0,tl).reduce((s,c)=>s+c.w,0);
  let x=pr.left||0;if(pr.align=='CENTER')x+=Math.max(0,(avail-vis)/2);else if(pr.align=='RIGHT')x+=Math.max(0,avail-vis);
  const pt=li==0?(pr.prev||0):0,pbm=li==lines.length-1?(pr.next||0):0,base=pt+mh*.85,chars=[];
  for(const c of ln){chars.push({c:c.c=='\t'?' ':c.c,x,y:base-c.h*.8,w:c.w,h:c.h,b:base,bold:c.bold,col:c.col,L:id,src:c.src,draw:c.c!='\t'&&c.c!=' '});x+=c.w}
  items.push({h:pt+lh+pbm,chars,lines:[],imgs:[],rects:[],pb:li==0&&!!b.pb})});
 return items}
function hwLayBlocks(blocks,w,B){const out=[];for(const b of blocks){
  if(b.k=='p')out.push(...hwLayPara(b,w));
  else if(b.k=='img'){const bm=B.get(b.id);let iw=b.w||50,ih=b.h||50;if(iw>w){ih*=w/iw;iw=w}const al=(b.pr||{}).align,x=al=='CENTER'?(w-iw)/2:al=='RIGHT'?w-iw:0;out.push({h:ih,chars:[],lines:[],imgs:[{id:b.id,x,y:0,w:iw,h:ih,ok:!!bm}],rects:[],pb:!!b.pb})}
  else if(b.k=='tbl')out.push(...hwLayTable(b,w,B))}
 return out}
function hwLayTable(t,w,B){const cells=t.cells;if(!cells.length)return[];const nc=Math.max(...cells.map(c=>c.c+c.cs)),nr=Math.max(...cells.map(c=>c.r+c.rs)),cw=Array(nc).fill(0);
 cells.filter(c=>c.cs==1).forEach(c=>{cw[c.c]=Math.max(cw[c.c],c.w)});
 cells.filter(c=>c.cs>1).forEach(c=>{const ids=[...Array(c.cs).keys()].map(k=>c.c+k),kn=ids.reduce((s,i)=>s+cw[i],0),z=ids.filter(i=>!cw[i]);if(z.length&&c.w>kn){z.forEach(i=>cw[i]=(c.w-kn)/z.length)}});
 for(let i=0;i<nc;i++)if(!cw[i])cw[i]=Math.max(20,w/nc);
 let tot=cw.reduce((a,b)=>a+b,0);if(tot>w){const f=w/tot;for(let i=0;i<nc;i++)cw[i]*=f;tot=w}
 const cx=[0];for(let i=0;i<nc;i++)cx.push(cx[i]+cw[i]);const al=(t.pr||{}).align,off=al=='CENTER'?(w-tot)/2:al=='RIGHT'?w-tot:0;
 const rh=Array(nr).fill(0);cells.forEach(c=>{c.cw=cx[Math.min(nc,c.c+c.cs)]-cx[c.c];c.inner=hwLayBlocks(c.blocks,Math.max(10,c.cw-c.m.l-c.m.r),B);c.ch=c.inner.reduce((s,i)=>s+i.h,0);c.need=Math.max(c.h,c.ch+c.m.t+c.m.b)});
 cells.filter(c=>c.rs==1).forEach(c=>{rh[c.r]=Math.max(rh[c.r],c.need)});for(let r=0;r<nr;r++)if(!rh[r])rh[r]=14;
 cells.filter(c=>c.rs>1).forEach(c=>{const e=Math.min(nr,c.r+c.rs),s=rh.slice(c.r,e).reduce((a,b)=>a+b,0);if(s<c.need)rh[e-1]+=c.need-s});
 const items=[];for(let r=0;r<nr;r++){items.push({h:rh[r],chars:[],lines:[],imgs:[],rects:[],pb:r==0&&!!t.pb})}
 cells.forEach(c=>{if(c.r>=nr)return;const it=items[c.r],e=Math.min(nr,c.r+c.rs),H=rh.slice(c.r,e).reduce((a,b)=>a+b,0),x0=off+cx[c.c],W=c.cw,bf=c.bf;
  if(bf&&bf.bg)it.rects.push({x:x0,y:0,w:W,h:H,fill:bf.bg});
  const lw=.6,L=(x1,y1,x2,y2)=>it.lines.push({x1,y1,x2,y2,lw});
  if(!bf||bf.l)L(x0,0,x0,H);if(!bf||bf.r)L(x0+W,0,x0+W,H);if(!bf||bf.t)L(x0,0,x0+W,0);if(!bf||bf.b)L(x0,H,x0+W,H);
  let y=c.va=='CENTER'?Math.max(0,(H-c.ch-c.m.t-c.m.b)/2):c.va=='BOTTOM'?Math.max(0,H-c.ch-c.m.t-c.m.b):0;y+=c.m.t;
  for(const q of c.inner){const dx=x0+c.m.l,dy=y;q.chars.forEach(h=>it.chars.push({...h,x:h.x+dx,y:h.y+dy,b:h.b+dy}));q.lines.forEach(h=>it.lines.push({...h,x1:h.x1+dx,x2:h.x2+dx,y1:h.y1+dy,y2:h.y2+dy}));q.imgs.forEach(h=>it.imgs.push({...h,x:h.x+dx,y:h.y+dy}));q.rects.forEach(h=>it.rects.push({...h,x:h.x+dx,y:h.y+dy}));y+=q.h}});
 return items}
/* ---- 쪽 구성 ---- */
function hwSecPage(secDoc){const pp=hf1(secDoc.documentElement,'pagePr'),mg=pp?hkid(pp,'margin')[0]:null;let w=hnum(pp,'width',59528)/100,h=hnum(pp,'height',84186)/100;if(pp&&pp.getAttribute('landscape')=='NARROWLY'&&w<h){[w,h]=[h,w]}
 const g=n=>hnum(mg,n,{left:8504,right:8504,top:5668,bottom:4252,header:4252,footer:4252,gutter:0}[n])/100;
 return{w,h,l:g('left')+g('gutter'),r:g('right'),t:g('top')+g('header'),b:g('bottom')+g('footer')}}
function hwCompose(secs,B){const pages=[];
 for(const s of secs){const P0=s.page,bw=Math.max(50,P0.w-P0.l-P0.r),top=P0.t,bot=P0.h-P0.b,items=hwLayBlocks(s.blocks,bw,B);let pg=null,y=0;
  const np=()=>{pg={w:P0.w,h:P0.h,chars:[],lines:[],imgs:[],rects:[]};pages.push(pg);y=top;if(pages.length>501)throw new HwErr('500쪽을 넘는 문서는 처리할 수 없습니다. 나눠서 올려 주세요.')};np();
  for(const it of items){const has=y>top+.01;if(has&&(it.pb||y+it.h>bot+.5))np();const dx=P0.l,dy=y;
   it.chars.forEach(h=>pg.chars.push({...h,x:h.x+dx,y:h.y+dy,b:h.b+dy}));it.lines.forEach(h=>pg.lines.push({...h,x1:h.x1+dx,x2:h.x2+dx,y1:h.y1+dy,y2:h.y2+dy}));it.imgs.forEach(h=>pg.imgs.push({...h,x:h.x+dx,y:h.y+dy}));it.rects.forEach(h=>pg.rects.push({...h,x:h.x+dx,y:h.y+dy}));y+=it.h}}
 return pages}
function hwDraw(cx,pg,sc,B){cx.save();cx.scale(sc,sc);cx.fillStyle='#fff';cx.fillRect(0,0,pg.w,pg.h);
 for(const r of pg.rects){cx.fillStyle=r.fill;cx.fillRect(r.x,r.y,r.w,r.h)}
 for(const m of pg.imgs){const bm=B.get(m.id);if(bm)cx.drawImage(bm,m.x,m.y,m.w,m.h);else{cx.strokeStyle='#999';cx.lineWidth=.6;cx.strokeRect(m.x,m.y,m.w,m.h)}}
 cx.textBaseline='alphabetic';let f='',col='';for(const c of pg.chars){if(!c.draw)continue;const nf=`${c.bold?'bold ':''}${c.h}px ${HW.FAM}`;if(nf!=f){cx.font=nf;f=nf}if(c.col!=col){cx.fillStyle=c.col;col=c.col}cx.fillText(c.c,c.x,c.b)}
 cx.strokeStyle='#000';for(const l of pg.lines){cx.lineWidth=l.lw;cx.beginPath();cx.moveTo(l.x1,l.y1);cx.lineTo(l.x2,l.y2);cx.stroke()}cx.restore()}
function hwDoc(pages,B){return{numPages:pages.length,async getPage(i){const pg=pages[i-1];return{getViewport:({scale})=>({width:pg.w*scale,height:pg.h*scale,scale,transform:[scale,0,0,scale,0,0]}),render:({canvasContext:cx,viewport:vp})=>({promise:Promise.resolve().then(()=>hwDraw(cx,pg,vp.scale,B))})}}}}
async function hwBitmap(bytes,name){const ext=(name.split('.').pop()||'').toLowerCase(),type={png:'image/png',jpg:'image/jpeg',jpeg:'image/jpeg',gif:'image/gif',bmp:'image/bmp',svg:'image/svg+xml',webp:'image/webp'}[ext];if(!type)return null;const bl=new Blob([bytes],{type});
 try{if(ext!='svg')return await createImageBitmap(bl)}catch(e){}
 try{const u=URL.createObjectURL(bl),im=new Image();im.src=u;await im.decode();return im}catch(e){return null}}
async function hwBuild(f){const z=await hwUnzip(await f.arrayBuffer());
 const mf=await z.get('META-INF/manifest.xml');if(mf&&/encryption-data|EncryptionData/i.test(new TextDecoder().decode(mf)))throw new HwErr('암호화(배포용) HWPX는 처리할 수 없습니다. 한글에서 암호를 해제하거나 PDF로 저장해 올려 주세요.');
 const hb=await z.get('Contents/header.xml');if(!hb)throw new HwErr('HWPX 문서 구조(Contents/header.xml)를 찾지 못했습니다. 한글에서 PDF로 저장해 올려 주세요.');
 const H=hwHeader(hwXml(new TextDecoder().decode(hb),'header.xml'));let order=[],hpf=null,man={};
 const hp=await z.get('Contents/content.hpf');if(hp){hpf=hwXml(new TextDecoder().decode(hp),'content.hpf');for(const it of hpf.getElementsByTagNameNS('*','item'))man[it.getAttribute('id')]=it.getAttribute('href');for(const r of hpf.getElementsByTagNameNS('*','itemref')){const h=man[r.getAttribute('idref')];if(h&&/section\d+\.xml$/i.test(h))order.push(h)}}
 if(!order.length)order=z.names.filter(n=>/^Contents\/section\d+\.xml$/i.test(n)).sort((a,b)=>parseInt(a.match(/\d+/)[0])-parseInt(b.match(/\d+/)[0]));
 if(!order.length)throw new HwErr('본문(section) 파일을 찾지 못했습니다.');
 const N={hf:0,shapes:0,imgFail:0},secs=[];
 for(const nm of order){const bytes=await z.get(nm.startsWith('Contents/')||nm.startsWith('/')?nm.replace(/^\//,''):'Contents/'+nm);if(!bytes)throw new HwErr('본문 파일('+nm+')을 찾지 못했습니다.');const d=hwXml(new TextDecoder().decode(bytes),nm);secs.push({page:hwSecPage(d),doc:d,blocks:hwParas(d.documentElement,H,N)})}
 const B=new Map(),need=new Set();const walk=bl=>bl.forEach(b=>{if(b.k=='img')need.add(b.id);else if(b.k=='tbl')b.cells.forEach(c=>walk(c.blocks))});secs.forEach(s=>walk(s.blocks));
 for(const id of need){let href=man[id];if(!href)href=z.names.find(n=>n.startsWith('BinData/')&&n.replace(/^.*\//,'').replace(/\.[^.]*$/,'')==id);const by=href&&await z.get(href.replace(/^\//,''));const bm=by?await hwBitmap(by,href):null;if(bm)B.set(id,bm);else N.imgFail++}
 const pages=hwCompose(secs,B);return{pages,B,N,z,docs:order.map((nm,i)=>({name:nm.startsWith('Contents/')||nm.startsWith('/')?nm.replace(/^\//,''):'Contents/'+nm,doc:secs[i].doc})),man}}
function hwPagesToP(pages){return pages.map(pg=>{const chars=[],map=[];let s='',pl=null;pg.chars.forEach(c=>{if(pl!=null&&c.L!=pl){s+='\n';map.push(-1)}pl=c.L;chars.push({c:c.c,x:c.x,y:c.y,w:c.w,h:c.h,b:c.b,si:s.length,ii:c.L,src:c.src});for(let u=0;u<c.c.length;u++){s+=c.c[u];map.push(chars.length-1)}});
 return{w:pg.w,h:pg.h,chars,s,map,its:[],words:mkWords(chars),scan:false,rot:false,hw:true,imgs:pg.imgs.filter(m=>m.w>=24&&m.h>=24).map(m=>({x:m.x,y:m.y,w:m.w,h:m.h}))}})}
async function hwLoad(f){P.busy=true;P.fn=f.name;P.hw=null;render();await new Promise(r=>setTimeout(r,30));
 try{const{pages,B,N,z,docs,man}=await hwBuild(f);P.hwPages=pages;P.hwSrc={z,docs,man};P.pages=hwPagesToP(pages);P.doc=hwDoc(pages,B);P.hw=N;await morphReady();detect()}
 catch(e){P.doc=null;P.pages=[];P.hw=null;P.err=e instanceof HwErr?e.message:'HWPX를 읽지 못했습니다: '+(e.message||e)}
 P.busy=false;render()}
function hwDet(){if(!P.hw)return'';const N=P.hw,l=[];if(N.hf)l.push(`머리말·꼬리말·각주 ${N.hf}개`);if(N.shapes)l.push(`도형·수식 등 ${N.shapes}개`);if(N.imgFail)l.push(`이미지 ${N.imgFail}개`);
 return`<p style="margin:6px 0">미리보기는 이 앱이 다시 배치한 화면이라 글꼴·쪽 나눔·쪽 번호가 한글과 다를 수 있습니다.${l.length?` 미리보기에 표시하지 못한 요소: ${l.join(', ')}. 머리말·꼬리말·각주 안의 글자는 선택한 글자와 같은 내용일 때만 함께 가려지므로 그 밖의 개인정보는 직접 확인해 주세요.`:''}</p>`}
function hwWarn(){if(!P.hw)return'';return`<div class=warn>미리보기는 한글 화면과 모양이 다를 수 있습니다. 결과 파일은 원본 그대로이고 가린 부분만 바뀝니다.<details><summary>자세히</summary>${hwDet()}</details></div>`}
/* ---- HWPX 안에서 직접 가리기 (원본 서식 유지, 결과도 HWPX) ---- */
const HW_MASK='■';
let HWCRC=null;
function hwCrc(b){if(!HWCRC){HWCRC=new Uint32Array(256);for(let n=0;n<256;n++){let c=n;for(let k=0;k<8;k++)c=c&1?0xEDB88320^(c>>>1):c>>>1;HWCRC[n]=c>>>0}}let c=-1;for(let i=0;i<b.length;i++)c=HWCRC[(c^b[i])&255]^(c>>>8);return(c^-1)>>>0}
async function hwDeflate(b){return new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new CompressionStream('deflate-raw'))).arrayBuffer())}
async function hwZip(entries){const te=new TextEncoder(),parts=[],cen=[];let off=0;
 for(const e of entries){const nm=te.encode(e.name),crc=hwCrc(e.data),st=e.store||e.data.length<64,body=st?e.data:await hwDeflate(e.data),meth=st?0:8;
  const lh=new Uint8Array(30+nm.length),dv=new DataView(lh.buffer);dv.setUint32(0,0x04034b50,true);dv.setUint16(4,20,true);dv.setUint16(6,0x0800,true);dv.setUint16(8,meth,true);dv.setUint16(10,0,true);dv.setUint16(12,0x21,true);dv.setUint32(14,crc,true);dv.setUint32(18,body.length,true);dv.setUint32(22,e.data.length,true);dv.setUint16(26,nm.length,true);lh.set(nm,30);
  parts.push(lh,body);
  const ch=new Uint8Array(46+nm.length),cv=new DataView(ch.buffer);cv.setUint32(0,0x02014b50,true);cv.setUint16(4,20,true);cv.setUint16(6,20,true);cv.setUint16(8,0x0800,true);cv.setUint16(10,meth,true);cv.setUint16(12,0,true);cv.setUint16(14,0x21,true);cv.setUint32(16,crc,true);cv.setUint32(20,body.length,true);cv.setUint32(24,e.data.length,true);cv.setUint16(28,nm.length,true);cv.setUint32(42,off,true);ch.set(nm,46);cen.push(ch);
  off+=lh.length+body.length}
 let cs=0;cen.forEach(c=>cs+=c.length);const ee=new Uint8Array(22),ev=new DataView(ee.buffer);ev.setUint32(0,0x06054b50,true);ev.setUint16(8,entries.length,true);ev.setUint16(10,entries.length,true);ev.setUint32(12,cs,true);ev.setUint32(16,off,true);
 return new Blob([...parts,...cen,ee],{type:'application/octet-stream'})}
const hwHidden=n=>{for(let e=n.parentNode;e;e=e.parentNode){if(e.nodeType==1){const k=hln(e);if(k=='header'||k=='footer'||k=='footNote'||k=='endNote'||k=='memo')return true}}return false};
async function hwBlack(w,h,type){const cv=document.createElement('canvas');cv.width=w;cv.height=h;const cx=cv.getContext('2d');cx.fillStyle='#000';cx.fillRect(0,0,w,h);return new Uint8Array(await(await new Promise(r=>cv.toBlob(r,type,.95))).arrayBuffer())}
async function hwExport(st){const S0=P.hwSrc,z=S0.z,rep={chars:0,imgs:0,imgFail:0,hidden:0,noHit:0,prev:0};
 const sel=P.items.filter(i=>i.on),masks=sel.flatMap(i=>i.rects.map(r=>({page:i.page,item:i,...r})));
 const used=new Set(),ed=new Map();
 P.pages.forEach((pd,pi)=>{const ms=masks.filter(m=>m.page==pi);if(!ms.length)return;const hit=new Set();
  pd.chars.forEach(c=>{if(!c.c.trim())return;const cx=c.x+c.w/2,cy=c.y+c.h*.5;ms.forEach(m=>{if(cx>=m.x-1&&cx<=m.x+m.w+1&&cy>=m.y-1&&cy<=m.y+m.h+1){if(c.src){let a=ed.get(c.src.n);if(!a)ed.set(c.src.n,a=new Map());a.set(c.src.o,c.src.l)}used.add(m);hit.add(m)}})});
  const gi=P.hwPages[pi].imgs;ms.forEach(m=>{gi.forEach(im=>{if(!im.ok)return;const ox=Math.min(im.x+im.w,m.x+m.w)-Math.max(im.x,m.x),oy=Math.min(im.y+im.h,m.y+m.h)-Math.max(im.y,m.y);if(ox>0&&oy>0&&ox*oy>.02*im.w*im.h){used.add(m);(st.imgM=st.imgM||[]).push({id:im.id,im,m})}})})});
 // 글자 치환
 const edit=(n,map)=>{let v=n.nodeValue;[...map.entries()].sort((a,b)=>b[0]-a[0]).forEach(([o,l])=>{v=v.slice(0,o)+HW_MASK.repeat(1)+v.slice(o+l)});n.nodeValue=v};
 ed.forEach((map,n)=>{rep.chars+=map.size;edit(n,map)});
 // 표시되지 않는 영역(머리말·꼬리말·각주·미주·메모)의 같은 글자
 const forb=[...new Set(sel.filter(i=>i.kind!='man'&&i.type!='img'&&i.text).map(i=>i.text.trim()).filter(t=>t.length>1))];
 for(const{doc}of S0.docs){const w=doc.createTreeWalker?null:null;const all=[];const walk=n=>{for(const c of n.childNodes){if(c.nodeType==3)all.push(c);else if(c.nodeType==1)walk(c)}};walk(doc.documentElement);
  all.forEach(n=>{if(!hwHidden(n))return;let v=n.nodeValue,ch=false;forb.forEach(t=>{while(v.includes(t)){v=v.replace(t,HW_MASK.repeat(t.length));rep.hidden++;ch=true}});if(ch)n.nodeValue=v})}
 // 이미지
 const byId=new Map();(st.imgM||[]).forEach(x=>{(byId.get(x.id)||byId.set(x.id,[]).get(x.id)).push(x)});const binNew=new Map();
 for(const[id,list]of byId){let href=S0.man[id];if(!href)href=z.names.find(n=>n.startsWith('BinData/')&&n.replace(/^.*\//,'').replace(/\.[^.]*$/,'')==id);href=href&&href.replace(/^\//,'');const by=href&&await z.get(href),ext=(href||'').split('.').pop().toLowerCase(),type=ext=='png'?'image/png':(ext=='jpg'||ext=='jpeg')?'image/jpeg':null;
  if(!by||!type){rep.imgFail++;continue}
  try{const bm=await createImageBitmap(new Blob([by],{type})),cv=document.createElement('canvas');cv.width=bm.width;cv.height=bm.height;const cx=cv.getContext('2d');cx.drawImage(bm,0,0);cx.fillStyle='#000';
   list.forEach(({im,m})=>{const fx=bm.width/im.w,fy=bm.height/im.h,x0=Math.max(0,(m.x-im.x)*fx),y0=Math.max(0,(m.y-im.y)*fy),x1=Math.min(bm.width,(m.x+m.w-im.x)*fx),y1=Math.min(bm.height,(m.y+m.h-im.y)*fy);const full=(x1-x0)*(y1-y0)>.85*bm.width*bm.height;if(full)cx.fillRect(0,0,bm.width,bm.height);else cx.fillRect(Math.floor(x0),Math.floor(y0),Math.ceil(x1-x0)+1,Math.ceil(y1-y0)+1)});
   binNew.set(href,new Uint8Array(await(await new Promise(r=>cv.toBlob(r,type,.95))).arrayBuffer()));rep.imgs++}catch(e){rep.imgFail++}}
 rep.noHit=masks.filter(m=>!used.has(m)).length;
 // 압축 파일 다시 만들기
 const ents=[],sx=new XMLSerializer(),dm=new Map(S0.docs.map(d=>[d.name,d.doc]));
 for(const nm of z.names){if(nm.endsWith('/'))continue;let data;
  if(dm.has(nm))data=new TextEncoder().encode('<?xml version="1.0" encoding="UTF-8" standalone="yes" ?>'+sx.serializeToString(dm.get(nm).documentElement));
  else if(binNew.has(nm))data=binNew.get(nm);
  else if(/^Preview\/PrvText\.txt$/i.test(nm)){data=new Uint8Array(0);rep.prev++}
  else if(/^Preview\/PrvImage\./i.test(nm)){data=await hwBlack(16,16,'image/png');rep.prev++}
  else data=await z.get(nm);
  ents.push({name:nm,data,store:nm=='mimetype'||/\.(png|jpe?g|gif)$/i.test(nm)})}
 const blob=await hwZip(ents);
 // 결과 파일을 다시 열어 확인
 const chk=await hwUnzip(await blob.arrayBuffer()),nrem=[];
 for(const nm of chk.names){if(!/\.(xml|hpf|txt)$/i.test(nm))continue;const b=await chk.get(nm);let tx=new TextDecoder().decode(b);if(/\.(xml|hpf)$/i.test(nm)){const d=new DOMParser().parseFromString(tx,'application/xml');if(d.getElementsByTagName('parsererror').length)throw new Error('결과 파일의 '+nm+'을 다시 읽지 못했습니다.');tx=d.documentElement.textContent}
  tx=tx.replace(/\s/g,'');forb.forEach(t=>{const k=t.replace(/\s/g,'');if(k&&tx.includes(k))nrem.push(nm.replace(/^.*\//,'')+': '+t)})}
 rep.remain=nrem;rep.names=chk.names.length;return{blob,rep}}
async function hbuild(){P.cancel=false;P.out=null;P.outHw=null;const st={},s4=m=>{$('#p4s').innerHTML=`<div class=ok>${m}</div>`};$('#pout').innerHTML='';
 try{s4('HWPX 파일 안의 글자를 가리는 중');await new Promise(r=>setTimeout(r,30));const{blob,rep}=await hwExport(st);P.out=blob;P.left=leftovers();$('#p4s').innerHTML='';
  const l=[];l.push(`가린 글자 ${rep.chars}자`);if(rep.imgs)l.push(`그림 ${rep.imgs}개`);if(rep.hidden)l.push(`머리말·꼬리말·각주 등 보이지 않는 영역의 같은 글자 ${rep.hidden}곳`);if(rep.prev)l.push('미리보기(Preview) 정보 비움');
  let h=`<div class=ok>${l.join(' · ')}을(를) 처리했습니다. 글꼴·쪽 나눔·표 모양 등 서식은 원본 그대로이고, 가린 글자만 ${HW_MASK}로 바뀝니다.</div>`;
  if(rep.noHit)h+=`<div class=warn>가릴 글자나 그림을 찾지 못한 영역이 ${rep.noHit}개 있습니다(빈 곳이거나 이 앱이 표시하지 못한 요소 위일 수 있습니다). 결과가 달라지지 않았으니 해당 위치를 직접 확인해 주세요.</div>`;
  if(rep.imgFail)h+=`<div class=err>그림 ${rep.imgFail}개를 가리지 못했습니다(지원하지 않는 그림 형식 등). 한글에서 직접 지우거나 가려 주세요.</div>`;
  h+=rep.remain.length?`<div class=err><b>결과 파일의 내부 글자에서 선택한 글자와 같은 내용이 ${rep.remain.length}건 발견되었습니다.</b><div class=sm>${rep.remain.slice(0,30).map(esc).join('<br>')}</div><div class=sm>줄이나 문단이 나뉜 글자의 우연한 일치일 수도 있으니 한글에서 열어 확인해 주세요.</div></div>`:`<div class=ok>검증: 결과 파일 내부 모든 글자(본문·머리말·각주·미리보기 포함)에서 선택한 글자와 같은 내용이 발견되지 않았습니다. 이는 선택한 항목의 처리 결과이며 파일 전체에 개인정보가 없다는 뜻이 아닙니다.</div>`;
  h+=P.left.length?leftHtml():'';
  h+=`<div class=warn>이 앱은 한글 프로그램으로 결과 파일을 열어 보지 못했습니다. 다운로드 후 반드시 한글에서 열어 가려진 곳과 서식을 확인해 주세요.</div>`;
  $('#pout').innerHTML=h;const p=document.createElement('p');p.innerHTML='<button class=btn data-p=dl>HWPX 다운로드</button>';$('#pout').appendChild(p)}
 catch(e){$('#p4s').innerHTML=`<div class=err>처리 중 오류가 발생했습니다: ${esc(e.message||e)}</div>`}}
