# (stick agent) how high the lower edge of the drawn blade is at heel, toe and its lowest point, frame by frame through a glidefilm.py scene: bladelow.py FILE SCENE FROM TO [HAND]
import sys,os
from playwright.sync_api import sync_playwright
D='/home/claude/hockey'
src=open(D+'/glidefilm.py').read();a=src.index('SC={');b=src.index('}\n',a)+1;exec(src[a:b])
f,nm,n0,n1=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);hand=int(sys.argv[5]) if len(sys.argv)>5 else 1
gap,thumb,ev,_,_,_=SC[nm]
J="""([gap,hand,n0,n1,thumb,ev])=>{let sd=11;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;const {S,gl,T}=G,h=hand;G.R.render=()=>{};
  const th=new Function('n','S','return '+thumb),E=new Function('n','h','G','S',ev);S.hand=hand;const BL=G.BLEN_,CV=G.CURVE_,v=new T.Vector3(),out=[];
  S.user=true;G.reset();S.hold=true;for(let i=0;i<900&&S.pz-gl.z>gap;i++){S.tx=-.1*h;gl.cool=9;G.frame(1/60)}gl.cool=0
  for(let n=0;n<n1;n++){const [x,y]=th(n,S);S.tx=x*h;if(S.phase=='skate'&&(y||S.dm=='drag'||n>0))S.ty=y;E(n,h,G,S);G.frame(1/60);if(n<n0)continue;
    G.blade.updateWorldMatrix(true,false);let lo=9,lu=0,hi=-9,hu=0,toe=0,heel=0;
    for(let i=0;i<=20;i++){const u=i/20,c=CV*Math.pow(Math.max(0,Math.min(1,(u-.22)/.78)),1.75),t=Math.sqrt(Math.max(.0004,1-Math.pow(Math.max(0,Math.min(1,(u-.8)/.2)),2.1))),bot=.003+.011*Math.pow(Math.max(0,Math.min(1,(u-.7)/.3)),2)+.0235*(1-t);
      v.set(c,bot,-BL*u).applyMatrix4(G.blade.matrixWorld);if(v.y<lo){lo=v.y;lu=u}if(v.y>hi){hi=v.y;hu=u}if(i==0)heel=v.y;if(i==18)toe=v.y}
    out.push(n+' '+S.phase+' '+S.dm+' sd '+S.sd.toFixed(2)+' td '+S.td.toFixed(2)+' cu '+S.cu.toFixed(2)+' cl '+S.cl.toFixed(2)+' lowest edge '+(lo*100).toFixed(1)+' cm at u '+lu.toFixed(2)+'  heel '+(heel*100).toFixed(1)+' u.9 '+(toe*100).toFixed(1)+' highest '+(hi*100).toFixed(1))}
  return out.join('\\n')}"""
with sync_playwright() as p:
  br=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  s=open(f).read().replace('window.G={S,','window.G={cam,T,takeOver,legs,blade,puck,gTop,gLow,arc,BLEN_:BLEN,CURVE_:CURVE,S,',1)
  dn=os.path.join(os.path.dirname(os.path.abspath(f)),f'dbglo{os.getpid()}.html');open(dn,'w').write(s)
  pg=br.new_page(viewport={'width':200,'height':400});pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file://'+dn+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G');pg.evaluate("window.requestAnimationFrame=()=>0")
  print(pg.evaluate(J,[gap,hand,n0,n1,thumb,ev]));pg.close();os.remove(dn);br.close()
