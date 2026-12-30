import sys;sys.path.insert(0,'/home/claude/duo/rink');src=open('/home/claude/duo/test.py').read();exec(src[:src.index("def main():")])
import io,re;from PIL import Image,ImageDraw,ImageFont;from draw2 import rink2
old=re.search(r'<svg class="rk rp".*?</svg>',open('/tmp/m2/ldrink_old.html').read(),re.S)[0]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);ims=[]
  for era,isa,w,h in(('modern',1,393,852),('vintage',1,393,852),('modern',0,390,664)):
    c=b.new_context(viewport={'width':w,'height':h},screen={'width':w,'height':852 if isa else 844},has_touch=True,is_mobile=True,device_scale_factor=2)
    c.add_init_script(f"localStorage.setItem('dangle-era','{era}');"+("Object.defineProperty(navigator,'standalone',{get:()=>true})" if isa else ''))
    pg=c.new_page();pg.set_default_timeout(120000);pg.goto(U+'#nosw-holdload');pg.wait_for_function("window.DANGLE&&document.querySelector('#ld em')?.textContent=='98%'");pg.wait_for_timeout(500)
    def put(s,css): pg.evaluate("([a,s])=>{document.querySelector('#ld .rk').outerHTML=a;document.querySelector('#ld .rk').style.cssText=s}",[s,css]);ims.append(Image.open(io.BytesIO(pg.screenshot())).convert('RGB'))
    m="mask:linear-gradient(#000 calc(100% - 36px),#0000 100%);"
    if era=='modern' and isa: put(old,"inset:0;height:calc(100% - 45px);mask:linear-gradient(#000 calc(100% - 50px),#0000 calc(100% - 15px))")
    put(rink2(),"overflow:hidden;inset:0;width:100%;"+("height:calc(100% - 59px);"+m if isa else "height:100%;mask:none"));c.close()
  b.close()
o=Image.new('RGB',(4*400,60+852),'#e9edf0');d=ImageDraw.Draw(o);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24)
for i,(n,a) in enumerate(zip(('Before','New','New, vintage','New, in a browser'),ims)): a=a.resize((a.width//2,a.height//2),Image.LANCZOS);o.paste(a,(i*400+4,60));d.text((i*400+8,18),n,font=f,fill='#14202b')
o.save('/home/claude/lampart/opt/Loading rink fix.png')
import os;os._exit(0)
