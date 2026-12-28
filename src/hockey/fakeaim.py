# a fake thrown at a side, with the goalie leaning that way when he bites: is faking one way and going the other fair? fakeaim.py FILE [n]
# each line twice: with the lean as built (LEAN), and with it switched off (the goalie square, every fake believed as before)
import sys
from playwright.sync_api import sync_playwright
f=sys.argv[1];N=int(sys.argv[2]) if len(sys.argv)>2 else 400
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  T='dbgf.html';open(T,'w').write(open(f).read().replace('window.G={S,','window.G={poseGoalie,S,'))
  pg=b.new_page(viewport={'width':300,'height':500});pg.set_default_timeout(0);pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file:///home/claude/hockey/'+T+'#still',wait_until='domcontentloaded')
  print(pg.evaluate("""(N)=>{const {S,gl}=G,out=[],R=Math.random;S.user=true;let bit=0,fk=0;const st=()=>{G.step(1/60);G.poseGoalie(S.t)},up=d=>{while(S.phase=='skate'&&S.pz-gl.z>d)st()},w=n=>{while(n-->0&&S.phase=='skate')st()};
  const fake=()=>{G.fake();const b=S.moves.length;w(14);fk++;if(gl.bite>0&&gl.dir==0)bit++},aim=()=>(R()<.5?1:-1)*(.62+R()*.2);
  const fk2=(a)=>{G.fake(a);w(14);fk++;if(gl.bite>0&&gl.dir==0)bit++};
  const M={
   'straight fake, shoot':d=>{S.tx=.15*d;up(7.5+R()*1.5);fk2(0);w(4+R()*10|0);return aim()},
   'fake at a side, shoot there':d=>{S.tx=.15*d;up(7.5+R()*1.5);const s=R()<.5?1:-1;fk2(.8*s);w(4+R()*10|0);return s*(.62+R()*.2)},
   'fake at a side, shoot other':d=>{S.tx=.15*d;up(7.5+R()*1.5);const s=R()<.5?1:-1;fk2(.8*s);w(4+R()*10|0);return -s*(.62+R()*.2)},
   'fake at a side, deke away':d=>{S.tx=-.3*d;up(7.6+R());fk2(-.8*d);S.tx=.62*d;w(17);return 0},
   'fake at a side, deke to it':d=>{S.tx=-.3*d;up(7.6+R());fk2(.8*d);S.tx=.62*d;w(17);return 0},
   'straight fake, deke':d=>{S.tx=-.3*d;up(7.6+R());fk2(0);S.tx=.62*d;w(17);return 0},
   'shoot, no fake':d=>{S.tx=.15*d;up(4.6+R()*2.5);return aim()},
   'across, no fake':d=>{S.tx=-.3*d;up(5.6);S.tx=.62*d;w(17);return 0},
   'single':d=>{S.tx=-.35*d;up(6.5);S.tx=.62*d;w(13);S.tx=-.62*d;w(18);return 0},
   'double':d=>{S.tx=-.35*d;up(8);S.tx=.6*d;w(13);S.tx=-.6*d;w(16);S.tx=.62*d;w(17);return 0}};
  const play=(k)=>{G.reset();S.hold=true;const d=R()<.5?1:-1,a=M[k](d);G.shoot(k.includes("high")?.95:.3+R()*.7,a);let n=0;while((S.phase=='skate'||S.phase=='shot')&&n++<400)st();return S.phase=='goal'?1:0},fresh=()=>{gl.mem.length=0;gl.lean=0;gl.high=0;S.goals=0;if(gl.spots)gl.spots.length=0},pc=x=>(100*x).toFixed(0).padStart(3)+'%';
  const L0=Object.assign({},G.LEAN),OFF={slide:0,roll:0,open:0,shut:0,p:0};
  const one=(k)=>{let a=0,r=0,m=0;bit=fk=0;for(let i=0;i<N;i++){S.hand=i%2?1:-1;fresh();a+=play(k)}for(let q=0;q<N/8;q++){fresh();for(let i=0;i<8;i++){r+=play(k);m++}}return 'first '+pc(a/N)+' every time '+pc(r/m)+(fk?' bites '+pc(bit/fk):'')};
  const mix=(K)=>{let r=0,m=0;bit=fk=0;for(let q=0;q<N/2;q++){S.hand=q%2?1:-1;fresh();for(let i=0;i<8;i++){r+=play(K[R()*K.length|0]);m++}}return pc(r/m)+(fk?' bites '+pc(bit/fk):'')};
  const both=(nm,f)=>{Object.assign(G.LEAN,L0);const a=f();Object.assign(G.LEAN,OFF);const b=f();Object.assign(G.LEAN,L0);out.push(nm.padEnd(30)+' lean: '+a.padEnd(40)+' off: '+b)};
  for(const k of ['straight fake, shoot','fake at a side, shoot there','fake at a side, shoot other','fake at a side, deke away','fake at a side, deke to it','straight fake, deke'])both(k,()=>one(k));
  const base=['shoot, no fake','across, no fake','single','double'];
  both('mixed, no fakes',()=>mix(base));
  both('mixed, straight fakes',()=>mix([...base,...base,'straight fake, shoot','straight fake, deke','straight fake, shoot']));
  both('mixed, fakes the wrong way',()=>mix([...base,...base,'fake at a side, shoot other','fake at a side, deke away','fake at a side, shoot other']));
  both('mixed, fakes either way',()=>mix([...base,...base,'fake at a side, shoot other','fake at a side, deke away','fake at a side, shoot there','fake at a side, deke to it']));
  return out.join('\\n')}""",N));b.close()
  __import__('os').remove(T)
