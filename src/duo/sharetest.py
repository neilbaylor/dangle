# what a posted link and Google get, from the hosting server as it will run: raw page, picture, robots, sitemap; and that no words of the game itself can be quoted
import sys,re,json,subprocess,urllib.request as U,time,io,os
from PIL import Image
base=sys.argv[1] if len(sys.argv)>1 else None;srv=None
if not base:
  d='/tmp/m2/host_try';os.makedirs(d,exist_ok=True);subprocess.run(['cp','/home/claude/duo/host/server.js',d]);os.path.islink(d+'/public') or os.symlink('/home/claude/duo/out',d+'/public');srv=subprocess.Popen(['node',d+'/server.js'],env={**os.environ,'PORT':'8123'},stdout=subprocess.DEVNULL);time.sleep(1);base='http://127.0.0.1:8123/'
g=lambda p:(lambda r:(r.status,r.headers['Content-Type'],r.headers.get('X-Robots-Tag'),r.read()))(U.urlopen(U.Request(base+p,headers={'User-Agent':'curl/8'}),timeout=20))
bad=0
def ok(n,c,x=''):
  global bad;bad+=not c;print('ok  ' if c else 'FAIL',n,x if not c else '')
try:
  st,ty,rb,h=g('');h=h.decode();head=h[:h.index('<script>')]
  ok('page',st==200 and 'text/html' in ty and not rb);ok('tags come before any script or style of the game','og:image"' in head and '<style' not in head)
  for t in('<title>Dangle</title>','name="description"','rel="canonical" href="https://dangle.city/"','og:title','twitter:card" content="summary_large_image"'): ok(t,t in head)
  ok('no noindex','noindex' not in h);j=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',h,re.S)[1]);ok('structured data reads',[x['@type'] for x in j['@graph']]==['WebSite','VideoGame'])
  im=re.search(r'og:image" content="https://dangle.city/([^"]+)"',h)[1];st,ty,_,b=g(im);ok('picture',st==200 and ty=='image/png' and Image.open(io.BytesIO(b)).size==(1200,630) and len(b)<500000,(st,ty,len(b)))
  d=re.search(r'name="description" content="([^"]+)"',h)[1];print('    description',len(d),'letters')
  st,ty,_,b=g('robots.txt');ok('robots',st==200 and 'text/plain' in ty and b'Disallow' not in b);st,ty,_,b=g('sitemap.xml');ok('sitemap',st==200 and 'xml' in ty and b'<loc>https://dangle.city/</loc>' in b)
  for f in('version.json','sw.js','manifest.webmanifest'): ok(f,g(f)[0]==200)
finally:
  if srv: srv.kill()
print('bad',bad)
