# ten moments (title, both hands, swinging out, shot, save, goal, stop) in two builds that must look alike: how far apart the pictures are, and a sheet to look at: same.py OLD NEW OUT [FOLDER]   (REH=1: the second build goes through its rehearsal first)
# (one frame is drawn before the dice are set, because building materials on the first frame uses some up)
import sys,subprocess,os
from playwright.sync_api import sync_playwright
import numpy as np
from PIL import Image
fs=sys.argv[1:3];out=sys.argv[3];D=os.path.abspath(sys.argv[4] if len(sys.argv)>4 else '.')+'/'
SET="G.S.t=0;G.S.dt=0;let s=SEED;Math.random=()=>(s=s*16807%2147483647)/2147483647;G.S.user=USER;G.S.hand=HAND;G.gl.mem.length=0;if(G.gl.spots)G.gl.spots.length=0;G.gl.lean=G.gl.high=0;REHSKIPG.reset();G.S.hold=true;const F=n=>{while(n-->0)G.frame(1/60)},up=d=>{while(G.S.pz-G.gl.z>d&&G.S.phase=='skate')G.frame(1/60)};"
M=[('title',1,'false','F(90)'),('far',1,'true','G.S.tx=.3;up(17)'),('mid',-1,'true','G.S.tx=-.4;up(10.5)'),('near',1,'true','G.S.tx=-.4;up(4)'),('swing',1,'true','G.S.tx=.1;up(16);G.S.tx=.65;G.S.ov=.42;up(6)'),('swing cut',-1,'true','G.S.tx=.1;up(16);G.S.tx=-.65;G.S.ov=.42;up(7);G.S.tx=.6;up(4)'),
 ('shot',1,'true','G.S.tx=.2;up(5);G.shoot(.6,.7);F(9)'),('save',-1,'true','G.S.tx=.2;up(5);G.shoot(.5);F(34)'),('goal',1,'true','G.S.tx=.2;up(5);G.gl.x=-.88;G.shoot(.8,.84);for(let i=0;i<22;i++){G.gl.x=-.88;F(1)};F(20)'),('stopped',1,'true','G.S.tx=-.3;up(6);G.shoot(.6);F(110)')]
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for k,f in enumerate(fs):
    pg=b.new_page(viewport={'width':390,'height':760},device_scale_factor=1.8);pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file://'+D+f+'#still',wait_until='domcontentloaded');pg.add_style_tag(content='.bar,#ui,#call,#edge{display:none!important}');pg.evaluate("()=>{G.S.user=true;G.reset();G.frame(1e-5);window.r0=G.R.render}")
    if k and os.environ.get('REH'):pg.evaluate("()=>{for(const _ of G.rehearsal());}")
    if os.environ.get('REH'):M=M[:4]+M[7:9];M[0]=('title',1,'false','F(3)')
    for n,(nm,h,u,js) in enumerate(M):
      pg.evaluate("s=>new Promise(r=>requestAnimationFrame(()=>{G.R.render=()=>{};(0,eval)('{'+s+'}');G.R.render=r0;G.frame(1e-6);r(0)}))",SET.replace('REHSKIP','' if os.environ.get('REH') else 'G.gl.hL.set(.46,.72,.3);G.gl.hR.set(-.44,.66,.3);').replace('SEED',str(7+n)).replace('USER',u).replace('HAND',str(h))+js);pg.wait_for_timeout(100);pg.screenshot(path=f'/tmp/m2/sm{k}{n}.png',timeout=90000)
    pg.close()
  b.close()
R=[]
for n,m in enumerate(M):
  a,c=[np.asarray(Image.open(f'/tmp/m2/sm{k}{n}.png').convert('RGB')).astype(int) for k in(0,1)];d=abs(a-c).max(2);print(m[0].ljust(10),f'mean {d.mean():.3f}  over 8: {(d>8).mean()*100:.3f}%  over 40: {(d>40).mean()*100:.4f}%  most {d.max()}')
  R.append(np.hstack([a,c,np.repeat(np.minimum(d*4,255)[:,:,None],3,2)]))
S=[np.vstack(R[i::5]) for i in range(5) if R[i::5]];S=[x for x in S if x.shape==S[0].shape];Image.fromarray(np.hstack(S).astype('uint8')).resize((sum(x.shape[1] for x in S)//4,S[0].shape[0]//4)).save(out)
