# big close-ups of the hands from the real game view
import sys,subprocess
from playwright.sync_api import sync_playwright
f,out,hand=sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 1
P=[(0,0),(.55,.05),(-.6,.2),(.1,-.5)]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=1.4);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda q:q.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/'+f+'#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#call,#vig{display:none!important}')
  fs=[]
  for c,(x,y) in enumerate(P):
    pg.evaluate(f"G.S.user=true;G.S.hand={hand};G.reset();G.R.setPixelRatio(.2);G.S.hold=true;for(let i=0;i<60;i++)G.frame(.0167);G.S.tx={x*hand};G.S.ty={y};for(let i=0;i<26;i++)G.frame(.0167);G.R.setPixelRatio(1.4);0")
    pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(.0001);r()}))");fn=f'gz_{out[:3]}{c}.png';pg.screenshot(path=fn,clip={'x':0,'y':330,'width':390,'height':430});fs.append(fn)
  b.close()
subprocess.run(['montage',*fs,'-tile','4x','-geometry','+4+4',out])
