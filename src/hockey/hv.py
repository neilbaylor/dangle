# contact sheet of the arms in the true game view: hv.py file out [hand] [scale]. Prints [wrist bend, elbow angle] for the top and the low arm
import sys,subprocess,os
from playwright.sync_api import sync_playwright
f,out=sys.argv[1],sys.argv[2];hand=int(sys.argv[3]) if len(sys.argv)>3 else 1;sc=float(sys.argv[4]) if len(sys.argv)>4 else 1.4
P=[('mid',0,0,0),('forehand',-.6,.1,0),('backhand',.6,.1,0),('wide close',.55,-.4,0),('toe drag',.3,-.5,0),('shot load',-.35,.05,5),('shot',-.35,.05,16),('shot end',-.35,.05,40),('bh load',.6,.05,5),('bh shot',.6,.05,16),('bh end',.6,.05,44),('far',-.1,.45,0)]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  s=open(f).read().replace('window.G={S,','window.G={gTop,gLow,S,');open('dbgh.html','w').write(s)
  pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=sc);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda q:q.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/dbgh.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#call,#vig{display:none!important}')
  pg.evaluate("window.F=G.R.render;window.stp=(n)=>{const r=G.R.render;G.R.render=()=>{};for(let i=0;i<n;i++)G.frame(1/60);G.R.render=r}")
  pg.evaluate(os.environ.get("PRE","0"));fs=[]
  for c,(nm,x,y,sh) in enumerate(P):
    pg.evaluate(f"()=>{{const S=G.S;let sd=7;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;S.user=true;S.hand={hand};G.reset();S.hold=true;S.tx=0;S.ty=0;stp(50);if({int(nm=='toe drag')}){{S.tx=-.6*{hand};S.ty=.3;stp(20);for(let i=0;i<24;i++){{const k=i/24;S.tx=(-.6+.9*k)*{hand};S.ty=.3-.85*k;stp(1)}}}}else{{S.tx={x*hand};S.ty={y};stp(28)}}if({sh}){{G.shoot(.5);stp({sh})}}}}")
    pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(1e-6);r()}))");fn=f'hv_{c:02d}.png';y0=150 if sh else 330
    pg.screenshot(path=fn,clip={'x':0,'y':y0,'width':390,'height':760-y0 if not sh else 610});fs+=['-label',nm,fn]
    a=pg.evaluate("()=>G.gTop.arm?[G.gTop,G.gLow].map(o=>{const[s,e,j,x]=o.arm,f=e.clone().sub(j);return[f.angleTo(x)*57.3|0,s.clone().sub(e).angleTo(f.clone().negate())*57.3|0]}):null")
    if a:print(nm.ljust(11),a)
  b.close()
subprocess.run(['montage',*fs,'-tile','6x','-geometry','+3+3',out])
