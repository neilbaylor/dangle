from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  k=0
  for vw,vh in((760,390),):
   pg=b.new_page(viewport={'width':vw,'height':vh},device_scale_factor=1);pg.on('pageerror',lambda e:print('ERR',e))
   pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
   pg.goto('file:///home/claude/hockey/index.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='#ui{display:none!important}')
   for h,gap,off in((-1,4.5,.9),(1,2.0,.9),(1,8,.9),(-1,3,-.0)) if vw<500 else((1,4.5,.9),(-1,2.2,0)):
    pg.evaluate(f"G.S.user=true;G.S.hand={h};G.reset();G.S.hold=true;G.S.tx=.3;while(G.S.pz-G.gl.z>{gap}&&G.S.phase=='skate')G.frame(.0167);G.gl.x=G.S.px>0?0-{off}:{off};G.gl.eye=G.gl.x;G.shoot(.5);let k=0;while(!G.S.sk0&&k++<300){{G.gl.x=G.S.px>0?0-{off}:{off};G.frame(.0167)}};0")
    for n in(10,14,45):
      pg.evaluate(f"()=>new Promise(r=>requestAnimationFrame(()=>{{for(let i=0;i<{n};i++)G.frame(.0167);r()}}))");pg.screenshot(path=f'{"s" if vw<500 else "w"}{k:02d}.png');k+=1
  b.close()
