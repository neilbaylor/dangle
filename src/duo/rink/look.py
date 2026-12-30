src=open('/home/claude/duo/test.py').read();exec(src[:src.index("def main():")])
import io;from PIL import Image
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);I=[]
  for era,w,h,isa,desk in(('modern',393,852,1,0),('vintage',390,664,0,0),('modern',375,553,0,0),('vintage',430,932,1,0),('modern',800,1180,0,0),('modern',1280,800,0,1),('vintage',844,390,0,0)):
    c=b.new_context(viewport={'width':w,'height':h},screen={'width':w,'height':h},has_touch=not desk,is_mobile=not desk,device_scale_factor=1.5)
    c.add_init_script(f"localStorage.setItem('dangle-era','{era}');"+("Object.defineProperty(navigator,'standalone',{get:()=>true})" if isa else ''))
    pg=c.new_page();pg.set_default_timeout(120000);pg.goto(U+'#nosw-holdload');pg.wait_for_function("window.DANGLE&&parseInt(document.querySelector('#ld em')?.textContent)>=60");pg.wait_for_timeout(300);I.append(Image.open(io.BytesIO(pg.screenshot())).convert('RGB'));c.close()
  b.close()
H=560;I=[a.resize((round(a.width*H/a.height),H),Image.LANCZOS) if a.width<a.height else a.resize((560,round(a.height*560/a.width)),Image.LANCZOS) for a in I];o=Image.new('RGB',(sum(a.width+8 for a in I[:5]),H+370),'white');x=0
for a in I[:5]: o.paste(a,(x,0));x+=a.width+8
o.paste(I[5],(0,H+8));o.paste(I[6],(570,H+8));o.save('/tmp/m2/tt.jpg',quality=90)
import os;os._exit(0)
