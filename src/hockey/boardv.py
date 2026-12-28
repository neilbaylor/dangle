# the real scoreboard: far, close up, title screen, landscape -> boardv.py OUT
import sys,subprocess,os
from playwright.sync_api import sync_playwright
fs=[]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for d in('hockey','classic'):
    f=f'/home/claude/{d}/dbgb.html';open(f,'w').write(open(f'/home/claude/{d}/index.html').read().replace("window.G={S,","window.G={tally,camera:cam,S,"))
    for w,h in((390,760),(844,390)):
      pg=b.new_page(viewport={'width':w,'height':h},device_scale_factor=3);pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print(m.text[:300]) if m.type=='error' else 0);pg.set_default_timeout(60000)
      pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
      pg.goto('file://'+f+'#still',wait_until='domcontentloaded')
      def shot(js,name):
        pg.evaluate("s=>new Promise(r=>requestAnimationFrame(()=>{const R=G.R,r0=R.render.bind(R);R.render=()=>{};(0,eval)(s);R.render=r0;G.frame(1e-6);r()}))",js);pg.wait_for_timeout(500);q=f'/tmp/m2/bv_{d}_{w}_{name}.png';pg.screenshot(path=q,timeout=90000);subprocess.run(['convert',q,'-resize','x2280',q]);fs.append(q)
      if w==390: shot("for(let i=0;i<240;i++)G.frame(1/60)",'title')
      shot("G.S.user=true;document.querySelector('#ui')&&(document.querySelector('#ui').style.display='none');G.reset();G.S.hold=true;G.S.goals=12;G.S.shots=31;G.tally.splice(0,9,1,0,0,1,0);while(G.S.pz-G.gl.z>22)G.frame(1/60)",'far')
      if w==390: shot("while(G.S.pz-G.gl.z>14)G.frame(1/60)",'mid')
      pg.close()
    os.remove(f)
  b.close()
subprocess.run(['convert',*fs[:4],'+append','/tmp/m2/x1.png']);subprocess.run(['convert',*fs[4:],'+append','/tmp/m2/x2.png']);subprocess.run(['convert','/tmp/m2/x1.png','/tmp/m2/x2.png','-append',sys.argv[1]])
