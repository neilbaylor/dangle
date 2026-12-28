s=open('v32.html').read()
def q(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:120]; s=s.replace(a,b,n)
i=s.index("function dangle(dt){"); j=s.index("function tapped(v)")
s=s[:i]+r'''// Runs in 1/240 s slices, so it feels the same at any frame rate. The blade has weight: the hands push it, it hits the puck, both feel it.
function dangle(dt){if(!dt)return;const n=Math.max(1,Math.ceil(dt*240-.01)),h=dt/n,F=1-Math.exp(-dt*30.6);
 S.idle=Math.abs(S.tx-S.txo)<.004?S.idle+dt:0;S.txo=S.tx;const X=clamp(S.tx+(S.idle>.3?.15*(Math.sin(S.t*8.6)>0?1:-1):0),-.72,.72);
 S.tyv=mix(S.tyv,(S.ty-S.tyo)/dt,F);S.txv=mix(S.txv,Math.abs(S.tx-S.txp)/dt,F);S.txp=S.tx;S.tyo=S.ty;if(S.dm!='drag'){S.ty+=(0-S.ty)*Math.min(1,dt*(S.tyv<-.3?0:1.1));S.tyo=S.ty}
 // pull the thumb back with the puck on the forehand and the wrists roll into a toe drag, quick or slow
 if(S.dm!='drag'&&(S.px-S.bx)*S.hand<.2&&S.ty<.15&&(S.tyv<-1&&-S.tyv>S.txv*.5||S.ty<-.15&&S.tyv<-.25)){S.dm='drag';S.dt0=S.t;S.dragged=true;S.tch=false;S.wob*=.3}
 for(let k=0;k<n;k++)hands(h,X);
 const vb=S._bx||0,d=S.dm=='drag';sp(S,'td',d?1:0,d?25:13,dt);
 // the blade turns to face the way the puck is being pulled: square for side to side, hooked right around it for a drag
 {const c=S.hand,yx=S.ovx*c,yy=S.ovy,sp_=Math.hypot(yx,yy);if(d&&sp_>.25)S.aim=mix(S.aim,clamp(Math.atan2(-yy,Math.max(yx,.02)),.55,1.5),1-Math.exp(-dt*16));else if(!d)S.aim=mix(S.aim,.75,1-Math.exp(-dt*6))}
 sp(S,'sl',d?1:0,d?9:7,dt);sp(S,'ld',clamp((S.pv-vb)*.055,-.2,.2),14,dt);sp(S,'cup',S.free?0:1,20,dt);
 S.pz=S.bz-1.82-S.pf;S.py=0;
 S.vx=mix(S.vx,S.pv,1-Math.exp(-dt*41.6));if(Math.abs(S.pv-vb)>.5&&Math.sign(S.pv-vb)!=S.rev){if(S.rev&&Math.abs(S.px-S.ox0)>.4)spray(S.px,0,S.pz,-S.rev*1.4,1.1,-1.3,12,.3);S.rev=Math.sign(S.pv-vb);S.ox0=S.px}}
function hands(h,X){const E=k=>1-Math.exp(-h*k);sp(S,'bx',S.tx*1.05,6,h);const vb=S._bx,acc=(v,a)=>{const d=v-S.ovx;S.ovx+=clamp(d,-a*h,a*h)};
 let p=S.px-S.bx;const err=X-p,dir=Math.sign(err)||1,rel=S.pv-vb,on=Math.abs(S.sd-S.face)<.45;let touch=false;S.sd+=(S.face-S.sd)*E(38);
 // where the hands want the blade, fore and aft
 {const w=S.dm=='drag'?24:24,to=S.dm=='drag'?S.ty:S.pf+clamp(S.ty-S.pf,-.13,.13),a=(to-S.oy)*w*w-2*w*S.ovy;S.ovy+=clamp(a,-170,170)*h;S.oy+=S.ovy*h}
 if(S.dm=='drag'){ // the toe hooks over the puck and drags it; the puck is heavy, so it trails the blade and swings in on an arc
  S.face=-S.hand;const w=21;S.ovx+=clamp((X-S.ox)*w*w-2*w*S.ovx,-150,150)*h;S.ox+=S.ovx*h;const hook=smooth(.25,.75,S.td);touch=hook>.3;
  const ax=(S.ox-p)*620-(rel-S.ovx)*44,ay=(S.oy-S.pf)*620-(S.fz-S.ovy)*44,m=Math.hypot(ax,ay),g=hook*Math.min(1,125/(m||1));S.pv+=ax*g*h;S.fz+=ay*g*h;
  const gx=S.ox-p,gy=S.oy-S.pf,l=Math.hypot(gx,gy);if(l>.1&&hook>.5){S.ox=p+gx/l*.1;S.oy=S.pf+gy/l*.1}
  const a=S.t-S.dt0;if(a>.16&&(S.tyv>.6||Math.abs(S.tyv)<.2&&(a>.5||X*S.hand>.2&&a>.3))){S.dm='hold';S.ct=0}}
 else if(S.dm=='push'){if(dir!=S.dd&&Math.abs(err)>.05)S.dd=dir;S.face=-S.dd;const gap=(p-S.ox)*S.dd,want=S.dd*clamp(Math.abs(err)*6.2+.55,0,4.3);
  if(on){acc(gap>.004?want+S.dd*Math.min(1.2,gap*14):want,gap>.004?190:105);touch=gap<.012;
   if(gap<=0){const u=(rel-S.ovx)*S.dd;if(u<0){if(!S.tch){S.tch=true;S.fz+=(Math.random()-.3)*.55;tapped(-u)}const J=-u*(u<-.8?1.22:1);S.pv+=S.dd*J*.86;S.ovx-=S.dd*J*.14}S.ox=p}
   if((S.pv-vb)*S.dd>Math.abs(want)*.9&&S.tch){S.dm='catch';S.ct=0;S.tch=false}}
  else{S.ovx=mix(S.ovx,rel+(p-S.ox)*30,E(60))}
  S.ox+=S.ovx*h}
 else if(S.dm=='catch'){S.ct+=h;S.face=S.dd;const over=on&&S.sd*S.dd>0,ahead=S.dd>0?clamp(X,p+.01,p+.42):clamp(X,p-.42,p-.01),w=30;
  S.ovx+=clamp((ahead-S.ox)*w*w-2*w*(S.ovx-rel*.35),-260,260)*h;S.ox+=S.ovx*h;
  if(over&&(p-S.ox)*S.dd>-.006){ // soft hands: the blade gives with the puck instead of stopping it dead
   const u=(rel-S.ovx)*S.dd;tapped(Math.max(0,u)*.7);if(u>0){const J=u*(1.06+u*.03);S.pv-=S.dd*J*.72;S.ovx+=S.dd*J*.28}S.fz+=(Math.random()-.35)*Math.abs(rel)*.16;S.ox=p;S.dm='hold';S.ct=0;S.dd=dir}
  else if(dir!=S.dd&&Math.abs(err)>.09&&over){S.dd=dir;S.dm='push'}
  else if(dir==S.dd&&Math.abs(err)>.22&&rel*S.dd<Math.abs(err)*3.2){S.dm='push'}
  else if(S.ct>.12&&rel*S.dd<Math.min(.35,Math.abs(err)*2)){S.dd=dir;S.dm='push'}}
 else{S.ct+=h;const w=26;S.ovx+=((p-S.ox)*w*w-2*w*(S.ovx-rel))*h;S.ox+=S.ovx*h;touch=Math.abs(p-S.ox)<.03;const f=(S.ovx-rel)*E(12);S.pv+=f;S.pv+=(vb-S.pv)*E(5.5);if(Math.abs(err)>.1&&S.ct>.04){S.dd=dir;S.dm='push';S.tch=false}}
 // ice: next to no drag, so a loose puck keeps going
 S.pv-=(S.pv-vb)*Math.min(1,h*.35);S.px+=S.pv*h;p=S.px-S.bx;if(Math.abs(p)>.86){S.px=S.bx+Math.sign(p)*.86;S.pv=vb;S.dm='push'}
 if(S.dm!='drag'){S.fz+=((S.oy-S.pf)*(touch?190:34)-S.fz*(touch?21:5))*h}else S.fz*=1-E(3);
 S.pf=clamp(S.pf+S.fz*h,-.86,.52);S.free=!touch}
'''+s[j:]
q("S.idle:0" if "S.idle:0" in s else "dm:'hold',dd:1","dm:'hold',dd:1" if "S.idle:0" not in s else "")
q("dm:'hold',dd:1","dm:'hold',dd:1,ovx:0,ovy:0,sd:-1,aim:.75,sl:0,ld:0,cup:1")
q("S.side+=(S.face-S.side)*(1-Math.exp(-dt*38));","S.side=S.phase=='skate'?S.sd:S.side+(S.face-S.side)*(1-Math.exp(-dt*38));")
# deeper pull
q("S.ty-dy/w*(dy>0?2:1.5),-.56,.42)","S.ty-dy/w*(dy>0?2.5:1.5),-.7,.42)")
q("ArrowDown:[null,-.56]","ArrowDown:[null,-.7]")
q("S.ty=mix(.34,-.55,smooth(0,.4,a))","S.ty=mix(.34,-.68,smooth(0,.4,a))")
# pose
q("sp(S,'vo',S.ox-p_,52,dt)","sp(S,'vo',S.ox-p_,85,dt)")
q("if(skating){S.fx=mix(S.gx??S.ox,p_,S.td);S.fy=mix(S.vy,S.pf,S.td)}","if(skating){S.fx=mix(S.gx??S.ox,p_+clamp(S.ox-p_,-.03,.03),S.td);S.fy=mix(S.vy,S.pf+clamp(S.oy-S.pf,-.03,.03),S.td)}")
q("applyAxisAngle(Y,-td*.95)","applyAxisAngle(Y,-td*S.aim-S.ld*h*(1-td))")
q("addScaledVector(fw,-.19-td*.06)","addScaledVector(fw,-.185-S.sl*.095)")
q("side*(.13+td*.42)","side*(.13+td*.42+S.cup*.07)")
open('index.html','w').write(s)
