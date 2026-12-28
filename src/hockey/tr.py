from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':300,'height':500});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/index.html#still',wait_until='domcontentloaded')
  for l in pg.evaluate("""()=>{const {S,gl}=G,out=[];S.user=true;S.hand=1;const st=()=>G.step(.0167),upto=g=>{while(S.phase=='skate'&&S.pz-gl.z>g)st()};
   gl.mem.length=0;for(let i=0;i<16;i++){G.reset();S.hold=true;S.tx=.35;upto(6.5);let log=[];const w=n=>{while(n-->0&&S.phase=='skate'){const b0=gl.bite,s0=gl.set;st();if(gl.bite>b0+.1)log.push('BITE'+gl.dir+'@px'+S.px.toFixed(2));if(gl.set>s0+.1)log.push('READ'+gl.read+'@px'+S.px.toFixed(2))}};S.tx=-.62;w(13);S.tx=.62;w(18);const y=[.1,.35,.6,.85][i%4];const a='px'+S.px.toFixed(2)+' vx'+S.vx.toFixed(1)+' gx'+gl.x.toFixed(2)+' gap'+(S.pz-gl.z).toFixed(1)+' d'+gl.d.toFixed(2)+' y'+y;G.shoot(y);const bx=S.shot?.b.x.toFixed(2);let n=0;while(S.phase=='shot'&&n++<200)st();out.push([S.phase,a,'to'+bx,'gxEnd'+gl.x.toFixed(2),S.moves,log.join(' ')].join(' | '))}return out}"""): print(l)
  b.close()
