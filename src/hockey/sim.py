from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':300,'height':500})
  pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/index.html#still',wait_until='domcontentloaded')
  print(pg.evaluate("""()=>{const {S,gl}=G,out={};S.user=true;
  const run=(f)=>{const c={};for(let n=0;n<40;n++){G.reset();S.hold=true;S.slow=0;let k=0,m={};S.tx=(n%9-4)*.02;while((S.phase=='skate'||S.phase=='shot')&&k++<900){if(S.phase=='skate')f(S.pz-gl.z,m,n);G.step(.0167)}c[S.phase]=(c[S.phase]||0)+1}return c};
  out.straightFar=run(g=>{if(g<8)G.shoot(.6)});
  out.straightMid=run((g,m,n)=>{if(g<3.5)G.shoot(n%5/5)});
  out.sideHold=run((g,m,n)=>{S.tx=.66*(n%2?1:-1);if(g<3)G.shoot(n%5/5)});
  out.sideHoldClose=run((g,m,n)=>{S.tx=.66*(n%2?1:-1);if(g<1.4)G.shoot(n%5/5)});
  out.deke=run((g,m,n)=>{const d=n%2?1:-1;if(g<9&&!m.a){S.tx=.66*d;if(gl.bite>0)m.a=1}if(m.a){S.tx=-.66*d;m.t=(m.t||0)+1;if(m.t>20+n%8)G.shoot(n%5/5)}});
  out.lateDeke=run((g,m,n)=>{const d=n%2?1:-1;if(g<6&&!m.a){S.tx=.66*d;if(gl.bite>0)m.a=1}if(m.a){S.tx=-.66*d;m.t=(m.t||0)+1;if(m.t>20)G.shoot(n%5/5)}});
  out.wiggle=run((g,m,n)=>{S.tx=.66*Math.sin(S.t*8+n);if(g<2)G.shoot(n%5/5)});
  out.noShot=run(()=>{});return out}"""))
  b.close()
