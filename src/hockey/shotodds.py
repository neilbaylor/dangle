# clean shots: straight in, one deke, chest, far out, tight; first tries, mixed corners, same corner every time
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    N='dbgz'+f.replace('.','_')+'.html';open(N,'w').write(open(f).read().replace('window.G={S,','window.G={poseGoalie,S,'))
    pg=b.new_page(viewport={'width':300,'height':500});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file:///home/claude/hockey/'+N+'#still',wait_until='domcontentloaded')
    print('=====',f);print(pg.evaluate("""()=>{const {S,gl}=G,out=[];S.user=true;const st=()=>{G.step(1/60);G.poseGoalie(S.t)},up=d=>{while(S.phase=='skate'&&S.pz-gl.z>d)st()},w=n=>{while(n-->0&&S.phase=='skate')st()},R=Math.random;
     const why={};const run=(prep,fl,aim)=>{G.reset();S.hold=true;prep();G.shoot(fl,aim);let n=0;while((S.phase=='skate'||S.phase=='shot')&&n++<400)st();return S.phase=='goal'?1:0},fresh=()=>{gl.mem.length=0;gl.lean=0;gl.high=0;S.goals=0;if(gl.spots)gl.spots.length=0};
     const AIM=.64,c=()=>(R()<.5?1:-1)*(AIM+R()*.2),pc=x=>(x*100).toFixed(0).padStart(3)+'%';
     const set=(name,prep,fl,aim)=>{let a=0,b=0,d=0;const n=120;for(let i=0;i<n;i++){S.hand=i%2?1:-1;fresh();let q=prep(1);a+=run(q[0],fl(),aim(q[1]))}for(let k=0;k<12;k++){fresh();for(let i=0;i<10;i++){let q=prep();b+=run(q[0],fl(),aim(q[1]))}}for(let k=0;k<12;k++){fresh();const s=k%2?1:-1;for(let i=0;i<10;i++){let q=prep(s);d+=run(q[0],.6,q[1]*.8)}}out.push(name.padEnd(34)+' first '+pc(a/n)+'  mixing corners '+pc(b/120)+'  same corner '+pc(d/120))};
     let N9=()=>9;const lift=()=>R()*.95;
     const straight=(lo,hi)=>(s)=>{const g=lo+R()*(hi-lo);return[()=>{S.tx=(R()-.5)*.3;up(g)},s||(R()<.5?1:-1)]};
     const deke=(lo,hi,n)=>(s)=>{const d=s||(R()<.5?1:-1),g=lo+R()*(hi-lo);return[()=>{S.tx=.3*d;up(g+2.6);S.tx=-.55*d;up(g+n);S.tx=.5*d;w(N9())},d]};
     set('straight in 5-9 m, picks a corner',straight(5,9),lift,()=>c());set('straight in 5-9 m, centre',straight(5,9),lift,()=>.0001);set('from 11-14 m, corner',straight(11,14),lift,()=>c());set('in tight 2-3 m, corner',straight(2,3),lift,()=>c());
     set('one deke, shoot, 5-8 m, aimed',deke(5,8,1.4),lift,d=>d*(AIM+R()*.2));set('one deke, shoot, not aimed',deke(5,8,1.4),lift,()=>0);set('one deke, back across',deke(5,8,1.4),lift,d=>-d*(AIM+R()*.2));
     N9=()=>12+(R()*8|0);set('one deke, puck across, straight up',deke(5.6,8.5,1.6),lift,()=>0);set('one deke, puck across, aimed',deke(5.6,8.5,1.6),lift,d=>d*(.62+R()*.16));return out.join('\\n')}"""));pg.close();__import__('os').remove(N)
  b.close()
