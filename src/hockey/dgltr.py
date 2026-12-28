# numbers frame by frame for a thumb path given as JS of t (seconds; x forehand negative, y): dgltr.py FILE HZ GAP FRAMES 'x expr' 'y expr or 0' 'S.px-S.bx,S.dm,...' [hand] [every]
import sys,os
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.abspath(__file__))
f,hz,gap,N,fx,fy,ex=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]),sys.argv[5],sys.argv[6],sys.argv[7];hand=int(sys.argv[8]) if len(sys.argv)>8 else 1;ev=int(sys.argv[9]) if len(sys.argv)>9 else 1
J="""([hz,gap,N,fx,fy,ex,hand,ev])=>{const {S,gl,T}=G,out=[];G.R.render=()=>{};let sd=11;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;const e=u=>{u=Math.max(0,Math.min(1,u));return u*u*u*(u*(u*6-15)+10)};
 const X=new Function('t','e','return '+fx),Y=new Function('t','e','return '+fy),Q=new Function('S','G','gl','h','return ['+ex+']');S.hand=hand;S.user=true;G.reset();S.hold=true;for(let i=0;i<900&&S.pz-gl.z>gap;i++){S.tx=X(0,e)*hand;gl.cool=9;G.frame(1/60)}
 for(let m=0;m<N;m++){const t=m/hz;S.tx=X(t,e)*hand;const y=Y(t,e);if(S.phase=='skate'&&(y||S.dm=='drag'||m>0))S.ty=y;gl.cool=9;G.frame(1/hz);if(m%ev==0)out.push((t*1000).toFixed(0).padStart(5)+' '+X(t,e).toFixed(3)+' | '+Q(S,G,gl,hand).map(v=>typeof v=='number'?v.toFixed(3).padStart(7):v).join(' '))}return out.join('\\n')}"""
with sync_playwright() as p:
  br=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  s=open(f).read().replace('window.G={S,','window.G={cam,T,takeOver,legs,blade,puck,gTop,gLow,arc,S,',1)
  dn=os.path.join(os.path.dirname(os.path.abspath(f)),f'dbgdt{os.getpid()}.html');open(dn,'w').write(s)
  pg=br.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file://'+dn+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G');pg.evaluate("window.requestAnimationFrame=()=>0")
  print(pg.evaluate(J,[hz,gap,N,fx,fy,ex,hand,ev]));pg.close();os.remove(dn);br.close()
