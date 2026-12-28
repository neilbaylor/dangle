# Is anything left to do the first time an effect is used? firstuse.py [OUT_DIR]: after the opening screen is up, a visit of eight rushes over both looks and hands (dekes high to the corners: saves, goals, bottle, lamp, letters, bites).
#  Lists every shader built, picture handed over and point buffer made AFTER loading, and for each effect the longest frame script around its first use against its later ones (DANGLE.prof is not needed: the frames are timed from outside).
import sys
from test import *
import test,functools,threading,http.server
O=(sys.argv+['/home/claude/duo/out'])[1] if len(sys.argv)>1 else '/home/claude/duo/out'
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=O));threading.Thread(target=srv.serve_forever,daemon=True).start()
IN="""(()=>{const P=WebGL2RenderingContext.prototype;for(const f of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced'])P[f]=function(){};
 window.LATE=[];window.EV=[];window.FR=[];for(const f of ['linkProgram','compileShader','texStorage2D','texImage2D','bufferData','createTexture','renderbufferStorageMultisample','renderbufferStorage']){const o=P[f];P[f]=function(...a){if(window.DANGLE?.at1)LATE.push([Math.round(performance.now()),f,this.canvas.closest('.look')?.dataset.era,f=='bufferData'?(a[1]?.byteLength??a[1]):f.startsWith('render')?a.slice(-2).join('x'):a[3]+'x'+a[4]]);return o.apply(this,a)}}
 const ra=window.requestAnimationFrame.bind(window);window.requestAnimationFrame=f=>ra(t=>{const a=performance.now();f(t);const d=performance.now()-a;if(d>1)FR.push([a,d])});
 const an=Element.prototype.animate;Element.prototype.animate=function(...a){const n=this.id||this.getAttribute('class')||this.parentElement?.id+' '+this.tagName;EV.push([performance.now(),n=='sk'?'bite glints':n=='ring'?'look switch':n=='H1'||/H1/.test(n)?'title flight':'moves '+n]);return an.apply(this,a)};
 let pv={};new MutationObserver(L=>{for(const {target:e} of L){if(!e.closest?.('.look'))continue;const c=e.getAttribute('class')||'';if(e.id=='call'&&/\\bon\\b/.test(c)&&!/\\bon\\b/.test(pv.call||''))EV.push([performance.now(),'letters '+(/goal/.test(c)?'goal':'save')]);if(e.id=='call')pv.call=c;if(e.id=='score'&&/hit/.test(c)&&!/hit/.test(pv.score||''))EV.push([performance.now(),'goal lamp']);if(e.id=='score')pv.score=c}}).observe(document,{subtree:true,attributes:true,attributeFilter:['class']})})()"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);c=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True,device_scale_factor=3);pg=c.new_page();pg.set_default_timeout(200000);pg.add_init_script(IN);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto(f'http://127.0.0.1:{srv.server_port}/');pg.wait_for_function("window.DANGLE&&DANGLE.at1&&DANGLE.at2",polling=100);pg.wait_for_timeout(3000)
  s=c.new_cdp_session(pg);T=lambda k,x=0,y=0:s.send('Input.dispatchTouchEvent',{'type':k,'touchPoints':[] if k=='touchEnd' else [{'x':x,'y':y}]})
  def rush(i):
    pg.wait_for_function("DANGLE.at()=='play'&&!(DANGLE.eye()[9]>0)",polling=50);d=1 if i%2 else -1;T('touchStart',195,600)
    while pg.evaluate("DANGLE.at()=='play'&&DANGLE.eye()[8]>7"):T('touchMove',195+50*d,600);pg.wait_for_timeout(60)
    T('touchMove',195-90*d,600);pg.wait_for_timeout(200);T('touchMove',195+90*d,600);pg.wait_for_timeout(190)
    for k in range(1,5):T('touchMove',195+90*d+k*14*d,600-k*55)
    T('touchEnd');pg.wait_for_function("DANGLE.at()=='wait'",polling=100);pg.wait_for_timeout(2500)
  pg.touchscreen.tap(195,640);rush(0)
  for i in range(1,8):
    if i==4:tap(pg,'#eV')
    elif i==6:tap(pg,'#hR')
    else:pg.touchscreen.tap(195,330)
    rush(i)
  L=pg.evaluate('LATE');print('made after loading:',len(L));[print('  ',x) for x in L[:30]]
  E=pg.evaluate('EV');F=pg.evaluate('FR');K={}
  med=sorted(d for _,d in F)[len(F)//2];print('frame script, middle',round(med,1),'ms')
  for t,n in E:
    if K.get(n) and t-K[n][-1][0]<800:continue
    K.setdefault(n,[]).append((t,max([d for a,d in F if t-60<a<t+500] or [0])))
  for n,v in sorted(K.items()):print('  ',n.ljust(22),'longest frame script in the half second: first',f'{v[0][1]:.1f}','later',' '.join(f'{x[1]:.1f}' for x in v[1:]))
  b.close()
