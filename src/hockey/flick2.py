# what flickers as you come in: films consecutive frames of an approach and maps pixels whose brightness jumps back and forth: flick2.py FILE OUT [from m] [frames]
import sys,io
from playwright.sync_api import sync_playwright
import numpy as np
from PIL import Image
f,out=sys.argv[1:3];d0=float(sys.argv[3]) if len(sys.argv)>3 else 11;N=int(sys.argv[4]) if len(sys.argv)>4 else 36
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=2);pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/'+f+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G',timeout=120000);pg.add_style_tag(content='#ui,#call,.bar,#vig,#edge{display:none!important}')
  pg.evaluate("d=>{const {S,gl}=G;let s=7;Math.random=()=>(s=s*16807%2147483647)/2147483647;S.user=true;G.reset();S.hold=true;S.tx=.25;for(let i=0;i<900&&S.pz-gl.z>d;i++)G.step(1/60)}",d0)
  F=[]
  for i in range(N):
    pg.evaluate("i=>{G.S.tx=.25+.2*Math.sin(i*.2);G.step(1/60);G.frame(1e-6)}",i);F.append(np.asarray(Image.open(io.BytesIO(pg.screenshot())).convert('RGB')).astype(np.float32))
  b.close()
A=np.stack(F);L=A.mean(3)
d2=np.abs(L[:-2]-2*L[1:-1]+L[2:])         # back-and-forth change
d1=np.abs(L[1:]-L[:-1])
fl=np.minimum(d2.mean(0),40)
print('whole picture: mean back-and-forth',round(float(d2.mean()),3),' steady change',round(float(d1.mean()),3))
H,W=fl.shape
for name,(y0,y1,x0,x1) in {'crowd/glass':(0,.2,0,1),'boards':(.2,.3,0,1),'net+goalie':(.12,.42,.25,.75),'ice near goalie':(.38,.6,.1,.9),'ice near you':(.6,1,0,1)}.items():
  r=d2[:,int(y0*H):int(y1*H),int(x0*W):int(x1*W)];print(f'{name:16s} mean {r.mean():.3f}  share of pixels jumping >12: {(r>12).mean()*100:.2f}%')
heat=np.clip(fl*8,0,255).astype(np.uint8);img=np.stack([heat,heat//3,np.zeros_like(heat)],2)
Image.fromarray(np.hstack([A[N//2].astype(np.uint8),img,A[-1].astype(np.uint8)])).save(out)
