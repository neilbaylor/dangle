# the goalie on contact sheets, game clock stepped at 60 a second: gfilm.py OUT.jpg FILE:SCENE[:HAND[:VIEW]] ...   one row per argument
# SCENE: see SC below (stance, weave, wide, glove, blocker, pad, kick, chest, cover, five, top, deke, dekeshot, bite, biteL, flinch, poke, aglove, apad, agoal, ...)
# VIEW: game (default; the phone view 390x844), front, side, q, top, back, low (outside cameras on the goalie, 500x500)
# Env: ZOOM=px (game view: keep a box that wide round the goalie, drawn larger), N=, STEP=, FROM= (frames after the event of the first picture), PER= pictures per line, HZ=60, H=row picture height
import sys,os,io,base64
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw
D=os.path.dirname(os.path.abspath(__file__))
# name: (gap at which the event runs, thumb x before (times hand), event JS (n = frames since event; h hand), wanted result as JS or '', first frame, step, count)
SC={
 'stance':(15,"-.1","S.tx=-.1*h",'',0,14,12),
 'weave':(13,"-.1","S.tx=.62*Math.sin(n*.075)*h",'',0,6,14),
 'wide':(13,"-.1","S.tx=.66*h",'',0,8,14),
 'wideF':(13,"-.1","S.tx=-.66*h",'',0,8,14),
 'glove':(7,"-.1","if(n==0)G.shoot(.75,.6)",  "S.phase=='save'&&gl.caught",2,3,14),
 'blocker':(7,"-.1","if(n==0)G.shoot(.7,-.6)", "S.phase=='save'&&!gl.caught&&!gl.ks&&!gl.cover",2,3,14),
 'pad':(7,"-.1","if(n==0)G.shoot(.05,.3)", "S.phase=='save'&&gl.ks==1",2,3,14),
 'kick':(7,"-.1","if(n==0)G.shoot(.05,-.7)", "S.phase=='save'&&gl.ks==-1",2,3,14),
 'chest':(7,"-.1","if(n==0)G.shoot(.5+Math.random()*.3,(Math.random()-.5)*.14)", "S.phase=='save'&&gl.cover=='T'",2,3,14),
 'cover':(7,"-.1","if(n==0)G.shoot(.1,.04)", "S.phase=='save'&&gl.cover=='C'",2,3,14),
 'kickS':(7,"-.1","if(n==0)G.shoot(.05,-.7);if(S.phase=='shot')window.d0=gl.d", "S.phase=='save'&&gl.ks&&window.d0<0.25",14,3,14),
 'padS':(7,"-.1","if(n==0)G.shoot(.05,.7);if(S.phase=='shot')window.d0=gl.d", "S.phase=='save'&&gl.ks&&window.d0<0.25",14,3,14),
 'blockS':(7,"-.1","if(n==0)G.shoot(.7,-.7);if(S.phase=='shot')window.d0=gl.d", "S.phase=='save'&&!gl.caught&&!gl.ks&&!gl.cover&&window.d0<0.25",14,3,14),
 'gloveS':(7,"-.1","if(n==0)G.shoot(.75,.7);if(S.phase=='shot')window.d0=gl.d", "S.phase=='save'&&gl.caught&&window.d0<0.25",14,3,14),
 'five':(6,"0","if(n==0)G.shoot(.02,(Math.random()-.5)*.3)", "S.phase=='goal'&&Math.abs(S.bx2*.9-gl.x)<.2&&S.by2<.3",10,2,14),
 'top':(7,"-.1","if(n==0)G.shoot(.9,.7)", "S.phase=='goal'",2,3,14),
 'low':(7,"-.1","if(n==0)G.shoot(.05,-.75)", "S.phase=='goal'",2,3,14),
 'deke':(6,"-.35","S.tx=(n<12?-.35:.62)*h",'',0,4,14),
 'dekeshot':(6,"-.35","S.tx=(n<12?-.35:n<26?.62:-.62)*h;if(n==40)G.shoot(.3)",'',10,4,14),
 'bite':(7.5,"-.12","if(n==0){window.BITE=1;G.fake()}if(n==3)window.BITE=0",'',0,4,14),
 'biteA':(7.5,"-.12","if(n==0){window.BITE=1;G.fake(.7)}if(n==3)window.BITE=0",'',0,4,14),
 'biteB':(7.5,"-.12","if(n==0){window.BITE=1;G.fake(-.7)}if(n==3)window.BITE=0",'',0,4,14),
 'bitetop':(7.5,"-.12","if(n==0){window.BITE=1;G.fake()}if(n==3)window.BITE=0;if(n==22)G.shoot(.9,.6)",'S.phase=="goal"',14,3,14),
 'flinch':(7.5,"-.12","if(n==0){window.BITE=-1;G.fake()}if(n==16)window.BITE=0",'',0,3,14),
 'poke':(6,"0","S.tx=0",'',20,4,14),
 # afterwards: long looks at what he does once it is decided
 'aglove':(7,"-.1","if(n==0)G.shoot(.75,.6)",  "S.phase=='save'&&gl.caught",10,12,14),
 'ablocker':(7,"-.1","if(n==0)G.shoot(.7,-.6)", "S.phase=='save'&&!gl.caught&&!gl.ks&&!gl.cover",10,12,14),
 'apad':(7,"-.1","if(n==0)G.shoot(.05,.3)", "S.phase=='save'&&gl.ks==1",10,12,14),
 'akick':(7,"-.1","if(n==0)G.shoot(.05,-.7)", "S.phase=='save'&&gl.ks==-1",10,12,14),
 'achest':(7,"-.1","if(n==0)G.shoot(.5+Math.random()*.3,(Math.random()-.5)*.14)", "S.phase=='save'&&gl.cover=='T'",10,12,14),
 'acover':(7,"-.1","if(n==0)G.shoot(.1,.04)", "S.phase=='save'&&gl.cover=='C'",10,12,14),
 'agoal':(7,"-.1","if(n==0)G.shoot(.9,.7)", "S.phase=='goal'",10,26,14),
 'agoalB':(7,"-.1","if(n==0)G.shoot(.9,-.7)", "S.phase=='goal'",10,26,14),
 'alow':(7,"-.1","if(n==0)G.shoot(.05,-.75)", "S.phase=='goal'",10,26,14),
}
CAM={'cf':'0,1.05,3.0,0,.78,0,30','cq':'1.9,1.2,2.4,0,.78,0,30','cs':'3.0,1.0,0.2,0,.78,.1,30','cb':'-1.6,1.3,-2.4,0,.78,0,30','hd':'.45,1.5,1.1,0,1.42,.1,30','gl':'-1.0,1.0,2.6,.35,.5,.3,30','front':'0,1.0,4.6,0,.72,0,26','side':'4.6,1.0,.3,0,.72,.2,26','q':'3.0,1.3,3.6,0,.7,.1,26','top':'0,5.5,.6,0,0,.25,26','back':'0,1.5,-4.4,0,.7,.3,28','low':'1.6,.35,3.6,0,.6,0,28','q2':'-3.0,1.3,3.6,0,.7,.1,26'}
EXP='window.G={GST:typeof GST=="undefined"?{}:GST,cam,T,GG:G,pads,mitt,block,torso,head,gStick,arc,takeOver,poseGoalie,S,'
J="""([gap,pre,ev,want,hand,view,N0,ST,NN,hz])=>{const {S,gl,T}=G,h=hand,R=G.R,r0=R.render.bind(R);const E=new Function('n','h','G','S','gl',ev),W=want?new Function('S','gl','return '+want):null;
 const r1=view?(s,c)=>{if(c.isPerspectiveCamera){const v=view,a=G.arc.a,cs=Math.cos(a),sn=Math.sin(a),gx=gl.x*cs+gl.z*sn,gz=-gl.x*sn+gl.z*cs,rx=(x,z)=>x*cs+z*sn,rz=(x,z)=>-x*sn+z*cs;c.position.set(gx+rx(v[0],v[2]),v[1],gz+rz(v[0],v[2]));c.fov=v[6];c.aspect=1;c.up.set(0,1,0);c.lookAt(gx+rx(v[3],v[5]),v[4],gz+rz(v[3],v[5]));c.updateProjectionMatrix();c.updateMatrixWorld()}r0(s,c)}:r0;
 const run=(seed,show)=>{let sd=seed;const rnd=()=>(sd=sd*16807%2147483647)/2147483647;Math.random=()=>window.BITE>0?0.01:window.BITE<0?0.99:rnd();window.BITE=0;R.render=()=>{};gl.mem.length=0;gl.spots.length=0;gl.lean=0;gl.high=0;S.goals=0;S.hand=hand;S.user=true;S.t=0;if(gl.vis)for(const k in gl.vis)if(k[0]=='_')gl.vis[k]=0;G.reset();S.hold=true;
   for(let i=0;i<1200&&S.pz-gl.z>gap;i++){S.tx=pre*h;gl.cool=9;G.frame(1/60)}gl.cool=0;gl.seen=S.ox0;
   const out=[],k=hz/60,last=N0+ST*(NN-1);
   for(let m=0;m<=last*k;m++){const n=Math.floor(m/k);if(m%k==0)E(n,h,G,S,gl);const sh=show&&m%k==0&&n>=N0&&(n-N0)%ST==0;R.render=sh?r1:()=>{};G.frame(1/hz);
     if(sh){const g=G.GG.getWorldPosition(new T.Vector3());g.y=.75;g.project(G.cam);out.push([document.getElementById('c').toDataURL('image/jpeg',.9),n,S.phase,(S.pz-gl.z).toFixed(1),g.x,g.y])}}
   R.render=r0;return [out,W?!!W(S,gl):true]};
 if(W){for(let s=11;s<400;s+=7){const r=run(s,true);if(r[1])return r[0].concat([['seed',s]])}return []}
 return run(11,true)[0]}"""
if __name__=='__main__':
  out=sys.argv[1];Z=int(os.environ.get('ZOOM','0'));PER=int(os.environ.get('PER','14'));HZ=int(os.environ.get('HZ','60'));RH=int(os.environ.get('H','0'))
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);rows=[]
    for a in sys.argv[2:]:
      q=a.split(':');f,c=q[:2];hand=int(q[2]) if len(q)>2 and q[2] else 1;view=q[3] if len(q)>3 else 'game'
      gap,pre,ev,want,n0,st,nn=SC[c];n0=int(os.environ.get('FROM',n0));st=int(os.environ.get('STEP',st));nn=int(os.environ.get('N',nn))
      f=os.path.abspath(f);dn=f'{os.path.dirname(f)}/dbggf{os.getpid()}.html';open(dn,'w').write(open(f).read().replace('window.G={S,',EXP,1))
      W,H=(390,844) if view=='game' else (500,500)
      pg=b.new_page(viewport={'width':W,'height':H},device_scale_factor=1);pg.set_default_timeout(280000);pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print(m.text[:300]) if 'RERUN' in m.text else None)
      pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
      pg.goto('file://'+dn+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G');os.remove(dn);pg.evaluate("window.requestAnimationFrame=()=>0;"+(':'.join(q[4:])))
      fr=pg.evaluate(J,[gap,float(pre),ev,want,hand,[float(x) for x in CAM[view].split(',')] if view!='game' else None,n0,st,nn,HZ]);pg.close()
      ims=[]
      for d in fr:
        if d[0]=='seed':continue
        im=Image.open(io.BytesIO(base64.b64decode(d[0].split(',')[1]))).convert('RGB')
        if view=='game' and Z:
          cx=(d[4]*.5+.5)*im.width;cy=(1-(d[5]*.5+.5))*im.height;x0=int(max(0,min(im.width-Z,cx-Z/2)));y0=int(max(0,min(im.height-Z,cy-Z*.55)));im=im.crop((x0,y0,x0+Z,y0+Z)).resize((300,300),Image.LANCZOS)
        elif view=='game': im=im.crop((0,150,390,700)).resize((234,330),Image.LANCZOS)
        else: im=im.resize((300,300),Image.LANCZOS)
        if RH: im=im.resize((im.width*RH//im.height,RH),Image.LANCZOS)
        ImageDraw.Draw(im).text((3,2),f'{d[1]} {d[2]} {d[3]}',fill=(255,255,0));ims.append(im)
      if not ims: print('no result for',a);continue
      for i in range(0,len(ims),PER):
        r=ims[i:i+PER];row=Image.new('RGB',(sum(x.width for x in r)+2*len(r),r[0].height+14),(20,20,20));x=0
        for im in r: row.paste(im,(x,14));x+=im.width+2
        ImageDraw.Draw(row).text((3,1),a.replace(D+'/','') if i==0 else '',fill=(255,255,255));rows.append(row)
    b.close()
  sheet=Image.new('RGB',(max(r.width for r in rows),sum(r.height for r in rows)),(20,20,20));y=0
  for r in rows: sheet.paste(r,(0,y));y+=r.height
  sheet.save(out,quality=86);print(out,sheet.size)
