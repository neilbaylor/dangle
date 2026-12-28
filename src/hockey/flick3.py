# consecutive frames of the goalie as you come in, magnified, to look for shimmer: flick3.py FILE OUT DIST
import sys,io
from playwright.sync_api import sync_playwright
from PIL import Image
f,out,d0=sys.argv[1],sys.argv[2],float(sys.argv[3])
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=3);pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/'+f+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G',timeout=120000);pg.add_style_tag(content='#ui,#call,.bar,#vig,#edge{display:none!important}')
  pg.evaluate("d=>{const {S,gl}=G;let s=7;Math.random=()=>(s=s*16807%2147483647)/2147483647;S.user=true;G.reset();S.hold=true;S.tx=.2;for(let i=0;i<900&&S.pz-gl.z>d;i++)G.step(1/60)}",d0)
  F=[]
  for i in range(8):
    pg.evaluate("()=>{G.step(1/60);G.frame(1e-6)}");im=Image.open(io.BytesIO(pg.screenshot())).convert('RGB');W,H=im.size
    F.append(im.crop((int(W*.3),int(H*.16),int(W*.7),int(H*.42))))
  b.close()
w,h=F[0].size;S=Image.new('RGB',(w*4,h*2))
for i,im in enumerate(F): S.paste(im,((i%4)*w,(i//4)*h))
S.save(out)
