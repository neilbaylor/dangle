# scoring odds in the real loop (hands moving): each move, both ways, by flick height; first try and repeated
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    s=open(f).read().replace('window.G={S,','window.G={poseGoalie,S,');open('dbgo.html','w').write(s)
    pg=b.new_page(viewport={'width':300,'height':500});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file:///home/claude/classic/dbgo.html#still',wait_until='domcontentloaded')
    print('=====',f);print(pg.evaluate("""()=>{const {S,gl}=G,out=[];S.user=true;const st=()=>{G.step(1/60);G.poseGoalie(S.t)},up=d=>{while(S.phase=='skate'&&S.pz-gl.z>d)st()},w=n=>{while(n-->0&&S.phase=='skate')st()};
     const M={single:(d)=>{S.tx=-.35*d;up(6.5);S.tx=.62*d;w(13);S.tx=-.62*d;w(18)},toeDrag:()=>{const h=S.hand;up(9);S.tx=-.6*h;S.ty=.3;up(6.6);for(let i=0;i<24;i++){const k=i/24;S.tx=(-.6+.9*k)*h;S.ty=.3-.95*k;w(1)}w(4)},double:(d)=>{S.tx=-.35*d;up(8);S.tx=.6*d;w(13);S.tx=-.6*d;w(16);S.tx=.62*d;w(17)},triple:(d)=>{up(9.5);for(let k=0;k<3;k++){S.tx=(k%2?-.6:.6)*d;w(14)}S.tx=-.62*d;w(16)},late:(d)=>{S.tx=.35*d;up(4);S.tx=-.62*d;w(9);S.tx=.62*d;w(10)},lateWide:(d)=>{S.tx=.62*d;up(3.6+Math.random()*.8);S.tx=-.62*d;w(18)},crease:(d)=>{S.tx=.5*d;up(4.2);S.tx=-.55*d;w(25);S.tx=.4*d;up(1.4)},straight:(d)=>{S.tx=.2*d;up(3+Math.random()*4)},wide:(d)=>{S.tx=.62*d;up(3+Math.random()*3)},quick:(d)=>{S.tx=.4*d;up(12);S.tx=-.4*d;w(12)}};
     const play=(k,d,fl)=>{G.reset();S.hold=true;M[k](d);G.shoot(fl);let n=0;while((S.phase=='skate'||S.phase=='shot')&&n++<400)st();return S.phase=='goal'?1:0},fresh=()=>{gl.mem.length=0;gl.lean=0;gl.high=0;S.goals=0},F=[.05,.4,.7,1];
     let tot=[0,0,0,0];for(const k in M){const r=[];for(const fl of F){let g=0,N=60;for(let i=0;i<N;i++){S.hand=i%2?1:-1;fresh();g+=play(k,i%4<2?1:-1,fl)}r.push(Math.round(g/N*100)+'%')}let rp=0;for(let i=0;i<50;i++){fresh();const d=i%2?1:-1;play(k,d,.7);play(k,d,.7);S.goals=2;rp+=play(k,d,.7)+play(k,d,.7)}out.push(k.padEnd(9)+' low '+r[0].padStart(4)+'  mid '+r[1].padStart(4)+'  high '+r[2].padStart(4)+'  max '+r[3].padStart(4)+'   repeated high '+Math.round(rp)+'%')}
     let m=0,n=0;const K=['single','toeDrag','double','triple','late'];for(let q=0;q<40;q++){fresh();for(let i=0;i<10;i++){m+=play(K[(i*2+q)%5],Math.random()<.5?1:-1,.3+Math.random()*.7);n++}}out.push('mixing it up, flicking: '+Math.round(m/n*100)+'%');return out.join('\\n')}"""));pg.close()
  b.close()
