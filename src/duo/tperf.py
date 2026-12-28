# Transition performance harness, part 1: plays every transition in real time under a throttled main thread and records a Chromium trace.
#   python3 tperf.py OUT_DIR NAME [rate=4] [era=modern] [scenario=main|early|lamp] [gl=nodraw|draw]     -> /tmp/m2/NAME.trace.json.gz
# gl=nodraw (default): the page's WebGL draw calls are swallowed (everything else three.js does still runs: traversal, matrices, uniforms, state, shader
#   compiles, texture uploads). This machine has no graphics chip: drawing the rink in software takes ~0.1-0.3 s a frame and the main thread waits for it,
#   so with real drawing a 0.4 s transition is two frames long and nothing about the page's own work can be seen. Without the draws the page runs at the
#   screen's 60 a second and each frame's main-thread work (script, style, layout, paint, commit) is what a phone's main thread would have to do.
# gl=draw: real software drawing, for a cross-check of first-use hitches (shader compiles show up as long tasks either way).
# Read the trace with tperf_report.py. The page is served untouched; an init script only drops marks (console.timeStamp) when a look's class,
# data-hold or the page's `lv` flips, and when a goal is counted. Taps are marked from here just before they are sent.
#   main : open -> home entrance (the other rink builds behind) -> idle home -> tap to start -> rush -> shot -> between shots -> next (4 shots)
#          -> look switch between shots -> shot -> home (corner logo) -> look switch at home -> hand switch -> start again
#   lamp : open -> start -> shot -> the goal lamp's show three times over (the counter's test link plays it on a tap)
#   early: open -> tap to start 0.4 s after the rink is live, while the other rink is still being built -> rush -> shot
import sys, json, gzip, time, http.server, threading, functools
from playwright.sync_api import sync_playwright

a = [x for x in sys.argv[1:] if x != 'prof'] + [''] * 6
PROF = 'prof' in sys.argv  # also record the JS sampling profiler (read with tperf_prof.py); the samples cost a little, so not for the table
OUT = a[0] or '/home/claude/duo/out'
NAME = a[1] or 'run'
RATE = float(a[2] or 4)
ERA = a[3] or 'modern'
SCEN = a[4] or 'main'
GL = a[5] or 'nodraw'
THREE = '/home/claude/hockey/node_modules/three/build/three.min.js'
if PROF:
    THREE = THREE.replace('.min.js', '.js')  # readable names in the profile


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a):
        pass


srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=OUT))
threading.Thread(target=srv.serve_forever, daemon=True).start()

INIT = """{const M=(s)=>console.timeStamp('T:'+s);window.__M=M;
const seen=new WeakMap();
new MutationObserver((rs)=>{for(const r of rs){const e=r.target;if(e.nodeType!=1)continue;
 if(e==document.documentElement){if(r.attributeName=='class'&&e.classList.contains('lv')&&!window.__lv){window.__lv=1;M('lv')}continue}
 if(e.classList.contains('look')){const era=e.dataset.era;
  if(r.attributeName=='class'){const c=e.className.replace('look','').trim();if(seen.get(e)!=c){seen.set(e,c);M('cls:'+era+':'+c)}}
  else if(r.attributeName=='data-hold'){M(('hold' in e.dataset?'hold+:':'hold-:')+era)}
  else if(r.attributeName=='data-on'){M(('on' in e.dataset?'on+:':'on-:')+era)}}
 else if(e.id=='score'&&r.attributeName=='class'&&e.classList.contains('hit')&&r.oldValue!=null&&!/hit/.test(r.oldValue)){M('goal')}
 else if(e.id=='call'&&r.attributeName=='class'&&e.classList.contains('on')&&!/\\bon\\b/.test(r.oldValue||'')){M('call:'+e.className)}
}}).observe(document,{subtree:true,attributes:true,attributeOldValue:true,attributeFilter:['class','data-hold','data-on']});
localStorage.setItem('dangle-era','%s');
if(%s)for(const C of [window.WebGL2RenderingContext,window.WebGLRenderingContext])if(C)for(const f of ['drawElements','drawArrays','drawElementsInstanced','drawArraysInstanced','drawRangeElements'])if(C.prototype[f])C.prototype[f]=function(){};}""" % (ERA, 'true' if GL == 'nodraw' else 'false')

CATS = ['devtools.timeline', 'disabled-by-default-devtools.timeline', 'disabled-by-default-devtools.timeline.frame', 'blink.animations', 'v8', 'gpu', 'cc', 'benchmark', 'rail', 'toplevel', '-*']
CATS = ['-*', 'devtools.timeline', 'disabled-by-default-devtools.timeline', 'disabled-by-default-devtools.timeline.frame', 'blink.animations', 'v8', 'benchmark', 'rail']

with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    c = b.new_context(viewport={'width': 390, 'height': 760}, has_touch=True, is_mobile=True, device_scale_factor=2 if GL == 'nodraw' else 1)
    pg = c.new_page()
    pg.set_default_timeout(280000)
    ER = []
    pg.on('pageerror', lambda e: ER.append(str(e)[:300]))
    pg.add_init_script(INIT)
    pg.route('**/three.min.js', lambda r: r.fulfill(path=THREE, content_type='text/javascript'))
    cdp = c.new_cdp_session(pg)
    cdp.send('Emulation.setCPUThrottlingRate', {'rate': RATE})
    b.start_tracing(page=pg, categories=CATS + (['disabled-by-default-v8.cpu_profiler'] if PROF else []))
    t0 = time.time()
    log = lambda *x: print(f'{time.time()-t0:6.1f}', *x, flush=True)
    mark = lambda s: pg.evaluate("s=>__M(s)", s)
    at = lambda: pg.evaluate("DANGLE.at()")
    eye = lambda: pg.evaluate("DANGLE.eye()")
    sleep = lambda s: pg.wait_for_timeout(int(s * 1000))

    def until(js, every=150, timeout=200000):
        pg.wait_for_function(js, polling=every, timeout=timeout)

    def look(sel):
        return '.look[data-on]:not([style*="z-index: 1"]) ' + sel

    def rush(tag, shoot_at=9.0):
        # carries the puck in with a couple of drags, then a flick up: a real shot, from a real thumb
        until("DANGLE.at()=='play'&&DANGLE.eye()&&!(DANGLE.eye()[9]>0)")
        mark('picked:' + tag)
        m = pg.mouse
        x = 195
        pg.touchscreen  # (touch has no move in playwright: the drag is sent as CDP touch events)
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': 600}]})
        k = 0
        move = lambda x, y=600: cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x, 'y': y}]})
        deke = shoot_at < 8  # every other shot is a late deke (wide one way, cut back, up into the far corner): those are the ones that score
        while True:
            e = eye()
            if at() != 'play' or e[8] < shoot_at:
                break
            k += 1
            x = 195 + 50 if deke else 195 + (40 if k % 2 else -40)
            move(x)
            sleep(0.12)
        dx = 0
        if deke and at() == 'play':
            x = 195 - 90
            move(x)
            sleep(0.15)
            x = 195 + 90
            move(x)
            sleep(0.17)
            dx = 30
        mark('shot:' + tag)
        for i in range(1, 4):
            move(x + i * dx, 600 - i * 45)
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        until("DANGLE.at()=='wait'")
        log('shot', tag, 'done')
        sleep(6.2)  # the letters, the between-shots screen, and the whole of the lamp's show

    pg.goto(f'http://127.0.0.1:{srv.server_port}/')
    until("window.DANGLE&&DANGLE.at1")
    log('live', pg.evaluate("DANGLE.at1"))
    if SCEN == 'lamp':
        # the goal lamp's show, played on demand by the counter's own test link: each tap on the counter shows the next lamp and plays its goal.
        # The lamp the game ships is the third tap in modern (lamp A again) and the second in vintage (lamp C)
        until("DANGLE.at2")
        sleep(2.5)
        pg.touchscreen.tap(195, 640)
        rush('l1')
        pg.evaluate("location.hash='#lamp-a'")
        sleep(1.5)
        for i in range(3):
            mark(f'lamp:demo{i+1}')
            pg.tap(look('#score'))
            sleep(6.3)
    elif SCEN == 'early':
        sleep(0.4)
        mark('tap:start-early')
        pg.touchscreen.tap(195, 640)
        rush('e1')
        until("DANGLE.at2")
        log('other rink', pg.evaluate("DANGLE.at2"))
    else:
        until("DANGLE.at2")
        mark('two')
        log('other rink', pg.evaluate("DANGLE.at2"))
        sleep(1.0)
        mark('idle:home')
        sleep(3.0)
        mark('idle:home-end')
        mark('tap:start')
        pg.touchscreen.tap(195, 640)
        for i in range(4):
            rush(f's{i+1}', shoot_at=[9.0, 6.0, 9.0, 6.0][i])
            mark('idle:wait')
            sleep(1.5)
            mark('idle:wait-end')
            if i < 3:
                mark('tap:next')
                pg.touchscreen.tap(195, 420)
        other = 'vintage' if ERA == 'modern' else 'modern'
        mark('tap:era-wait')
        pg.tap(look('#eV' if other == 'vintage' else '#eM'))
        rush('s5')
        mark('tap:hand-wait')
        pg.tap(look('#hR'))
        rush('s6')
        mark('tap:home')
        pg.tap(look('#home'))
        sleep(2.0)
        mark('tap:era-home')
        pg.tap(look('#eM' if other == 'vintage' else '#eV'))
        sleep(2.0)
        mark('tap:hand-home')
        pg.tap(look('#hL'))
        sleep(1.2)
        mark('tap:start2')
        pg.touchscreen.tap(195, 640)
        sleep(3.0)
        mark('idle:play')
        sleep(1.0)
        mark('idle:play-end')
    mark('end')
    log('stop tracing')
    raw = b.stop_tracing()
    f = f'/tmp/m2/{NAME}.trace.json.gz'
    gzip.open(f, 'wb', compresslevel=3).write(raw)
    log('wrote', f, len(raw) >> 20, 'MB', 'errors', ER[:3])
    b.close()
