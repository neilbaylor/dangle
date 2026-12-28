# films a shot off the post, the bar, the side of the net and over it, in the phone view: ironfilm.py FILE OUT [hand]
import sys,subprocess
from playwright.sync_api import sync_playwright
f,out=sys.argv[1:3];hand=int(sys.argv[3]) if len(sys.argv)>3 else 1
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);rows=[]
  for k in (sys.argv[4].split(',') if len(sys.argv)>4 else ('post','postin','bar','barin','side','high')):
    pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=1);pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file:///home/claude/'+f+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G',timeout=120000);pg.evaluate("window.requestAnimationFrame=()=>0")
    print(k,pg.evaluate("""([hand,k])=>{let s=11;Math.random=()=>(s=s*16807%2147483647)/2147483647;const {S,gl,IRON}=G;S.user=true;S.hand=hand;G.reset();S.hold=true;for(let i=0;i<900&&S.pz-gl.z>7;i++){S.tx=.1;G.frame(1/60)}IRON.force=k;G.shoot(k[0]=='b'||k=='high'?.95:.4,-.75*hand);IRON.force='';return [S.phase,S.shot.iron,S.shot.nx.toFixed(2),S.shot.b.y.toFixed(2),S.shot.T.toFixed(2)]}""",[hand,k]));fs=[]
    for i in range(7):
      r=pg.evaluate("n=>{for(let i=0;i<n;i++)G.frame(1/60);return [G.S.phase,+G.S.px.toFixed(2),+G.S.py.toFixed(2),+G.S.pz.toFixed(2),document.getElementById('call').textContent]}",[19,4,5,7,9,14,40][i]);print('  ',r);o=f'/tmp/m2/if{i}.png';pg.screenshot(path=o,timeout=90000);fs.append(o)
    subprocess.run(['convert',*fs,'+append',f'/tmp/m2/ifr{len(rows)}.png']);rows.append(f'/tmp/m2/ifr{len(rows)}.png');pg.close()
  subprocess.run(['convert',*rows,'-append','-resize','1900x',out]);b.close()
