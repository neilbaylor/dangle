# where do tight wide shots come from, and how often do they score? Random rushes held or deked wide, shot late; goals by how much of the mouth the puck could see. sharpscan.py FILE [n]
import sys,os
from playwright.sync_api import sync_playwright
f=sys.argv[1];N=int(sys.argv[2]) if len(sys.argv)>2 else 600
JS=r"""(N)=>{const {S,gl}=G,R=Math.random;S.user=true;const L0=Object.assign({},G.SHARP),out=[];
 for(const on of [1,0]){Object.assign(G.SHARP,on?L0:{a:-2,b:-1,most:0});const B={};let lo=9;
  for(let i=0;i<N;i++){G.reset();S.hold=true;gl.mem.length=0;gl.spots.length=0;gl.lean=gl.high=0;S.hand=R()<.5?1:-1;const d=R()<.5?1:-1,kind=i%3,late=1.35+R()*1.3;let n=0;S.tx=(kind==0?.66:-.4)*d;S.ov=kind==0?.3:0;
   while(S.phase=='skate'&&n++<1200){const g=S.pz-gl.z;if(kind==1&&g<4.2)S.tx=.66*d,S.ov=.3;if(kind==2){if(g<5.5)S.tx=.6*d;if(g<3.6)S.tx=-.66*d,S.ov=.3}if(g<late)break;G.step(1/60)}
   if(S.phase!='skate')continue;const c={x:0,z:gl.z-0.7};G.shoot(.3+R()*.6,R()<.5?0:(R()<.5?1:-1)*.8);if(S.phase!='shot')continue;
   const open=S.shot.open;lo=Math.min(lo,open);const k=open<.25?'<0.25':open<.35?'0.25-0.35':open<.45?'0.35-0.45':open<.6?'0.45-0.6':open<.75?'0.6-0.75':'>0.75';
   n=0;while((S.phase=='skate'||S.phase=='shot')&&n++<400)G.step(1/60);(B[k]||(B[k]=[0,0]))[0]++;if(S.phase=='goal')B[k][1]++}
  out.push((on?'rule on ':'rule off')+'  least seen '+lo.toFixed(2)+'  '+Object.keys(B).sort().map(k=>k+': '+B[k][1]+'/'+B[k][0]+' ('+(100*B[k][1]/B[k][0]).toFixed(0)+'%)').join('   '))}
 Object.assign(G.SHARP,L0);return out.join('\n')}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':300,'height':500});pg.set_default_timeout(0);pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file://'+os.path.abspath(f)+'#still',wait_until='domcontentloaded');pg.wait_for_function("window.G&&G.S");print(pg.evaluate(JS,N));b.close()
