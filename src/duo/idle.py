# the look that isn't showing must cost nothing: frame callbacks and draws of each canvas over 3 s, with both looks loaded
from test import *
from playwright.sync_api import sync_playwright
I="""{const o=requestAnimationFrame;window.N={raf:0};window.requestAnimationFrame=f=>o(t=>{N.raf++;f(t)});for(const k of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced','bufferSubData','clear']){const P=WebGL2RenderingContext.prototype,q=P[k];P[k]=function(...a){const e=this.canvas.closest('.look')?.dataset.era;N[e]=(N[e]||0)+1;return q.apply(this,a)}}}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=page(b,init=I);two(pg);pg.wait_for_timeout(1500)
  J="()=>{N.raf=0;N.modern=N.vintage=0;return new Promise(r=>setTimeout(()=>r(JSON.stringify(N)),3000))}"
  print('modern showing',pg.evaluate(J));tap(pg,'#eV');to(pg,'vintage');pg.wait_for_timeout(500);print('vintage showing',pg.evaluate(J));b.close()
import os;os._exit(0)
