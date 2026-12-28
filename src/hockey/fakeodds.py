# is the fake shot fair? scoring with and without it, first try, repeated, and mixed in: fakeodds.py FILE [n]
import sys
from playwright.sync_api import sync_playwright
f=sys.argv[1];N=int(sys.argv[2]) if len(sys.argv)>2 else 400
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  T='dbgf.html';open(T,'w').write(open(f).read().replace('window.G={S,','window.G={poseGoalie,S,'))
  pg=b.new_page(viewport={'width':300,'height':500});pg.set_default_timeout(0);pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file:///home/claude/hockey/'+T+'#still',wait_until='domcontentloaded')
  print(pg.evaluate("""(N)=>{const {S,gl}=G,out=[],R=Math.random;S.user=true;let bit=0,fk=0;const st=()=>{G.step(1/60);G.poseGoalie(S.t)},up=d=>{while(S.phase=='skate'&&S.pz-gl.z>d)st()},w=n=>{while(n-->0&&S.phase=='skate')st()};
  const fake=()=>{G.fake();const b=S.moves.length;w(14);fk++;if(gl.bite>0&&gl.dir==0)bit++},aim=()=>(R()<.5?1:-1)*(.62+R()*.2);
  const M={
   'shoot, no fake':d=>{S.tx=.15*d;up(4.6+R()*2.5);return aim()},
   'fake then shoot':d=>{S.tx=.15*d;up(7.5+R()*1.5);fake();w(4+R()*10|0);return aim()},
   'fake then shoot high':d=>{S.tx=.15*d;up(7.5+R()*1.5);fake();w(4+R()*10|0);return aim()},
   'across, no fake':d=>{S.tx=-.3*d;up(5.6);S.tx=.62*d;w(17);return 0},
   'fake then across':d=>{S.tx=-.3*d;up(7.6+R());fake();S.tx=.62*d;w(17);return 0},
   'fake, across, back':d=>{S.tx=-.3*d;up(8.6+R());fake();S.tx=.6*d;w(15);S.tx=-.6*d;w(16);return 0},
   'fake in tight, across':d=>{S.tx=-.3*d;up(4.4);fake();S.tx=.62*d;w(14);return 0},
   'fake from way out, shoot':d=>{S.tx=.15*d;up(14);fake();up(6);return aim()},
   'two fakes, across':d=>{S.tx=-.3*d;up(11);fake();w(14);fake();S.tx=.62*d;w(16);return 0},
   'single':d=>{S.tx=-.35*d;up(6.5);S.tx=.62*d;w(13);S.tx=-.62*d;w(18);return 0},
   'double':d=>{S.tx=-.35*d;up(8);S.tx=.6*d;w(13);S.tx=-.6*d;w(16);S.tx=.62*d;w(17);return 0}};
  const play=(k)=>{G.reset();S.hold=true;const d=R()<.5?1:-1,a=M[k](d);G.shoot(k.includes("high")?.95:.3+R()*.7,a);let n=0;while((S.phase=='skate'||S.phase=='shot')&&n++<400)st();return S.phase=='goal'?1:0},fresh=()=>{gl.mem.length=0;gl.lean=0;gl.high=0;S.goals=0;if(gl.spots)gl.spots.length=0},pc=x=>(100*x).toFixed(0).padStart(3)+'%';
  for(const k in M){let a=0,r=0,f1=0,b1=0;bit=fk=0;for(let i=0;i<N;i++){S.hand=i%2?1:-1;fresh();a+=play(k)}f1=fk;b1=bit;bit=fk=0;let m=0;for(let q=0;q<N/8;q++){fresh();for(let i=0;i<8;i++){r+=play(k);m++}}out.push(k.padEnd(26)+' first '+pc(a/N)+'  every time '+pc(r/m)+(f1?'   he bites: first '+pc(b1/f1)+' every time '+pc(bit/fk):''))}
  const mix=(nm,K)=>{let r=0,m=0;bit=fk=0;for(let q=0;q<N/2;q++){S.hand=q%2?1:-1;fresh();for(let i=0;i<8;i++){r+=play(K[R()*K.length|0]);m++}}out.push(nm.padEnd(34)+pc(r/m)+(fk?'   bites '+pc(bit/fk):''))};
  mix('mixed, no fakes',['shoot, no fake','across, no fake','single','double']);
  mix('mixed, a quarter fakes',['shoot, no fake','across, no fake','single','double','single','double','fake then shoot','fake then across','fake, across, back']);
  return out.join('\\n')}""",N));b.close()
  __import__('os').remove(T)
