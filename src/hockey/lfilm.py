# Lighting stills at the phone's size (402x758 page, pixel ratio 1.8 by default), same seeds every time: lfilm.py OUTDIR FILE [HAND=1] [DPR=1.8]
# Writes OUTDIR/{r12,r6,r2,save,goal,home}.png (whole canvas) and crops {goalie,net,ice,stands}.png, plus sheet.jpg (all of them on one page).
import sys,os,io,base64
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw
D=os.path.dirname(os.path.abspath(__file__))
out,f=sys.argv[1],os.path.abspath(sys.argv[2]);HAND=int((sys.argv+['']*9)[3] or 1);DPR=float((sys.argv+['']*9)[4] or 1.8);os.makedirs(out,exist_ok=True)
J="""([HAND])=>{let sd=11;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;const {S,gl}=G,R=G.R,r0=R.render.bind(R),off=()=>{R.render=()=>{}},on=()=>{R.render=r0},cv=R.domElement,out={};
 const snap=(k)=>{on();G.frame(1/60);out[k]=cv.toDataURL('image/png');off()};
 const pr=(x,y,z,tab)=>{const v=new G.T.Vector3(x,y,z);if(tab)G.sim.localToWorld(v);v.project(G.cam);return [(v.x+1)/2,(1-v.y)/2]};
 off();S.hand=HAND;S.user=false;G.reset();for(let i=0;i<50;i++)G.frame(1/60);snap('home');
 S.user=true;G.reset();S.hold=true;const to=(d)=>{for(let i=0;i<900&&S.pz-gl.z>d&&S.phase=='skate';i++){S.tx=-.1*HAND;gl.cool=9;G.frame(1/60)}};
 to(12);snap('r12');to(6);snap('r6');out.gbox=[pr(gl.x-.75,1.95,gl.z,1),pr(gl.x+.75,-.1,gl.z,1)];out.nbox=[pr(-1.25,1.5,0,0),pr(1.25,-.15,0,0)];to(2);snap('r2');
 gl.cool=0;G.shoot(.5,0);for(let k=0;k<400&&!S.wait;k++){G.frame(1/60);if(k==24)snap('save')}snap('save2');
 G.takeOver();S.hold=true;for(let k=0;k<200&&S.pre>0;k++)G.frame(1/60);for(let k=0;k<400&&S.pz-gl.z>5&&S.phase=='skate';k++){S.tx=HAND*.2;G.frame(1/60)}G.shoot(.8,.84*HAND);
 for(let k=0;k<400&&!S.wait;k++){if(k<30)gl.x=-.88*HAND;G.frame(1/60);if(S.phase=='goal'&&!out.goal&&S.lamp>0&&S.lamp<.8)snap('goal')}snap('goal2');out.ph=S.phase;return out}"""
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  s=open(f).read().replace('window.G={S,','window.G={cam,T,sim,takeOver,S,',1);dn=os.path.join(os.path.dirname(f),f'dbglf{os.getpid()}.html');open(dn,'w').write(s)
  pg=b.new_page(viewport={'width':402,'height':758},device_scale_factor=DPR);pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e))
  pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file://'+dn+'#still',wait_until='domcontentloaded');os.remove(dn);pg.wait_for_function('window.G');pg.evaluate("window.requestAnimationFrame=()=>0")
  o=pg.evaluate(J,[HAND]);b.close()
I={}
for k,v in o.items():
  if isinstance(v,str) and v.startswith('data:'):I[k]=Image.open(io.BytesIO(base64.b64decode(v.split(',')[1]))).convert('RGB');I[k].save(f'{out}/{k}.png')
w,h=I['r6'].size
def box(im,bx,pad=0):
  (x0,y0),(x1,y1)=bx;return im.crop((int(max(0,min(x0,x1))*w),int(max(0,min(y0,y1))*h),int(min(1,max(x0,x1))*w),int(min(1,max(y0,y1))*h)))
C={'goalie':box(I['r6'],o['gbox']),'net':box(I['r6'],o['nbox']),'ice':I['r12'].crop((0,int(h*.5),w,h)),'stands':I['r12'].crop((0,0,w,int(h*.42)))}
for k,v in C.items():v.save(f'{out}/{k}.png')
# one page: three across of whole frames at half size, then the crops
T=[('r12',I['r12']),('r6',I['r6']),('r2',I['r2']),('save',I['save']),('goal',I.get('goal',I['goal2'])),('goal2',I['goal2']),('home',I['home'])]
tw,th=w//2,h//2;sheet=Image.new('RGB',(tw*4,th*2+14*2),(255,255,255));d=ImageDraw.Draw(sheet)
for i,(k,im) in enumerate(T):
  x,y=(i%4)*tw,(i//4)*(th+14);sheet.paste(im.resize((tw,th),Image.LANCZOS),(x,y+14));d.text((x+3,y+1),k,fill=(0,0,0))
sheet.save(f'{out}/sheet.jpg',quality=90)
cw=max(C['goalie'].size[0],C['net'].size[0]);z=Image.new('RGB',(C['goalie'].size[0]*2+C['net'].size[0]*2+w,max(C['goalie'].size[1]*2,C['net'].size[1]*2,C['ice'].size[1]+C['stands'].size[1])),(255,255,255))
g2=C['goalie'].resize((C['goalie'].size[0]*2,C['goalie'].size[1]*2),Image.NEAREST);n2=C['net'].resize((C['net'].size[0]*2,C['net'].size[1]*2),Image.NEAREST)
z.paste(g2,(0,0));z.paste(n2,(g2.size[0],0));z.paste(C['stands'],(g2.size[0]+n2.size[0],0));z.paste(C['ice'],(g2.size[0]+n2.size[0],C['stands'].size[1]));z.save(f'{out}/crops.jpg',quality=92)
print(out,o.get('ph'),I['r6'].size)
