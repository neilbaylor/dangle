# gripnear.py FILE...: does an arm or a glove ever come up against the eye? Seeded rushes (the thumb paths of samenum.py), both hands, every frame to the next tap:
# the nearest any part of either arm (shoulder to wrist) or glove that is inside the picture comes to the eye, and how wide the widest piece then looks (share of the picture's width).
import sys,os
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.abspath(__file__))
J="""()=>{const {S,gl,cam,gTop,gLow,T}=G;S.user=true;G.R.render=()=>{};const gear=gTop.h.parent,p=new T.Vector3(),a=new T.Vector3(),out=[];let seed=1;const rnd=()=>(seed=seed*16807%2147483647)/2147483647;
const paths={dead:n=>[0,0,n==110],straight:n=>[.1,0,n==110],single:n=>[n<70?-.35:n<83?.62:-.62,0,n==101],dble:n=>[n<60?-.35:n<73?.6:n<89?-.6:.62,0,n==106],drag:n=>n<60?[-.6,.3]:n<84?[-.6+.9*(n-60)/24,.3-.95*(n-60)/24]:[.3,-.65,n==88],wide:n=>[n<8?.1:.65,0,n==130],across:n=>[n<8?.1:n<70?.65:-.65,0,n==125],backh:n=>[n<50?-.5:.62,0,n==100,0,.8],corner:n=>[-.3,0,n==80,.8,.9],corner2:n=>[.4,0,n==85,-.8,.3],close:n=>[.2,0,n==150],closeb:n=>[-.6,0,n==160,.5,.6],never:n=>[n%40<20?.6:-.6,0,0]};
for(const name of Object.keys(paths))for(const hand of [1,-1])for(const sd of [303,404,505]){seed=sd;const r0=Math.random;Math.random=rnd;gl.mem.length=0;gl.spots.length=0;S.goals=0;S.hand=hand;G.reset();S.wait=true;S.ts=1;S._ts=0;G.takeOver();S.hold=true;
 let best=[9,0,0,'',''],wide=[0,0,''];
 for(let n=0,m=0;n<700;n++){if(S.pre>0){G.frame(1/60);continue}m++;const [x,y,sh,aim,fl]=paths[name](m);if(S.phase=='skate'){S.tx=x*hand;S.ty=y}if(sh&&S.phase=='skate')G.shoot(fl??.5,(aim||0)*hand);G.frame(1/60);
  cam.updateMatrixWorld();gear.updateMatrixWorld();const th=Math.tan(cam.fov*Math.PI/360),tw=th*cam.aspect;
  for(const [nm,g] of [['top',gTop],['low',gLow]]){const A=g.arm;if(!A)continue;const e=g.h.matrix.elements;const P=[];for(let i=0;i<=8;i++){P.push([p.copy(A[0]).lerp(A[1],i/8).clone(),.09,'upper arm']);P.push([p.copy(A[1]).lerp(A[2],i/8).clone(),.075,'forearm'])}P.push([new T.Vector3(e[12],e[13],e[14]),.07,'glove']);
   for(const [q,r,what] of P){a.copy(q).applyMatrix4(gear.matrixWorld).applyMatrix4(cam.matrixWorldInverse);const d=-a.z;if(d<.02)continue;if(Math.abs(a.x)-r>tw*d||Math.abs(a.y)-r>th*d)continue;const c=a.length()-r;if(c<best[0])best=[c,m,S.phase,nm+' '+what,S.shot?S.shot.k:''];const w=r/(tw*d);if(w>wide[0])wide=[w,m,nm+' '+what]}}
  if(S.wait&&S.phase!='skate'&&m>300)break}
 Math.random=r0;out.push([name,hand,sd,...best,...wide])}
return out}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    dn=f'{D}/dbgnr{os.getpid()}.html';open(dn,'w').write(open(D+'/'+f).read().replace('window.G={S,','window.G={cam,T,gTop,gLow,takeOver,S,'))
    try:
      pg=b.new_page(viewport={'width':195,'height':422});pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e))
      pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file://'+dn+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G',timeout=200000)
      R=pg.evaluate(J);print('==',f);R.sort(key=lambda r:r[3])
      for r in R[:10]: print(f"  {r[0]:9s} hand {r[1]:2d} seed {r[2]}: nearest {r[3]*100:5.1f} cm ({r[6]}, frame {r[4]}, {r[5]} {r[7]}); widest piece {r[8]*200:3.0f}% of the width ({r[10]}, frame {r[9]})")
      print(f"  rushes {len(R)}, nearer than 25 cm: {sum(r[3]<.25 for r in R)}, nearer than 15 cm: {sum(r[3]<.15 for r in R)}, worst {min(r[3] for r in R)*100:.1f} cm, median {sorted(r[3] for r in R)[len(R)//2]*100:.1f} cm")
      pg.close()
    finally: os.remove(dn)
  b.close()
