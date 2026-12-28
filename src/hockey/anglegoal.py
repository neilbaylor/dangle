import subprocess
from playwright.sync_api import sync_playwright
fs=[]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=1.5);pg.on('pageerror',lambda e:print('ERR',e))
  open('dbgg.html','w').write(open('index.html').read().replace("window.G={S,","window.G={arc,outX,outZ,S,"))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file:///home/claude/hockey/dbgg.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#vig{display:none!important}')
  for q in(1,-1):
    print(pg.evaluate("""q=>{const {S,gl}=G;window.R0=window.R0||G.R.render.bind(G.R);G.R.render=()=>{};S.user=true;for(let n=0;n<80;n++){S.hand=n%2?1:-1;gl.mem.length=0;G.reset();S.hold=true;while(S.phase=='skate'&&S.pz-gl.z>3.4){S.tx=S.pz-gl.z>15?.1:.66*q;G.frame(1/60)}G.shoot(.6);let i=0;while(S.phase=='shot'&&i++<90)G.frame(1/60);if(S.phase=='goal'&&Math.abs(G.arc.a)>.45)return 'goal after '+n+' arc '+(G.arc.a*57.3|0)}return 'none'}""",q))
    for k in(2,14,40):
      print(pg.evaluate("k=>new Promise(r=>requestAnimationFrame(()=>{G.R.render=()=>{};for(let i=0;i<k;i++)G.frame(1/60);G.R.render=R0;G.frame(1e-6);G.R.render=()=>{};r('puck in the rink at '+G.outX(G.S.px,G.S.pz).toFixed(2)+', '+G.S.py.toFixed(2)+', '+G.outZ(G.S.px,G.S.pz).toFixed(2))}))",k));f=f'/tmp/m2/ag{len(fs)}.png';pg.wait_for_timeout(300);pg.screenshot(path=f,timeout=90000);fs.append(f)
  b.close()
import os;os.remove('dbgg.html')
subprocess.run(['montage',*fs,'-tile','6x','-geometry','330x+2+2','/tmp/m2/ag.jpg'])
