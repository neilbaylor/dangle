# player's legs and arms up close, from his own eyes and from the front quarter: limbs.py DIR OUT
import sys,subprocess
from playwright.sync_api import sync_playwright
d,out=sys.argv[1:3];fs=[]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':460,'height':460},device_scale_factor=1.5);pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print(m.text[:500]) if m.type=='error' else 0)
  pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
  s=open(f'{d}/index.html').read();s=s.replace('window.G={S,','window.G={cam,T,legs,sTop,sLow,S,',1).replace('window.G={cam,T,legs,sTop,sLow,S,cam','window.G={T,legs,sTop,sLow,S,cam',1)
  open(f'{d}/limb_.html','w').write(s)
  pg.goto(f'file://{d}/limb_.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#call,#vig,#edge{display:none!important}')
  pg.evaluate("""()=>{const R=G.R,r0=R.render.bind(R);window.r0=r0;G.S.user=true;G.S.hand=1;G.reset();G.S.hold=true;R.render=()=>{};
   window.run=(s)=>{(0,eval)(s)};
   window.shot=(what,fov,off)=>new Promise(ok=>requestAnimationFrame(()=>{R.render=(s,c)=>{const T=G.T,v=new T.Vector3(),k=[c.fov,c.aspect,c.position.clone(),c.quaternion.clone()];
     if(what[0]=='l'){const o=G.legs[+what[1]];v.copy(o.ank);v.y+=.2}else{const g=(what[1]=='0'?G.sTop:G.sLow);g.g.computeBoundingSphere();v.copy(g.g.boundingSphere.center);g.localToWorld(v)}
     c.fov=fov;c.aspect=1;if(off)c.position.set(v.x+off[0],v.y+off[1],v.z+off[2]);c.lookAt(v);c.updateProjectionMatrix();c.updateMatrixWorld();r0(s,c);c.fov=k[0];c.aspect=k[1];c.position.copy(k[2]);c.quaternion.copy(k[3]);c.updateProjectionMatrix();c.updateMatrixWorld()};G.frame(1e-6);R.render=()=>{};ok()}))}""")
  L=[("G.S.tx=.05;while(G.S.pz-G.gl.z>9)G.frame(1/60)",[('l0',28,0),('l1',28,0),('a1',45,0)]),("0",[('l0',30,[.7,.35,-1.2]),('l1',30,[-.8,.3,-1.1]),('a1',40,[-.55,.5,-.9])]),("G.S.tx=-.4;while(G.S.pz-G.gl.z>6)G.frame(1/60)",[('l0',28,0),('a0',50,0)]),("while(G.S.pz-G.gl.z>4.2)G.frame(1/60);G.shoot(.4);for(let i=0;i<16;i++)G.frame(1/60)",[('l0',34,0),('l0',34,[-.9,.5,-1.2])])]
  n=0
  for js,V in L:
    pg.evaluate("s=>run(s)",js)
    for v in V: pg.evaluate("v=>shot(...v)",[v[0],v[1],v[2] or None]);f=f'/tmp/m2/lb{n}.png';pg.screenshot(path=f,timeout=90000);fs.append(f);n+=1
  b.close()
import os;os.remove(f'{d}/limb_.html')
subprocess.run(['montage',*fs,'-tile','5x','-geometry','400x400+2+2',out])
