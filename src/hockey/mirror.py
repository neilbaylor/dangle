# mirror.py FILE...: (also with the thumb live while skating on to the puck: held either side, far out, sweeping, touching down late, flicked) the same seeded rushes played left-handed and, with the thumb path mirrored, right-handed. Up to the moment the puck reaches the goalie (who is not symmetric himself) everything sideways must come out exactly negated and the rest identical.
import sys,os
from playwright.sync_api import sync_playwright
D='/home/claude/hockey'
J="""()=>{const {S,gl,arc}=G;S.user=true;const st=()=>{G.step(1/60);G.poseGoalie(S.t)};
const NEG=['px','bx','ox','sd','pv','lat','tx','hx','ovx','vx','veer','face','dd','nd','spin'],SAME=['pz','bz','pf','oy','v','ty','fz','td','al','wob'],GN=['x','v','eye','yl','reach','kick','push','sx'],GS=['z','d','bite','late','blind','set','cool','slip','poke'];
let AP='';const APS={still:n=>0,back:n=>.5*Math.min(1,n/10),fore:n=>-.5*Math.min(1,n/10),farback:n=>.66,farfore:n=>-.66,sweep:n=>.6*Math.sin(n*.17),late:n=>n<34?0:.55,flick:n=>n<38?0:n<41?-.6:.3};let seed=1,fakes=0;const rnd=()=>(seed=seed*16807%2147483647)/2147483647;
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
 corner2:(n,r)=>[.4,0,n==85,-.8,.3],
 fake:(n,r)=>[.1,0,n==125,0,.5,n==88],
 fakedrag:(n,r)=>[n<98?-.3:.62,0,n==120,0,.5,n==88],
 fakeback:(n,r)=>[n<98?.3:-.62,0,n==120,0,.5,n==88],
 fakeshot:(n,r)=>[.1,0,n==97,.8,.9,n==88],
 fakewide:(n,r)=>[n<8?.1:.65,0,n==125,0,.5,n==95],
 twofakes:(n,r)=>[-.2,0,n==125,0,.5,n==80||n==112]};
const play=(name,hand,sd)=>{seed=sd;const r0=Math.random;Math.random=rnd;gl.mem.length=0;gl.spots.length=0;gl.lean=0;gl.high=0;S.goals=0;S.hand=hand;if(AP){S.user=true;G.reset();S.wait=true;const r=G.R.render;G.R.render=()=>{};S.ts=1;S._ts=0;G.takeOver();S.hold=true;const f=APS[AP];for(let n=0;S.pre>0&&n<200;n++){const x=f(n);if(x||S.pa){S.tx=x*hand;S.pa=1}G.frame(1/60)}G.R.render=r;seed=sd}else{G.reset();S.ts=1;S.hold=true}
 const L=[],r={x:0,y:0};let ws=sd*7919%2147483647;const wr=()=>(ws=ws*16807%2147483647)/2147483647; // the thumb's own dice, apart from the game's
 let nx=null,res='';
 for(let n=0;n<420;n++){if(name.startsWith('walk')){if(n%7==0){r.x=Math.max(-.66,Math.min(.66,r.x+(wr()-.5)*.9));r.y=wr()<.15?-.6*wr():wr()<.3?.3:r.y}}
  const [x,y,sh,aim,fl,fk]=paths[name](n,r);
  if(S.phase=='skate'){S.tx=x*hand;S.ty=y;S.ov=name=='wide'||name=='across'?.3:0}
  if(fk&&S.phase=='skate'){G.fake();fakes+=S.fk>0}
  if(sh&&S.phase=='skate'){G.shoot(fl??.5,(aim||0)*hand);nx=S.shot?S.shot.nx:null}
  st();
  L.push([NEG.map(k=>S[k]||0),SAME.map(k=>S[k]||0),GN.map(k=>gl[k]||0),GS.map(k=>gl[k]||0),arc.a,S.phase,S.dm]);
  if(S.wait)break}
 Math.random=r0;return {L,nx,res:S.phase,moves:S.moves}};
play('walk',1,5);play('walk',-1,5);const out=[];let hard=0,worst=0,bad=0,total=0,diffres=0;
for(const pass of [0,1])for(const ap of ['',...Object.keys(APS)])for(const name of Object.keys(paths).filter(k=>/fake/.test(k)==!!pass))for(let sd=3;sd<(ap?5:9);sd++){AP=ap;const A=play(name,1,sd*101),B=play(name,-1,sd*101);let first=null,w=0,shotAt=A.L.findIndex(l=>l[5]!='skate');
 const cmp=(a,b,s,what,i)=>{const d=Math.abs(a-s*b);if(d>w)w=d;if(d>1e-9&&!first)first=`frame ${i} ${what} ${a} vs ${b}`};
 const N=Math.min(A.L.length,B.L.length);
 for(let i=0;i<N;i++){const a=A.L[i],b=B.L[i];const live=a[5]=='skate'||a[5]=='shot';if(!live||!(b[5]=='skate'||b[5]=='shot')){for(const k of [1,10])cmp(a[0][k],b[0][k],-1,'after the shot S.'+NEG[k],i);if(a[5]!=b[5])first=first||`frame ${i} phase ${a[5]} vs ${b[5]} (the goalie himself is not symmetric: glove one side, blocker and stick the other)`;break}
  a[0].forEach((v,k)=>cmp(v,b[0][k],-1,'S.'+NEG[k],i));a[1].forEach((v,k)=>cmp(v,b[1][k],1,'S.'+SAME[k],i));
  if(live){a[2].forEach((v,k)=>cmp(v,b[2][k],-1,'gl.'+GN[k],i));a[3].forEach((v,k)=>cmp(v,b[3][k],1,'gl.'+GS[k],i))}
  cmp(a[4],b[4],-1,'arc.a',i);if(a[5]!=b[5]&&!first)first=`frame ${i} phase ${a[5]} vs ${b[5]}`;if(a[6]!=b[6]&&!first)first=`frame ${i} dm ${a[6]} vs ${b[6]}`;if(first)break}
 if(A.nx!=null&&B.nx!=null)cmp(A.nx,B.nx,-1,'shot nx','-');
 total++;if(first)bad++;if(A.res!=B.res)diffres++;worst=Math.max(worst,w);
 if(first&&!/goalie himself/.test(first))hard++;if(first&&out.length<8&&(out.length<3||!/goalie himself/.test(first)))out.push(`${ap?'approach '+ap+', ':''}${name} seed ${sd}: ${first}  (shot at frame ${shotAt}, result ${A.res}/${B.res})`)}
out.unshift(`${total} rushes, ${bad} not mirrored, worst difference ${worst.toExponential(2)}, different result ${diffres}, not mirrored before the puck reaches the goalie ${hard}; fakes begun in them ${fakes}`);return out.join('\\n')}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    dn=f'dbgmi{os.getpid()}.html';open(D+'/'+dn,'w').write(open(D+'/'+f).read().replace('window.G={S,','window.G={poseGoalie,arc,takeOver,S,'))
    pg=b.new_page(viewport={'width':300,'height':500});pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file://'+D+'/'+dn+'#still',wait_until='domcontentloaded');print('=====',f);print(pg.evaluate(J));pg.close();os.remove(D+'/'+dn)
  b.close()
