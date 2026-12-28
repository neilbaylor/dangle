# Lighting stability: films the skate-in frame by frame (60 a second, 15 m to 1 m from the goalie) at the phone's size and measures what shimmers.
#   stab.py FILE [FILE2 ...]   env: DPR=1.8  HAND=1  PATH_=straight|weave  HZ=60  SAVE=dir (keeps heat pictures)  FROM=15 TO=1
# For each window (goalie, net, ice in front of him, crowd behind the net, end boards, ice near the camera) every frame t is compared with the mean of t-1 and t+1 after all three
# have been pulled into the same shape using the camera's own projection of that window's flat patch of the world: what moves evenly with the camera cancels, what pops, crawls or sparkles
# is left over ('pop' forgives a change smaller than half the contrast already there, so a sliding outline does not count but a sparkle does). Numbers are in steps of brightness out of 255, halved in size first (what an eye sees at phone density): mean, the 99.5th percentile, and the share of points over 8.
import sys,os,base64
import numpy as np,cv2
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.abspath(__file__))
fs=[os.path.abspath(x) for x in sys.argv[1:]];DPR=float(os.environ.get('DPR','1.8'));HAND=int(os.environ.get('HAND','1'));PATH=os.environ.get('PATH_','straight');HZ=int(os.environ.get('HZ','60'));SAVE=os.environ.get('SAVE');F0=float(os.environ.get('FROM','15'));F1=float(os.environ.get('TO','1'))
J="""([HAND,PATH,HZ,F0,F1])=>{let sd=11;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;const {S,gl}=G,R=G.R,g=R.getContext(),r0=R.render.bind(R);R.render=()=>{};S.hand=HAND;S.user=true;G.reset();S.hold=true;
 const th=(n)=>PATH=='weave'?.5*Math.sin(n*.075*60/HZ):-.1;let n=0;for(let i=0;i<900&&S.pz-gl.z>F0;i++){S.tx=th(n++)*HAND;gl.cool=9;G.frame(1/60)}R.render=r0;
 window.NEXT=()=>{if(!(S.pz-gl.z>F1&&S.phase=='skate'))return null;S.tx=th(n++)*HAND;gl.cool=9;G.frame(1/HZ);const w=g.drawingBufferWidth,h=g.drawingBufferHeight,b=new Uint8Array(w*h*4),l=new Uint8Array(w*h);g.readPixels(0,0,w,h,g.RGBA,g.UNSIGNED_BYTE,b);
  for(let i=0,j=0;i<l.length;i++,j+=4)l[i]=(b[j]*77+b[j+1]*150+b[j+2]*29)>>8;let s='';for(let i=0;i<l.length;i+=32768)s+=String.fromCharCode.apply(null,l.subarray(i,i+32768));
  const c=G.cam;c.updateMatrixWorld();const vp=new G.T.Matrix4().multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse);G.sim.updateMatrixWorld();
  return [w,h,btoa(s),vp.elements,G.sim.matrixWorld.elements,[gl.x,gl.z,c.position.x,c.position.y,c.position.z,S.pz-gl.z]]}}"""
def quads(m):
  gx,gz,cx,cy,cz,gap=m[5];S=np.array(m[4]).reshape(4,4).T
  tab=lambda P:[(S@np.array([x,y,z,1.]))[:3] for x,y,z in P]
  q={'goalie':tab([(gx-.75,1.95,gz),(gx+.75,1.95,gz),(gx+.75,-.1,gz),(gx-.75,-.1,gz)]),
     'net':[(-1.25,1.5,0),(1.25,1.5,0),(1.25,-.15,0),(-1.25,-.15,0)],
     'ice by him':[(-1.7,0,.3),(1.7,0,.3),(1.7,0,4.2),(-1.7,0,4.2)],
     'crowd':[(-4.5,5.2,-6),(4.5,5.2,-6),(4.5,1.3,-6),(-4.5,1.3,-6)],
     'boards':[(-4.5,1.25,-4),(4.5,1.25,-4),(4.5,0,-4),(-4.5,0,-4)],
     'ice near':[(cx-1.3,0,cz-5.5),(cx+1.3,0,cz-5.5),(cx+1.1,0,cz-2.4),(cx-1.1,0,cz-2.4)]}
  return q
def proj(vp,P,w,h):
  M=np.array(vp).reshape(4,4).T;o=[]
  for x,y,z in P:
    v=M@np.array([x,y,z,1.]);o.append(((v[0]/v[3]+1)/2*w,(1-(v[1]/v[3]+1)/2)*h))  # readPixels rows run bottom-up: flipped once below
  return np.array(o,np.float32)
def run(pg):
  F=[];
  while 1:
    v=pg.evaluate("NEXT()")
    if not v:break
    w,h=v[0],v[1];im=np.frombuffer(base64.b64decode(v[2]),np.uint8).reshape(h,w)[::-1].copy();F.append((im,v))
  return F
def measure(F,tag):
  R={};w,h=F[0][1][0],F[0][1][1]
  for t in range(1,len(F)-1):
    Q=quads(F[t][1]);gap=F[t][1][5][5]
    for k,P in Q.items():
      p1=proj(F[t][1][3],P,w,h);x0,y0=p1.min(0);x1,y1=p1.max(0);W=int(min(max(x1-x0,8),w));H=int(min(max(y1-y0,8),h));W-=W%2;H-=H%2
      if x1<0 or x0>w or y1<0 or y0>h or W<16 or H<16:continue
      dst=np.array([[0,0],[W,0],[W,H],[0,H]],np.float32);L=[]
      for d in(-1,0,1):
        Pd=P if k!='goalie' else quads(F[t+d][1])[k]  # the goalie's patch travels with him; the rest stay put in the rink
        L.append(cv2.resize(cv2.warpPerspective(F[t+d][0],cv2.getPerspectiveTransform(proj(F[t+d][1][3],Pd,w,h),dst),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),(W//2,H//2),interpolation=cv2.INTER_AREA).astype(np.float32))
      d2=np.abs(L[0]+L[2]-2*L[1])/2
      ke=np.ones((3,3),np.uint8);pop=np.maximum(0,d2-.5*(cv2.dilate(L[1],ke)-cv2.erode(L[1],ke)))  # change bigger than half the local contrast: not an edge sliding by, a point that popped
      R.setdefault(k,[]).append((gap,float(d2.mean()),float(np.percentile(d2,99.5)),float((d2>8).mean()*100),float((pop>6).mean()*100)))
      if SAVE and t%6==0:
        os.makedirs(SAVE,exist_ok=True);cv2.imwrite(f'{SAVE}/{tag}_{k.replace(" ","_")}_{t:03d}.png',np.hstack([L[1],np.clip(d2*8,0,255)]).astype(np.uint8))
  return R
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);OUT={}
  for f in fs:
    s=open(f).read().replace('window.G={S,','window.G={cam,T,sim,takeOver,S,',1);dn=os.path.join(os.path.dirname(f),f'dbgst{os.getpid()}.html');open(dn,'w').write(s)
    pg=b.new_page(viewport={'width':402,'height':758},device_scale_factor=DPR);pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file://'+dn+'#still',wait_until='domcontentloaded');os.remove(dn);pg.wait_for_function('window.G');pg.evaluate("window.requestAnimationFrame=()=>0");pg.evaluate(J,[HAND,PATH,HZ,F0,F1])
    F=run(pg);pg.close();tag=os.path.basename(os.path.dirname(f))+'_'+os.path.basename(f).split('.')[0];OUT[f]=measure(F,tag);print(tag,len(F),'frames',F[0][0].shape,f'dpr {DPR} {PATH} hand {HAND}')
  b.close()
bands=[(9,99,'15-9 m'),(5,9,'9-5 m'),(0,5,'5-1 m')]
for k in OUT[fs[0]]:
  print(k)
  for f in fs:
    r=np.array(OUT[f].get(k,[[0,0,0,0,0]]));row=[]
    for a,b_,nm in bands:
      x=r[(r[:,0]>=a)&(r[:,0]<b_)]
      row.append(f'{nm}: mean {x[:,1].mean():5.2f} p99.5 {x[:,2].mean():5.1f} worst {x[:,2].max():5.1f} hot {x[:,3].mean():5.2f}% pop {x[:,4].mean():5.3f}%' if len(x) else f'{nm}: -')
    print('  ',(os.path.basename(os.path.dirname(f))+'/'+os.path.basename(f))[-22:].rjust(22),' | '.join(row))
