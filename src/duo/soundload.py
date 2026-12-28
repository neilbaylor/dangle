# How much later the opening screen comes up with sound asked for: python3 soundload.py [rounds=3]
# Each round loads the page fresh without a sound word, with #sound-1 (made in a worker) and with #sound-1-soundpage (made on the page itself), in turn.
# This machine has 2 cores and draws in software, so a worker has no core to itself here as it would on a phone: read the worker's own time ("work") as well.
from playwright.sync_api import sync_playwright
import http.server,threading,functools,sys,statistics
class Q(http.server.SimpleHTTPRequestHandler):
  def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='/home/claude/duo/out'));threading.Thread(target=srv.serve_forever,daemon=True).start()
U=f'http://127.0.0.1:{srv.server_port}/';N=int(sys.argv[1]) if len(sys.argv)>1 else 3;R={}
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for i in range(N):
    for h in ('','#sound-1','#sound-1-soundpage','#sound-2','#sound-3'):
      c=b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True);pg=c.new_page();pg.set_default_timeout(180000)
      pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
      pg.goto(U+h);pg.wait_for_function("DANGLE.now&&DANGLE.now()");I=pg.evaluate("({at1:DANGLE.at1,s:window.DANGLESND&&{ms:DANGLESND.ms,work:Math.round(DANGLESND.work),how:DANGLESND.how,hello:DANGLESND.hello,longest:Math.round(DANGLESND.longest||0),mb:+(DANGLESND.bytes/1e6).toFixed(2)}})")
      R.setdefault(h,[]).append(I['at1']);print(i,h or '(silent)',I);c.close()
  b.close()
for h,v in R.items(): print('%-20s opening screen up at: quickest %5d  middle %5d ms'%(h or '(silent)',min(v),statistics.median(v)))
