exec(open('test.py').read().split("with sync_playwright")[0])
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for n,(w,h) in enumerate([(390,664),(844,390)]):
    c=b.new_context(viewport={'width':w,'height':h},has_touch=True,is_mobile=True);pg=c.new_page();pg.set_default_timeout(120000);E=[];pg.on('pageerror',lambda e:E.append(str(e)[:200]))
    pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
    info=lambda:pg.evaluate("()=>{const e=document.getElementById('era');if(!e)return 'NO ERA';const r=e.getBoundingClientRect(),q=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return [document.documentElement.dataset.era,document.body.className,getComputedStyle(e).visibility,getComputedStyle(e).display,Math.round(r.y),Math.round(r.height),q&&(q.closest('button')?.id||q.tagName)].join(' ')}")
    rd=lambda:pg.wait_for_function("!document.getElementById('msg')&&!document.getElementById('cover').classList.contains('on')")
    pg.goto(U);rd();pg.wait_for_timeout(500);pg.screenshot(path=f'/tmp/m2/x{n}t.png');print(w,h,'modern first:',info())
    pg.tap('#eV');pg.wait_for_function("document.documentElement.dataset.era=='vintage'");rd();pg.wait_for_timeout(500);print('  vintage:',info())
    def play():
      pg.touchscreen.tap(w/2,h*.8);pg.wait_for_timeout(500);pg.keyboard.press('ArrowLeft');pg.wait_for_function("document.body.className=='wait'",timeout=100000);pg.wait_for_timeout(500)
    play();print('  vintage between shots:',info());pg.screenshot(path=f'/tmp/m2/x{n}v.png')
    pg.tap('#eM');pg.wait_for_function("document.documentElement.dataset.era=='modern'");rd();pg.wait_for_timeout(900);print('  back to modern:',info(),E);play();print('  modern between shots:',info());pg.screenshot(path=f'/tmp/m2/x{n}m.png');pg.tap('#eV');pg.wait_for_function("document.documentElement.dataset.era=='vintage'");rd();print('  and back again:',info(),pg.evaluate("document.getElementById('score').textContent"),E);c.close()
  b.close()
