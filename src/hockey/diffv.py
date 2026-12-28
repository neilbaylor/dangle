# same moment in two builds, side by side with the difference: diffv.py OLD NEW OUT
import sys,subprocess
from playwright.sync_api import sync_playwright
fs=sys.argv[1:3];out=sys.argv[3];S=[]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for k,f in enumerate(fs):
    pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=2);pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file:///home/claude/hockey/'+f+'#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#call{display:none!important}')
    pg.evaluate("()=>{let s=7;Math.random=()=>(s=s*16807%2147483647)/2147483647;const r=G.R.render.bind(G.R);window.quiet=f=>{G.R.render=()=>{};f();G.R.render=r};G.S.user=true;G.S.hand=1;quiet(()=>{G.reset();G.S.hold=true})}")
    for n,js in enumerate(("G.S.tx=.3;while(G.S.pz-G.gl.z>12)G.frame(1/60)","G.S.tx=-.4;while(G.S.pz-G.gl.z>4)G.frame(1/60)","G.shoot(.6);for(let i=0;i<24;i++)G.frame(1/60)")):
      pg.evaluate("s=>new Promise(r=>requestAnimationFrame(()=>{quiet(()=>(0,eval)(s));G.frame(1e-6);r(0)}))",js);pg.wait_for_timeout(100);pg.screenshot(path=f'/tmp/m2/df{k}{n}.png',timeout=90000)
    pg.close()
  b.close()
for n in range(3):
  subprocess.run(['convert',f'/tmp/m2/df0{n}.png',f'/tmp/m2/df1{n}.png','-compose','difference','-composite','-colorspace','gray','-evaluate','multiply','3',f'/tmp/m2/dfd{n}.png'])
subprocess.run(['montage',*[f'/tmp/m2/df{k}{n}.png' for n in range(3) for k in (0,1,'d')],'-tile','9x','-geometry','330x+2+2',out])
