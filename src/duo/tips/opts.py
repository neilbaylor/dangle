import sys;sys.path.insert(0,"/home/claude/duo")
src=open('/home/claude/duo/test.py').read();exec(src[:src.index("def main():")])
import io;from step import CLOCK;from PIL import Image,ImageDraw,ImageFont
two="const e=document.querySelector('.tips .tip u');if(e&&!e.querySelector('br')){const b=e.querySelector('b');b.after(document.createElement('br'));if(b.nextSibling.nextSibling)b.nextSibling.nextSibling.textContent=b.nextSibling.nextSibling.textContent.trimStart()}"
O={'Now':('',''),
'1  Bigger, no TIP box':('.tip em{display:none!important}.tip span,.tip span:has(br){font-size:min(19px,4.9vw)!important;padding:9px 19px 9px 31px!important}.tip span:has(br){font-size:min(17.5px,4.5vw)!important;padding:5px 19px 5px 31px!important}',''),
'2  Two lines, big top line':('.tip span{font-size:min(16px,4.1vw)!important;line-height:1.14!important;padding:6px 20px 6px 30px!important;border-radius:30px!important}.tip b{font-size:1.28em;font-weight:900}.tip i{width:60px!important;height:60px!important}.tip svg{width:37px}.tip em svg{width:1.42em!important}',two),
'3  Outlined letters':('.tip span{font-size:min(17px,4.35vw)!important;font-weight:800!important;padding-left:26px!important;padding-right:15px!important}.tip b{font-weight:900!important}.tip span:has(br){font-size:min(15.5px,4vw)!important}.tip u{paint-order:stroke;-webkit-text-stroke:3.5px #0e1a3a;letter-spacing:.01em}.look[data-era=vintage] .tip u{-webkit-text-stroke:0}.look[data-era=vintage] .tips{--bg:#2f5a41;--tx:#fff8e6;--st:#ffd98a;--ed:#f1e8d2;--ou:#1b3325}.look[data-era=vintage] .tip u{-webkit-text-stroke:3.5px #17301f!important}',''),
'4  Dark box, white letters':('.tip span{font-size:min(17px,4.35vw)!important;font-weight:800!important;padding-left:26px!important;padding-right:15px!important}.tip b{font-weight:900!important}.tip span:has(br){font-size:min(15.5px,4vw)!important}.look .tips{--bg:#0d1520;--tx:#fff;--st:#ffd166;--ed:#2f6be0;--ou:#0d1520}.look[data-era=vintage] .tips{--bg:#20140d;--tx:#fff6e2;--st:#f2c469;--ed:#e9d9b4;--ou:#20140d}','')}
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);o=Image.new('RGB',(3*790+10,5*300),'#e9edf0');d=ImageDraw.Draw(o)
  for r,(n,(css,js)) in enumerate(O.items()):
    for c,(era,tip) in enumerate((('modern','toe'),('modern','goalie'),('vintage','aim'))):
      if r==0 or True:
        pg=page(b,390,844,2,init=CLOCK+f"localStorage.setItem('dangle-era','{era}');localStorage.setItem('dangle-two','2,'+Date.now())");pg.wait_for_timeout(400);pg.evaluate("V.start()")
        for i in range(30): pg.evaluate("V.step(100)")
        pg.touchscreen.tap(195,760)
        for i in range(24): pg.evaluate("V.step(50)")
        pg.add_style_tag(content=css or '.zz{}');pg.evaluate(f"DANGLE.tips.try('{tip}',99999)")
        pg.evaluate("V.step(20)");js and pg.evaluate("()=>{"+js+"}")
        for i in range(12): pg.evaluate("V.step(60)")
        g=pg.evaluate("(()=>{const a=document.querySelector('.tips .tip').getBoundingClientRect(),s=document.querySelector('.tips .tip span').getBoundingClientRect();return [a.left,s.right,s.height].map(Math.round)})()");print(n,era,tip,g)
        o.paste(Image.open(io.BytesIO(pg.screenshot(timeout=120000,clip={'x':0,'y':88,'width':390,'height':122}))).convert('RGB'),(c*790+5,r*300+46));pg.context.close()
    d.text((8,r*300+9),n,font=f,fill='#14202b')
  o.save('/home/claude/lampart/opt/Tip readability options.png');b.close()
import os;os._exit(0)
