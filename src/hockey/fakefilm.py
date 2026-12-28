# films a fake shot (and a real off-wing one) in the phone view, whole frames: fakefilm.py FILE OUT
import sys,subprocess
from playwright.sync_api import sync_playwright
f,out=sys.argv[1:3]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);rows=[]
  for hand,wide,real in ((1,0,1),(1,0,0),(1,1,0),(-1,-1,0)):
    pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=1);pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file:///home/claude/'+f+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G',timeout=120000);pg.add_style_tag(content='#ui,#call{display:none!important}')
    pg.evaluate("window.requestAnimationFrame=()=>0")
    print(hand,wide,real,pg.evaluate("""([hand,wide,real])=>{let s=11;Math.random=()=>(s=s*16807%2147483647)/2147483647;const {S,gl}=G;S.user=true;S.hand=hand;G.reset();S.hold=true;for(let i=0;i<900&&S.pz-gl.z>7;i++){S.tx=wide?(S.pz-gl.z>10.5?.66*hand*wide:-.28*hand):-.12*hand;gl.cool=9;G.frame(1/60)}gl.cool=0;gl.seen=S.ox0;if(real)G.shoot(.6,0);else G.fake();return [S.phase,S.fk,S.kk,S.pz-gl.z]}""",[hand,wide,real]));fs=[]
    for i in range(10):
      r=pg.evaluate("n=>{for(let i=0;i<n;i++)G.frame(1/60);return [+G.S.pf.toFixed(2),+G.S.kg.toFixed(2),G.S.dm,G.S.moves,+G.gl.bite.toFixed(2),+G.gl.d.toFixed(2),+(G.S.px-G.S.bx).toFixed(2)]}",[2,3,3,3,3,3,4,4,5,6][i]);print('  ',r);o=f'/tmp/m2/ff{i}.png';pg.screenshot(path=o,timeout=90000);fs.append(o)
    subprocess.run(['convert',*fs,'+append',f'/tmp/m2/ffr{len(rows)}.png']);rows.append(f'/tmp/m2/ffr{len(rows)}.png');pg.close()
  subprocess.run(['convert',*rows,'-append','-resize','2000x',out]);b.close()
