# from between shots into the next rush: watches every frame for anything from the opening screen, and logs where the camera is each frame. flash.py [URL hash]
from test import *
W="""()=>{window.LOG=[];const t0=performance.now();const f=()=>{const r=document.querySelector('.look[data-on]'),u=r.querySelector('#ui'),s=getComputedStyle(u),o=s.visibility=='hidden'?0:+s.opacity;
const vis=[...u.querySelectorAll('.logo,#moves,#picks,#go')].filter(e=>{const c=getComputedStyle(e);return e.getClientRects().length&&c.visibility!='hidden'&&c.display!='none'}).map(e=>e.id||e.className.baseVal||e.className);
LOG.push([Math.round(performance.now()-t0),r.dataset.era[0],o.toFixed(2),vis.join('+'),r.querySelector('#go').textContent.replace(/ /g,'_'),Math.round(r.querySelector('#go').getBoundingClientRect().top),'cam',...(DANGLE.eye?.()||[]).slice(0,3).map(v=>v.toFixed(2))].join(' '));performance.now()-t0<900?requestAnimationFrame(f):0};f()}"""
h=sys.argv[1] if len(sys.argv)>1 else ''
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=page(b,390,760)
  if h: pg.evaluate("h=>{location.hash=h}",h);pg.wait_for_timeout(500)
  two(pg);pg.touchscreen.tap(195,660);pg.wait_for_timeout(900);ok('a tap on the board starts the game',at(pg)=='play',at(pg))
  for how in('tap','switch look','switch hand'):
    pg.wait_for_function("DANGLE.at()=='wait'",timeout=120000);pg.wait_for_timeout(700);pg.evaluate(W)
    if how=='tap': pg.touchscreen.tap(195,600)
    elif how=='switch look': tap(pg,'#eV' if era(pg)=='modern' else '#eM')
    else: tap(pg,'#hR')
    pg.wait_for_timeout(1500);L=pg.evaluate("LOG");x=[l for l in L if float(l.split()[2])>0 and ('logo' in l or 'moves' in l or 'to start' in l)]
    ok(how,not x,f'{len(L)} frames');[print('    ',l) for l in (x[:4] or L)] # every frame: ms, look, how much of the screen shows, which pieces, the button's words and place, where the camera is (frames here are real and far apart on this machine: the camera's path is checked frame by frame in titleplay.py, on a clock turned by hand)
  tap(pg,'#home');pg.wait_for_timeout(600);ok('home shows the opening screen',q(pg,'#go','e.textContent')=='Tap to start' and pg.evaluate("document.querySelector('.look[data-on] #moves').getClientRects().length")>0);print(pg.E);b.close()
