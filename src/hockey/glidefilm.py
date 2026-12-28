# skating and toe-drag contact sheets in the phone view (390x844), game clock stepped at 60 a second, thumb scripted:
#   glidefilm.py OUT.jpg FILE:SCENE[:HAND[:VIEW]] ...      one row per argument
# SCENE: straight, carveF, carveB (thumb held wide to forehand / backhand), pickup, pickupF (thumb to the forehand on the way), start (first second of a rush),
#        td (toe drag kept on the forehand), tdx (pulled across to the backhand), tdshot (pulled across, then shot), tdslow, stop (shot, then the stop)
# HAND: 1 or -1.  VIEW: game (default), side, front, top, back, q (outside cameras on the skater).  Env: CROP=0 keeps whole frames, N= frames per row, STEP= frames between pictures, ZOOM=px keeps a box that wide around the puck (drawn at twice the size), BOT=1 keeps only the bottom of the view (feet), PER= pictures per line, SCALE=
import sys,os,io,base64
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw
D=os.path.dirname(os.path.abspath(__file__))
SC={ # name: (start gap to goalie or 'pre', frame->[x (forehand negative), y] as JS, event JS run each frame with n, default first frame, step, count)
 'straight':(24,"[-.1,0]","",0,5,14),
 'start':(99,"[-.1,0]","",0,5,14),
 'carveF':(22,"[-.1-.54*Math.min(1,n/8),0]","",0,6,14),
 'carveB':(22,"[-.1+.74*Math.min(1,n/10),0]","",0,6,14),
 'weave':(22,"[.62*Math.sin(n*.075),0]","",0,6,14),
 'pickup':('pre',"[0,0]","",0,7,14),
 'pickupF':('pre',"[-.5*Math.min(1,n/10),0]","",0,7,14),
 'td':(14,"n<20?[-.1-.4*Math.min(1,n/8),.25*Math.min(1,n/8)]:n<44?[-.5+.15*(n-20)/24,.25-.8*(n-20)/24]:n<62?[-.35,-.55]:[-.35,Math.min(.1,-.55+(n-62)*.06)]","",14,4,14),
 'tdx':(14,"n<20?[-.1-.52*Math.min(1,n/8),.3*Math.min(1,n/8)]:n<44?[-.62+.92*(n-20)/24,.3-.85*(n-20)/24]:[.3,Math.min(-.05,-.55+(n-44)*.1)]","",14,4,14),
 'tdslow':(15,"n<20?[-.1-.5*Math.min(1,n/8),.25*Math.min(1,n/8)]:n<70?[-.6+.9*(n-20)/50,.25-.75*(n-20)/50]:[.3,Math.min(-.1,-.5+(n-70)*.1)]","",14,5,14),
 'tdshot':(14,"n<20?[-.1-.52*Math.min(1,n/8),.3*Math.min(1,n/8)]:n<44?[-.62+.92*(n-20)/24,.3-.85*(n-20)/24]:[.3,Math.min(-.05,-.55+(n-44)*.1)]","if(n==52)G.shoot(.7,.6*h)",16,4,14),
 # stickhandling (dangle agent): slow wide, fast tight, a double move (eased steps), a dangle into a toe drag pulled across and out the other side, a toe drag round the goalie's stick in tight
 'dslow':(20,"[.6*Math.sin(n*.075),0]","",0,6,14),
 'dfast':(16,"[.3*Math.sin(n*.3),0]","",0,2,14),
 'dmed':(16,"[.5*Math.sin(n*.16),0]","",0,3,14),
 'dbl':(12,"((e)=>[n<10?-.35:n<23?-.35+.95*e((n-10)/5):n<39?.6-1.2*e((n-23)/6):.62-1.22*(1-e((n-39)/6)),0])(u=>{u=Math.max(0,Math.min(1,u));return u*u*(3-2*u)})","",6,3,14),
 'dtd':(13,"((e)=>n<14?[-.3+.8*e(n/7),0]:n<30?[.5-1.08*e((n-14)/8),.3*e((n-14)/8)]:n<52?[-.58+.9*e((n-30)/22),.3-.9*e((n-30)/22)]:[.32-.9*e((n-52)/9),-.6+.6*e((n-52)/9)])(u=>{u=Math.max(0,Math.min(1,u));return u*u*(3-2*u)})","",8,4,14),
 # dangle13: three quick ones across and back, a pull right across the body, a swing wide (held past the edge), a dangle straight into a shot, a dangle into a shot from in tight (the stop follows)
 'triple':(12,"((e)=>[n<8?-.3:n<22?-.3+.9*e((n-8)/6):n<36?.6-1.2*e((n-22)/6):n<50?-.6+1.2*e((n-36)/6):.6-1.22*e((n-50)/6),0])(u=>{u=Math.max(0,Math.min(1,u));return u*u*(3-2*u)})","",6,4,15),
 'across':(12,"((e)=>[n<10?-.55:-.55+1.17*e((n-10)/9),0])(u=>{u=Math.max(0,Math.min(1,u));return u*u*(3-2*u)})","",6,3,14),
 'swing':(20,"[n<8?.1:n<70?.72:-.72,0]","S.ov=n<8?0:.3",4,8,14),
 'dshot':(9,"((e)=>[n<8?-.3:n<22?-.3+.9*e((n-8)/6):.6-1.1*e((n-22)/6),0])(u=>{u=Math.max(0,Math.min(1,u));return u*u*(3-2*u)})","if(n==30)G.shoot(.6,0)",16,2,14),
 'dstop':(4.4,"((e)=>[n<4?-.3:-.3+.85*e((n-4)/6),0])(u=>{u=Math.max(0,Math.min(1,u));return u*u*(3-2*u)})","if(n==12)G.shoot(.6,0)",4,4,14),
 'tdnear':(7.5,"n<20?[-.1-.52*Math.min(1,n/8),.3*Math.min(1,n/8)]:n<44?[-.62+.92*(n-20)/24,.3-.85*(n-20)/24]:[.3,Math.min(-.05,-.55+(n-44)*.1)]","",14,4,14),
 # shots from a settled puck (stick agent): low and high off the forehand, one off the backhand
 'shlow':(8,"[-.3,0]","if(n==24)G.shoot(.1,0)",22,1,18),
 'shhigh':(8,"[-.3,0]","if(n==24)G.shoot(.95,.5*h)",22,1,18),
 'shback':(9,"[.55,0]","if(n==30)G.shoot(.6,0)",28,1,18),
 'stopN':(2.7,"[-.1,0]","if(n==1)G.shoot(.6,0)",0,5,14),
 'stopW':(4.6,"[.6,0]","if(n==1)G.shoot(.6,0)",0,5,14),
 'stop':(4.6,"[-.1,0]","if(n==1)G.shoot(.6,0)",0,5,14),
 # after the result (player2): a goal into the far corner with the goalie held away from it, a save; fake then shot; fake across the body
 'goal':(5.2,"[-.1,0]","if(n==0)G.shoot(.8,-.84*h);if(n<30)G.gl.x=.88*h",0,8,14),
 'save':(5.2,"[-.1,0]","if(n==1)G.shoot(.5,0)",0,8,14),
 'goalb':(5.2,"[.5,0]","if(n==1)G.shoot(.8,-.84*h);if(n<30)G.gl.x=.88*h",0,8,14),
}
VIEWS={'feetE':'FM.x,1.7,FM.z+.75','feetS':'FM.x+2.6,.22,FM.z-.05','feetR':'FM.x-2.6,.22,FM.z-.05','feetF':'FM.x+.3,.3,FM.z-2.6','feetQ':'FM.x+1.7,.7,FM.z-1.9','feetB':'FM.x-.5,.5,FM.z+2.5','bltop':'S.bx-.2*S.hand,3.2,S.bz-1.75','blside':'S.bx-3.4*S.hand,.5,S.bz-1.9','neartop':'S.px,2.6,S.pz+.35','near':'S.px-.25*S.hand,.5,S.pz-1.3','nearb':'S.px+.9*S.hand,.45,S.pz+.5','side':'S.bx+5,.9,S.bz-.7','sideR':'S.bx-5,.9,S.bz-.7','front':'S.bx+.0,1.0,S.bz-5.5','top':'S.bx,5.5,S.bz-.69','q':'S.bx+3,1.6,S.bz-4','qR':'S.bx-3,1.6,S.bz-4','back':'S.bx,1.4,S.bz+4.5','low':'S.bx+2.2,.3,S.bz-3'}
out=sys.argv[1];rows=[];C=os.environ.get('CROP','1')=='1';SCALE=float(os.environ.get('SCALE','.5'));BOT=os.environ.get('BOT');ZOOM=os.environ.get('ZOOM')
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for r,a in enumerate(sys.argv[2:]):
    q=a.split(':')+['']*3;f,sc=q[:2];hand=int(q[2] or 1);view=q[3] or 'game'
    gap,thumb,ev,n0,step,N=SC[sc];N=int(os.environ.get('N',N));step=int(os.environ.get('STEP',step));n0=int(os.environ.get('FROM',n0))
    s=open(f).read().replace('window.G={S,','window.G={cam,T,takeOver,legs,blade,puck,S,',1)
    if view!='game':
      a0="    cam.updateProjectionMatrix();\n    const gz";assert a0 in s
      tg='FM.x,.14,FM.z' if view.startswith('feet') else 'S.px,.05,S.pz' if view.startswith('near') else 'S.bx-.2*S.hand,.05,S.bz-2.05' if view.startswith('bl') else 'S.bx,.5,S.bz-.75'
      s=s.replace(a0,"    if(S.mode=='play'&&S.user){const P_=(x,y,z)=>new T.Vector3(outX(x,z),y,outZ(x,z));const FM={x:(legs[0].a.position.x+legs[1].a.position.x)/2,z:(legs[0].a.position.z+legs[1].a.position.z)/2};cam.fov="+os.environ.get('FOV','17')+";cam.position.copy(P_("+VIEWS[view]+"));cam.lookAt(P_("+tg+"))}\n"+a0,1)
    dn=os.path.join(os.path.dirname(os.path.abspath(f)),f'dbggf{os.getpid()}.html');open(dn,'w').write(s)
    pg=b.new_page(viewport={'width':390,'height':844} if view=='game' else {'width':620,'height':520},device_scale_factor=2 if ZOOM or os.environ.get('BOX') else 1);pg.set_default_timeout(250000);pg.on('pageerror',lambda e:print('ERR',e))
    pg.route('**/three.min.js',lambda r:r.fulfill(path=D+'/node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file://'+dn+'#still',wait_until='domcontentloaded');pg.wait_for_function('window.G');pg.evaluate("window.requestAnimationFrame=()=>0")
    fs=pg.evaluate("""([gap,hand,n0,step,N,thumb,ev])=>{let sd=11;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;const {S,gl}=G,h=hand,r=G.R.render.bind(G.R),off=()=>{G.R.render=()=>{}},on=()=>{G.R.render=r};
      const th=new Function('n','S','return '+thumb),E=new Function('n','h','G','S',ev),cv=G.R.domElement,out=[];off();S.hand=hand;
      if(gap=='pre'){S.user=false;G.reset();G.takeOver();S.hold=true}else{S.user=true;G.reset();S.hold=true;for(let i=0;i<900&&S.pz-gl.z>gap;i++){S.tx=-.1*h;gl.cool=9;G.frame(1/60)}gl.cool=0}
      for(let n=0;n<n0+step*N;n++){const [x,y]=th(n,S);if(gap=='pre'){if(S.pre>0){if(x||S.pa){S.tx=x*h;S.pa=1}}else S.tx=x*h}else{S.tx=x*h;if(S.phase=='skate'&&(y||S.dm=='drag'||n>0))S.ty=y}
        E(n,h,G,S);const shot=n>=n0&&(n-n0)%step==0;if(shot)on();G.frame(1/60);if(shot){G.puck.updateWorldMatrix(true,false);const pp=new G.T.Vector3().setFromMatrixPosition(G.puck.matrixWorld).project(G.cam);out.push([n,cv.toDataURL('image/jpeg',.9),S.dm+' td'+S.td.toFixed(1),pp.x,pp.y]);off()}}
      return out}""",[gap,hand,n0,step,N,thumb,ev]);pg.close();os.remove(dn)
    ims=[]
    if os.environ.get('VID'):
      os.makedirs(os.environ['VID'],exist_ok=True)
      for k,(n,u,lab,px,py) in enumerate(fs): open(os.environ['VID']+'/%04d.jpg'%k,'wb').write(base64.b64decode(u.split(',')[1]))
    for n,u,lab,px,py in fs:
      im=Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB');w,h=im.size
      if os.environ.get('BOX') and view=='game': bx_=[float(v) for v in os.environ['BOX'].split(',')];im=im.crop((int(bx_[0]*w),int(bx_[1]*h),int(bx_[2]*w),int(bx_[3]*h)))
      elif ZOOM and view=='game': cx,cy,z=(px+1)/2*w,(1-py)/2*h,int(ZOOM);im=im.crop((int(cx-z),int(cy-z*.8),int(cx+z),int(cy+z*1.2)))
      elif view=='game' and (C or BOT): im=im.crop((0,int(h*(.62 if BOT else .38)),w,h))
      im=im.resize((int(im.size[0]*SCALE),int(im.size[1]*SCALE)),Image.LANCZOS);d=ImageDraw.Draw(im);d.text((3,2),str(n)+(' '+lab if sc.startswith('td') else ''),fill=(255,0,0));ims.append(im)
    PER=int(os.environ.get('PER','5'));iw,ih=ims[0].size;row=Image.new('RGB',(iw*min(PER,len(ims)),ih*((len(ims)+PER-1)//PER)+12),(255,255,255))
    for i,im in enumerate(ims): row.paste(im,(iw*(i%PER),12+ih*(i//PER)))
    ImageDraw.Draw(row).text((3,0),f"{os.path.basename(os.path.dirname(os.path.abspath(f)))}/{os.path.basename(f)} {sc} {'left' if hand>0 else 'right'} shot, {view}",fill=(0,0,0));rows.append(row)
  b.close()
W=max(r.size[0] for r in rows);sheet=Image.new('RGB',(W,sum(r.size[1] for r in rows)),(255,255,255));y=0
for r in rows: sheet.paste(r,(0,y));y+=r.size[1]
sheet.save(out,quality=88);print(out,sheet.size)
