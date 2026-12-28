# What the page asks of the compositor while nothing changes screen: layers.py OUT_DIR...   At home, in a rush, between shots (after a save, after a goal):
#  animations running, style recalcs / layouts / paints over 1.5 s, and the layers over the rink with their size and why they are layers.
import sys,json,functools,threading,http.server
from playwright.sync_api import sync_playwright
V='-v' in sys.argv;fs=[x for x in sys.argv[1:] if x[0]!='-']
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a):pass
NO="for(const C of [WebGL2RenderingContext,WebGLRenderingContext])for(const f of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced'])C.prototype[f]=function(){};"
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in fs:
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=f));threading.Thread(target=srv.serve_forever,daemon=True).start();print('=====',f)
    c=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True,device_scale_factor=3);pg=c.new_page();pg.set_default_timeout(200000);pg.on('pageerror',lambda e:print('ERR',e));pg.add_init_script(NO)
    pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto(f'http://127.0.0.1:{srv.server_port}/')
    s=c.new_cdp_session(pg);L=[];s.on('LayerTree.layerTreeDidChange',lambda e:L.append(e.get('layers')) if e.get('layers') else 0);s.send('DOM.enable');s.send('DOM.getDocument',{'depth':-1});s.send('LayerTree.enable');s.send('Performance.enable')
    M=lambda:{m['name']:m['value'] for m in s.send('Performance.getMetrics')['metrics']}
    def look(tag,ms=1500):
      a=M();n0=pg.evaluate("()=>{window.__n=0;(function f(){window.__n++;window.__r=requestAnimationFrame(f)})()}");pg.wait_for_timeout(ms);n=pg.evaluate("()=>{cancelAnimationFrame(__r);return __n}");z=M()
      an=pg.evaluate("()=>document.getAnimations().map(a=>[a.playState,a.animationName||a.transitionProperty||'waapi',(a.effect?.target?.id||a.effect?.target?.getAttribute('class')||a.effect?.target?.tagName)+(a.effect?.pseudoElement||''),!!a.effect?.target?.closest('.look:not([data-on])')])")
      run=[x for x in an if x[0]=='running'];l=L[-1] if L else [];dr=[x for x in l if x.get('drawsContent')];mem=sum(x['width']*x['height']*36 for x in dr)/1e6
      print(f"{tag:12s} frames {n:3d}  recalcs {z['RecalcStyleCount']-a['RecalcStyleCount']:.0f} layouts {z['LayoutCount']-a['LayoutCount']:.0f} style {1000*(z['RecalcStyleDuration']-a['RecalcStyleDuration']):.1f} ms layout {1000*(z['LayoutDuration']-a['LayoutDuration']):.1f} ms script {1000*(z['ScriptDuration']-a['ScriptDuration'])/max(1,n):.2f} ms/frame task {1000*(z['TaskDuration']-a['TaskDuration'])/max(1,n):.2f} ms/frame | animations running {len(run)} of {len(an)}: {sorted({x[1]+'@'+str(x[2]) for x in run})[:14]} | layers {len(dr)} drawing, {mem:.1f} MB at 3x")
      if V:
        for x in sorted(dr,key=lambda x:-x['width']*x['height'])[:26]:
          try:r=s.send('LayerTree.compositingReasons',{'layerId':x['layerId']});r=r.get('compositingReasonIds')
          except Exception as e:r='?'
          nm='?'
          if x.get('backendNodeId'):
            try:o=s.send('DOM.describeNode',{'backendNodeId':x['backendNodeId']})['node'];nm=o['nodeName']+' '+' '.join(o.get('attributes',[]))[:60]
            except Exception:pass
          print('      ',f"{x['width']:.0f}x{x['height']:.0f}",f"paints {x['paintCount']}",r,nm)
    pg.wait_for_function("window.DANGLE&&DANGLE.at1&&DANGLE.at2",polling=200);pg.wait_for_timeout(4500);look('home')
    pg.touchscreen.tap(195,640);pg.wait_for_timeout(1500);look('rush',1200)
    pg.wait_for_function("DANGLE.at()=='wait'",polling=100);pg.wait_for_timeout(1500);look('between');pg.wait_for_timeout(4500);look('later')
    pg.touchscreen.tap(195,330);pg.wait_for_timeout(1500);look('rush 2',1200)
    c.close()
  b.close()
