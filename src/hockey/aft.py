# film what follows a shot, from his eyes: aft.py FILE OUT "Call text" STEP N [crop y0] [frames before the result to start from]
import sys,subprocess
from playwright.sync_api import sync_playwright
f,out,want=sys.argv[1],sys.argv[2],sys.argv[3];step=int(sys.argv[4]);N=int(sys.argv[5]);y0=float(sys.argv[6]) if len(sys.argv)>6 else 0
DEF="""()=>{const {S,gl}=G;window.R0=window.R0||G.R.render.bind(G.R);G.R.render=()=>{};
   window.run=(n)=>{S.user=true;let sd=3+n*7;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;gl.mem.length=0;gl.spots.length=0;gl.lean=0;gl.high=0;S.goals=0;S.shots=0;S.hand=n%2?1:-1;G.reset();S.hold=true;let i=0;while(i++<900&&S.phase=='skate'){S.tx=Math.sin(S.t*(2+n%5))*.6;if(n%7==6){S.tx=.1}else if(S.pz-gl.z<[2.6,3.4,4.5,6,8][n%5])G.shoot((n%4)/3.2,n%3?0:(n%2?.8:-.8));G.frame(1/60)}};
   window.chunk=(k,show)=>{S.user=true;for(let i=0;i<k;i++)G.frame(1/60);if(show)G.R.render=R0;G.frame(1e-6);G.R.render=()=>{};S.user=false;return (S.shot?.t||0).toFixed(2)+' y'+S.py.toFixed(2)+' '+S.phase}}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file:///home/claude/hockey/'+f+'#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#call,#vig{display:none!important}');pg.wait_for_timeout(1500)
  pg.evaluate(DEF)
  n=pg.evaluate("""([want,step,N])=>{for(let n=0;n<90;n++){run(n);for(let i=0;i<N;i++)chunk(i?step:0);if(document.querySelector('#call span').textContent==want)return n}return -1}""",[want,step,N])
  print('rush',n)
  if n<0: sys.exit()
  pg.goto('file:///home/claude/hockey/'+f+'#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#call,#vig{display:none!important}');pg.wait_for_timeout(1500)
  pg.evaluate(DEF)
  pg.evaluate("([n,step,N])=>{for(let j=0;j<n;j++){run(j);for(let i=0;i<N;i++)chunk(i?step:0)}run(n)}",[n,step,N]);fs=[]
  for i in range(N):
    l=pg.evaluate("k=>new Promise(r=>requestAnimationFrame(()=>r(chunk(k,1))))",step if i else 0)
    fn=f'/tmp/m2/af_{i:02d}.png';pg.screenshot(path=fn,clip={'x':0,'y':760*y0,'width':390,'height':760*(1-y0)});fs+=['-label',l,fn]
  b.close()
subprocess.run(['montage',*fs,'-tile','8x','-geometry','236x+3+3','-pointsize','13',out])
