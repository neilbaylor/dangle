# a top-shelf goal on the bottle's side, filmed: bottlef.py FILE OUT
import sys,subprocess
from playwright.sync_api import sync_playwright
f,out=sys.argv[1:3]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=2);pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/'+f+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G',timeout=120000);pg.add_style_tag(content='#ui,#call{display:none!important}')
  fs=[]
  for side in(-1,1):
    print(pg.evaluate("s=>{const {S,gl}=G;S.user=true;S.hand=-s;G.reset();S.hold=true;S.tx=.2*s;for(let i=0;i<400&&S.pz-gl.z>6;i++)G.step(1/60);gl.x=-.88*s;G.shoot(.8,.84*s);for(let i=0;i<60&&S.phase=='shot';i++){gl.x=-.88*s;G.step(1/60)}return [S.phase,S.bx2,S.by2]}",side))
    for i in range(7):
      pg.evaluate("n=>{for(let i=0;i<n;i++)G.step(1/60);G.frame(1e-6)}",[30,12,6,6,6,6,20][i]);pg.wait_for_timeout(100);o=f'/tmp/m2/bt{side}{i}.png';pg.screenshot(path=o);fs.append(o)
  subprocess.run(['convert',*fs,'+append','-resize','2400x',out]);b.close()
