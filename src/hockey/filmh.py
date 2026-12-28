# film a gesture in the true game view: film.py file out gesture hand
import sys,json,subprocess,os
from playwright.sync_api import sync_playwright
f,out,ges,hand=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]) if len(sys.argv)>4 else 1
step=int(sys.argv[5]) if len(sys.argv)>5 else 3; N=int(sys.argv[6]) if len(sys.argv)>6 else 12
G={ # frame n -> thumb (x in forehand-negative terms, y)
 'drag':"n<20?[-.62,.3]:n<44?[-.62+.92*(n-20)/24,.3-.85*(n-20)/24]:[.3,-.05]",
 'slow':"n<20?[-.6,.25]:n<70?[-.6+.9*(n-20)/50,.25-.75*(n-20)/50]:[.3,-.1]",
 'side':"[Math.sin(n*.09)*.6,0]",
 'shot':"[-.35,.05]",'back':"[.6,.05]",
 'snap':"[(n/16|0)%2?.6:-.6,0]"}[ges]
Y0=.2 if ges in('shot','back') else .44
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/'+f+'#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#call,#vig{display:none!important}')
  pg.evaluate("sd=>{Math.random=()=>(sd=sd*16807%2147483647)/2147483647}",7)
  pg.evaluate(f"G.S.user=true;G.S.hand={hand};G.reset();G.S.hold=true;while(G.S.pz-G.gl.z>9)G.frame(.0167);0")
  start=16 if ges in('drag','slow') else 26 if ges in('shot','back') else 0
  pg.evaluate(os.environ.get('PRE','0'));n=0;fs=[]
  pg.evaluate("()=>{const r=G.R.render;window.R0=()=>{G.R.render=()=>{}};window.R1=()=>{G.R.render=r}}");pg.evaluate("fn=>{window.gf=eval('n=>('+fn+')');window.go=(a,k)=>{R0();for(let i=0;i<k;i++){const[x,y]=gf(a+i);G.S.tx=x*G.S.hand;if(!window.ly||y!==ly){G.S.ty=y;window.ly=y}G.frame(1/60)}R1()}}",G)
  pg.evaluate(f"go(0,{start})");n=start
  if ges in('shot','back'): pg.evaluate('G.shoot(.5);0')
  for i in range(N):
    pg.evaluate(f"go({n},{step})");n+=step
    pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(1e-6);r()}))")
    fn=f'fm_{i:02d}.png';pg.screenshot(path=fn,clip={'x':0,'y':760*Y0,'width':390,'height':760*(1-Y0)});fs.append(fn)
  b.close()
subprocess.run(['montage',*fs,'-tile','6x','-geometry','+3+3',out])
