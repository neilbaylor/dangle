# goalie viewer: gv.py out.jpg W H cols "js setup" ; "js" [ax,ay,az,lx,ly,lz,fov]|mitt:yaw:pitch:dist:fold ...   (camera relative to the goalie; 'game' for the true view)
import sys,subprocess
from playwright.sync_api import sync_playwright
out,W,Hh,cols,file=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],sys.argv[5];L=sys.argv[6:]
s=open(file).read().replace("window.G={S,","window.G={cam,T,mitt,block,foldMitt,GG:G,torso,pads,poseGoalie,poseGear,poseCam,S,");tag=out.split('/')[-1].split('.')[0];open(f'dbgv{tag}.html','w').write(s)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':W,'height':Hh},device_scale_factor=float(__import__('os').environ.get('DSF','1')));pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print(m.text[:900]) if m.type=='error' and 'ERR_' not in m.text else None)
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  if '41ref' in file: pg.route('**/goalie.js',lambda r:r.fulfill(path='/tmp/goalie41.js',content_type='text/javascript'));pg.route('**/body.js',lambda r:r.fulfill(path='/tmp/body41.js',content_type='text/javascript'))
  pg.goto(f'file:///home/claude/hockey/dbgv{tag}.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#call,#vig,#edge,.hud{display:none!important}')
  pg.evaluate("""()=>{let q=7;Math.random=()=>(q=q*16807%2147483647)/2147483647;const o=G.R.render.bind(G.R);G.R.setPixelRatio(devicePixelRatio);dispatchEvent(new Event('resize'));G.R.render=(s,c)=>{const v=window.V3;if(v&&c.isPerspectiveCamera){const g=G.gl;if(v.m){const T=G.T;if(v.f!=null)G.foldMitt(v.f);G.mitt.updateWorldMatrix(true,true);const p=G.mitt.localToWorld(new T.Vector3(0,.02,0)),d=new T.Vector3(Math.sin(v.y)*Math.cos(v.p),Math.sin(v.p),Math.cos(v.y)*Math.cos(v.p)).multiplyScalar(v.d).applyQuaternion(G.mitt.getWorldQuaternion(new T.Quaternion()));c.position.copy(p).add(d);c.fov=26;c.lookAt(p)}else{c.position.set(g.x+v[0],v[1],g.z+v[2]);c.fov=v[6];c.lookAt(g.x+v[3],v[4],g.z+v[5])}c.updateProjectionMatrix();c.updateMatrixWorld()}o(s,c)};
   window.F=(n,d=1/60)=>{for(let i=0;i<n;i++){G.S.dt=d;G.step(d);G.poseGear(d);G.poseCam();G.poseGoalie(G.S.t)}};window.near=(d)=>{G.S.user=true;G.reset();G.S.hold=true;while(G.S.pz-G.gl.z>d)F(1)}}""")
  fs=[];i=0
  for a in L:
    if a[0]=='!': pg.evaluate(a[1:]+';0');continue
    if a=='game': pg.evaluate("window.V3=0;0")
    elif a.startswith('mitt'): y,pt,d,f=a.split(':')[1:];pg.evaluate(f"window.V3={{m:1,y:{y},p:{pt},d:{d},f:{f}}};0")
    else: pg.evaluate(f"window.V3=[{a}];0")
    l=pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(1e-6);r(G.S.phase+' '+(G.S.t-G.gl.st).toFixed(2)+' gap'+(G.S.bz-G.gl.z).toFixed(1))}))");fn=f'/tmp/gk/v_{tag}_{i}.png';pg.screenshot(path=fn);fs+=['-label',l if a=='game' else a[:30],fn];i+=1
  b.close()
subprocess.run(['montage',*fs,'-tile',cols+'x','-geometry','+3+3','-pointsize','12','-quality','88',out])
