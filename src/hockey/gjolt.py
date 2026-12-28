# the goalie's parts through the scenes of gfilm.py, no pictures: largest change of step between frames (mm, scaled to 60 a second) and of turn (deg), and the frame it happens at,
# at 60 and 120 a second: gjolt.py FILE [FILE2] [scene,scene] [frames]     (frames counted from the scene's event; default 260)
import sys,os
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.abspath(__file__))
src=open(D+'/gfilm.py').read();a=src.index('SC={');b=src.index('\n}\n',a)+2;exec(src[a:b]);EXP=src[src.index("EXP='")+5:].split("'")[0]
files=[x for x in sys.argv[1:] if x.endswith('.html')];rest=[x for x in sys.argv[1:] if not x.endswith('.html')]
names=rest[0].split(',') if rest else ['weave','wide','glove','blocker','pad','kick','chest','cover','top','low','deke','dekeshot','bite','biteA','flinch','poke'];NF=int(rest[1]) if len(rest)>1 else 260
J="""([gap,pre,ev,want,hand,NF,hz])=>{const {S,gl,T}=G,h=hand,R=G.R;R.render=()=>{};const E=new Function('n','h','G','S','gl',ev),W=want?new Function('S','gl','return '+want):null;
 const parts={pelvis:G.GG,padL:G.pads[0],padR:G.pads[1],torso:G.torso,head:G.head,glove:G.mitt,blocker:G.block,stick:G.gStick};
 const run=(seed)=>{let sd=seed;const rnd=()=>(sd=sd*16807%2147483647)/2147483647;Math.random=()=>window.BITE>0?0.01:window.BITE<0?0.99:rnd();window.BITE=0;gl.mem.length=0;gl.spots.length=0;gl.lean=0;gl.high=0;S.goals=0;S.hand=hand;S.user=true;S.t=0;G.reset();S.hold=true;
   for(let i=0;i<1200&&S.pz-gl.z>gap;i++){S.tx=pre*h;gl.cool=9;G.frame(1/60)}gl.cool=0;gl.seen=S.ox0;const P={};for(const k in parts)P[k]=[];P.puck=[];
   const k=hz/60;for(let m=0;m<NF*k;m++){const n=Math.floor(m/k);if(m%k==0)E(n,h,G,S,gl);G.frame(1/hz);if(S.wait&&S.phase=='skate')break;
     for(const q in parts){const o=parts[q];o.updateWorldMatrix(true,false);const p=new T.Vector3(),r=new T.Quaternion(),s=new T.Vector3();o.matrixWorld.decompose(p,r,s);P[q].push([p,r,n,S.phase])}
     P.puck.push([new T.Vector3(S.px,S.py,S.pz),new T.Quaternion(),n,S.phase])}
   const out={};for(const q in P){const a=P[q];let mv=0,mn=0,tr=0,tn=0;for(let i=2;i<a.length;i++){if(q=='puck'&&a[i][3]!='save')continue;const d=a[i][0].clone().sub(a[i-1][0]).sub(a[i-1][0].clone().sub(a[i-2][0])).length()*1000*k*k;if(d>mv){mv=d;mn=a[i][2]+a[i][3][0]}
     const w=Math.abs(a[i][1].angleTo(a[i-1][1])-a[i-1][1].angleTo(a[i-2][1]))*57.3*k*k;if(w>tr){tr=w;tn=a[i][2]+a[i][3][0]}}out[q]=[mv,mn,tr,tn]}
   return [out,W?!!W(S,gl):true]};
 if(W){for(let s=11;s<400;s+=7){const r=run(s);if(r[1])return r[0]}return null}return run(11)[0]}"""
with sync_playwright() as p:
  br=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for nm in names:
    for hz in (60,120):
      line=[]
      for f in files:
        f=os.path.abspath(f);dn=f'{os.path.dirname(f)}/dbggj{os.getpid()}.html';open(dn,'w').write(open(f).read().replace('window.G={S,',EXP,1))
        pg=br.new_page(viewport={'width':300,'height':500});pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
        pg.goto('file://'+dn+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G');os.remove(dn);pg.evaluate("window.requestAnimationFrame=()=>0")
        gap,pre,ev,want,n0,st,nn=SC[nm];r=pg.evaluate(J,[gap,float(pre),ev,want,1,NF,hz]);pg.close()
        line.append(' '.join(f"{k} {v[0]:.0f}mm@{v[1]} {v[2]:.1f}d@{v[3]}" for k,v in r.items()) if r else 'no result')
      print(f'{nm:9s}{hz:4d}  '+'\n               '.join(line),flush=True)
  br.close()
