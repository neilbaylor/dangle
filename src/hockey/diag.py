from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':300,'height':500});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
  pg.goto('file:///home/claude/hockey/index.html#still',wait_until='domcontentloaded')
  print(pg.evaluate("""()=>{const {S,gl}=G,L=[];S.user=true;S.hand=1;const st=()=>G.step(.0167);
   for(let n=0;n<60;n++){gl.mem=['L','L','L','L','L'];S.goals=2;G.reset();S.hold=true;S.tx=.35;while(S.pz-gl.z>6.5)st();S.tx=-.62;let w=13,sold='',log='';while(w-->0){st();if(gl.bite>0)sold+='B';if(gl.set>0)sold+='r'}const x1=gl.x;S.tx=.62;w=18;while(w-->0&&S.phase=='skate'){st();sold+=gl.bite>0?'B':gl.set>0?'r':'.'}
    const a=[S.phase,sold.slice(0,31),'moves '+S.moves,'gx '+x1.toFixed(2)+'>'+gl.x.toFixed(2),'px '+S.px.toFixed(2),'gap '+(S.pz-gl.z).toFixed(1)];if(S.phase=='skate')G.shoot(.4);if(S.shot)a.push('to '+S.shot.b.x.toFixed(2)+','+S.shot.b.y.toFixed(2));while(S.phase=='shot')st();a.push(S.phase,'gx '+gl.x.toFixed(2),'d '+gl.d.toFixed(2));if(n<14)L.push(a.join(' | '))}return L.join('\\n')}"""))
  b.close()
