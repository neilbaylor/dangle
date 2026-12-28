# how long the goalie's arms are drawn (shoulder to cuff, m) through the scenes of gfilm.py: longest, and when; and the stance length:  garm.py FILE [scene,scene]
import sys,os
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.abspath(__file__))
src=open(D+'/gfilm.py').read();a=src.index('SC={');b=src.index('\n}\n',a)+2;exec(src[a:b]);EXP=src[src.index("EXP='")+5:].split("'")[0]
f=os.path.abspath(sys.argv[1]);names=sys.argv[2].split(',') if len(sys.argv)>2 else ['weave','wide','glove','blocker','pad','kick','chest','cover','top','low','deke','dekeshot','bite','biteA','flinch','poke']
J="""([gap,pre,ev,want,hand])=>{const {S,gl,T}=G,h=hand,R=G.R;R.render=()=>{};const E=new Function('n','h','G','S','gl',ev),W=want?new Function('S','gl','return '+want):null;
 const run=(seed)=>{let sd=seed;const rnd=()=>(sd=sd*16807%2147483647)/2147483647;Math.random=()=>window.BITE>0?0.01:window.BITE<0?0.99:rnd();window.BITE=0;gl.mem.length=0;gl.spots.length=0;gl.lean=0;gl.high=0;S.goals=0;S.hand=hand;S.user=true;S.t=0;G.reset();S.hold=true;
   for(let i=0;i<1200&&S.pz-gl.z>gap;i++){S.tx=pre*h;gl.cool=9;G.frame(1/60)}gl.cool=0;gl.seen=S.ox0;const mx=[[0,0,''],[0,0,'']],mn=[[9,0,''],[9,0,'']];
   for(let n=0;n<300;n++){E(n,h,G,S,gl);G.frame(1/60);if(S.wait&&S.phase=='skate')break;
     [[G.mitt,1,[-0.05,-0.19,-0.075]],[G.block,-1,[-0.018,-0.1,-0.1]]].forEach(([o,s,c],i)=>{const sh=new T.Vector3(s*.31,.52,.04).applyMatrix4(G.torso.matrix),hd=new T.Vector3(...c).applyMatrix4(o.matrix),l=sh.distanceTo(hd);if(l>mx[i][0])mx[i]=[l,n,S.phase];if(l<mn[i][0])mn[i]=[l,n,S.phase]})}
   return [mx.map(a=>a[0].toFixed(2)+'@'+a[1]+a[2][0]).join(' / ')+'   shortest '+mn.map(a=>a[0].toFixed(2)+'@'+a[1]+a[2][0]).join(' / '),W?!!W(S,gl):true]};
 if(W){for(let s=11;s<400;s+=7){const r=run(s);if(r[1])return r[0]}return null}return run(11)[0]}"""
with sync_playwright() as p:
  br=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  dn=f'{os.path.dirname(f)}/dbgga{os.getpid()}.html';open(dn,'w').write(open(f).read().replace('window.G={S,',EXP,1))
  pg=br.new_page(viewport={'width':300,'height':500});pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file://'+dn+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G');os.remove(dn);pg.evaluate("window.requestAnimationFrame=()=>0")
  print('longest glove arm / blocker arm (m) @frame+phase')
  for nm in names:
    gap,pre,ev,want,n0,st,nn=SC[nm];print(f'{nm:9s}',pg.evaluate(J,[gap,float(pre),ev,want,1]),flush=True)
  br.close()
