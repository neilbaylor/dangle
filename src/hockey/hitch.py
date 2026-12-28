import sys,re
from playwright.sync_api import sync_playwright
f=sys.argv[1] if len(sys.argv)>1 else 'index.html'
s=re.sub(r'if ?\(/#still/\.test\(location\.hash\)\)','window.G={S,gl,shoot,reset,R,far};if(/#still/.test(location.hash))',open(f).read(),count=1);open('dbgh.html','w').write(s)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--js-flags=--expose-gc'])
  pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=2);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.add_init_script("""const o=requestAnimationFrame;window.LOG=[];let last=0;window.requestAnimationFrame=f=>o(t=>{const a=performance.now();f(t);const c=performance.now()-a;LOG.push([t-last,c,window.G?G.S.phase+(G.S.wait?'/wait':''):'',window.G?G.S.t:0]);last=t})""")
  pg.goto('file:///home/claude/hockey/dbgh.html',wait_until='domcontentloaded');pg.wait_for_timeout(1500)
  pg.evaluate("()=>{const g=G.R.getContext();g.drawElements=g.drawElementsInstanced=g.drawArrays=()=>{};LOG.length=0}")
  for k in range(5):
    pg.mouse.move(180,480);pg.mouse.down();
    for i in range(16):pg.mouse.move(180+(-1)**i*70,470,steps=4);pg.wait_for_timeout(60)
    pg.evaluate("()=>new Promise(r=>{const w=()=>G.S.pz<17||G.S.phase!='skate'?r():setTimeout(w,20);w()})");
    if k%2:pg.evaluate("G.gl.bite=.7;G.gl.bt=.1;G.gl.dir=-1;G.gl.x=-.8")
    pg.evaluate("G.shoot(.8)");pg.mouse.up();pg.wait_for_timeout(3000)
  print(pg.evaluate("""()=>{const L=LOG.slice(5),c=L.map(x=>x[1]).sort((a,b)=>a-b),g=L.map(x=>x[0]).sort((a,b)=>a-b);const q=(a,p)=>a[a.length*p|0].toFixed(1);return ['frames '+L.length,'script ms: median '+q(c,.5)+' p95 '+q(c,.95)+' p99 '+q(c,.99)+' max '+c[c.length-1].toFixed(1),'gap ms: median '+q(g,.5)+' p95 '+q(g,.95)+' p99 '+q(g,.99)+' max '+g[g.length-1].toFixed(1),'worst: '+L.map((x,i)=>[...x,i]).sort((a,b)=>b[0]-a[0]).slice(0,10).map(x=>x[0].toFixed(0)+'ms gap/'+x[1].toFixed(1)+' script @'+x[2]+' '+x[3].toFixed(2)+'#'+x[4]).join(' | ')].join('\\n')}"""))
  b.close()
