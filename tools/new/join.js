  // The three pages in one list. A recording that stands on two pages is shown once, with the labels of both; a piece with the same title and composer is the same piece on every page
  const F=BOX.map(p=>['people.json','tracks.json'].map(f=>{const q=grab(p+f);q.catch(()=>{});return q})),W=new Map(),WN=[],seen=new Map(),L=[];KC=new Set()
  for(const b of [0,1,2]){const H=JSON.parse(await F[b][0]);await breath();const A=JSON.parse(await F[b][1]);await breath()
    const C=H.w.map(()=>new Map()),used=new Set();for(const x of H.c)KC.add(H.n[x])
    for(const r of H.r)if(r[3]>=0)for(const m of r[1])C[r[3]].set(m,(C[r[3]].get(m)||0)+1)
    const piece=H.w.map((n,i)=>{const c=[...C[i]].sort((x,y)=>y[1]-x[1])[0],m=c?H.n[c[0]]:'';let k=plain(n.replace(` (${m})`,''))+'|'+(m?plain(m):b+' '+i);while(used.has(k))k+='+';used.add(k);if(!W.has(k)){W.set(k,WN.length);WN.push(n)}return W.get(k)})
    for(let n=0;n<A.length;n++){if(n%3000==2999)await breath();const [id,t,a,i,s,c,y]=A[n],p=H.r[n],q=mk([id,t,a,i+IO[b],s.map(x=>SM[b][x]),c,y],[p[0],p[1],p[2],p[3]<0?-1:piece[p[3]],p[4],p[5]],n,H,WN),o=seen.get(id)
      if(b)q.x=null;q.bx=b
      if(o){o.s=[...new Set([...o.s,...q.s])];o.by=b;if(o.i!=q.i)o.j=q.i;o.k+=' '+q.k;if(o.w<0)o.w=q.w;if(!o.m.length)o.m=q.m;continue}
      q.at=[b,n];q.r=(n+.5)/A.length;seen.set(id,q);L.push(q)}}
  L.sort((a,b)=>a.r-b.r);L.forEach((t,n)=>t.r=n+1);ROWS=L.map(t=>t.at);WK=WN;return L
