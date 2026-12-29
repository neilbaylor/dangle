# the game as installed on an iPhone (pretended): full height from the first picture although the page says it is shorter
import sys;src=open('/home/claude/duo/test.py').read();exec(src[:src.index("def main():")])
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  c=b.new_context(viewport={'width':393,'height':793},screen={'width':393,'height':852},has_touch=True,is_mobile=True,device_scale_factor=2)
  c.add_init_script("Object.defineProperty(navigator,'standalone',{get:()=>true});window.HH=[];(function f(){const d=document.documentElement;if(d&&document.getElementById('ld'))HH.push([d.offsetHeight,Math.round(document.getElementById('ld').getBoundingClientRect().bottom),+getComputedStyle(document.getElementById('ver')).opacity]);requestAnimationFrame(f)})()")
  pg=c.new_page();pg.set_default_timeout(120000);E=[];pg.on('pageerror',lambda e:E.append(str(e)[:200]));pg.goto(U+'#nosw');pg.wait_for_function("document.getElementById('ld')");pg.wait_for_function("HH.length>12||!document.getElementById('ld')");pg.screenshot(path='/tmp/m2/isa1.png')
  h=pg.evaluate("HH");ok('full height in every picture',h and all(x[0]==852 and x[1]==852 for x in h),(len(h),h[:2]));ok('drawing fades in',h[0][2]<.1 and max(x[2] for x in h)>.4,[x[2] for x in h][:14])
  pg.wait_for_function("window.DANGLE&&DANGLE.now&&DANGLE.now()&&window.DANGLEUP");pg.wait_for_timeout(3000);pg.screenshot(path='/tmp/m2/isa2.png')
  ok('no errors',not E,E[:2]);b.close()
print('bad',bad)
