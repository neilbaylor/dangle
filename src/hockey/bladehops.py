# (stick agent) how often the blade goes over the puck per change of direction, and how much of the time it is in the air: bladehops.py FILE...
import sys,os
from playwright.sync_api import sync_playwright
D='/home/claude/hockey'
J="""()=>{const {S,gl}=G,out=[];G.R.render=()=>{};
 for(const [nm,f,gap,N] of [['slow wide .6 @0.72Hz',t=>.6*Math.sin(t*4.5),26,150],['medium .5 @1.5Hz',t=>.5*Math.sin(t*9.6),24,130],['quick .3 @2.9Hz',t=>.3*Math.sin(t*18),22,120],['quick small .2 @4.1Hz',t=>.2*Math.sin(t*26),22,120],['wide quick .5 @2.4Hz',t=>.5*Math.sin(t*15),22,120],['resting thumb',t=>-.1,26,150]]){
  for(const hand of [1,-1]){let sd=11;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;S.hand=hand;S.user=true;G.reset();S.hold=true;for(let i=0;i<900&&S.pz-gl.z>gap;i++){S.tx=f(0)*hand;gl.cool=9;G.frame(1/60)}
   let hops=0,revs=0,ls=Math.sign(S.sd),lv=0,air=0,n=0,lt=0,trev=0;for(let m=0;m<N;m++){const t=m/60;S.tx=f(t)*hand;gl.cool=9;G.frame(1/60);if(S.phase!='skate')break;n++;const s=Math.abs(S.sd)>.5?Math.sign(S.sd):ls;if(s!=ls){hops++;ls=s}
     const v=S.pv-(S._bx||0),d=Math.abs(v)>.6?Math.sign(v):lv;if(d!=lv){if(lv)revs++;lv=d}if(Math.abs(S.sd)<.8)air++;const tr=Math.sign(f(t+.01)-f(t));if(tr!=lt){if(lt)trev++;lt=tr}}
   out.push(nm.padEnd(24)+(hand>0?'L':'R')+' thumb turns '+String(trev).padStart(2)+'  puck turns '+String(revs).padStart(2)+'  blade over the puck '+String(hops).padStart(2)+' times  blade in the air '+(air/n*100).toFixed(0)+'% of frames')}}
 return out.join('\\n')}"""
with sync_playwright() as p:
  br=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    pg=br.new_page(viewport={'width':200,'height':400});pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file://'+os.path.abspath(f)+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G');pg.evaluate("window.requestAnimationFrame=()=>0")
    print('=====',f);print(pg.evaluate(J));pg.close()
  br.close()
