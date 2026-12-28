# random and nasty thumbs: do the hands ever leave the body? largest |blade|, |swap|, |puck| seen, by frame rate
import sys
from playwright.sync_api import sync_playwright
J="""()=>{const {S,gl,step}=G,o=[];let sd=9;const r=()=>(sd=sd*16807%2147483647)/2147483647;for(const fps of [30,45,60,120]){let m=[0,0,0,0],bad=0;for(let q=0;q<60;q++){S.user=true;S.hand=q%2?1:-1;G.reset();S.hold=true;let tx=0,ty=0,k=q%6,n=0,T=0;while(S.phase=='skate'&&n++<fps*4){T+=1/fps;if(k==0){if(r()<8/fps)tx=r()*1.5-.75,ty=r()*1.2-.6}else if(k==1)tx=Math.sin(T*(4+q*.3))*.7,ty=Math.cos(T*3)*.4;else if(k==2)tx=(T*(3+q*.1)|0)%2?.72:-.72;else if(k==3)tx+=(r()-.5)*.5,tx=Math.max(-.75,Math.min(.75,tx)),ty=(r()-.5)*.3;else if(k==4)tx=Math.sin(T*22)*.7;else tx=Math.sin(T*2)*.6,ty=Math.sin(T*5)*.6;S.tx=tx;S.ty=ty;step(1/fps*(q%5==4?.6+r()*.8:1));const v=[Math.abs(S.ox-S.bx*0),Math.abs(S.sd),Math.abs(S.px-S.bx),Math.abs(S.oy)];v.forEach((x,i)=>m[i]=Math.max(m[i],x));if(v[0]>3||v[1]>2.5||!(v[2]<3))bad++}}o.push(fps+' fps: blade '+m[0].toFixed(2)+' swap '+m[1].toFixed(2)+' puck '+m[2].toFixed(2)+' reach '+m[3].toFixed(2)+'  bad frames '+bad)}return o.join('\\n')}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    pg=b.new_page(viewport={'width':60,'height':90});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file:///home/claude/classic/'+f+'#still',wait_until='domcontentloaded');print('==',f);print(pg.evaluate(J));pg.close()
  b.close()
