# What the two rinks hold and whether the one out of sight is really still: mem.py OUT_DIR...   Bytes of pictures, points, picture buffers per rink (from the GL calls), and GL calls / frames / timers of the resting one over 3 s, at home and in a rush, then the same after a switch.
import sys,functools,threading,http.server
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a):pass
INIT="""(()=>{const P=WebGL2RenderingContext.prototype;window.CX=[];const st=g=>{let s=CX.find(x=>x.g==g);if(!s)CX.push(s={g,calls:0,draws:0,tex:new Map(),buf:new Map(),rb:new Map(),b:{},rbb:null});return s};
 const T={6408:4,33321:1,35905:3,35907:4,33190:4,33189:2,35056:4,34836:16,34842:8,32856:4,34843:6,33323:2,32849:3,36012:4,33191:4};
 const wrap=(n,f)=>{const o=P[n];if(!o)return;P[n]=function(...a){const s=st(this);s.calls++;f&&f.call(this,s,a);if(/^draw/.test(n)){s.draws++;return}return o.apply(this,a)}};
 const tb=(s,g,t)=>g.getParameter(t==3553?32873:t==34067?34068:t==35866?35869:32874);
 for(const n of ['texStorage2D'])wrap(n,function(s,[t,l,f,w,h]){let b=0;for(let i=0;i<l;i++)b+=Math.max(1,w>>i)*Math.max(1,h>>i);s.tex.set(tb(s,this,t),[w,h,l,b*(T[f]||4)*(t==34067?6:1)])});
 wrap('texImage2D',function(s,a){if(a.length>=8){const [t,l,f,w,h]=a;if(!l)s.tex.set(tb(s,this,t),[w,h,1,w*h*(T[f]||4)])}});wrap('deleteTexture',function(s,[t]){s.tex.delete(t)});
 wrap('bindBuffer',function(s,[t,b]){s.b[t]=b});wrap('bufferData',function(s,[t,d]){s.buf.set(s.b[t]??t,typeof d=='number'?d:d?.byteLength||0)});wrap('deleteBuffer',function(s,[b]){s.buf.delete(b)});
 wrap('bindRenderbuffer',function(s,[t,b]){s.rbb=b});wrap('renderbufferStorage',function(s,[t,f,w,h]){s.rb.set(s.rbb,w*h*(T[f]||4))});wrap('renderbufferStorageMultisample',function(s,[t,n,f,w,h]){s.rb.set(s.rbb,w*h*n*(T[f]||4))});wrap('deleteRenderbuffer',function(s,[b]){s.rb.delete(b)});
 for(const n of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced','clear','useProgram','bindTexture','uniformMatrix4fv','bindFramebuffer','bufferSubData','texSubImage2D'])wrap(n);
 window.MEM=()=>CX.map(s=>{const m=x=>+(x/1048576).toFixed(1),S=v=>[...v].reduce((a,b)=>a+b,0),c=s.g.canvas,ms=s.g.getContextAttributes().antialias?4:1,px=s.g.drawingBufferWidth*s.g.drawingBufferHeight;return {era:c.closest('.look')?.dataset.era,canvas:s.g.drawingBufferWidth+'x'+s.g.drawingBufferHeight,['canvas MB (2 colour + '+ms+'x colour and depth)']:m(px*4*2+(ms>1?px*8*ms:px*4)),'pictures MB':m(S([...s.tex.values()].map(x=>x[3]))),n:s.tex.size,big:[...s.tex.values()].sort((a,b)=>b[3]-a[3]).slice(0,7).map(x=>x[0]+'x'+x[1]+(x[2]>1?'m':'')+' '+m(x[3])).join(', '),'points MB':m(S(s.buf.values())),'other buffers MB':m(S(s.rb.values())),calls:s.calls}})})()"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--enable-precise-memory-info'])
  for f in sys.argv[1:]:
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=f));threading.Thread(target=srv.serve_forever,daemon=True).start();print('=====',f)
    c=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True,device_scale_factor=3);pg=c.new_page();pg.set_default_timeout(200000);pg.on('pageerror',lambda e:print('ERR',e));pg.add_init_script(INIT)
    pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'));pg.goto(f'http://127.0.0.1:{srv.server_port}/')
    pg.wait_for_function("window.DANGLE&&DANGLE.at1&&DANGLE.at2",polling=200);pg.wait_for_timeout(3500)
    def show(t):
      a=pg.evaluate("MEM().map(x=>x.calls)");an=pg.evaluate("document.getAnimations().filter(a=>a.playState=='running'&&a.effect?.target?.closest('.look:not([data-on])')).length");pg.wait_for_timeout(3000);z=pg.evaluate('MEM()')
      print(t,' script heap',round(pg.evaluate("performance.memory.usedJSHeapSize")/1048576),'MB, animations in the hidden look',an)
      for x,y in zip(a,z):n=y.pop('calls');print('  ',n-x,'GL calls in 3 s',y)
    show('home');pg.touchscreen.tap(195,640);pg.wait_for_function("DANGLE.at()=='wait'",polling=100);pg.wait_for_timeout(500);show('between shots');pg.tap('.look[data-on] #eV');pg.wait_for_timeout(1500);show('after the switch');c.close()
  b.close()
