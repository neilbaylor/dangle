# every picture and list of points handed to the graphics chip after loading, and at which frame: uploads.py FILE  (after the opening there should be none)
import sys
from playwright.sync_api import sync_playwright
f=sys.argv[1];H='/home/claude/hockey/'
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path=H+'node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto('file://'+H+f+'#still',wait_until='domcontentloaded')
  print(pg.evaluate("""()=>{const out=[];let lab='rehearsal';const g=G.R.getContext();
   for(const n of ['texSubImage2D','texImage2D','generateMipmap','texStorage2D','bufferData','compileShader','linkProgram']){const o=g[n].bind(g);g[n]=(...a)=>{const s=a.find(x=>x&&x.width);const t0=performance.now();const r=o(...a);out.push(lab+' '+n+' '+(s?s.width+'x'+s.height:(n=='bufferData'?(a[1].byteLength||a[1]):''))+' '+(performance.now()-t0).toFixed(2)+'ms');return r}}
   if(G.rehearsal)for(const _ of G.rehearsal());lab='first whole frame';G.frame(1e-5);
   const S=G.S;for(let i=0;i<20;i++){lab='title'+i;G.frame(1/60)}
   for(let r=0;r<3;r++){S.user=true;lab='rush'+r+' reset';G.reset();S.hold=true;let i=0;while(S.pz-G.gl.z>6){lab='rush'+r+' skate'+i;S.tx=Math.sin(i++*.13)*.55;G.frame(1/60)}lab='rush'+r+' shoot';if(r==1){G.gl.x=-.88;G.gl.v=-1;G.gl.set=0}G.shoot(.75,r==1?.84:0);for(let i=0;i<150;i++){if(r==1&&i<20)G.gl.x=-.88;lab='rush'+r+' after'+i+' '+S.phase;G.frame(1/60)}}
   return out.join('\\n')}"""))
  b.close()
