# What a frame costs, phase by phase, for several builds taken in turn: phase.py [-n ROUNDS] [-draw] DIR_OR_FILE...   (DIR = a folder with index.html and its mesh files)
#  home (opening screen, live rink), pickup (skating on to the puck), far / mid / near (stickhandling in), shot, save (just stopped, then waiting), goal (the same after a goal)
#  Without -draw: draw calls and triangles per pass, GL calls of each kind, and the game's own script time per frame with the drawing itself swallowed (quickest quarter of the rounds).
#  With -draw: how long the software renderer takes over a whole frame there (quickest of the rounds): a rough stand-in for the graphics chip, good only for old against new.
import sys,os,json
from playwright.sync_api import sync_playwright
a=sys.argv[1:];N=9;DRAW='-draw' in a;JS='-json' in a
if '-n' in a:i=a.index('-n');N=int(a[i+1]);del a[i:i+2]
fs=[os.path.abspath(x) for x in a if x[0]!='-'];THREE='/home/claude/hockey/node_modules/three/build/three.min.js'
SET="""(DRAW)=>{const {S,gl}=G,R=G.R,g=R.getContext(),C={},px=new Uint8Array(4);window.C=C;let cur='';window.D0={};
 const KEY={useProgram:'program',bindTexture:'texture',bindBuffer:'buffer',bindVertexArray:'vao',vertexAttribPointer:'attrib',bufferSubData:'upload',bufferData:'upload',texSubImage2D:'texupload',texImage2D:'texupload',texSubImage3D:'texupload'};
 const inc=k=>C[k]=(C[k]||0)+1;
 for(const n of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced']){const f=g[n].bind(g);g[n]=(...a)=>{const c=n[4]=='E'?a[1]:a[2],k=n.endsWith('Instanced')?a[a.length-1]:1;inc('draw '+cur);if(a[0]==4)C['tri '+cur]=(C['tri '+cur]||0)+c/3*k;if(window.DO)f(...a)}}
 const cl=g.clear.bind(g);g.clear=x=>{if(window.DO)cl(x)};
 for(const n in g)if(typeof g[n]=='function'&&(KEY[n]||/^uniform[1-4]/.test(n)||/^uniformMatrix/.test(n)||n=='enable'||n=='disable')){const f=g[n].bind(g),k=KEY[n]||(n[0]=='u'?'uniform':'state');if(!DRAW)g[n]=(...a)=>{if(window.CNT)inc(k);return f(...a)}}
 const r0=R.render.bind(R);R.render=(s,c)=>{const m=!!R.getRenderTarget();cur=m?'mirror':'main';window.SC=s;r0(s,c)};
 const s0=R.shadowMap.render;R.shadowMap.render=function(...a){const c=cur;cur='shadow';try{return s0.apply(this,a)}finally{cur=c}};
 G.dpr=R.getPixelRatio()}"""
RUN="""(DRAW)=>{const {S,gl}=G,R=G.R,g=R.getContext(),px=new Uint8Array(4),O={};let sd=5;const mr=Math.random;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;
 const sync=()=>g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px);let n=0;
 // n frames of a phase; every one timed, one of them counted
 const go=(k,m,each)=>{let T=[];for(let i=0;i<m;i++){each&&each(i);if(DRAW){window.DO=i==(m>>1);if(window.DO){sync();const t=performance.now();G.frame(1/60);sync();T.push(performance.now()-t);window.DO=false}else G.frame(1/60)}
   else{const c=i==(m>>1)&&!window.CC?.[k];if(c){for(const q in C)delete C[q];window.CNT=true;G.frame(1/60);window.CNT=false;(window.CC??={})[k]={...C}}else{const t=performance.now();G.frame(1/60);T.push(performance.now()-t)}}}
   T.sort((a,b)=>a-b);O[k]=T.reduce((a,b)=>a+b)/T.length};
 const st=()=>S.tx=.5*Math.sin(n++*.13);
 window.DO=false;S.user=false;G.hand(1);G.reset();for(let i=0;i<30;i++)G.step(1/60);go('home',30);
 const rush=(res)=>{S.pre=0;G.reset();S.user=true;S.phase='skate';S.hold=true;S.ts=1;n=0;while(S.pz-gl.z>15){st();G.step(1/60)}go(res?'far ':'far',16,st);while(S.pz-gl.z>10){st();G.step(1/60)}go(res?'mid ':'mid',12,st);while(S.pz-gl.z>5){st();G.step(1/60)}go(res?'near ':'near',8,st)};
 G.takeOver();S.hold=true;go('pickup',44,st);
 rush();S.bx=0;gl.late=0;G.shoot(.1,0);go('shot',12);let q=0;while(!S.wait&&q++<400)G.frame(1/60);O.res1=S.phase;go('save wait',30);
 rush(1);G.shoot(.8,.84);gl.late=9;q=0;for(let i=0;i<14;i++){gl.x=-.88;G.frame(1/60)}while(S.phase=='shot'&&q++<200){gl.x=-.88;G.frame(1/60)}O.res2=S.phase;go('call',20);q=0;while(!S.wait&&q++<400)G.frame(1/60);go('goal wait',30);
 S.wait=true;G.takeOver();S.hold=true;go('pickup2',34,st);
 for(const k of ['far ','mid ','near '])delete O[k];Math.random=mr;return O}"""
R={f:{} for f in fs};CC={}
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--enable-precise-memory-info']);P={}
  for f in fs:
    d,h=(f,'index.html') if os.path.isdir(f) else os.path.split(os.path.abspath(f));dn=f'dbgph{os.getpid()}.html';s=open(d+'/'+h).read();assert s.count('window.G={S,')==1
    open(d+'/'+dn,'w').write(s.replace('window.G={S,','window.G={hand:setHand,takeOver,S,'))
    pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=3 if not DRAW else 2);pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path=THREE,content_type='text/javascript'));pg.goto('file://'+d+'/'+dn+'#still',wait_until='domcontentloaded');os.remove(d+'/'+dn);pg.evaluate(SET,DRAW);P[f]=pg
  for r in range(N):
    for f in fs:
      for k,v in P[f].evaluate(RUN,DRAW).items():R[f].setdefault(k,[]).append(v)
  if not DRAW:
    for f in fs:CC[f]=P[f].evaluate('CC')
  b.close()
import statistics as S
ks=[k for k in R[fs[0]] if not k.startswith('res')]
print('results',{f[-28:]:(R[f]['res1'][0],R[f]['res2'][0]) for f in fs})
for i,f in enumerate(fs):print('ABCDEFG'[i],f)
for k in ks:
  print(k)
  for i,f in enumerate(fs):
    v=sorted(R[f][k]);t=v[0] if DRAW else sum(v[:max(1,len(v)//4)])/max(1,len(v)//4);l=f"   {'ABCDEFG'[i]} {t:7.2f} ms"
    if not DRAW:
      c=CC[f].get(k,{});l+='  '+'  '.join(f"{n}: {c.get('draw '+n,0):3d} draws {c.get('tri '+n,0)/1000:6.1f}k tri" for n in('mirror','shadow','main'))+'  | '+' '.join(f"{n} {c[n]}" for n in ('program','texture','vao','buffer','uniform','state','upload','attrib','texupload') if n in c)
    print(l)
