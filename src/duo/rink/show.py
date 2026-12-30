import sys;sys.path.insert(0,'/home/claude/duo/rink');src=open('/home/claude/duo/test.py').read();exec(src[:src.index("def main():")])
import io;from PIL import Image,ImageDraw,ImageFont;from draw import rink
BAR='var(--bar,0px)'
# the board's middle is 3% of the screen above the middle of the loading screen: a box that starts 6% higher has its own middle right there
OPT={'Now':None,
'1  Whole rink':(rink('rp','-44 -101.5 88 203'),'inset:10px 0 auto 0;height:calc(100% - 20px - B)'),
'2  Boards at the edges':(rink('rp','-44.5 -70 89 140'),'inset:calc(H * -.06) 0 auto 0;height:calc(100% + H * .06)'),
'3  Closer in':(rink('rp','-37.5 -101 75 100','xMidYMin meet'),'inset:0;height:100%')}
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);ims=[]
  for isa,w,h in((1,393,852),(0,390,664)):
    c=b.new_context(viewport={'width':w,'height':h},screen={'width':w,'height':852 if isa else 844},has_touch=True,is_mobile=True,device_scale_factor=2)
    if isa: c.add_init_script("Object.defineProperty(navigator,'standalone',{get:()=>true})")
    pg=c.new_page();pg.set_default_timeout(120000);pg.goto(U+'#nosw-holdload');pg.wait_for_function("window.DANGLE&&document.querySelector('#ld em')?.textContent=='98%'");pg.wait_for_timeout(500)
    for n,o in OPT.items():
      if o:
        s=o[1].replace('H',f'{h}px').replace('- B',f'- {59 if isa else 0}px')
        pg.evaluate("([a,s])=>{const e=document.querySelector('#ld .rk.rp');e.outerHTML=a;const n=document.querySelector('#ld .rk.rp');n.style.cssText='width:100%;overflow:visible;'+s}",[o[0],s])
      ims.append((n,isa,Image.open(io.BytesIO(pg.screenshot())).convert('RGB')))
    c.close()
  b.close()
o=Image.new('RGB',(4*400,60+852+20+664),'#e9edf0');d=ImageDraw.Draw(o);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24)
for i,(n,isa,a) in enumerate(ims): a=a.resize((a.width//2,a.height//2),Image.LANCZOS);x=(i%4)*400+4;o.paste(a,(x,60 if isa else 932));isa and d.text((x+4,18),n,font=f,fill='#14202b')
o.save('/home/claude/lampart/opt/Loading rink options.png')
import os;os._exit(0)
