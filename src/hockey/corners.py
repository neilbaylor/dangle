import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    s=open(f).read().replace('window.G={S,','window.G={poseGoalie,S,').replace("        if (hit) {\n          const gv","        window.LOG&&LOG.push([touch?'body':a<.33&&y<mix(1.5,1.12,d)?'core':y<.34&&a<mix(.33,.95,d)?'padzone':hit?'hand':'miss',x,y,d,gl.hL.x,gl.hL.y,gl.hR.x,gl.hR.y]);\n        if (hit) {\n          const gv")
    open('dbgk2.html','w').write(s);pg=b.new_page(viewport={'width':300,'height':500});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file:///home/claude/hockey/dbgk2.html#still',wait_until='domcontentloaded')
    print(f);print(pg.evaluate("""()=>{const {S,gl}=G,out=[];S.user=true;const st=()=>{G.step(1/60);G.poseGoalie(S.t)};for(const [nm,fl] of [['low ',[0,.2]],['mid ',[.3,.6]],['high',[.75,1]]])for(const q of [1,-1]){for(const dk of [0,1]){window.LOG=[];let n=0,N=150;for(let i=0;i<N;i++){S.hand=i%2?1:-1;gl.mem.length=gl.spots.length=0;gl.lean=gl.high=0;G.reset();S.hold=true;const g=5+Math.random()*3.5;const up=d=>{while(S.phase=='skate'&&S.pz-gl.z>d)st()};if(dk){S.tx=.3*q;up(g+2.6);S.tx=-.55*q;up(g+1.4);S.tx=.5*q;for(let k=0;k<11;k++)st()}else{S.tx=0;up(g)}G.shoot(fl[0]+Math.random()*(fl[1]-fl[0]),q*(.64+Math.random()*.2));let k=0;while(S.phase=='shot'&&k++<200)st();n+=S.phase=='goal'}
     const c={};for(const l of LOG)c[l[0]]=(c[l[0]]||0)+1;const m=k=>(LOG.reduce((a,l)=>a+l[k],0)/LOG.length).toFixed(2);out.push(nm+(q>0?' glove side  ':' blocker side')+(dk?' after a deke':' straight in ')+' '+(n/N*100).toFixed(0).padStart(3)+'%  '+JSON.stringify(c)+' puck '+m(1)+','+m(2)+' glove '+m(4)+','+m(5)+' blk '+m(6)+','+m(7))}}return out.join('\\n')}"""));pg.close()
  b.close()
import os;os.remove('dbgk2.html')
