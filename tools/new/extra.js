// ===== New page: views, addresses, suggestions, player, saved recordings, comparing =====
const desk=matchMedia('(min-width:1000px)'),tell=(s,ms=3500)=>{const t=$('toast');t.textContent=s;t.hidden=false;clearTimeout(tell.t);tell.t=setTimeout(()=>t.hidden=true,ms)}
const LS=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch{return d}},put=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch{}}
// The four views of the phone; on a computer browse and search stand on one page
const look=v=>{$('home').dataset.v=v;$('home').hidden=false;for(const b of document.querySelectorAll('.dock button'))b.toggleAttribute('aria-current',b.dataset.w==(v=='search'&&who?.r=='s'?'saved':v))}
const toList=()=>{look('search');const y=$('res').getBoundingClientRect().top;if(y<0||y>innerHeight*.5)scrollTo(0,scrollY+y)}
const guide=(id,back)=>{look('guide');const e=id&&$(id);scrollTo(0,0);if(e)e.scrollIntoView()}
document.querySelector('.dock').onclick=e=>{const w=e.target.closest('button')?.dataset.w;if(!w)return;for(const x of document.querySelectorAll('.nm,.cp'))x.hidden=true;if(w=='saved')return saved2('s');if(w=='guide')return guide();if(w=='search'&&who&&'sh'.includes(who.r)){who=null;page=0;look('search');draw()}look(w);scrollTo(0,0);if(w=='search')$('q').focus({preventScroll:true})}
document.addEventListener('click',e=>{const a=e.target.closest('a[href^="#"]');if(!a||a.closest('.jump,.nm,.cp'))return;const h=a.hash.slice(1);if(h=='keep'){e.preventDefault();xopen()}else if($('guide').contains($(h))){e.preventDefault();guide(h)}else if(h=='top'){e.preventDefault();look('search');scrollTo(0,0)}})
$('toguide').onclick=()=>guide();$('tosug').onclick=()=>guide('suggest');$('gback').onclick=()=>{look('search');scrollTo(0,0)}
// Filters: a panel beside the list on a computer, a full screen on a phone
const F0=$('filt'),fopen0=()=>{if(!desk.matches&&!F0.open)F0.showModal()},side=()=>{if(F0.open)F0.close();if(desk.matches)F0.setAttribute('open','')};side()
$('fo').onclick=fopen0;$('fx').onclick=$('fgo').onclick=()=>{F0.close();toList()};desk.addEventListener('change',side)
const xopen=()=>{$('copied').textContent='';$('xd').showModal()};$('exp').onclick=xopen;$('xx').onclick=()=>$('xd').close()
// ===== Addresses: every search, piece, person and album has its own link =====
const RK={f:'performer',m:'composer-of',g:'arranger',a:'album'}
const addr=()=>{const p=new URLSearchParams();p.set('lang',WL||LG);const q=$('q').value.trim(),S=(k,v)=>v&&p.set(k,v)
  if(who){if('sh'.includes(who.r))p.set('list',who.r=='s'?'saved':'recent');else{p.set(RK[who.r],who.n);if(who.r=='a')S('page-of',AL?.a[who.i]?.[1]?.replace(/^.*\//,''))}}
  else if(ver>=0){p.set('piece',WK[ver]);p.set('id',BY.get(ver)[0].id)}
  else if(lot.length)lot.like?p.set('like',lot.like.id):p.set('tracks',lot.map(t=>t.id).join(','))
  else{S('q',q);for(const x of sel)p.append('style',STY[x]);for(const v of vals('dan'))p.append('dance',TYP[v]);for(const v of vals('com'))p.append('composer',v);for(const v of vals('ins'))p.append('instrument',INS[v]??v);S('arr',$('arr').value);S('on',$('typ').value)
    S('all',[every&&sel.size>1&&'style',how('dan')=='every'&&'dance',how('com')=='every'&&'composer'].filter(Boolean).join('.'));S('or',loose?'any':alt?'each'+KN.filter(k=>alt[k]).map(k=>'.'+k).join(''):'')}
  S('sort',$('ord').value);if(seed)p.set('shuffle',seed);if(page)p.set('page',page+1);return '?'+p}
const apply=p=>{const g=k=>p.get(k)||'';plus={};$('q').value=g('q');sel=new Set(p.getAll('style').map(x=>STY.indexOf(x)).filter(x=>x>=0));const A=g('all').split('.');every=A.includes('style')
  for(const [i,k] of [['dan','dance'],['com','composer'],['ins','instrument']]){const v=p.getAll(k).map(x=>i=='dan'?TYP.indexOf(x):i=='ins'&&INS.includes(x)?INS.indexOf(x):x).filter(x=>x!==-1).map(String),n=v.pop()??'';if(i=='com'&&n&&![...$('com').options].some(o=>o.value==n))$('com').insertAdjacentHTML('beforeend',`<option>${esc(n)}</option>`);$(i).value=n;if(v.length)plus[i]={v:n,x:v,a:A.includes(k)}}
  $('arr').value=g('arr');$('typ').value=g('on');const o=g('or');loose=o=='any';alt=o.startsWith('each')?Object.fromEntries(o.split('.').slice(1).map(k=>[k,1])):null
  const so=$('ord').value;$('ord').value=g('sort');if($('ord').value!=so&&full)order();seed=+g('shuffle')||0;page=Math.max(0,(+g('page')||1)-1);lot=[];ver=-1;who=null
  if(!full)return;const by1=id=>all.find(t=>t.id==id)
  for(const r in RK)if(g(RK[r])){who={r,n:g(RK[r])};if(r=='a'){who.i=AL?AL.a.findIndex(x=>g('page-of')?x[1].endsWith(g('page-of')):x[0]==who.n):-2;if(who.i==-1)who=null}}
  if(g('list'))who={r:g('list')=='saved'?'s':'h',n:'-'};if(g('piece')){const t=by1(g('id'));ver=t?t.w:WK.indexOf(g('piece'));if(!BY.has(ver))ver=-1;vi=-1;duel=null}
  if(g('tracks'))lot=g('tracks').split(',').map(by1).filter(Boolean);if(g('like')){const t=by1(g('like'));if(t)lot=alike(t)}}
let typing=false,quiet=true
const note=()=>{const u=addr(),b=label();document.title=(b?b+' | ':'')+T('@NAME@');const m=typing?'replaceState':'pushState';typing=false;if(quiet||u==location.search)return;try{history[m](null,'',u)}catch{}}
const busy=()=>!!($('q').value.trim()||sel.size||who||ver>=0||lot.length||['ins','typ','dan','com','arr'].some(i=>$(i).value))
addEventListener('popstate',()=>{if(!full)return;const p=new URLSearchParams(location.search),l=isLang(p.get('lang'));quiet=true;apply(p);for(const x of document.querySelectorAll('.nm,.cp'))x.hidden=true;look('search');draw();quiet=false;if(l&&l!=LG)setLang(l)})
$('share').onclick=async()=>{const u=location.origin+location.pathname+addr();try{await navigator.clipboard.writeText(u);tell(T('Link copied. Anyone who opens it sees this list.'))}catch{xopen();$('out').hidden=false;$('out').value=u;$('out').select()}}
// ===== Saved recordings and recently played, kept in this browser only =====
let FAV=LS('saved',[]),HIS=LS('recent',[]);const heart='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20.5S3.500 15.500 3.500 9.200A4.700 4.700 0 0 1 12 6.500a4.700 4.700 0 0 1 8.500 2.700c0 6.300-8.500 11.300-8.500 11.300z"/></svg>',arrow='<svg viewBox="0 0 18 18" aria-hidden="true"><path d="M5 2.500v13l11-6.500z"/></svg>'
const own=r=>{const M=new Map((r=='s'?FAV:HIS).map((x,i)=>[x,i]));return all.filter(t=>M.has(t.id)).sort((a,b)=>M.get(a.id)-M.get(b.id))}
const saved2=r=>{if(!full)return tell(T('One moment, the list is still loading.'));if(!who)from=page;ver=-1;lot=[];who={r,n:'-'};page=0;look('search');draw();scrollTo(0,0);$('where').focus({preventScroll:true})}
$('tosaved').onclick=()=>saved2('s');$('torecent').onclick=()=>saved2('h')
const love=id=>{const on=!FAV.includes(id);FAV=on?[id,...FAV]:FAV.filter(x=>x!=id);put('saved',FAV);for(const b of document.querySelectorAll(`[data-h="${CSS.escape(id)}"]`))b.setAttribute('aria-pressed',on);psave();tell(on?T('Saved in this browser.'):T('No longer saved.'))}
// ===== Player: the video plays in the page; YouTube is loaded only after the first press on play =====
let Q=[],qi=-1,yp=null,ready=false,blocked=false,wait=0,bad=0
const cur=()=>Q[qi],rest=()=>view.slice(page*50,page*50+50).filter(plays)
const nameT=t=>t.f.filter(Boolean).join(', ')||'-'
const psave=()=>$('psv').setAttribute('aria-pressed',!!cur()&&FAV.includes(cur().id))
const pshow0=()=>{const t=cur();$('pl').hidden=!t;$('home').classList.toggle('pon',!!t);document.body.classList.toggle('mini',!!t&&$('pl').classList.contains('mini'));if(!t)return
  $('pt').innerHTML=`<b>${esc(t.t)}</b><span>${esc(nameT(t))}, ${esc(T(INS[t.i]))}${t.m.length?`<br>${T('Composer')}: ${esc(t.m.join(', '))}`:''}</span>`;$('pver').hidden=!others(t);$('pout').href=url(t);psave()
  $('pq').innerHTML=Q.slice(qi+1,qi+13).map((x,i)=>`<li><button data-j="${qi+1+i}"><span>${esc(x.t)}</span><small>${esc(nameT(x))}</small></button><button data-k="${qi+1+i}" aria-label="${esc(T('Remove {x}',{x:x.t}))}">×</button></li>`).join('');mark0()}
const mark0=()=>{for(const l of $('list').children)l.classList.toggle('on',!!cur()&&l.dataset.id==cur().id)}
$('psv').innerHTML=heart;const stopped=(s,t)=>{$('pno').hidden=false;$('pno').innerHTML=`<span>${s}</span><a target="_blank" rel="noopener" href="${url(t)}">${T('Open in YouTube')}</a>`}
const api=()=>new Promise((ok,no)=>{if(self.YT?.Player)return ok();self.onYouTubeIframeAPIReady=ok;const s=document.createElement('script');s.src='https://www.youtube.com/iframe_api';s.onerror=no;document.head.append(s);setTimeout(no,9000)})
const run=async()=>{const t=cur();if(!t)return;clearTimeout(wait);$('pno').hidden=true;HIS=[t.id,...HIS.filter(x=>x!=t.id)].slice(0,200);put('recent',HIS);pshow0()
  if(blocked)return stopped(T('This page cannot show YouTube videos here.'),t)
  if(ready)return yp.loadVideoById({videoId:vid(t),startSeconds:at0(t)})
  if(yp)return
  try{yp=1;await api();const now=cur();yp=new YT.Player('yt',{host:'https://www.youtube-nocookie.com',width:'100%',height:'100%',videoId:vid(now),playerVars:{autoplay:1,playsinline:1,rel:0,start:at0(now),hl:pg()},events:{onReady:()=>{ready=true;if(cur()!=now)run();else yp.playVideo()},onStateChange:e=>{if(e.data==1)bad=0;if(e.data==0)step(1)},onError:()=>{const x=cur();clearTimeout(wait);if(!x)return;/* three in a row: YouTube plays nothing here, so do not run through the whole list */if(++bad>2){bad=0;return stopped(T('This page cannot show YouTube videos here.'),x)}stopped(T('This video does not play outside YouTube.'),x);wait=setTimeout(()=>cur()==x&&step(1),6000)}}})}
  catch{blocked=true;yp=null;stopped(T('This page cannot show YouTube videos here.'),cur())}}
const step=n=>{if(qi+n<0||qi+n>=Q.length)return;qi+=n;run()}
const playL=(L,t)=>{L=one(L);if(!L.length)return tell(T('There are no YouTube tracks in this selection.'));Q=L;qi=Math.max(0,t?L.findIndex(x=>x==t):0);if(!desk.matches&&$('pl').hidden)$('pl').classList.remove('mini');run()}
const playT=t=>{if(!t)return;if(!plays(t))return self.open(to(t),'_blank','noopener');const L=rest();playL(L.includes(t)?[...new Set([t,...L.slice(L.indexOf(t)+1)])]:[t],t)}
$('p50').onclick=()=>playL(rest());$('pnx').onclick=()=>step(1);$('ppr').onclick=()=>step(-1);$('ppl').onclick=()=>{if(!ready)return run();yp.getPlayerState()==1?yp.pauseVideo():yp.playVideo()}
$('pstop').onclick=()=>{clearTimeout(wait);try{yp?.stopVideo?.()}catch{}Q=[];qi=-1;$('pl').classList.remove('mini');pshow0();mark0()}
$('pmin').onclick=()=>{$('pl').classList.add('mini');pshow0()};$('pmax').onclick=()=>{$('pl').classList.remove('mini');pshow0()}
$('psv').onclick=()=>cur()&&love(cur().id);$('pq').onclick=e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.j){qi=+b.dataset.j;run()}else{Q.splice(+b.dataset.k,1);pshow0()}}
const small=()=>{if(!desk.matches&&!$('pl').hidden){$('pl').classList.add('mini');pshow0()}}
$('pver').onclick=()=>{const w=cur().w;small();vopen(w)};$('plike').onclick=()=>{const t=cur();small();likes(t)}
// ===== More like this: shared styles, forms, composer and instrument; rare labels weigh more =====
const alike=t=>{const c={};for(const x of all)for(const s of x.s)c[s]=(c[s]||0)+1;const N=all.length,wt=Object.fromEntries(t.s.map(s=>[s,Math.log(N/c[s])*(dim(s)==3?1:.5)])),R=[]
  for(const x of all){if(x==t||!plays(x)||gone.has(x.id)||t.w>=0&&x.w==t.w)continue;let p=0;for(const s of x.s)p+=wt[s]||0;for(const y of x.y)if(t.y.includes(y))p+=2;for(const m of x.m)if(t.m.includes(m))p+=2.5;if(p>1)R.push([p+(x.i==t.i?1.5:0)+Math.random(),x])}
  R.sort((a,b)=>b[0]-a[0]);const F=new Map(),W=new Set(),L=[];for(const [,x] of R){const f=pk(x.f[0]||x.a);if((F.get(f)||0)>1||x.w>=0&&W.has(x.w))continue;F.set(f,(F.get(f)||0)+1);if(x.w>=0)W.add(x.w);L.push(x);if(L.length==50)break}
  L.like=t;return L}
const likes=t=>{const L=alike(t);if(!L.length)return tell(T('Nothing similar found.'));keep();ver=-1;who=null;page=0;lot=L;draw();toList();$('where').focus({preventScroll:true})}
// ===== One piece: how it sounds on each instrument, and two versions side by side =====
let vi=-1,duel=null,allB=false;const vopen=w=>{if(!who&&ver<0)from=page;who=null;ver=w;vi=-1;duel=null;page=0;draw();toList();$('all').focus({preventScroll:true})}
const cmp=()=>{const b=$('cmp');b.hidden=ver<0||!!who;if(b.hidden)return;const L=(BY.get(ver)||[]).filter(t=>!gone.has(t.id)),c=new Map();for(const t of L)c.set(t.i,(c.get(t.i)||0)+1);const C=[...c].sort((a,b)=>b[1]-a[1]),m=C[0]?.[1]||1
  if(!duel){const P=L.filter(plays),a=P[0];duel=[a,P.find(t=>t.i!=a?.i&&t.v!=a?.v)||P.find(t=>t.v!=a?.v)]}
  const B=`<div class="bars" role="group" aria-label="${T('Instrument')}">${(allB?C:C.slice(0,5)).map(([i,n])=>`<button data-i="${i}" aria-pressed="${vi==i}"><span>${esc(T(INS[i]))}</span><i style="width:${Math.max(1,n/m*100)}%"></i><span>${nf(n)}</span></button>`).join('')}${C.length>5&&!allB?`<button class="lk" data-m="1">${T('Show all instruments')}</button>`:''}</div>`;b.innerHTML=`<h2>${esc(WK[ver])}</h2><div class="duel" role="group" aria-label="${T('Two versions side by side')}">${duel.map((t,k)=>t?`<button data-d="${k}" aria-pressed="${!!cur()&&cur()==t}"><b>${'AB'[k]}</b><span>${esc(nameT(t))}<small>${esc(T(INS[t.i]))}</small></span></button>`:'').join('')}</div><p class="by">${T('Press A or B to switch. Choose other versions in the list.')}</p>${B}`}
$('cmp').onclick=e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.m){allB=true;cmp()}else if(b.dataset.i){vi=vi==b.dataset.i?-1:+b.dataset.i;page=0;draw();$('cmp').querySelector(`[data-i="${b.dataset.i}"]`)?.focus({preventScroll:true})}else{const k=+b.dataset.d,o=duel.filter(Boolean);Q=k?[o[0],o[1]].filter(Boolean):o;qi=Q.indexOf(duel[k]);if(!desk.matches)$('pl').classList.add('mini');run();cmp();$('cmp').querySelector(`[data-d="${k}"]`)?.focus({preventScroll:true})}}
// ===== Clicks in the list =====
$('list').addEventListener('click',e=>{const b=e.target.closest('[data-y],[data-h],[data-r],[data-ab],.tt');if(!b)return;const id=b.closest('li').dataset.id,t=all.find(x=>x.id==id);if(!t)return
  if(b.dataset.h)love(id);else if(b.dataset.y)playT(t);else if(b.dataset.ab){duel[+b.dataset.ab]=t;draw();tell(T('{x} is now version {n}.',{x:nameT(t),n:'AB'[b.dataset.ab]}))}
  else if(b.dataset.r){guide('suggest');$('sugl').value=url(t);$('sugr').value=T('Mistake')+': ';$('sugr').focus()}
  else if(b.classList.contains('tt')&&svc=='y'&&plays(t)&&!e.ctrlKey&&!e.metaKey&&!e.shiftKey){e.preventDefault();playT(t)}})
// ===== Suggestions while typing, also after a typing error =====
// AK: titles that are known under other names. A name on one line finds all the others.
const AK=new Map();for(const l of `four seasons|vier jaargetijden|vier seizoenen|jaargetijden|quattro stagioni|quatre saisons|vier jahreszeiten|cuatro estaciones|quatro estacoes|времена года|四季|사계
flight of the bumblebee|flight of the bumble bee|bumblebee|hommelvlucht|vlucht van de hommel|vol du bourdon|hummelflug|volo del calabrone|vuelo del moscardon|vuelo del abejorro|voo do besouro|полет шмеля|熊蜂の飛行|熊蜂は飛ぶ|野蜂飞舞|野蜂飛舞|왕벌의 비행
dark eyes|ochi chernye|ochi chyornye|zwarte ogen|les yeux noirs|schwarze augen|occhi neri|ojos negros|очи черные|黒い瞳|검은 눈동자
silent night|stille nacht|douce nuit|astro del ciel|noche de paz|noite feliz|тихая ночь|平安夜|きよしこの夜|고요한 밤
fur elise|lettre a elise|per elisa|para elisa|pour elise|к элизе|エリーゼのために|엘리제를 위하여|致爱丽丝|給愛麗絲
swan lake|zwanenmeer|lac des cygnes|schwanensee|lago dei cigni|lago de los cisnes|lago dos cisnes|лебединое озеро|白鳥の湖|백조의 호수|天鹅湖|天鵝湖
blue danube|blauwe donau|beau danube bleu|schonen blauen donau|bel danubio blu|danubio azul|голубой дунай
turkish march|turkse mars|marche turque|turkischer marsch|marcia turca|marcha turca|rondo alla turca|турецкий марш|トルコ行進曲|터키 행진곡|土耳其进行曲
wedding march|bruiloftsmars|bruidsmars|marche nuptiale|hochzeitsmarsch|marcia nuziale|marcha nupcial|свадебный марш
carnival of venice|carnaval van venetie|carnaval de venise|karneval von venedig|carnevale di venezia|carnaval de venecia|carnaval de veneza|венецианский карнавал
lonely shepherd|eenzame herder|einsame hirte|einsamer hirte|berger solitaire|pastore solitario|pastor solitario|одинокий пастух
under paris skies|under the paris sky|sous le ciel de paris|onder de hemel van parijs|sotto il cielo di parigi|bajo el cielo de paris|под небом парижа|パリの空の下|파리의 하늘 아래
nutcracker|notenkraker|casse noisette|nussknacker|schiaccianoci|cascanueces|quebra nozes|щелкунчик
sabre dance|sabeldans|danse du sabre|sabeltanz|danza delle spade|danza del sable|танец с саблями|剣の舞
hungarian dance|hongaarse dans|danse hongroise|ungarischer tanz|danza ungherese|danza hungara|венгерский танец
ode to joy|ode an die freude|alle menschen werden broeders|hymne a la joie|inno alla gioia|himno a la alegria
csardas|czardas|tsjardas|чардаш|チャルダッシュ|차르다시`.split('\n')){const L=l.split('|').map(plain);for(const x of L)AK.set(x,L)}
// Damerau-Levenshtein: letters added, missing, changed or swapped; stops above m
const dl=(a,b,m)=>{const n=a.length,k=b.length;if(Math.abs(n-k)>m)return m+1;let p2=null,p=Array.from({length:k+1},(_,i)=>i);for(let i=1;i<=n;i++){const c=[i];let lo=i;for(let j=1;j<=k;j++){let v=Math.min(p[j]+1,c[j-1]+1,p[j-1]+(a[i-1]!=b[j-1]));if(i>1&&j>1&&a[i-1]==b[j-2]&&a[i-2]==b[j-1])v=Math.min(v,p2[j-2]+1);c[j]=v;if(v<lo)lo=v}if(lo>m)return m+1;p2=p;p=c}return p[k]}
let IX=null,VO=null
const index=()=>{if(IX)return;const P=new Map();VO=new Map();const add=(n,r)=>{const o=P.get(n)||{f:0,m:0};o[r]++;P.set(n,o)};for(const t of all){for(const n of t.f)if(n)add(n,'f');for(const n of t.m)add(n,'m')}
  IX=[...[...BY].filter(([,v])=>v.length>1).map(([w,v])=>({k:'w',n:WK[w],w,c:v.length,by:v.find(t=>t.m.length)?.m.slice(0,2).join(', ')})),...[...P].map(([n,o])=>({k:o.m>o.f?'m':'f',n,c:Math.max(o.m,o.f)}))];for(const x of IX){x.p=plain(x.n);if(x.c>1)for(const w of x.p.split(' '))if(w.length>3)VO.set(w,(VO.get(w)||0)+x.c)}}
const rank=(p,q)=>p==q?0:p.startsWith(q)?1:(' '+p).includes(' '+q)?2:q.length>3&&p.includes(q)?3:9
const ideas=q=>{index();const alt0=AK.get(q)||[],R=[];for(const x of IX){let s=rank(x.p,q);if(s>2&&alt0.some(a=>x.p.startsWith(a)))s=1;if(s<9)R.push([s,x])}
  const L=[...STY.map((n,i)=>({k:'s',n:T(n),i,c:SC[i],e:n})),...TYP.map((n,i)=>({k:'d',n:T(n),i,c:0,e:n})),...INS.map((n,i)=>({k:'i',n:T(n),i,c:0,e:n}))];for(const x of L){let s=Math.min(rank(plain(x.n),q),rank(plain(x.e),q));const o=NAMES.get(q);if(o&&(x.k=='i'?o.i:x.k=='s'?o.g?.s:o.g?.y)?.includes(x.i))s=0;if(s<3)R.push([s-.5,x])}
  R.sort((a,b)=>a[0]-b[0]||b[1].c-a[1].c);const n={},O=[];for(const [,x] of R){const g='sdi'.includes(x.k)?'l':x.k;if((n[g]=(n[g]||0)+1)>(g=='w'?4:2))continue;O.push(x);if(O.length==8)break}return O}
const KD={w:'Piece',f:'Performer',m:'Composer',s:'Style',d:'Dance or form',i:'Instrument'}
// The words that come closest to a word nobody uses, and the first combination that does give results
const mend=q=>{index();const W=q.split(' ').filter(Boolean).slice(0,5);if(!W.length||/[^a-zа-я0-9 ]/.test(q))return [];const C=W.map(w=>{const m=w.length>6?2:w.length>3?1:0,o=[[0,w,0]];if(m)for(const [v,c] of VO){const d=dl(w,v,m);if(d&&d<=m)o.push([d,v,c])}return o.sort((a,b)=>a[0]-b[0]||b[2]-a[2]).slice(0,W.length>2?3:6)})
  let S=[[0,'',0]];for(const c of C)S=S.flatMap(s=>c.map(x=>[s[0]+x[0],(s[1]+' '+x[1]).trim(),s[2]+x[2]]));const O=[];for(const [,s] of S.filter(x=>x[1]!=q).sort((a,b)=>a[0]-b[0]||b[2]-a[2]).slice(0,14)){const w=terms(s),n=all.reduce((n,t)=>n+w.every(x=>fits(t,x)),0);if(n)O.push([s,n]);if(O.length==3)break}return O}
{const inp=$('q'),ul=$('sgl');let L=[],at=-1,tm=0;const close=()=>{ul.hidden=true;at=-1;inp.setAttribute('aria-expanded',false);inp.removeAttribute('aria-activedescendant')}
const show=()=>{const q=plain(inp.value);if(!full||q.length<2)return close();L=ideas(q);if(!L.length)return close();at=-1;ul.innerHTML=L.map((x,k)=>`<li role="option" id="sg${k}" aria-selected="false"><span><b>${esc(x.n)}</b><small>${T(KD[x.k])}${x.by?': '+esc(x.by):''}</small></span>${x.c?`<i>${nf(x.c)}</i>`:''}</li>`).join('');ul.hidden=false;inp.setAttribute('aria-expanded',true)}
const take=k=>{const x=L[k];if(!x)return;close();inp.blur();if(x.k=='w'){inp.value='';vopen(x.w)}else if('fm'.includes(x.k)){inp.value='';open({p:x.k,n:x.n})}else go(x.k=='s'?{sel:[STY[x.i]]}:x.k=='d'?{dan:TYP[x.i]}:{ins:x.i})}
inp.addEventListener('input',()=>{clearTimeout(tm);tm=setTimeout(show,140)});inp.addEventListener('focus',()=>inp.value&&show());inp.addEventListener('blur',()=>setTimeout(close,150))
inp.addEventListener('keydown',e=>{if(e.isComposing)return;if(e.key=='Escape'&&!ul.hidden){e.preventDefault();close()}else if(e.key=='Enter'){clearTimeout(tm);e.preventDefault();if(at>=0)take(at);else{close();inp.blur();toList()}}else if((e.key=='ArrowDown'||e.key=='ArrowUp')&&!ul.hidden){e.preventDefault();at=(at+(e.key=='ArrowDown'?1:L.length))%L.length;[...ul.children].forEach((l,k)=>l.setAttribute('aria-selected',k==at));inp.setAttribute('aria-activedescendant','sg'+at);ul.children[at].scrollIntoView({block:'nearest'})}})
ul.onmousedown=e=>e.preventDefault();ul.onclick=e=>take([...ul.children].indexOf(e.target.closest('li')))}
$('miss').addEventListener('click',e=>{const b=e.target.closest('[data-q]');if(b){$('q').value=b.dataset.q;reset()}if(e.target.id=='sugx')guide('suggest')})
// ===== Piece of the day and often recorded, from start.json =====
let PK0=null,SC=[];const band=()=>{if(!PK0)return;const d=new Date,k=Math.floor((d-d.getTimezoneOffset()*6e4)/864e5)%PK0.day.length,[n,m,c,id]=PK0.day[k];$('dayt').innerHTML=`<b>${esc(n)}</b><span>${esc(m)}, ${T('{n} recordings',{n:nf(c)})}</span>`
  const go1=(id,f)=>()=>{if(!full)return tell(T('One moment, the list is still loading.'));const t=all.find(x=>x.id==id);if(t)f(t)};$('dayc').onclick=go1(id,t=>vopen(t.w));$('dayp').onclick=go1(id,t=>playL(BY.get(t.w).filter(plays)))
  $('oftl').innerHTML=PK0.often.slice(0,4).map(([n,c,id])=>`<li><button data-o="${id}"><b>${esc(n)}</b><span>${T('{n} recordings',{n:nf(c)})}</span></button></li>`).join('');$('oftl').onclick=e=>{const b=e.target.closest('[data-o]');if(b)go1(b.dataset.o,t=>vopen(t.w))()}}
RL.push(band);look('search')
// ===== Variety: a shuffled list and the random fifty mix performers, composers, pieces, albums, instruments and styles as much as the selection allows =====
// First everyone gets one turn, then everyone a second one, and so on. For the first 500 the least heard is chosen each time from the next 400.
const spread=L=>{const cn=()=>{const m=new Map();return k=>{const n=m.get(k)||0;m.set(k,n+1);return n}},f=cn(),m=cn(),w=cn()
  const K=new Map(L.map(t=>[t,3*Math.max(0,...(t.f.length?t.f:[t.a]).map(x=>f(pk(x||t.a))))+2*Math.max(0,...t.m.map(x=>m(x)))+(t.w>=0?3*w(t.w):0)]));L=[...L].sort((a,b)=>K.get(a)-K.get(b))
  const C={},n=(k,x)=>C[k+x]||0,sum=(k,X)=>X.reduce((s,x)=>s+n(k,x),0),keys=t=>[['f',(t.f.length?t.f:[t.a]).map(x=>pk(x||t.a)),6],['m',t.m.length?t.m:['?'],4],['w',t.w>=0?[t.w]:[],8],['l',alb(t)>=0?[alb(t)]:[],5],['i',[t.i],.5],['s',t.s.filter(x=>dim(x)==3),.6],['y',t.y,.5]],O=[]
  let at=0;const W=[];while(O.length<500&&(at<L.length||W.length)){while(W.length<400&&at<L.length)W.push(L[at++]);let b=0,bp=1e9;for(let i=0;i<W.length;i++){let p=0;for(const [k,X,g] of keys(W[i]))p+=g*sum(k,X);if(p<bp){bp=p;b=i;if(!p)break}}
    const [t]=W.splice(b,1);O.push(t);for(const [k,X] of keys(t))for(const x of X)C[k+x]=n(k,x)+1}
  return [...O,...W,...L.slice(at)]}
const some=(L,n)=>{L=L.slice();n=Math.min(n,L.length);for(let i=0;i<n;i++){const j=i+Math.floor(Math.random()*(L.length-i));[L[i],L[j]]=[L[j],L[i]]}return L.slice(0,n)}

// ===== The picture: complete on a computer, a strip on a phone until it is opened; the choice is remembered =====
const pict=(v,keepIt)=>{const p=$('pic');p.classList.toggle('small',!v);p.querySelector('.box').inert=!v;if(keepIt)put('picture',v);dispatchEvent(new Event('resize'))}
$('big').onclick=()=>{pict(true,1);$('sml').focus({preventScroll:true})};$('sml').onclick=()=>{pict(false,1);$('big').focus({preventScroll:true})};pict(LS('picture',desk.matches))
RL.push(()=>{$('big').dataset.t=T('Open the picture');$('big').setAttribute('aria-label',T('Open the picture'))})
