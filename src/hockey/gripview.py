# gripview.py FILE OUTDIR [poses] [views] [hands]: the first-person rig posed in every stick situation and photographed
#  (a) as the phone shows it (390x844, twice the pixels, cut to the lower part where the hands are) and
#  (b) from outside: side, top, front, the player's own eye zoomed in, close on each hand, with or without the stick or the sleeves.
# FILE is a page in this folder or a path (../classic/index.html). poses, views: comma lists or 'all'. hands: 1,-1 (1 = left shot).
# Makes OUTDIR/<pose>_<hand>_<view>.jpg and one sheet per view: OUTDIR/sheet_<view>.jpg. Slow (software GL): about a second a picture.
import sys,os,io
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw
D=os.path.dirname(os.path.abspath(__file__))
f=sys.argv[1];out=sys.argv[2];os.makedirs(out,exist_ok=True)
src=os.path.abspath(f if os.path.exists(f) else D+'/'+f);folder=os.path.dirname(src)
# how each pose is reached (h: 1 left shot, -1 right). Every one starts from a fresh, seeded rush and is played through whole frames (the rig's own springs only move in frame(), not in step()).
START="const {S,gl}=G;let sd=5;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;S.user=true;S.hand=h;G.reset();S.ts=1;S.hold=true;S.tx=0;S.ty=0;const st=(n,x,y)=>{const r=G.R.render;G.R.render=()=>{};for(let i=0;i<n;i++){if(S.phase=='skate'){if(x!=null)S.tx=x*h;if(y!=null)S.ty=y}G.frame(1/60)}G.R.render=r};"
PICK="const {S,gl}=G;let sd=5;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;S.user=true;S.hand=h;G.reset();S.wait=true;S.ts=1;S._ts=0;G.takeOver();S.hold=true;const r=G.R.render;G.R.render=()=>{};const go=(to,x)=>{for(let n=0;S.pre>to&&n<300;n++){if(x){S.tx=x*h;S.pa=1}G.frame(1/60)}G.R.render=r};"
POSES={
 'carry':START+"st(125,0,0)",
 'fore':START+"st(60,0,0);st(40,-.66,0)",
 'foremid':START+"st(60,0,0);st(40,-.33,0)",
 'back':START+"st(60,0,0);st(40,.66,0)",
 'backmid':START+"st(60,0,0);st(40,.33,0)",
 'pull':START+"st(60,0,0);st(30,-.6,.34)",
 'pullmid':START+"st(60,0,0);st(30,.1,.34)",
 'push':START+"st(60,0,0);st(30,.1,-.5)",
 'drag1':START+"st(60,-.6,.3);for(let n=0;n<12;n++)st(1,-.6+.9*n/24,.3-.95*n/24)",
 'drag2':START+"st(60,-.6,.3);for(let n=0;n<24;n++)st(1,-.6+.9*n/24,.3-.95*n/24);st(3,.3,-.65)",
 'cross1':START+"st(70,-.35,0);st(5,.62,0)",
 'cross2':START+"st(70,-.35,0);st(13,.62,0);st(5,-.62,0)",
 'wide':START+"st(8,.1,0);S.ov=.3;st(110,.65,0)",
 'widefore':START+"st(8,.1,0);S.ov=.3;st(110,-.65,0)",
 'shot0':START+"st(110,.1,0);G.shoot(.5,0);st(2)",
 'shot1':START+"st(110,.1,0);G.shoot(.5,0);st(5)",
 'shot2':START+"st(110,.1,0);G.shoot(.5,0);st(9)",
 'shot3':START+"st(110,.1,0);G.shoot(.5,0);st(16)",
 'shot4':START+"st(110,.1,0);G.shoot(.5,0);st(30)",
 'bshot1':START+"st(50,-.5,0);st(50,.62,0);G.shoot(.8,0);st(5)",
 'bshot2':START+"st(50,-.5,0);st(50,.62,0);G.shoot(.8,0);st(12)",
 'bshot3':START+"st(50,-.5,0);st(50,.62,0);G.shoot(.8,0);st(28)",
 'stop1':START+"st(110,.1,0);G.shoot(.5,0);st(50)",
 'stop2':START+"st(110,.1,0);G.shoot(.5,0);st(80)",
 'pre9':PICK+"go(1.0,0)",
 'pre5':PICK+"go(.5,0)",
 'pre3':PICK+"go(.3,0)",
 'pre1':PICK+"go(.1,0)",
 'prefore':PICK+"go(.2,-.66)",
 'preback':PICK+"go(.2,.66)",
 'preback0':PICK+"go(.03,.66)",
 'prefore0':PICK+"go(.03,-.66)",
}
# outside cameras: [what it looks at (m: between the hands, t: top hand, l: low hand), where from (x for a left shot, y, z), field of view, what is hidden]
VIEWS={'fp':None,
 'eye':['m',None,34,''],
 'side':['m',[-1.25,.15,-.1],34,''],'sideR':['m',[1.25,.15,-.1],34,''],'top':['m',[0,1.3,.02],34,''],'front':['m',[0,.2,-1.3],34,''],
 'tE':['t',None,13,''],'lE':['l',None,13,''],
 'tF':['t',[.05,.1,-.5],30,''],'tS':['t',[.5,.1,0],30,''],'tU':['t',[0,-.5,-.12],30,''],'tO':['t',[-.5,.1,-.05],30,''],
 'lF':['l',[.05,.1,-.5],30,''],'lS':['l',[-.5,.1,0],30,''],'lU':['l',[0,-.5,-.12],30,''],'lI':['l',[.5,.1,-.05],30,''],
 'tFn':['t',[.05,.1,-.5],30,'stick'],'lFn':['l',[.05,.1,-.5],30,'stick'],'lUn':['l',[0,-.5,-.12],30,'stick'],'tUn':['t',[0,-.5,-.12],30,'stick'],
 'sideN':['m',[-1.25,.15,-.1],34,'sleeve'],'topN':['m',[0,1.3,.02],34,'sleeve'],
}
# films: cn@N (a high shot at the far corner from the forehand side), sv@N (as shot@N, but after two earlier rushes: here the goalie saves it and the eye follows the puck away), shot@N, bshot@N (N frames after the release), rush@N (N frames into a rush with the thumb swinging side to side), pre@N (N frames into the skate on to the puck, thumb going out to the backhand side), cross@N, drag@N
class Film(dict):
  def __missing__(s,k):
    n,t=k.split('@');t=int(t)
    return {'shot':START+"st(110,.1,0);G.shoot(.5,0);st(%d)"%t,'bshot':START+"st(50,-.5,0);st(50,.62,0);G.shoot(.8,0);st(%d)"%t,
      'sv':'{'+POSES['carry']+'}{'+POSES['stop1']+'}'+START+"st(110,.1,0);G.shoot(.5,0);st(%d)"%t,'cn':START+"st(80,-.3,0);G.shoot(.9,.8*h);st(%d)"%t,'rush':START+"for(let n=0;n<%d;n++)st(1,.62*Math.sin(n*.2),0)"%t,'cross':START+"st(70,-.62,0);st(%d,.62,0)"%t,
      'drag':START+"st(60,-.6,.3);for(let n=0;n<%d;n++)st(1,Math.min(.3,-.6+.9*n/24),Math.max(-.65,.3-.95*n/24))"%t,
      'pre':PICK+"for(let n=0;n<%d;n++){S.tx=.6*h*Math.min(1,n/10);S.pa=1;G.frame(1/60)}G.R.render=r"%t,
      'pref':PICK+"for(let n=0;n<%d;n++){S.tx=-.6*h*Math.min(1,n/10);S.pa=1;G.frame(1/60)}G.R.render=r"%t}[n]
POSES=Film(POSES)
arg=lambda i,d:d if len(sys.argv)<=i or sys.argv[i]=='all' else sys.argv[i].split(',')
poses=[q for a in arg(3,list(POSES)) for q in ([f"{a.split(':')[0]}@{i}" for i in range(*map(int,a.split(':')[1:]))] if ':' in a else [a])];views=arg(4,['fp','eye','side','top']);hands=[int(x) for x in arg(5,['1','-1'])]
HOOK="""()=>{const o=G.R.render.bind(G.R),V=G.T.Vector3,m=new V(),n=new V();G.R.render=(s,c)=>{const Z=window.Z;G.stickM.visible=!(Z&&/stick/.test(Z[3]));if(!(Z&&/sleeve/.test(Z[3])))0;
 if(Z&&c===G.cam){G.gTop.h.matrixWorldNeedsUpdate=true;G.gTop.h.updateWorldMatrix(true,false);G.gLow.h.updateWorldMatrix(true,false);m.setFromMatrixPosition(G.gTop.h.matrixWorld);n.setFromMatrixPosition(G.gLow.h.matrixWorld);
  if(Z[0]=='m')m.lerp(n,.5);else if(Z[0]=='l')m.copy(n);if(Z[1]){c.position.set(m.x+Z[1][0]*G.S.hand,m.y+Z[1][1],m.z+Z[1][2]);c.up.set(0,1,0);if(Math.abs(Z[1][1])>Math.hypot(Z[1][0],Z[1][2])*2)c.up.set(0,0,-1)}
  c.lookAt(m);c.fov=Z[2];c.near=.02;c.updateProjectionMatrix();c.updateMatrixWorld()}o(s,c)}}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  dn=f'{folder}/dbggv{os.getpid()}.html';open(dn,'w').write(open(src).read().replace('window.G={S,','window.G={cam,T,gTop,gLow,stickM,sleeves,blade,takeOver,S,'))
  try:
    pics={}
    for fp in (True,False):
      vs=[v for v in views if (v=='fp')==fp]
      if not vs: continue
      pg=b.new_page(viewport={'width':390,'height':844} if fp else {'width':440,'height':440},device_scale_factor=2 if fp else 1.5);pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e))
      pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'));pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
      pg.goto('file://'+dn+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G',timeout=200000);pg.add_style_tag(content='#ui,#call,.bar,#vig,#edge,.hud,#hint{display:none!important}')
      if not fp: pg.evaluate(HOOK)
      for ps in poses:
        for h in hands:
          pg.evaluate("window.Z=0");pg.evaluate("h=>{"+POSES[ps]+"}",h)
          for v in vs:
            pg.evaluate("z=>{window.Z=z;G.frame(1e-6)}",VIEWS[v]);im=Image.open(io.BytesIO(pg.screenshot())).convert('RGB')
            if fp: W,H=im.size;im=im.crop((0,int(H*.42),W,H))
            im.save(f'{out}/{ps}_{h}_{v}.jpg',quality=90);pics[(ps,h,v)]=im
      pg.close()
    for v in views:
      L=[(ps,h) for ps in poses for h in hands];w,hh=pics[(L[0][0],L[0][1],v)].size;s=.5 if v=='fp' else .6;w=int(w*s);hh=int(hh*s);cols=min(len(L),6 if len(hands)==2 else 5);rows=-(-len(L)//cols)
      sh=Image.new('RGB',(cols*w,rows*hh),'#222');d=ImageDraw.Draw(sh)
      for i,(ps,h) in enumerate(L):
        x,y=(i%cols)*w,(i//cols)*hh;sh.paste(pics[(ps,h,v)].resize((w,hh),Image.LANCZOS),(x,y));d.rectangle((x,y,x+70,y+12),fill='#000');d.text((x+2,y),f"{ps} {'L' if h>0 else 'R'}",fill='#fff')
      sh.save(f'{out}/sheet_{v}.jpg',quality=88);print(f'{out}/sheet_{v}.jpg',sh.size)
  finally:
    os.remove(dn);b.close()
