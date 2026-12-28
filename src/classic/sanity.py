# every frame of many full rushes: camera must stay finite and the picture must not be blank
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  s=open('index.html').read().replace("window.G={S,","window.G={cam,S,");open('dbg.html','w').write(s)
  for hot in(0,1):
    pg=b.new_page(viewport={'width':195,'height':380});pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print(m.text[:300]) if m.type=='error' and 'ERR_' not in m.text else None)
    pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
    pg.goto('file:///home/claude/classic/dbg.html#still',wait_until='domcontentloaded')
    print(pg.evaluate("""(user)=>{const {S,cam,R}=G,gl=R.getContext(),px=new Uint8Array(4*195*380);let bad=0,blank=0,n=0,ph={};S.user=!!user;const draw=R.render.bind(R);
     for(const v of['play','goalie','gear','play']){G.view(v);for(let i=0;i<520;i++){if(user&&v=='play'&&S.phase=='skate'){S.hold=true;S.tx=Math.sin(i*.09)*.6;if(S.pz-G.gl.z<2.4)G.shoot(i%4/4)}
      const look=i%40==0;R.render=look?draw:()=>{};if(S.wait)G.reset();G.frame(.0167);n++;ph[S.phase]=(ph[S.phase]||0)+1;if(![cam.fov,cam.position.x,cam.position.y,cam.position.z,cam.rotation.x,cam.rotation.y,cam.rotation.z,S.px,S.pz,G.gl.x].every(Number.isFinite))bad++;
      if(look){gl.readPixels(0,0,195,380,gl.RGBA,gl.UNSIGNED_BYTE,px);const c=new Set();for(let k=0;k<px.length;k+=388)c.add((px[k]>>4)+','+(px[k+1]>>4)+','+(px[k+2]>>4));if(c.size<12)blank++}}}
     return JSON.stringify({frames:n,badNumbers:bad,blankPictures:blank,ph})}""",hot))
    pg.close()
  b.close()
