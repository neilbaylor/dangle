# numbers frame by frame through a glidefilm.py scene: glidetr.py FILE SCENE HAND FROM TO 'js expression list'   (e.g. "S.dm,S.pf,S.oy")
import sys,os
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.abspath(__file__))
src=open(D+'/glidefilm.py').read();a=src.index('SC={');b=src.index('}\n',a)+1;exec(src[a:b])
f,nm,hand,n0,n1,ex=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
gap,thumb,ev,_,_,_=SC[nm]
with sync_playwright() as p:
  br=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  s=open(f).read().replace('window.G={S,','window.G={cam,T,takeOver,legs,blade,puck,gTop,gLow,arc,S,',1)
  dn=os.path.join(os.path.dirname(os.path.abspath(f)),f'dbggt{os.getpid()}.html');open(dn,'w').write(s)
  pg=br.new_page(viewport={'width':200,'height':400});pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file://'+dn+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G');pg.evaluate("window.requestAnimationFrame=()=>0")
  for l in pg.evaluate("""([gap,hand,n0,n1,thumb,ev,ex])=>{let sd=11;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;const {S,gl,T}=G,h=hand;G.R.render=()=>{};
  const th=new Function('n','S','return '+thumb),E=new Function('n','h','G','S',ev),X=new Function('S','G','gl','return ['+ex+']'),out=[];S.hand=hand;
  if(gap=='pre'){S.user=false;G.reset();G.takeOver();S.hold=true}else{S.user=true;G.reset();S.hold=true;for(let i=0;i<900&&S.pz-gl.z>gap;i++){S.tx=-.1*h;gl.cool=9;G.frame(1/60)}gl.cool=0}
  for(let n=0;n<n1;n++){const [x,y]=th(n,S);if(gap=='pre'){if(S.pre>0){if(x||S.pa){S.tx=x*h;S.pa=1}}else S.tx=x*h}else{S.tx=x*h;if(S.phase=='skate'&&(y||S.dm=='drag'||n>0))S.ty=y}
    E(n,h,G,S);G.frame(1/60);if(n>=n0)out.push(n+' '+X(S,G,gl).map(v=>typeof v=='number'?v.toFixed(3):v).join(' '))}return out}""",[gap,hand,n0,n1,thumb,ev,ex]): print(l)
  pg.close();os.remove(dn);br.close()
