# real goals and saves in the joined page: the counter follows, plays its goal, and what that costs to paint. countertest.py
from test import *
import json
def hook(r):
  s=open('/home/claude/duo/out/'+r.request.url.split('/',3)[3].split('?')[0]).read();k="  function reset() {";assert s.count(k)==1
  r.fulfill(body=s.replace(k,"  root.FIN=(g)=>{S.user=true;S.shots++;finish(g?'goal':'save','x','#fff')};\n"+k),content_type='text/javascript')
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for e in('modern','vintage'):
    c=b.new_context(viewport=dict(width=390,height=760),has_touch=True,is_mobile=True,device_scale_factor=3);pg=c.new_page();pg.set_default_timeout(120000);E=[];pg.on('pageerror',lambda x:E.append(str(x)[:300]))
    pg.add_init_script(f"localStorage.setItem('dangle-era','{e}');localStorage.setItem('dangle-two','2,'+Date.now())");pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'));pg.route('**/game.js',hook)
    req=[];pg.on('request',lambda r:req.append(r.url.split('/')[-1]))
    pg.goto(U);pg.wait_for_function("DANGLE.now&&DANGLE.now()&&document.querySelector('.lx')");ok(e+' no test drawings fetched','lamps.js' not in req);pg.touchscreen.tap(195,570);pg.wait_for_function("DANGLE.at()=='play'");pg.wait_for_timeout(800)
    pg.touchscreen.tap(330,45);pg.wait_for_timeout(200);ok('tap on it does nothing',not q(pg,'.lx',"e.classList.contains('go')"))
    J="()=>{const r=document.querySelector('.look[data-on]'),x=r.querySelector('.lx');return [x.dataset.k,x.querySelector('.xn').textContent,x.className,x.style.getPropertyValue('--h'),[...x.querySelectorAll('.b')].map(b=>b.getAttribute('class').split(' ').slice(2).join('/')).join(' ')]}"
    for g in(1,1,0,1):
      pg.evaluate("g=>document.querySelector('.look[data-on]').FIN(g)",g);pg.wait_for_timeout(100);print(g,pg.evaluate(J));pg.wait_for_timeout(1500)
    pg.wait_for_timeout(5600);ok('animation put away afterwards',not q(pg,'.lx',"e.classList.contains('go')"))
    # cost: the game's own drawing stopped, only the counter moving
    pg.evaluate("window.requestAnimationFrame=()=>0");pg.wait_for_timeout(400);cd=c.new_cdp_session(pg)
    def cost(go):
      ev=[];h=lambda m:ev.extend(m['value']);cd.on('Tracing.dataCollected',h);cd.send('Tracing.start',{'categories':'devtools.timeline,disabled-by-default-devtools.timeline','transferMode':'ReportEvents'})
      if go: pg.evaluate("document.querySelector('.look[data-on]').FIN(1)")
      pg.wait_for_timeout(4000);done=[];cd.once('Tracing.tracingComplete',lambda m:done.append(1));cd.send('Tracing.end')
      while not done: pg.wait_for_timeout(50)
      cd.remove_listener('Tracing.dataCollected',h);o={}
      for v in ev:
        if v.get('ph')=='X' and v['name'] in('Paint','UpdateLayoutTree','PrePaint','Layerize','Commit','RasterTask','Layout'): o.setdefault(v['name'],[]).append(v['dur']/1000)
      return {k:(len(v),round(sum(v),1),round(max(v),2)) for k,v in o.items()}
    print('goal (times, total ms, worst ms)',cost(True));print(E);c.close()
  b.close();print('bad',bad)
