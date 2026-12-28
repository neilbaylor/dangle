import sys,subprocess
from playwright.sync_api import sync_playwright
fs=[]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for d in('hockey','classic'):
    pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=3);pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto(f'file:///home/claude/{d}/index.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#call,#vig{display:none!important}')
    print(pg.evaluate("""()=>{let s=3;Math.random=()=>(s=s*16807%2147483647)/2147483647;window.r0=G.R.render.bind(G.R);G.R.render=()=>{};G.S.user=true;G.S.hand=1;for(let n=0;n<60;n++){G.reset();G.S.hold=true;G.S.tx=.1;while(G.S.pz-G.gl.z>4.5)G.frame(1/60);G.shoot(.95);let i=0;while(G.S.phase!='save'&&G.S.phase!='goal'&&i++<90)G.frame(1/60);if(G.S.phase=='save'&&G.S.shot.hold){return 'caught '+n+' '+G.gl.cover}}return 'none'}"""))
    for k in(1,8,22):
      pg.evaluate("k=>new Promise(r=>requestAnimationFrame(()=>{for(let i=0;i<k;i++)G.frame(1/60);G.R.render=r0;G.frame(1e-6);G.R.render=()=>{};r()}))",k);f=f'/tmp/m2/cv{len(fs)}.png';pg.screenshot(path=f,clip=dict(x=40,y=60,width=330,height=400),timeout=90000);fs.append(f)
  b.close()
subprocess.run(['montage',*fs,'-tile','6x','-geometry','330x+2+2','/tmp/m2/cv.jpg'])
