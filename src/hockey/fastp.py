import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--js-flags=--allow-natives-syntax']);pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/'+sys.argv[1]+'#still',wait_until='domcontentloaded')
  print(pg.evaluate("""()=>{const {S,gl}=G,hf=new Function('o','return %HasFastProperties(o)');const r=[['load',hf(S),hf(gl),Object.keys(S).length,Object.keys(gl).length]];const k0=Object.keys(S),g0=Object.keys(gl);S.user=true;G.reset();S.hold=true;for(let q=0;q<6;q++){G.reset();S.hold=true;while(S.phase=='skate'&&S.pz-gl.z>3+q)G.step(1/60);if(q%2){G.fake();for(let i=0;i<(q==3?9:40)&&S.phase=='skate';i++)G.frame(1/60)}G.shoot(q/6);for(let i=0;i<140;i++)G.frame(1/60)}r.push(['played',hf(S),hf(gl),Object.keys(S).length,Object.keys(gl).length]);r.push('S+ '+Object.keys(S).filter(k=>!k0.includes(k)).join(' '));r.push('gl+ '+Object.keys(gl).filter(k=>!g0.includes(k)).join(' '));return r.map(x=>x+'').join('\\n')}"""))
  b.close()
