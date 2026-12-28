# the goalie at one chosen moment, from every outside camera, large: gview.py OUT.jpg FILE:SCENE:FRAME[:HAND] ...   one row per argument
# Env: VIEWS=front,side,q,back,low,q2 (cameras of gfilm.py), SZ=420 picture size, PX=640 drawn size, ZM=1 (narrow the lens: 2 = twice as close), AT=x,y,z look-at offset
import sys,os,io,base64
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw
import gfilm
D=os.path.dirname(os.path.abspath(__file__))
# more moments than gfilm.py has: high reaches, a low glove save made on his knees
gfilm.SC.update({'gloveH':(7,"-.1","if(n==0)G.shoot(.95,.8)","S.phase=='save'&&gl.caught",2,3,14),'blockH':(7,"-.1","if(n==0)G.shoot(.95,-.8)","S.phase=='save'&&!gl.caught&&!gl.ks&&!gl.cover",2,3,14),'gloveL':(7,"-.1","if(n==0)G.shoot(.12,.55)","S.phase=='save'&&gl.caught",2,3,14),'blockL':(7,"-.1","if(n==0)G.shoot(.12,-.55)","S.phase=='save'&&!gl.caught&&!gl.ks&&!gl.cover",2,3,14)})
J="""([gap,pre,ev,want,hand,views,NF,zm,at])=>{const {S,gl,T}=G,h=hand,R=G.R,r0=R.render.bind(R);const E=new Function('n','h','G','S','gl',ev),W=want?new Function('S','gl','return '+want):null;let sc=null;
 const setv=(c,v)=>{const a=G.arc.a,cs=Math.cos(a),sn=Math.sin(a),gx=gl.x*cs+gl.z*sn,gz=-gl.x*sn+gl.z*cs,rx=(x,z)=>x*cs+z*sn,rz=(x,z)=>-x*sn+z*cs;c.position.set(gx+rx(v[0],v[2]),v[1],gz+rz(v[0],v[2]));c.fov=v[6]/zm;c.aspect=1;c.up.set(0,1,0);c.lookAt(gx+rx(v[3]+at[0],v[5]+at[2]),v[4]+at[1],gz+rz(v[3]+at[0],v[5]+at[2]));c.updateProjectionMatrix();c.updateMatrixWorld()};
 const r1=(s,c)=>{if(c.isPerspectiveCamera){sc=s;setv(c,views[0])}r0(s,c)};
 const run=(seed,show)=>{let sd=seed;const rnd=()=>(sd=sd*16807%2147483647)/2147483647;Math.random=()=>window.BITE>0?0.01:window.BITE<0?0.99:rnd();window.BITE=0;R.render=()=>{};gl.mem.length=0;gl.spots.length=0;gl.lean=0;gl.high=0;S.goals=0;S.hand=hand;S.user=true;S.t=0;if(gl.vis)for(const k in gl.vis)if(k[0]=='_')gl.vis[k]=0;G.reset();S.hold=true;
   for(let i=0;i<1200&&S.pz-gl.z>gap;i++){S.tx=pre*h;gl.cool=9;G.frame(1/60)}gl.cool=0;gl.seen=S.ox0;
   const out=[];
   for(let n=0;n<=NF;n++){E(n,h,G,S,gl);const sh=show&&n==NF;R.render=sh?r1:()=>{};G.frame(1/60);
     if(sh){out.push(document.getElementById('c').toDataURL('image/jpeg',.93));for(let i=1;i<views.length;i++){setv(G.cam,views[i]);R.clear();r0(sc,G.cam);out.push(document.getElementById('c').toDataURL('image/jpeg',.93))}}}
   R.render=r0;return [out,W?!!W(S,gl):true,S.phase]};
 if(W){for(let s=11;s<400;s+=7){const r=run(s,false);if(r[1])return run(s,true)[0]}return []}
 return run(11,true)[0]}"""
if __name__=='__main__':
  out=sys.argv[1];VW=os.environ.get('VIEWS','front,side,q,back,low,q2').split(',');SZ=int(os.environ.get('SZ','420'));PX=int(os.environ.get('PX','640'));ZM=float(os.environ.get('ZM','1'));AT=[float(x) for x in os.environ.get('AT','0,0,0').split(',')]
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);rows=[]
    for a in sys.argv[2:]:
      q=a.split(':');f,c,nf=q[0],q[1],int(q[2]);hand=int(q[3]) if len(q)>3 and q[3] else 1
      gap,pre,ev,want,n0,st,nn=gfilm.SC[c]
      f=os.path.abspath(f);dn=f'{os.path.dirname(f)}/dbggv{os.getpid()}.html';open(dn,'w').write(open(f).read().replace('window.G={S,',gfilm.EXP,1))
      pg=b.new_page(viewport={'width':PX,'height':PX},device_scale_factor=1);pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e))
      pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
      pg.goto('file://'+dn+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G');os.remove(dn);pg.evaluate("window.requestAnimationFrame=()=>0;")
      fr=pg.evaluate(J,[gap,float(pre),ev,want,hand,[[float(x) for x in gfilm.CAM[v].split(',')] for v in VW],nf,ZM,AT]);pg.close()
      if not fr: print('no result for',a);continue
      ims=[Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB').resize((SZ,SZ),Image.LANCZOS) for d in fr]
      row=Image.new('RGB',(sum(x.width for x in ims)+2*len(ims),SZ+14),(20,20,20));x=0
      for im in ims: row.paste(im,(x,14));x+=im.width+2
      ImageDraw.Draw(row).text((3,1),a.replace(D+'/','')+'  '+' '.join(VW),fill=(255,255,255));rows.append(row)
    b.close()
  sheet=Image.new('RGB',(max(r.width for r in rows),sum(r.height for r in rows)),(20,20,20));y=0
  for r in rows: sheet.paste(r,(0,y));y+=r.height
  sheet.save(out,quality=88);print(out,sheet.size)
