# a fair fight between two builds for one part of the picture, drawn alone many times in turn: fill.py PART GAP DPR OLD NEW   (PART: crowd ice goalie rig lower stands all)
import sys
from playwright.sync_api import sync_playwright
part,gap,dpr=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]);fs=sys.argv[4:]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);P={}
  for i,f in enumerate(fs):
    s=open(f).read();k='suit,' if 'const suit' in s else '';open(f'dbgf{i}.html','w').write(s.replace("window.G={S,","window.G={cam,ice,crowd,stands,rig,lower,goalie:G,"+k+"world,sim,scene,S,"))
    pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file:///home/claude/hockey/'+f'dbgf{i}.html#still',wait_until='domcontentloaded')
    pg.evaluate("""([part,gap,dpr])=>{const {S,gl,R,scene,world,sim}=G;G.frame(1e-5);let sd=5;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;S.user=true;S.hand=1;G.reset();S.hold=true;S.tx=.3;R.setPixelRatio(dpr);dispatchEvent(new Event('resize'));const r0=R.render;R.render=()=>{};while(S.pz-gl.z>gap)G.frame(1/60);R.render=r0;G.frame(1e-6);
      if(part!='all'){const keep=part=='goalie'?[G.goalie,G.suit]:[G[part]];const go=o=>{for(const c of [...o.children]){if(keep.includes(c))continue;let has=false;c.traverse(x=>{if(keep.includes(x))has=true});if(has)go(c);else if(!c.isLight&&!c.isObject3D||c.isMesh||c.isGroup||c.isPoints)c.visible=false}};go(scene);if(part!='ice')G.ice.visible=false}
      const g=R.getContext(),px=new Uint8Array(4);window.TT=n=>{g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px);const t=performance.now();for(let i=0;i<n;i++){R.shadowMap.needsUpdate=part=='all';R.clear();R.render(scene,G.cam)}g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px);return (performance.now()-t)/n}}""",[part,gap,dpr]);P[f]=pg
  V={f:[] for f in fs}
  for r in range(16):
    for f in fs if r%2 else fs[::-1]:V[f].append(P[f].evaluate("TT(4)"))
  for f in fs:v=sorted(V[f]);print(part,f.ljust(12),f'best quarter {sum(v[:4])/4:.2f} ms   middle {v[8]:.2f} ms')
  b.close()
import os
for i in range(len(fs)):os.remove(f'dbgf{i}.html')
