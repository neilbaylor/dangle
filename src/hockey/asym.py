import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  s=open(sys.argv[1]).read().replace('window.G={S,','window.G={poseGoalie,S,').replace('s.done=true;const x=S.px-gl.x,y=S.py,a=Math.abs(x),','s.done=true;window.CR=[S.px-gl.x,S.py,gl.x,gl.d,gl.hL.x,gl.hL.y,gl.hR.x,gl.hR.y,s.T,gl.bite,gl.set,S.pz];const x=S.px-gl.x,y=S.py,a=Math.abs(x),');open('dbga.html','w').write(s)
  pg=b.new_page(viewport={'width':300,'height':500});pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/dbga.html#still',wait_until='domcontentloaded')
  print(pg.evaluate("""()=>{const {S,gl}=G,out=[];S.user=true;const st=()=>{G.step(1/60);G.poseGoalie(S.t)};
   for(const hand of[1,-1])for(const sd of[-1,1])for(const fl of[.1,.4,.85]){S.hand=hand;let g=0,B=0,ex=[],N=120,rx=0;for(let i=0;i<N;i++){gl.mem.length=0;gl.lean=0;gl.high=0;S.goals=0;G.reset();S.hold=true;S.tx=-.35*sd;const up=d=>{while(S.phase=='skate'&&S.pz-gl.z>d)st()},w=n=>{while(n-->0&&S.phase=='skate')st()};up(6.5);S.tx=.62*sd;w(13);S.tx=-.62*sd;w(18);window.CR=null;rx+=(S.px-S.bx);G.shoot(fl);let n=0;while(S.phase=='shot'&&n++<200)st();if(S.phase=='goal')g++;if(window.CR&&ex.length<2&&S.phase=='goal')ex.push(CR.map(v=>v.toFixed(2)).join(' '))}
     out.push(['hand',hand,'fake',sd<0?'L':'R','flick',fl,(g/N*100).toFixed(0)+'%','rel p',(rx/N).toFixed(2),ex.join(' | ')].join(' '))}
   return out.join('\\n')}"""))
  b.close()
