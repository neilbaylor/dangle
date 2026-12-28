# swing out, cut back, shoot, stop: swingfilm.py FILE OUT SIDE
import sys,subprocess
from playwright.sync_api import sync_playwright
f,out,side=sys.argv[1],sys.argv[2],sys.argv[3];fs=[]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=1.5);pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print(m.text[:300]) if m.type=='error' else 0)
  d,n=f.rsplit('/',1);open(d+'/dbgw.html','w').write(open(f).read().replace("window.G={S,","window.G={arc,camera:cam,S,"))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file://'+d+'/dbgw.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#vig{display:none!important}')
  pg.evaluate("()=>{let s=7;Math.random=()=>(s=s*16807%2147483647)/2147483647;const r=G.R.render.bind(G.R);window.quiet=f=>{G.R.render=()=>{};f();G.R.render=r};G.S.user=true;G.S.hand=1;quiet(()=>{G.reset();G.S.hold=true});window.W=n=>{for(let i=0;i<n;i++)G.frame(1/60)};window.UP=g=>{while(G.S.phase=='skate'&&G.S.pz-G.gl.z>g)G.frame(1/60)}}")
  k=0
  for js in (f"UP(20);G.S.tx=.64*{side};W(18)","W(20)","W(20)","UP(7.5)",f"G.S.tx=-.64*{side};W(14)","W(12)","UP(3.4)","G.shoot(.7);W(7)","W(12)","W(18)","W(30)"):
    t=pg.evaluate("s=>new Promise(r=>requestAnimationFrame(()=>{quiet(()=>(0,eval)(s));G.frame(1e-6);const S=G.S;r([S.phase,'gap',(S.pz-G.gl.z).toFixed(1),'arc',(G.arc.a*57.3).toFixed(0),'lat',S.lat.toFixed(1),'glx',G.gl.x.toFixed(2),'yl',G.gl.yl.toFixed(2),'bx',S.bx.toFixed(2),'cv',S.cv.toFixed(2)].join(' '))}))",js);print(k,t);pg.wait_for_timeout(80);q=f'/tmp/m2/sw{k}.png';pg.screenshot(path=q,timeout=90000);fs.append(q);k+=1
  b.close()
import os;os.remove(d+'/dbgw.html')
subprocess.run(['montage',*fs,'-tile','6x','-geometry','330x+2+2',out])
