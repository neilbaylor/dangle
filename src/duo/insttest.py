import sys,io;src=open('/home/claude/duo/test.py').read();exec(src[:src.index("def main():")])
from PIL import Image
FIRE="(()=>{const e=new Event('beforeinstallprompt',{cancelable:true});window.ASKED=0;e.prompt=()=>{window.ASKED++};e.userChoice=Promise.resolve({outcome:'accepted'});window.dispatchEvent(e);return e.defaultPrevented})()"
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  c=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True,device_scale_factor=2);pg=c.new_page();pg.set_default_timeout(120000);E=[];pg.on('pageerror',lambda e:E.append(str(e)[:200]))
  pg.goto(U+'#nosw');pg.wait_for_function("window.DANGLE&&DANGLE.now&&DANGLE.now()&&window.DANGLEUP");pg.wait_for_timeout(2500)
  ok('no button until the browser offers',pg.evaluate("!document.getElementById('inst')"))
  ok('offer taken over',pg.evaluate(FIRE));pg.wait_for_timeout(1300)
  vis=lambda:pg.evaluate("(()=>{const e=document.getElementById('inst');return +getComputedStyle(e).opacity>.9&&getComputedStyle(e).pointerEvents=='auto'})()")
  ok('button shows on the opening screen',vis());pg.screenshot(path='/tmp/m2/inst_m.png')
  pg.tap('#eV');to(pg,'vintage');pg.wait_for_timeout(900);ok('still there in the old barn',vis());pg.screenshot(path='/tmp/m2/inst_v.png');pg.tap('#eM') if False else 0
  pg.tap('#inst');pg.wait_for_timeout(700);ok('asks the browser, once',pg.evaluate("ASKED")==1);ok('a tap on it does not start the game',at(pg)=='title');ok('gone once answered',not vis())
  pg.evaluate(FIRE);pg.wait_for_timeout(1300);ok('back if offered again',vis())
  pg.touchscreen.tap(195,640);pg.wait_for_timeout(1500);ok('hidden in play',at(pg)=='play' and not vis())
  ok('no page errors',not E,E[:2]);b.close()
print('bad',bad)
a=Image.open('/tmp/m2/inst_m.png').convert('RGB').resize((390,760));v=Image.open('/tmp/m2/inst_v.png').convert('RGB').resize((390,760));o=Image.new('RGB',(790,760),'white');o.paste(a,(0,0));o.paste(v,(400,0));o.save('/home/claude/lampart/opt/Install button in the game.jpg',quality=88)
