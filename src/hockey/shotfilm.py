import subprocess
from playwright.sync_api import sync_playwright
fs=[]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=1.5);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file:///home/claude/hockey/index.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#vig{display:none!important}')
  for q,fl in((1,.9),(-1,.1)):
    # find a seed that scores, then replay it frame by frame
    sd=pg.evaluate("""([q,fl])=>{const {S,gl}=G;window.R0=window.R0||G.R.render.bind(G.R);G.R.render=()=>{};S.user=true;S.hand=1;window.go=sd=>{let s=sd;Math.random=()=>(s=s*16807%2147483647)/2147483647;gl.mem.length=gl.spots.length=0;gl.lean=gl.high=0;G.reset();S.hold=true;S.tx=.1;while(S.pz-gl.z>7)G.frame(1/60);G.shoot(fl,q*.8)};for(let sd=11;sd<400;sd+=7){go(sd);let i=0;while(S.phase=='shot'&&i++<90)G.frame(1/60);if(S.phase=='goal')return sd}return 0}""",[q,fl])
    print('seed',sd);pg.evaluate("s=>go(s)",sd)
    for k in(6,9,6,5,30):
      print(pg.evaluate("k=>new Promise(r=>requestAnimationFrame(()=>{G.R.render=()=>{};for(let i=0;i<k;i++)G.frame(1/60);G.R.render=R0;G.frame(1e-6);G.R.render=()=>{};const S=G.S;r([S.phase,S.px.toFixed(2),S.py.toFixed(2),S.pz.toFixed(2),'late',G.gl.late.toFixed(2)].join(' '))}))",k));pg.wait_for_timeout(250);f=f'/tmp/m2/sh{len(fs)}.png';pg.screenshot(path=f,timeout=90000);fs.append(f)
  b.close()
subprocess.run(['montage',*fs,'-tile','5x','-geometry','330x+2+2','/tmp/m2/sh.jpg'])
