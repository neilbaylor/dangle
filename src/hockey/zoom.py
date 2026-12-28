# sharp close-ups: blade and puck, skate, goalie near and mid
import sys,subprocess
from playwright.sync_api import sync_playwright
d,out=sys.argv[1:3];fs=[]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=3);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto(f'file:///home/claude/{d}/index.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#call{display:none!important}')
  pg.evaluate("()=>{let s=7;Math.random=()=>(s=s*16807%2147483647)/2147483647;G.R.setPixelRatio(3);dispatchEvent(new Event('resize'));window.R0=G.R.render.bind(G.R);window.q=f=>new Promise(r=>requestAnimationFrame(()=>{G.R.render=()=>{};f();G.R.render=R0;G.frame(1e-6);r()}))}")
  for n,(js,c) in enumerate((("G.S.user=true;G.S.hand=1;G.reset();G.S.hold=true;G.S.tx=.05;while(G.S.pz-G.gl.z>10)G.frame(1/60)",(100,430,190,190)),("G.S.tx=-.4;while(G.S.pz-G.gl.z>8)G.frame(1/60)",(40,430,190,190)),("0",(90,570,190,190)),("G.S.tx=.1;while(G.S.pz-G.gl.z>4)G.frame(1/60)",(90,170,210,210)),("G.S.tx=.3;while(G.S.pz-G.gl.z>2.8)G.frame(1/60)",(80,150,240,240)))):
    pg.evaluate("s=>q(()=>(0,eval)(s))",js);f=f'/tmp/m2/zz{n}.png';pg.screenshot(path=f,clip=dict(x=c[0],y=c[1],width=c[2],height=c[3]),timeout=90000);fs.append(f)
  b.close()
subprocess.run(['montage',*fs,'-tile','5x','-geometry','400x400+3+3',out])
