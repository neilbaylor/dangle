# the GOAL / SAVE / NO GOAL letters in two builds must be the same picture at every stage of their landing, and land at the same times: letters.py OLD NEW OUT.png
# each build plays a real shot; once every letter is out, all are frozen at the same point of their own bounce and photographed; and the moment each letter starts is read off
import sys,os
from playwright.sync_api import sync_playwright
import numpy as np
from PIL import Image
fs=sys.argv[1:3];out=sys.argv[3]
SHOT={'save':"G.shoot(.5)",'goal':"G.gl.x=-.88;G.gl.v=-1;G.gl.set=0;G.shoot(.8,.84)",'no goal':"G.S.tx=.66;G.S.ov=.42;G.S.hold=true"}
PH=[40,120,200,300,430,900]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);IM={};worst=0
  for k,f in enumerate(fs):
    for kind,js in SHOT.items():
      pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=2);pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
      pg.goto('file://'+os.getcwd()+'/'+f+'#still',wait_until='domcontentloaded');pg.add_style_tag(content='canvas,#vig,#edge,.bar,#ui{visibility:hidden!important}body{background:#567!important}#call.on s{animation-fill-mode:both!important}')
      word=pg.evaluate("""async([js,kind])=>{const {S,gl}=G;const r0=G.R.render;G.R.render=()=>{};let sd=11;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;S.user=true;G.reset();S.hold=true;while(S.pz-gl.z>5)G.frame(1/60);(0,eval)(js);
        const e=document.getElementById('call');let n=0;while(!e.classList.contains('on')&&n++<200){if(kind=='goal'&&n<22)gl.x=-.88;await new Promise(r=>requestAnimationFrame(r));G.frame(1/60)}
        await new Promise(r=>setTimeout(r,700));return e.firstChild?.getAttribute('aria-label')+' / '+e.lastChild.textContent}""",[js,kind])
      # when each letter starts, counted from the first
      st=pg.evaluate("""()=>{const A=document.getAnimations().filter(a=>a.animationName=='slam');const t=A.map(a=>[+getComputedStyle(a.effect.target).getPropertyValue('--i'),a.startTime+a.effect.getComputedTiming().delay]);const t0=Math.min(...t.map(x=>x[1]));return t.map(x=>[x[0],x[1]-t0])}""")
      dev=max(abs(t-i*55) for i,t in st) if st else -1;worst=max(worst,dev)
      print(f,kind.ljust(8),word.ljust(22),'letters',len(st)/3,' furthest any letter starts from its 55 ms slot:',round(dev,1),'ms')
      for ph in PH:
        pg.evaluate("""([ph])=>{for(const a of document.getAnimations()){a.pause();const d=a.effect.getComputedTiming().delay;a.currentTime=a.animationName=='slam'?d+Math.min(ph,420):a.animationName=='pump'?(ph>=900?d+125:0):ph>=300?1e4:0}}""",[ph])
        pg.wait_for_timeout(120);IM[(k,kind,ph)]=np.asarray(Image.open(__import__('io').BytesIO(pg.screenshot(clip={'x':0,'y':40,'width':390,'height':300}))).convert('RGB')).astype(int)
      pg.close()
  b.close()
rows=[]
for kind in SHOT:
  for ph in PH:
    a,c=IM[(0,kind,ph)],IM[(1,kind,ph)];d=abs(a-c).max(2);print(kind.ljust(8),f'{ph:4d} ms into each bounce: pixels that differ {int((d>0).sum())}  most {d.max()}')
  rows.append(np.hstack([np.hstack([IM[(0,kind,ph)],IM[(1,kind,ph)]]) for ph in PH[1:5]]))
Image.fromarray(np.vstack(rows).astype('uint8')).resize((rows[0].shape[1]//2,rows[0].shape[0]*3//2)).save(out)
