# close-ups of blade and shaft in the true view + the angle between blade and shaft on the ice
import sys,subprocess
from playwright.sync_api import sync_playwright
f,out=sys.argv[1],sys.argv[2];hand=int(sys.argv[3]) if len(sys.argv)>3 else 1
C=[('hold mid',(0,0),26,0),('fore wide',(-.55,.05),26,0),('back wide',(.55,.05),26,0),('crossing',(-.5,0),9,0),('drag',(.1,-.55),24,0),('shot load',(-.3,0),26,5),('release',(-.3,0),26,9),('follow',(-.3,0),26,15)]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  s=open(f).read().replace("window.G={S,","window.G={T,cam,gTop,gLow,blade,poseGear,poseCam,S,");open('dbgb.html','w').write(s)
  pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=1.8);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda q:q.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/dbgb.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#call,#vig{display:none!important}')
  pg.evaluate("()=>{window.stp=n=>{for(let i=0;i<n;i++){G.S.dt=1/60;G.step(1/60);G.poseGear(1/60);G.poseCam()}}}");fs=[]
  for i,(nm,(x,y),n,sh) in enumerate(C):
    pre="G.S.tx=-.6*%d;G.S.ty=.3;stp(22);"%hand if nm=='drag' else ''
    r=pg.evaluate(f"""()=>{{let sd=9;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;G.S.user=true;G.S.hand={hand};G.reset();G.S.hold=true;while(G.S.pz-G.gl.z>8)stp(1);{pre}G.S.tx={x*hand};G.S.ty={y};stp({n});if({sh}){{G.shoot(.5);stp({sh})}}
      G.R.setPixelRatio(1.8);const B=G.blade,T=G.T;B.updateWorldMatrix(true,false);G.gTop.h.updateWorldMatrix(true,false);G.gTop.h.matrixWorld.multiplyMatrices(G.gTop.h.parent.matrixWorld,G.gTop.h.matrix);const f=new T.Vector3(0,0,-1).transformDirection(B.matrixWorld),h=new T.Vector3().setFromMatrixPosition(G.gTop.h.matrixWorld),o=new T.Vector3().setFromMatrixPosition(B.matrixWorld),d=o.clone().sub(h),a=v=>Math.atan2(-v.x,-v.z)*57.3;
      return ['blade',a(f).toFixed(0),'shaft',a(d).toFixed(0),'lie',(Math.acos(d.normalize().dot(f))*57.3).toFixed(0),'heelY',o.y.toFixed(3),'toe',(f.y*57).toFixed(0),'hand rel',(h.x-G.S.bx).toFixed(2),h.y.toFixed(2),(h.z-G.S.bz).toFixed(2)].join(' ')}}""")
    print(nm.ljust(10),r)
    pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(1e-6);r()}))");fn=f'bl_{i}.png';pg.screenshot(path=fn,clip={'x':0,'y':200,'width':390,'height':400});fs.append(fn)
  b.close()
subprocess.run(['montage',*fs,'-tile','4x','-geometry','+3+3',out])
