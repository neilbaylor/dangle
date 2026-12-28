# toe drag close-up: dragz.py file out hand
import sys,subprocess
from playwright.sync_api import sync_playwright
f,out,h=sys.argv[1],sys.argv[2],int(sys.argv[3])
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=1.6);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/classic/'+f+'#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#call,#vig{display:none!important}')
  pg.evaluate("sd=>{Math.random=()=>(sd=sd*16807%2147483647)/2147483647}",7)
  pg.evaluate("h=>{const S=G.S;S.user=true;S.hand=h;G.reset();S.hold=true;while(S.pz-G.gl.z>9)G.frame(1/60);window.n=0;window.adv=k=>{while(k-->0){const q=Math.min(1,Math.max(0,(n-18)/26));S.tx=(-.62+.95*q)*h;S.ty=n<18?.32:.32-.92*q;G.frame(1/60);n++}}}",h)
  fs=[]
  for i in range(8):
    pg.evaluate("k=>new Promise(r=>requestAnimationFrame(()=>{adv(k);r()}))",17 if i==0 else 5);fn=f'/tmp/m2/dz{i}.png';pg.screenshot(path=fn,clip={'x':0,'y':300,'width':390,'height':330});fs.append(fn)
  print(pg.evaluate("G.S.dm+' '+G.S.moves"));b.close()
subprocess.run(['montage',*fs,'-tile','4x','-geometry','450x+3+3',out])
