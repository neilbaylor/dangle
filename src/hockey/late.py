import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':300,'height':500});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
  pg.goto('file:///home/claude/hockey/index.html#still',wait_until='domcontentloaded')
  r=pg.evaluate("""()=>{const {S,gl}=G,out=[];S.user=true;S.hand=1;const st=()=>G.step(.0167);
   const go=(gap,hold,pull,d)=>{G.reset();S.hold=true;S.tx=.4*d;while(S.phase=='skate'&&S.pz-gl.z>gap)st();S.tx=-.62*d;let w=hold;while(w-->0&&S.phase=='skate')st();S.tx=.62*d;w=pull;while(w-->0&&S.phase=='skate')st();if(S.phase=='skate'&&pull<90)G.shoot([.1,.4,.8][Math.random()*3|0]);let n=0;while((S.phase=='skate'||S.phase=='shot')&&n++<400)st();return S.phase=='goal'?1:0};
   for(const pull of[4,8,12,16,99])for(const hold of[4,7,10,14]){const row=[];for(const gap of[7,6,5,4.5,4,3.5,3,2.5]){let g=0;for(let i=0;i<36;i++){gl.mem.length=0;for(let k=0;k<3;k++)gl.mem.push(['L','R','D','-'][Math.random()*4|0]);gl.lean=0;S.goals=2;g+=go(gap,hold,pull,i%2?1:-1)}row.push(Math.round(g/36*100))}out.push((pull>90?'carry':'pull '+pull).padEnd(8)+'hold '+String(hold).padEnd(3)+row.map(v=>String(v).padStart(5)).join(''))}
   return 'start distance:  7m   6m   5m 4.5m   4m 3.5m   3m 2.5m\\n'+out.join('\\n')}""")
  print(r);b.close()
