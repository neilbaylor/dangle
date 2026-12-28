# goalie mask and glove close-ups: head.py DIR OUT
import sys,subprocess
from playwright.sync_api import sync_playwright
d,out=sys.argv[1:3];fs=[]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':460,'height':460},device_scale_factor=1.5);pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print(m.text[:500]) if m.type=='error' else 0)
  pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
  s=open(f'{d}/index.html').read();s=s.replace('window.G={S,','window.G={cam,G_:G,T,mitt,',1).replace('T,mitt,gl','T,mitt,S,gl',1)
  a='head.position.set(0, 0.735, 0.07);';assert s.count(a)==1;s=s.replace(a,a+'window.HEAD=head;')
  open(f'{d}/head_.html','w').write(s)
  pg.goto(f'file://{d}/head_.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#call,#vig,#edge{display:none!important}')
  pg.evaluate("()=>{const R=G.R,r0=R.render.bind(R);G.S.user=true;G.reset();G.S.hold=true;R.render=()=>{};while(G.S.pz-G.gl.z>4)G.frame(1/60);window.shot=(what,a,e,r)=>new Promise(ok=>requestAnimationFrame(()=>{R.render=(s,c)=>{const v=new G.T.Vector3();if(what=='head'){v.set(G.gl.x,1.62,G.gl.z);HEAD.getWorldPosition(v);v.y+=.15}else G.mitt.getWorldPosition(v);c.fov=30;c.aspect=1;c.position.set(v.x+Math.sin(a)*Math.cos(e)*r,v.y+Math.sin(e)*r,v.z+Math.cos(a)*Math.cos(e)*r);c.lookAt(v);c.updateProjectionMatrix();c.updateMatrixWorld();r0(s,c)};G.draw?G.draw():G.frame(1e-6);R.render=()=>{};ok()}))}")
  for n,(w,a,e,r) in enumerate((('head',0,.05,.95),('head',.7,.08,.95),('head',-1.4,.05,1.0),('mitt',0,.1,1.0),('mitt',.8,.25,1.0),('mitt',-.9,.2,1.0))):
    pg.evaluate("([w,a,e,r])=>shot(w,a,e,r)",[w,a,e,r]);f=f'/tmp/m2/hh{n}.png';pg.screenshot(path=f,timeout=90000);fs.append(f)
  b.close()
import os;os.remove(f'{d}/head_.html')
subprocess.run(['montage',*fs,'-tile','6x','-geometry','330x330+2+2',out])
