import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  s=open(sys.argv[1]).read().replace('window.G={S,','window.G={poseGoalie,S,').replace('s.done=true;const x=S.px-gl.x,y=S.py,a=Math.abs(x),','s.done=true;window.CR=[S.px-gl.x,S.py,gl.x,gl.d,gl.hL.x,gl.hL.y,gl.hR.x,gl.hR.y,s.T,gl.bite,gl.set,S.pz];const x=S.px-gl.x,y=S.py,a=Math.abs(x),');open('dbga.html','w').write(s)
  pg=b.new_page(viewport={'width':300,'height':500});pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/dbga.html#still',wait_until='domcontentloaded')
  print(pg.evaluate("""()=>{const {S,gl}=G,out=[];S.user=true;S.hand=1;const st=()=>{G.step(1/60);G.poseGoalie(S.t)},up=d=>{while(S.phase=='skate'&&S.pz-gl.z>d)st()},w=n=>{while(n-->0&&S.phase=='skate')st()};
   for(let q=0;q<9;q++){gl.mem.length=0;gl.lean=0;G.reset();S.hold=true;up(9);S.tx=-.6;S.ty=.3;up(6.6);const l=[];for(let i=0;i<28;i++){const k=Math.min(1,i/24);S.tx=(-.6+.9*k);S.ty=.3-.95*k;w(1);if(i%9==0)l.push('['+S.dm+' px '+S.px.toFixed(2)+' gx '+gl.x.toFixed(2)+' bite '+gl.bite.toFixed(2)+' set '+Math.max(0,gl.set).toFixed(2)+' gap '+(S.pz-gl.z).toFixed(1)+' '+S.moves+']')}window.CR=null;G.shoot(.6);const b=S.shot?.b.x;let n=0;while(S.phase=='shot'&&n++<200)st();out.push(l.join(' ')+' aim '+(b??0).toFixed(2)+' '+S.phase+' '+(window.CR||[]).map(v=>v.toFixed(2)).join(' '))}return out.join('\\n')}"""))
  b.close()
