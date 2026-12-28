# the pictures on the left/right switch: your own gloves and stick in each look, from the game. Run again if gloves, stick or ice change: python3 handpics.py
import io,os
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # the folder that holds hockey/, classic/ and duo/: always its own neighbours
from playwright.sync_api import sync_playwright
from PIL import Image
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for look,era in(('hockey','modern'),('classic','vintage')):
    pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=2);pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto(f'file://{D}/{look}/index.html#still',wait_until='domcontentloaded');pg.wait_for_function('window.G',timeout=120000);pg.add_style_tag(content='#ui,#call,.bar,#vig,#edge{display:none!important}')
    for h,n in((1,'L'),(-1,'R')):
      pg.evaluate("h=>{const {S}=G;let s=5;Math.random=()=>(s=s*16807%2147483647)/2147483647;S.user=true;S.hand=h;G.reset();S.hold=true;S.tx=0;const r=G.R.render;G.R.render=()=>{};for(let i=0;i<125;i++)G.frame(1/60);G.R.render=r;G.frame(1e-6)}",h)
      im=Image.open(io.BytesIO(pg.screenshot())).convert('RGB');W,H=im.size
      im.crop((0,int(H*.59),W,int(H*.59)+int(W*.6))).resize((360,216),Image.LANCZOS).save(D+f'/duo/hand_{era}_{n}.jpg',quality=84)
    pg.close()
  b.close()
