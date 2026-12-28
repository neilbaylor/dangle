# close look at chosen frames of a rush: zf.py file out HAND DIST f0,f1,.. (frames relative to the shot) x,y,w,h DSF cols [side|still] [seed]
import sys,subprocess,os
from playwright.sync_api import sync_playwright
a=sys.argv[1:]+['']*12
f,out,hand,dist=a[0],a[1],int(a[2]),float(a[3]);fr=[int(v) for v in a[4].split(',')];X,Y,W,H=[int(v) for v in (a[5] or '0,0,390,760').split(',')];dsf=float(a[6] or 2);cols=a[7] or '4';ges=a[8] or 'side';seed=int(a[9] or 7);tag=out.split('/')[-1][:-4]
s=open(f).read().replace('window.G={S,','window.G={cam,T,poseGear,poseCam,legs,S,');open(f'dbgz{tag}.html','w').write(s)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=dsf);pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print(m.text[:600]) if m.type=='error' and 'ERR_' not in m.text else None)
  pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto(f'file:///home/claude/hockey/dbgz{tag}.html#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#call,#vig{display:none!important}')
  pg.evaluate("""([sd,hand,dist,ges,dsf])=>{G.R.setPixelRatio(dsf);dispatchEvent(new Event('resize'));Math.random=()=>(sd=sd*16807%2147483647)/2147483647;const S=G.S;window.n=0;S.user=true;S.hand=hand;
    window.tick=()=>{const u=n++/60;if(S.phase=='skate'){S.tx=ges=='side'?Math.sin(u*5)*.55:ges=='still'?0:.1;if(S.pz-G.gl.z<dist)G.shoot(.5)}S.dt=1/60;G.step(1/60);G.poseGear(1/60);G.poseCam()};
    window.start=()=>{sd=7;n=0;G.reset();S.hold=true};start();let c=0;while(S.phase=='skate'&&c<900){tick();c++}window.shotAt=c;start();window.c=0}""",[seed,hand,dist,ges,dsf])
  fs=[]
  for i,k in enumerate(fr):
    l=pg.evaluate("(k)=>{while(c<shotAt+k){tick();c++}return new Promise(r=>requestAnimationFrame(()=>{G.frame(1e-6);const S=G.S;r(k+' '+S.phase+' v'+S.v.toFixed(1)+' z'+S.bz.toFixed(1)+' k'+S.skid.toFixed(2)+' br'+S.br.toFixed(2))}))}",k)
    fn=f'/tmp/zf_{tag}_{i:02d}.png';pg.screenshot(path=fn,clip={'x':X,'y':Y,'width':W,'height':H});fs+=['-label',l,fn]
  b.close()
subprocess.run(['montage',*fs,'-tile',cols+'x','-geometry','+3+3','-pointsize','13','PNG24:'+out])
