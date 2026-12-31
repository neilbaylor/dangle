# The device report (prof.js): plays a short visit with #prof, opens the report, copies and closes it; and that without #prof nothing of it is there. proftest.py [ending=prof]
import sys
from test import *
NO="for(const f of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced'])WebGL2RenderingContext.prototype[f]=function(){};"
end=(sys.argv+['prof'])[1] if len(sys.argv)>1 else 'prof'
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  import test
  def go(u):
    c=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True,device_scale_factor=3);pg=c.new_page();pg.set_default_timeout(200000);pg.E=[];pg.F=[];pg.add_init_script(NO)
    pg.on('pageerror',lambda e:pg.E.append(str(e)[:300]));pg.on('console',lambda m:pg.E.append(m.text[:200]) if m.type=='error' else 0);pg.on('request',lambda r:pg.F.append(r.url))
    pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto(u);pg.wait_for_function("window.DANGLE&&DANGLE.at1",polling=100);return pg
  pg=go(U);ok('plain address: no trace',not any('prof' in f for f in pg.F) and pg.evaluate("!DANGLE.prof&&!window.DANGLEPROF&&/native/.test(Element.prototype.animate)&&!document.querySelector('[aria-label*=report]')"),pg.E);pg.context.close()
  pg=go(U+'#'+end);pg.wait_for_timeout(4000)
  pg.touchscreen.tap(195,640);pg.wait_for_timeout(800);ok('button away in play',not pg.is_visible('[aria-label*=report]'));pg.wait_for_function("DANGLE.at()=='wait'",polling=100);pg.wait_for_timeout(2500);pg.screenshot(path='/tmp/m2/prof_wait.png')
  if 'one' not in end:
    tap(pg,'#eV');pg.wait_for_timeout(1500);pg.wait_for_function("DANGLE.at()=='wait'",polling=100);pg.wait_for_timeout(1500)
  pg.tap('[aria-label*=report]');pg.wait_for_selector('#prof textarea');t=pg.input_value('#prof textarea');pg.screenshot(path='/tmp/m2/prof_open.png');print(t);ok('report full',all(k in t for k in('FRAMES','SLOWEST','JUDGED','MEMORY','LOADING','LAST')))
  pg.tap('#prof button:first-child');pg.wait_for_timeout(300);ok('copy answers',pg.inner_text('#prof button:first-child')!='Copy the report',pg.inner_text('#prof button:first-child'))
  a=pg.evaluate("DANGLE.at()");pg.tap('#prof button:last-child');pg.wait_for_timeout(300);ok('closes, game where it was',not pg.query_selector('#prof') and pg.evaluate("DANGLE.at()")==a,a)
  pg.E[:]=[e for e in pg.E if 'js-profiling' not in e]  # (without the header of host/server.js Chrome says no to its sampler: expected here, see whytest.py)
  ok('no errors',not pg.E,pg.E[:4]);print('bad',test.bad);b.close()
