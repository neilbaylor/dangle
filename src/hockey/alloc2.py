import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--js-flags=--expose-gc','--enable-precise-memory-info']);pg=b.new_page(viewport={'width':390,'height':760})
  s=open(sys.argv[1]).read().replace("window.G={S,","window.G={poseGear,poseCam,poseGoalie,scene,cam,S,");open('dbga.html','w').write(s)
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/dbga.html#still',wait_until='domcontentloaded')
  print(pg.evaluate("""async()=>{const {S}=G,g=G.R.getContext();for(const n of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced','clear'])g[n]=()=>{};S.user=true;
   const o={};const M=(k,f,n)=>{gc();const a=performance.memory.usedJSHeapSize;for(let i=0;i<n;i++)f(i);o[k]=((performance.memory.usedJSHeapSize-a)/n/1024).toFixed(1)};
   for(let r=0;r<12;r++){G.reset();S.hold=true;while(S.phase=='skate'&&S.pz-G.gl.z>4){S.tx=Math.sin(S.t*8)*.5;G.frame(1/60)}G.shoot(.6);for(let i=0;i<80;i++)G.frame(1/60);await new Promise(r=>setTimeout(r,30))}
   G.reset();S.hold=true;for(let i=0;i<50;i++)G.frame(1/60);
   M('step skate',i=>{S.tx=Math.sin(i*.13)*.5;G.step(1/60)},50);M('gear',()=>G.poseGear(1/60),50);M('cam',()=>G.poseCam(),50);M('goalie',()=>G.poseGoalie(S.t),50);M('render',()=>G.R.render(G.scene,G.cam),50);M('frame',()=>G.frame(1/600),50);
   while(S.phase=='skate'&&S.pz-G.gl.z>4)G.frame(1/60);G.shoot(.6);for(let i=0;i<3;i++)G.step(1/60);M('step shot',()=>G.step(1/600),20);for(let i=0;i<20;i++)G.step(1/60);M('step stop',()=>G.step(1/60),25);return JSON.stringify(o)}"""));b.close()
