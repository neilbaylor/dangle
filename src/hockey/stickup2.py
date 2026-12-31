# the stick up close, in hand as played and with the camera walked up to it: stickup.py OUT name=FILE ...
import sys,os
from playwright.sync_api import sync_playwright
D='/home/claude/hockey';out=sys.argv[1]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for a in sys.argv[2:]:
    n,f=a.split('=');s=open(f).read();assert 'window.G={S,' in s
    s=s.replace('window.G={S,','window.G={cam,T,blade,puck,gear,S,',1)
    dn=os.path.join(os.path.dirname(os.path.abspath(f)),f'dbgsu{os.getpid()}.html');open(dn,'w').write(s)
    pg=b.new_page(viewport={'width':760,'height':560},device_scale_factor=2);pg.set_default_timeout(200000);pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file://'+dn+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G');pg.add_style_tag(content='.bar,#ui,#call{display:none!important}')
    print(n,pg.evaluate("""()=>{let s=7;Math.random=()=>(s=s*16807%2147483647)/2147483647;G.R.setPixelRatio(2);dispatchEvent(new Event('resize'));const R0=G.R.render.bind(G.R);G.R.render=()=>{};window.R0=R0;
      window.q=f=>new Promise(r=>requestAnimationFrame(()=>{G.R.render=()=>{};f&&f();G.R.render=R0;G.frame(1e-6);r()}));
      window.VC=null;G.R.render=()=>{};G.S.user=true;G.S.hand=1;G.reset();G.S.hold=true;G.S.tx=-.35;while(G.S.pz-G.gl.z>9)G.frame(1/60);
      const m=G.blade;m.updateWorldMatrix(true,false);const v=new G.T.Vector3(0,.03,-.2).applyMatrix4(m.matrixWorld);const c=G.cam.getWorldPosition(new G.T.Vector3());return [v.toArray(),c.toArray(),G.cam.fov,G.gear.parent&&G.gear.parent.type]}"""))
    pg.evaluate("q()");pg.screenshot(path=f'/tmp/st/{n}_play.png')
    # walk the eye up to the blade: swap the camera for the draw only
    for k,(ox,oy,oz,tx,ty,tz,fov) in enumerate(((-.75,.42,-.3,0,.05,-.16,36),(.8,.42,-.3,0,.06,-.14,36),(-.02,1.0,-.16,0,0,-.17,36),(-1.6,.75,-.1,.1,.32,.3,42))):
      r=pg.evaluate("""([ox,oy,oz,tx,ty,tz,fov])=>new Promise(r=>requestAnimationFrame(()=>{const T=G.T,c=new T.PerspectiveCamera(fov,760/560,.02,200),m=G.blade;m.updateWorldMatrix(true,false);
        const a=new T.Vector3(0,0,0).applyMatrix4(m.matrixWorld),z=new T.Vector3(0,0,-1).transformDirection(m.matrixWorld);z.y=0;z.normalize();const x=new T.Vector3(-z.z,0,z.x);
        const at=(X,Y,Z)=>a.clone().addScaledVector(x,X).addScaledVector(z,-Z).add(new T.Vector3(0,Y,0));
        c.position.copy(at(ox,oy,oz));c.lookAt(at(tx,ty,tz));c.updateMatrixWorld();
        G.R.render=(s,k)=>{c.layers.mask=k.layers.mask;const P=[k.near,k.far];return R0(s,k.isPerspectiveCamera?c:k)};G.frame(1e-6);G.R.render=R0;r(1)}))""",[ox,oy,oz,tx,ty,tz,fov])
      pg.screenshot(path=f'/tmp/st/{n}_c{k}.png')
    pg.close();os.remove(dn)
  b.close()
