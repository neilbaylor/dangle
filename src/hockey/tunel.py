import sys,itertools,random
from playwright.sync_api import sync_playwright
J="""()=>{const {S,gl,step}=G,o=[];for(const [w,a] of [[.03,.4],[.05,.5],[.075,.5],[.11,.5]]){let e=0,j=0,bj=0,n0=0,over=0,rev=0,pp=0;for(const ph of [0,1.5]){S.user=true;S.hand=1;G.reset();S.hold=true;let p=[0,0],b=[0,0];for(let n=0;n<135;n++){const x=Math.sin(n*w+ph)*a,v=Math.cos(n*w+ph)*a*w;S.tx=x;S.ty=0;step(1/60);const q=S.px-S.bx,vp=q-p[0];if(n>30){n0++;e+=(vp-v)**2;j+=(vp-p[1])**2;const vb=S.ox-b[0];bj+=(vb-b[1])**2;over=Math.max(over,Math.abs(q)-a);if(vp*pp<0&&Math.abs(vp)>.0015)rev++;if(Math.abs(vp)>.0015)pp=vp}b=[S.ox,S.ox-b[0]];p=[q,vp]}}o.push([Math.sqrt(e/n0)*1e3,Math.sqrt(j/n0)*1e3,Math.sqrt(bj/n0)*1e3,over*100,rev/2].map(v=>+v.toFixed(1)))}return o}"""
def run(pg,html):
  open('dbgtu.html','w').write(html);pg.goto('about:blank');pg.goto('file:///home/claude/hockey/dbgtu.html#still',wait_until='domcontentloaded')
  return pg.evaluate(J)
def go(vs):
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':60,'height':90});pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
    for n,h in vs: print(n.ljust(44),run(pg,h),flush=True)
    b.close()
