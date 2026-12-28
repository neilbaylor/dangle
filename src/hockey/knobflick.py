# knobflick.py FILE...: does the butt end flicker? A slow side to side on the forehand (where the knob shows), 60 whole frames at phone size, a square round the knob cut out of each and followed.
# A pixel that jumps out and straight back between three frames running (more than 60 of 255 both ways) is a flicker. Prints how many a frame on average, and the worst frame; also for a square on the low glove, for comparison.
import sys,os,io
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.abspath(__file__))
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in sys.argv[1:]:
    src=os.path.abspath(f);dn=f'{os.path.dirname(src)}/dbgkf{os.getpid()}.html';open(dn,'w').write(open(src).read().replace('window.G={S,','window.G={cam,T,gTop,gLow,S,'))
    try:
      pg=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2);pg.set_default_timeout(280000)
      pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'));pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
      pg.goto('file://'+dn+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G',timeout=200000);pg.add_style_tag(content='#ui,#call,.bar,#vig,#edge,.hud,#hint{display:none!important}')
      pg.evaluate("()=>{const {S}=G;let sd=5;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;S.user=true;S.hand=1;G.reset();S.ts=1;S.hold=true;window.R0=G.R.render;G.R.render=()=>{};for(let n=0;n<70;n++){S.tx=-.5;S.ty=0;G.frame(1/60)}G.R.render=R0}")
      A={'knob':[],'low glove':[]}
      for n in range(60):
        q=pg.evaluate("n=>{const {S,cam,gTop,gLow,T}=G;S.tx=-.5-.12*Math.sin(n*.105);S.ty=0;G.frame(1/60);return [gTop,gLow].map((g,i)=>{const v=new T.Vector3(i?0:.045,i?0:.06,0).applyMatrix4(g.h.matrixWorld.copy(g.h.parent.matrixWorld).multiply(g.h.matrix)).project(cam);return [(v.x+1)*390,(1-v.y)*844]})}",n)
        im=np.asarray(Image.open(io.BytesIO(pg.screenshot())).convert('L')).astype(int);im=np.pad(im,130)
        for k,(x,y) in zip(A,q):x=int(round(x))+130;y=int(round(y))+130;A[k].append(im[y-70:y+70,x-70:x+70])
      for k,L in A.items():
        G=[t for t in zip(L,L[1:],L[2:]) if all(a.shape==(140,140) and (a[:,0]>0).any() and (a[:,-1]>0).any() and (a[-1]>0).any() for a in t)]
        F=[int((((b_-a)*(b_-c)>0)&(abs(b_-a)>60)&(abs(b_-c)>60)).sum()) for a,b_,c in G];print(f"{f}: {k}: {np.mean(F):.1f} pixels a frame, worst {max(F)} (of 19600, {len(G)} frames, median {np.median(F):.0f})")
        Image.fromarray(np.concatenate([a for a in L if a.shape==(140,140)][::6],1).astype('uint8')).save(f'/tmp/m2/kf_{os.path.basename(f)}_{k[:3]}.png')
      pg.close()
    finally:os.remove(dn)
  b.close()
