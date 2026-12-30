let full=false,PC=0
const WC=[],WP=w=>WC[w]??=plain(WK[w])
const early=()=>{const b=busy()||location.search.replace(/[?&]lang=\w+/,'');$('where').textContent=b||!all.length?T('Loading the whole list: {n}%',{n:PC}):T('{x}: {a}–{b} of {n}',{x:T('All tracks'),a:1,b:50,n:nf(PK0.p)});$('list').innerHTML=b||!all.length?'':all.slice(0,50).map(card).join('');for(const i of ['p50','mix','share','exp','none','nil'])$(i).hidden=true}
// One row of tracks.json with its row of people.json becomes a track object; every name is cleaned up only once
const IP=INS.map(plain),SP=STY.map(plain),YP=TYP.map(plain),NV=new Map(),nv=n=>{let v=NV.get(n);if(v==null)NV.set(n,v=norm(n));return v}
const mk=(row,p,n,H,W)=>{const [id,t,a,i,s,c,y]=row,[f0,m0,l,w,g0,b]=p,f=f0?f0.map(x=>H.n[x]):[a],m=m0.map(x=>H.n[x]),g=g0.map(x=>H.n[x]),pt=plain(t),pa=a?pk(a):'',K=[pt,pa]
  for(const x of f)if(x)K.push(pk(x));for(const x of m)K.push(pk(x));if(H.o)for(const x of [a,...f,...m,...g])if(H.o[x])K.push(H.o[x]);for(const x of g)K.push(pk(x));K.push(IP[i]);for(const x of s)K.push(SP[x]);for(const x of y)K.push(YP[x]);if(w>=0)K.push(pk(W[w]))
  return {x:H.v?.[n],g,b,id,t,a,i,s,c,y,f,m,l,w,v:nv(f[0]||a),r:n+1,n:pt.length,k:K.filter(Boolean).join(' '),z:(pa+pt).replaceAll(' ','')}}
let got=0;const breath=()=>new Promise(f=>setTimeout(f))
const grab1=async f=>{const r=await get(f);if(!r.ok)throw 0;const d=r.body.getReader(),c=[];for(;;){const {done,value}=await d.read();if(done)break;c.push(value);got+=value.length;const n=Math.min(99,Math.floor(got/PK0.b*100));if(n>PC){PC=n;if(!$('list').children.length)early()}}return new Blob(c).text()}
const grab=async(f,n=3)=>{try{return await grab1(f)}catch(e){if(!n)throw e;await new Promise(f=>setTimeout(f,900));return grab(f,n-1)}}
// All recordings, in small steps, so that the page keeps answering meanwhile
const loadAll=async()=>{
@LOAD@}
// First start.json, a small file with the first screen, then the whole list
const start=async()=>{
  const LP=setLang(first()),Q0=new URLSearchParams(location.search);$('q').value=Q0.get('q')||''
  const SE=get('@SEARCH@').then(r=>r.json()).then(more).then(()=>{const k=NAMES.get('kerst');if(k)NAMES.set('kerstmis',k)}).catch(()=>{})
  try{
    PK0=await get('start.json').catch(()=>get('start.json')).then(r=>r.json());all=PK0.t;await LP;band();draw()
    const A=await loadAll();await SE;all=A;$('com').insertAdjacentHTML('beforeend',@MENU@.map(n=>`<option>${esc(n)}</option>`).join(''))
    typs();for(const t of all){if(yt(t))PV.set(vid(t),(PV.get(vid(t))||0)+1);if(t.w>=0)BY.has(t.w)?BY.get(t.w).push(t):BY.set(t.w,[t])}
    full=true;Q0.set('q',$('q').value);apply(Q0)
    const hi=/^#ins=(\d+)$/.exec(location.hash)?.[1];if(INS[hi])$('ins').value=hi;shelves();draw();quiet=false
    @ALBUMS@if(who?.i==-2){quiet=true;apply(new URLSearchParams(location.search));quiet=false}if($('ord').value=='l')order();typing=true;draw();return get('../../regions.json')}).then(r=>r.json()).then(j=>{regions(j);typing=true;draw()}).catch(()=>{})
    if(location.hash=='#names')$('tonames').onclick()
  }catch(e){console.error(e);$('where').textContent=T('The track list did not load. Reload the page to try again.')}
}
start()
