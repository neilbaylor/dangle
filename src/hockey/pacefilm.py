import subprocess
from playwright.sync_api import sync_playwright
fs=[]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=1.5);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file:///home/claude/hockey/index.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#vig{display:none!important}')
  pg.evaluate("()=>{let s=7;Math.random=()=>(s=s*16807%2147483647)/2147483647;window.R0=G.R.render.bind(G.R);G.S.user=true;G.S.hand=1}")
  for pc in(1,-1):
    for js in(f"G.reset();G.S.hold=true;G.S.pace={pc};while(G.S.pz-G.gl.z>9)G.frame(1/60)",f"while(G.S.phase=='skate'&&G.S.pz-G.gl.z>4.5)G.frame(1/60);G.shoot(.4);for(let i=0;i<14;i++)G.frame(1/60)","for(let i=0;i<12;i++)G.frame(1/60)","for(let i=0;i<30;i++)G.frame(1/60)"):
      print(pg.evaluate("s=>new Promise(r=>requestAnimationFrame(()=>{G.R.render=()=>{};(0,eval)(s);G.R.render=R0;G.frame(1e-6);const S=G.S;r([S.phase,S.v.toFixed(1),S.bz.toFixed(1),S.skid.toFixed(2)].join(' '))}))",js));pg.wait_for_timeout(150);f=f'/tmp/m2/pf{len(fs)}.png';pg.screenshot(path=f,timeout=90000);fs.append(f)
  b.close()
subprocess.run(['montage',*fs,'-tile','8x','-geometry','250x+2+2','/tmp/m2/pf.jpg'])
