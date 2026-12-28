# turntable of one glove on a shaft
import subprocess
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  s=open('g1.html').read().replace("window.G={S,","window.G={T,cam,scene,gTop,gLow,gear,rig,setGlove,S,R,ink,");open('dbgv.html','w').write(s)
  pg=b.new_page(viewport={'width':500,'height':460},device_scale_factor=1);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda q:q.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/dbgv.html#still',wait_until='domcontentloaded')
  fs=[]
  for i,(az,el) in enumerate([(0,.2),(.8,.2),(1.6,.2),(2.4,.2),(3.14,.2),(-1.6,.2),(-.8,.6),(2.4,1.0)]):
    d=pg.evaluate(f"""()=>{{const T=G.T,sc=new T.Scene();const g=window.GG||(window.GG=(()=>{{const o=new T.Group();for(const k of ['h','c']){{const m=G.gTop[k].clone();m.matrixAutoUpdate=true;m.position.set(0,0,0);m.quaternion.identity();m.scale.set(1,1,1);if(k=='c')m.position.set(.078,.0,.028);o.add(m)}}const c=new T.Mesh(new T.BoxGeometry(.0236,.5,.034),new T.MeshStandardMaterial({{color:0x223040}}));c.position.set(-.018,0,.001);c.rotation.y=1.57;o.add(c);return o}})());sc.add(g);sc.background=new T.Color(0xdfe9f3);sc.add(new T.HemisphereLight(0xffffff,0x8899aa,2.2));const l=new T.DirectionalLight(0xffffff,2);l.position.set(1,2,1);sc.add(l);
     const c=new T.PerspectiveCamera(32,500/460,.01,10);c.layers.enable(1);const r=.62;c.up.set(0,1,0);c.position.set(.03+Math.cos({az})*Math.cos({el})*r,Math.sin({el})*r,Math.sin({az})*Math.cos({el})*r);c.lookAt(.03,0,0);G.R.setSize(500,460,false);G.R.setRenderTarget(null);G.R.clear();G.R.render(sc,c);return G.R.domElement.toDataURL('image/png')}}""")
    import base64;fn=f'gt_{i}.png';open(fn,'wb').write(base64.b64decode(d.split(',')[1]));fs.append(fn)
  b.close()
subprocess.run(['montage',*fs,'-tile','4x','-geometry','+3+3','gt.png'])
