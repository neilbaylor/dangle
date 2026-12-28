# samenum.py OLD NEW: the same seeded rushes in two versions, each hand: how many come out identical to the last number
import sys,os
from playwright.sync_api import sync_playwright
D='/home/claude/hockey'
J="""([HAND,APK])=>{const {S,gl,arc}=G;S.user=true;const st=()=>{G.step(1/60);G.poseGoalie(S.t)};
const NEG=['px','bx','ox','sd','pv','lat','tx','hx','ovx','vx','veer','face','dd','nd','spin'],SAME=['pz','bz','pf','oy','v','ty','fz','td','al','wob'],GN=['x','v','eye','yl','reach','kick','push','sx'],GS=['z','d','bite','late','blind','set','cool','slip','poke'];
let AP='';const APS={still:n=>0,back:n=>.5*Math.min(1,n/10),fore:n=>-.5*Math.min(1,n/10),farback:n=>.66,farfore:n=>-.66,sweep:n=>.6*Math.sin(n*.17),late:n=>n<34?0:.55,flick:n=>n<38?0:n<41?-.6:.3};let seed=1;const rnd=()=>(seed=seed*16807%2147483647)/2147483647;
const paths={
 dead:(n,r)=>[0,0,n==110],
 straight:(n,r)=>[.1,0,n==110],
 single:(n,r)=>[n<70?-.35:n<83?.62:-.62,0,n==101],
 dble:(n,r)=>[n<60?-.35:n<73?.6:n<89?-.6:.62,0,n==106],
 drag:(n,r)=>n<60?[-.6,.3]:n<84?[-.6+.9*(n-60)/24,.3-.95*(n-60)/24]:[.3,-.65,n==88],
 wide:(n,r)=>[n<8?.1:.65,0,n==130],
 across:(n,r)=>[n<8?.1:n<70?.65:-.65,0,n==125],
 walk:(n,r)=>[r.x,r.y,n==115],
 walk2:(n,r)=>[r.x,r.y,n==95],
 backh:(n,r)=>[n<50?-.5:.62,0,n==100,0,.8],
 corner:(n,r)=>[-.3,0,n==80,.8,.9],
 corner2:(n,r)=>[.4,0,n==85,-.8,.3]};
const play=(name,hand,sd)=>{seed=sd;const r0=Math.random;Math.random=rnd;gl.mem.length=0;gl.spots.length=0;gl.lean=0;gl.high=0;S.goals=0;S.hand=hand;if(AP){S.user=true;G.reset();S.wait=true;const r=G.R.render;G.R.render=()=>{};S.ts=1;S._ts=0;G.takeOver();S.hold=true;const f=APS[AP];for(let n=0;S.pre>0&&n<200;n++){const x=f(n);if(x||S.pa){S.tx=x*hand;S.pa=1}G.frame(1/60)}G.R.render=r;seed=sd}else{G.reset();S.ts=1;S.hold=true}
 const L=[],r={x:0,y:0};let ws=sd*7919%2147483647;const wr=()=>(ws=ws*16807%2147483647)/2147483647; // the thumb's own dice, apart from the game's
 let nx=null,res='';
 for(let n=0;n<420;n++){if(name.startsWith('walk')){if(n%7==0){r.x=Math.max(-.66,Math.min(.66,r.x+(wr()-.5)*.9));r.y=wr()<.15?-.6*wr():wr()<.3?.3:r.y}}
  const [x,y,sh,aim,fl]=paths[name](n,r);
  if(S.phase=='skate'){S.tx=x*hand;S.ty=y;S.ov=name=='wide'||name=='across'?.3:0}
  if(sh&&S.phase=='skate'){G.shoot(fl??.5,(aim||0)*hand);nx=S.shot?S.shot.nx:null}
  st();
  L.push([NEG.map(k=>S[k]||0),SAME.map(k=>S[k]||0),GN.map(k=>gl[k]||0),GS.map(k=>gl[k]||0),arc.a,S.phase,S.dm]);
  if(S.wait)break}
 Math.random=r0;return {L,nx,res:S.phase,moves:S.moves}};
const O={};play('walk',HAND,5);AP=APK;for(const name of Object.keys(paths))for(let sd=3;sd<9;sd++){const A=play(name,HAND,sd*101);O[name+sd]={L:A.L.map(l=>l.flat()),nx:A.nx,res:A.res}}return O}"""
R={}
with sync_playwright() as p:
  br=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for hand,APK in ((1,''),(-1,''),(1,'still'),(-1,'still')):
   for f in sys.argv[1:3]:
    if APK and 'takeOver' not in open(D+'/'+f).read(): continue
    dn=f'dbgsm{os.getpid()}.html';open(D+'/'+dn,'w').write(open(D+'/'+f).read().replace('window.G={S,','window.G={poseGoalie,arc,takeOver,S,'))
    pg=br.new_page(viewport={'width':300,'height':500});pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file://'+D+'/'+dn+'#still',wait_until='domcontentloaded');R[f]=pg.evaluate(J,[hand,APK]);pg.close();os.remove(D+'/'+dn)
   A,B=R[sys.argv[1]],R[sys.argv[2]];n=0;same=0;res=0;worst=0;wpre=0
   for k in A:
     n+=1;a,b=A[k],B[k];w=0;wp=0
     for x,y in zip(a['L'],b['L']):
       live=x[-2] in('skate','shot') and y[-2] in('skate','shot')
       for u,v in zip(x,y):
         if isinstance(u,(int,float)) and isinstance(v,(int,float)):
           w=max(w,abs(u-v))
           if live: wp=max(wp,abs(u-v))
     same+= w==0 and a['res']==b['res'] and len(a['L'])==len(b['L']);res+=a['res']!=b['res'];worst=max(worst,w);wpre=max(wpre,wp)
   print(f"hand {hand}{", skating on to the puck first (thumb still)" if APK else ""}: {n} seeded rushes, {same} identical to the last number, different result {res}, largest difference in any number {worst:.3g} (while the puck is in play {wpre:.3g})")
  br.close()
