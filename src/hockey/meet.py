from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  s=open('index.html').read().replace("window.G={S,","window.G={poseGear,S,");open('dbgj.html','w').write(s)
  pg=b.new_page(viewport={'width':390,'height':760});pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/dbgj.html#still',wait_until='domcontentloaded')
  print(pg.evaluate("""()=>{const {S,gl}=G;S.user=true;let st={},n={};for(let r=0;r<10;r++){G.reset();S.hold=true;for(let i=0;i<500&&S.phase=='skate';i++){const u=S.t*(2.4+r*.4);S.tx=Math.sin(u)*.6;S.ty=0;G.step(1/60);G.poseGear(1/60);const k=S.dm+(S.free?'-free':'-touch'),e=S.vo;(st[k]??=[]).push(Math.abs(e))}}
   const o={};for(const k in st){const a=st[k].sort((x,y)=>x-y);o[k]={frames:a.length,medianGapCm:+(a[a.length>>1]*100).toFixed(1),p90:+(a[a.length*.9|0]*100).toFixed(1)}}return JSON.stringify(o)}"""))
  b.close()
