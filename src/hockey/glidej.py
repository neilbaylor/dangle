# jolts at 60 (and 120) a second through the skating and toe-drag scenes of glidefilm.py: for camera, blade, puck, both gloves and both skates,
# the largest change of step between frames (mm, relative to the skater's own travel) and of turn (deg), and when:  glidej.py FILE [FILE2] [scene,scene]
import sys,os,importlib.util
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.abspath(__file__))
SC={k:v for k,v in [l.split(':',1) for l in []]}
src=open(D+'/glidefilm.py').read();a=src.index('SC={');b=src.index('}\n',a)+1;exec(src[a:b])
files=[x for x in sys.argv[1:] if x.endswith('.html')];only=[x for x in sys.argv[1:] if not x.endswith('.html')];names=only[0].split(',') if only else ['straight','start','carveF','carveB','weave','pickup','pickupF','td','tdx','tdslow','tdshot','stop']
J="""([gap,hand,n0,N,thumb,ev,hz])=>{let sd=11;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;const {S,gl,T}=G,h=hand;G.R.render=()=>{};
  const th=new Function('n','S','return '+thumb),E=new Function('n','h','G','S',ev);S.hand=hand;
  const parts={view:G.cam,blade:G.blade,puck:G.puck,topHand:G.gTop.h,lowHand:G.gLow.h,skate1:G.legs[0].a,skate2:G.legs[1].a},P={};for(const k in parts)P[k]=[];
  if(gap=='pre'){S.user=false;G.reset();G.takeOver();S.hold=true}else{S.user=true;G.reset();S.hold=true;for(let i=0;i<900&&S.pz-gl.z>gap;i++){S.tx=-.1*h;gl.cool=9;G.frame(1/60)}gl.cool=0}
  const k=hz/60;for(let m=0;m<N*k;m++){const n=Math.floor(m/k),[x,y]=th(n,S);if(gap=='pre'){if(S.pre>0){if(x||S.pa){S.tx=x*h;S.pa=1}}else S.tx=x*h}else{S.tx=x*h;if(S.phase=='skate'&&(y||S.dm=='drag'||n>0))S.ty=y}
    if(m%k==0)E(n,h,G,S);const pre=S.pre;G.frame(1/hz);
    for(const k in parts){const o=parts[k];o.updateWorldMatrix(true,false);const p=new T.Vector3(),q=new T.Quaternion(),s=new T.Vector3();o.matrixWorld.decompose(p,q,s);const a=G.arc.a,c=Math.cos(a),sn=Math.sin(a);
      // back on to the turntable and into the skater's own frame, so a steady run or swing counts as no movement
      const X=p.x,Z=p.z;p.x=X*c-Z*sn-S.bx;p.z=X*sn+Z*c-S.bz-(k=='puck'&&pre>0?pre*4.2:0);P[k].push([p,q,n,S.phase])}}
  const out={};for(const k in P){const a=P[k];let mv=0,mn=0,tr=0,tn=0;for(let i=2;i<a.length;i++){const d=a[i][0].clone().sub(a[i-1][0]).sub(a[i-1][0].clone().sub(a[i-2][0])).length()*1000*k_(hz);if(d>mv){mv=d;mn=a[i][2]}
     const w=Math.abs(a[i][1].angleTo(a[i-1][1])-a[i-1][1].angleTo(a[i-2][1]))*57.3*k_(hz);if(w>tr){tr=w;tn=a[i][2]}}out[k]=[mv,mn,tr,tn]}
  function k_(hz){return (hz/60)**2}
  return out}"""
with sync_playwright() as p:
  br=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);res={}
  for f in files:
    s=open(f).read().replace('window.G={S,','window.G={cam,T,takeOver,legs,blade,puck,gTop,gLow,arc,S,',1)
    dn=os.path.join(os.path.dirname(os.path.abspath(f)),f'dbggj{os.getpid()}.html');open(dn,'w').write(s)
    pg=br.new_page(viewport={'width':200,'height':400});pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file://'+dn+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G');pg.evaluate("window.requestAnimationFrame=()=>0")
    for nm in names:
      gap,thumb,ev,n0,step,N=SC[nm]
      for hand in (1,-1):
        res[(f,nm,hand)]=pg.evaluate(J,[gap,hand,n0,n0+step*N+20,thumb,ev,int(os.environ.get('HZ','60'))])
    pg.close();os.remove(dn)
  br.close()
parts=['view','blade','puck','topHand','lowHand','skate1','skate2']
print('largest change of step in a frame, mm (frame) / largest change of turn, deg'+('   [each cell: '+' -> '.join(files)+']' if len(files)>1 else ''))
print('scene     hand '+''.join(q.ljust(26 if len(files)>1 else 17) for q in parts))
for nm in names:
  for hand in (1,-1):
    print(nm.ljust(9),str(hand).rjust(3),' '+''.join((' -> '.join(f"{res[(f,nm,hand)][q][0]:.0f}@{res[(f,nm,hand)][q][1]}/{res[(f,nm,hand)][q][2]:.0f}" for f in files)).ljust(26 if len(files)>1 else 17) for q in parts))
