# spread of start times: rest for a random while, then flick
import sys
from playwright.sync_api import sync_playwright
J="""()=>{const {S,gl}=G,out=[];G.R.render=()=>{};
for(const [a,b] of[[-.45,.45],[.45,-.45],[-.2,.4],[.2,-.4],[0,.5],[0,-.5]]){const T=[],U=[];for(let q=0;q<24;q++){let s=7+q*13;Math.random=()=>(s=s*16807%2147483647)/2147483647;S.user=true;S.hand=q%2?1:1;G.reset();S.hold=true;while(S.pz-gl.z>15)G.step(1/60);S.tx=a;for(let i=0;i<30+q*2;i++)G.step(1/60);const x0=S.px-S.bx,d=Math.sign(b-a);let n=0,m0=0;S.tx=b;while(n++<60){G.step(1/60);if(!m0&&(S.px-S.bx-x0)*d>.08)m0=n;if((S.px-S.bx-x0)*d>Math.abs(b-a)*.75)break}T.push(m0*16.7);U.push(n*16.7)}
 T.sort((a,b)=>a-b);U.sort((a,b)=>a-b);out.push(`${a} to ${b}: puck starts ${T[2]|0} / ${T[12]|0} / ${T[21]|0} ms   arrives ${U[2]|0} / ${U[12]|0} / ${U[21]|0}`)}
let s=7;Math.random=()=>(s=s*16807%2147483647)/2147483647;G.reset();S.hold=true;while(S.pz-gl.z>15)G.step(1/60);S.tx=-.45;for(let i=0;i<50;i++)G.step(1/60);S.tx=.45;let L='';for(let i=0;i<26;i++){L+=`${i} ${S.dm} dd${S.dd} face${S.face} sd${S.sd.toFixed(2)} hx${S.hx.toFixed(2)} p${(S.px-S.bx).toFixed(2)} err idle${S.idle.toFixed(1)} calm${S.calm.toFixed(1)} rel${(S.pv-S._bx).toFixed(1)}\\n`;G.step(1/60)}
return out.join('\\n')+(TRACE?'\\n'+L:'')}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  tr='t' in sys.argv
  for f in [a for a in sys.argv[1:] if a!='t']:
    pg=b.new_page(viewport={'width':200,'height':390});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file:///home/claude/hockey/'+f+'#still',wait_until='domcontentloaded');print('==',f);print(pg.evaluate(J.replace('TRACE','true' if tr else 'false')));pg.close()
  b.close()
