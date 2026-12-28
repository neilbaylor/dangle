# whole rush in the true game view: rushf.py file out HAND SHOTDIST(from goalie) FROM(frames before shot) STEP N [view: game side front top] [gesture side|still] [crop y0 0..1] [shot x target]
import sys,subprocess
from playwright.sync_api import sync_playwright
a=sys.argv[1:]+['']*12
f,out=a[0],a[1];hand=int(a[2] or 1);dist=float(a[3] or 4.5);pre=int(a[4] or 30);step=int(a[5] or 5);N=int(a[6] or 24);view=a[7] or 'game';ges=a[8] or 'side';y0=float(a[9] or 0);seed=int(a[10] or 7)
s=open(f).read().replace('window.G={S,','window.G={cam,T,poseGear,poseCam,legs,S,')
if view!='game':
  P={'side':'S.bx+3.2,.9,S.bz-.5','front':'S.bx+.0,.8,S.bz-3.6','top':'S.bx,4,S.bz-.6','q':'S.bx+2,1.1,S.bz-2.6','back':'S.bx,1.2,S.bz+3.2'}[view]
  s=s.replace("    cam.updateProjectionMatrix();\n    const gz","    if(S.mode=='play'){cam.fov=38;cam.position.set("+P+");cam.lookAt(S.bx,.45,S.bz-.5)}\n    cam.updateProjectionMatrix();\n    const gz")
open(f'dbgr{hand}.html','w').write(s)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto(f'file:///home/claude/classic/dbgr{hand}.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#call,#vig{display:none!important}')
  pg.evaluate("""([sd,hand,dist,ges])=>{Math.random=()=>(sd=sd*16807%2147483647)/2147483647;const S=G.S;window.n=0;S.user=true;S.hand=hand;
    window.tick=()=>{const u=n++/60;if(S.phase=='skate'){S.tx=ges=='side'?Math.sin(u*5)*.55:ges=='still'?0:.1;if(S.pz-G.gl.z<dist)G.shoot(.5)}S.dt=1/60;G.step(1/60);G.poseGear(1/60);G.poseCam()};
    window.start=()=>{sd=7;n=0;G.reset();S.hold=true};start();let c=0;while(S.phase=='skate'&&c<900){tick();c++}window.shotAt=c;start()}""",[seed,hand,dist,ges])
  pg.evaluate(f"for(let i=0;i<shotAt-({pre});i++)tick()")
  fs=[]
  for i in range(N):
    if i: pg.evaluate(f"for(let i=0;i<{step};i++)tick()")
    l=pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>{G.frame(1e-6);const S=G.S;r(S.phase+' '+S.t.toFixed(2)+' v'+S.v.toFixed(1)+' z'+S.bz.toFixed(1)+' k'+S.skid.toFixed(2))}))")
    fn=f'rf_{i:02d}.png';pg.screenshot(path=fn,clip={'x':0,'y':760*y0,'width':390,'height':760*(1-y0)});fs+=['-label',l,fn]
  b.close()
subprocess.run(['montage',*fs,'-tile','8x','-geometry','236x+3+3','-pointsize','13',out])
