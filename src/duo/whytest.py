# the "why" part of the device report (prof2.js): stalls are planted during a rush and the report must name each one. Needs host/server.js on 8123 (it sends the header for function names at /?prof).
from playwright.sync_api import sync_playwright
NO="for(const f of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced'])WebGL2RenderingContext.prototype[f]=function(){};"
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);c=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True,device_scale_factor=2);pg=c.new_page();pg.set_default_timeout(120000);E=[];pg.on('pageerror',lambda e:E.append(str(e)));pg.on('console',lambda m:E.append(m.text[:200]) if m.type=='error' else 0);pg.add_init_script(NO)
  pg.goto('http://127.0.0.1:8123/?prof');pg.wait_for_function("window.DANGLE&&DANGLE.at&&DANGLE.at()=='title'&&!document.documentElement.classList.contains('ld')");pg.wait_for_timeout(1500)
  pg.touchscreen.tap(195,690);pg.wait_for_function("DANGLE.at()=='play'");pg.wait_for_timeout(1500)
  pg.evaluate("""async()=>{const spin=n=>{const t=performance.now();while(performance.now()-t<n);},w=n=>new Promise(r=>setTimeout(r,n));
    setTimeout(function plantedTimer(){spin(58)},5);await w(700);
    requestAnimationFrame(()=>{const o=WebGL2RenderingContext.prototype.drawElements;let k=1;WebGL2RenderingContext.prototype.drawElements=function(...a){if(k){k=0;spin(66)}return o.apply(this,a)}});await w(700);
    const d=document.createElement('div');d.style.cssText='position:fixed;top:0;opacity:.01';d.innerHTML='<p>x<b>y</b></p>'.repeat(9000);document.body.append(d);await w(900);d.remove();await w(500)}""")
  t=pg.evaluate("DANGLEPROF.why()");i=t.index('WHICH FUNCTIONS');print(t[:3800]);print('...');print(t[i:i+900])
  for k,q in {'timer named':'plantedTimer' in t,'drawing call':'three.js drawing calls' in t,'layout':'the browser after the frame' in t,'version':'version 0.' in t,'functions':'samples 10 ms apart' in t}.items(): print('ok  ' if q else 'FAIL',k)
  print('errors',E[:3]);b.close()
