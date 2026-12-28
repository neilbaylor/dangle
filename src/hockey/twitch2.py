# how much do things shake while the thumb is still, slow, or smooth? rms of frame-to-frame change in velocity, mm per frame^2 (screen-relative blade, puck, camera angle in mrad)
import sys
from playwright.sync_api import sync_playwright
J="""()=>{const {S,gl,step}=G,C=cam,out=[];const T_={still:n=>[.2,0],slow:n=>[Math.sin(n*.03)*.4,0],easy:n=>[Math.sin(n*.075)*.5,0],quick:n=>[Math.sin(n*.16)*.55,0]};
for(const k in T_){S.user=true;S.hand=1;G.reset();S.hold=true;const A={blade:[],puck:[],camx:[],roll:[]};for(let n=0;n<150;n++){const[a,b]=T_[k](n);S.tx=a;S.ty=b;G.frame(1/60);if(S.phase!='skate')break;if(n>30){A.blade.push(S.ox*1e3);A.puck.push((S.px-S.bx)*1e3);A.camx.push(C.rotation.y*1e3);A.roll.push(C.rotation.x*1e3)}}
const r=a=>{let s=0,rev=0,p=0;for(let i=2;i<a.length;i++){const d=a[i]-2*a[i-1]+a[i-2];s+=d*d;const v=a[i]-a[i-1];if(v*p<0&&Math.abs(v)>.8)rev++;if(Math.abs(v)>.8)p=v}return Math.sqrt(s/(a.length-2)).toFixed(1)+' ('+rev+' turns)'};out.push(k.padEnd(6)+Object.keys(A).map(q=>q+' '+r(A[q])).join('  '))}return out.join('\\n')}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    s=open(f).read().replace('window.G={S,','window.cam=cam;window.G={S,');open('dbgtw.html','w').write(s)
    pg=b.new_page(viewport={'width':200,'height':390});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
    if f=='v39.html': pg.route('**/gloves.js',lambda r:r.fulfill(path='/tmp/m2/gold.js',content_type='text/javascript'))
    pg.goto('file:///home/claude/hockey/dbgtw.html#still',wait_until='domcontentloaded')
    pg.evaluate("()=>{const g=G.R.getContext();for(const n of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced','clear'])g[n]=()=>{}}")
    print('==',f);print(pg.evaluate('''()=>{const {S}=G,o=[];for(const [w,a] of [[.03,.4],[.075,.5]]){S.user=true;S.hand=1;G.reset();S.hold=true;let l='';for(let n=0;n<125;n++){S.tx=Math.sin(n*w)*a;S.ty=0;G.frame(1/60);if(n>25&&n%3==0)l+=[S.tx,S.px-S.bx,S.ox].map(v=>(v*100|0)).join('/')+(S.dm||'')[0]+' '}o.push(l)}return o.join('\\n')}'''))
  b.close()
