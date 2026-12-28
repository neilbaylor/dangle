# films the opening screen's entrance, one frame every STEP ms of animation time: tfilm.py [options, e.g. abcd- ('-' = no test link)] [modern|vintage] [WxH] [title|full] [ms the rink takes to go live] [STEP] [END] [START]
# -> /tmp/m2/tf_OPT_ERA_W_MODE.jpg (time in ms on each frame). The page is loaded and left to go live, then the entrance is started again from nothing with every animation
# held on one clock (the parts that wait for the live rink, class `lv`, run LIVE ms behind the rest), so each frame is exactly what shows at that time.
import sys;sys.path.insert(0,'/home/claude/duo')
from test import *
import subprocess
a=(sys.argv[1:] if __name__=='__main__' else [])+['']*8;OPTS=a[0] or 'abcd-';E=a[1] or 'modern';W,H=map(int,(a[2] or '390x760').split('x'));MODE=a[3] or 'title';LIVE=int(a[4] or 0);STEP=int(a[5] or 70);END=int(a[6] or 2380);START=int(a[7] or 0)
AGAIN="""()=>{const h=document.documentElement,r=document.querySelector('.look[data-on]'),g=r.querySelector('#ui .wr');h.classList.remove('lv');delete r.dataset.in;g.removeAttribute('mask');r.offsetWidth;
r.dataset.in='';h.classList.add('lv');if(h.classList.contains('t-b'))g.setAttribute('mask','url(#pen)');r.offsetWidth;for(const a of document.getAnimations())a.pause()}"""
SET="""([t,live])=>{for(const a of document.getAnimations()){const e=a.effect.target,late=e.closest('.pk,#pen');a.currentTime=late?t-live:t}}"""
def film(b,k,era=E,w=W,h=H,mode=MODE,live=LIVE,step=STEP,end=END,cols=12):
  pg=page(b,w,h,2,init="localStorage.setItem('dangle-era','%s');localStorage.setItem('dangle-two','2,'+Date.now());%s"%(era,"history.replaceState(null,'','#title-%s')"%k if k!='-' else ''))
  pg.wait_for_function("document.documentElement.classList.contains('lv')&&!('hold' in document.querySelector('.look[data-on]').dataset)");pg.wait_for_timeout(2900);pg.evaluate(AGAIN);fs=[]
  box=pg.evaluate("(()=>{const r=document.querySelector('.look[data-on] #ui h1').getBoundingClientRect();return [r.top,r.bottom]})()");clip=dict(x=0,y=0,width=w,height=min(h,int(box[1]+26)) if mode=='title' else h)
  for t in range(START,end+1,step):
    pg.evaluate(SET,[t,live]);f=f'/tmp/m2/_tf{k}{t:05d}.png';pg.screenshot(path=f,clip=clip,timeout=90000);subprocess.run(['convert',f,'-gravity','NorthWest','-fill','#fff','-undercolor','#000a','-pointsize','22','-annotate','+4+4',str(t),*(['-resize','50%'] if mode=='full' else []),f]);fs.append(f)
  o=f'/tmp/m2/tf_{"0" if k=="-" else k}_{era}_{w}_{mode}.jpg';subprocess.run(['montage',*fs,'-tile',f'{cols}x','-geometry','+3+3','-background','#222','-quality','88',o]);[subprocess.run(['rm',f]) for f in fs];pg.context.close();print(o);return o
if __name__=='__main__':
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for k in OPTS: film(b,k,cols=6 if MODE=='title' else 12)
    b.close()
