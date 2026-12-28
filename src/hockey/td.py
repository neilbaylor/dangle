s=open('index.html').read()
def q(a,b):
    global s
    assert a in s,a[:100]; s=s.replace(a,b,1)
# ---- input: pulling the thumb back reaches all the way to the skates
q("S.ty=clamp(S.ty-dy/w*1.1,-.28,.4)","S.ty=clamp(S.ty-dy/w*(dy>0?2.3:1.5),-.78,.42)")
q("ArrowDown:[null,-.28]","ArrowDown:[null,-.75]")
# ---- physics
q("const err=X-p,dir=Math.sign(err)||1","S.tyv=mix(S.tyv,(S.ty-S.tyo)/dt,.4);S.tyo=S.ty;if(S.dm!='drag'){S.ty+=(0-S.ty)*Math.min(1,dt*(S.tyv<-.3?0:1.1));S.tyo=S.ty}\n if(S.dm!='drag'&&S.tyv<-1&&S.ty<.15&&p*S.hand<.2){S.dm='drag';S.dt0=S.t;S.dragged=true;S.tch=false;S.wob*=.3}\n const err=X-p,dir=Math.sign(err)||1")
q(" if(S.dm=='push'){"," if(S.dm=='drag'){ // toe drag: wrists roll over, the toe hooks the far side of the puck and pulls it in\n  S.face=-S.hand;S.ox+=(X-S.ox)*E(15);touch=Math.abs(S.side-S.face)<.6;if(touch)S.pv+=(vb+(S.ox-p)*15-S.pv)*E(24);const a=S.t-S.dt0;if(a>.14&&(S.tyv>.6||Math.abs(S.tyv)<.2&&a>.5)){S.dm='hold';S.ct=0}}\n else if(S.dm=='push'){")
q("S.pf=clamp(S.pf+S.fz*dt,-.36,.52);","S.pf=clamp(S.pf+S.fz*dt,-.82,.52);")
q("S.pv-=(S.pv-vb)*Math.min(1,dt*.35);","S.td+=((S.dm=='drag'?1:0)-S.td)*E(S.dm=='drag'?17:8);S.pv-=(S.pv-vb)*Math.min(1,dt*.35);")
q("pr:0,fz:0","pr:0,fz:0,td:0,tyv:0,tyo:0,dt0:0,dragged:false,sold:false,run:0")
q("Object.assign(S,{pv:0,pf:0,fz:0,","S.run++;Object.assign(S,{td:0,tyv:0,tyo:0,dragged:false,sold:false,pv:0,pf:0,fz:0,")
# ---- the goalie buys it: he goes with the puck to the outside
q("let want;if(gl.bite>0)","if(S.phase=='skate'&&S.dm=='drag'&&!S.sold&&gap<10&&gl.bite<=0&&S.t-S.dt0>.06){S.sold=true;if(Math.abs(S.px)>.28+lv*.035){gl.bite=1;gl.dir=Math.sign(S.px);gl.cool=1.5;spray(gl.x,0,gl.z,gl.dir*-1.5,1.6,.6,18)}}\n let want;if(gl.bite>0)")
q("finish('goal',S.py>.75?","finish('goal',S.dragged?'Toe drag':S.py>.75?")
# ---- pose: blade closes over the puck, stick stands up, hands come back to the hip, legs spread
q("const t0=V(","const pull=smooth(.08,.75,-oy),td=S.td;const t0=V(")
q("fw=pk.clone().sub(t0).setY(0).normalize()","_=t0.lerp(V(bx+.46+ox*.15,.98+bob,bz-.2),pull),fw=pk.clone().sub(t0).setY(0).normalize()")
q(".normalize();rt.set(-fw.z,0,fw.x);const heel=pk.clone().addScaledVector(fw,-.19)",".normalize().applyAxisAngle(Y,td*.8);rt.set(-fw.z,0,fw.x);const heel=pk.clone().addScaledVector(fw,-.19-td*.085)")
q("heel.y=.004+lift+hop;","heel.y=.004+lift+hop*(1-td)+td*.075;")
q("blade.rotation.set(lift*.9,","blade.rotation.set(lift*.9-td*.25,")
q("side*.15,'YXZ')","side*(.15+td*.7),'YXZ')")
q("setGlove(gTop,sTop,a,dir,lerp3(","const rollW=v=>v.applyAxisAngle(dir,td*.75);setGlove(gTop,sTop,a,dir,rollW(lerp3(")
i=s.index("rollW(lerp3(");j=s.index("]),1,",i);s=s[:j]+"]).normalize()),1,"+s[j+5:]
i=s.index("setGlove(gLow,sLow,b,dir,lerp3(");s=s[:i]+s[i:].replace("setGlove(gLow,sLow,b,dir,lerp3(","setGlove(gLow,sLow,b,dir,rollW(lerp3(",1);j=s.index("]),-1,",i);s=s[:j]+"]).normalize()),-1,"+s[j+6:]
q("V(bx+.62,.74,bz-.1)","V(bx+.62+pull*.1,.74+pull*.24,bz-.1+pull*.42)");q("V(bx+.36,1.3,bz+.32)","V(bx+.36,1.3,bz+.32+pull*.2)")
q("const x=mix(S.bx+s*(.2+out*.2*going)","const wide=(Math.abs(S.ox)*.09+S.td*.12)*(1-k),x=mix(S.bx+s*(.2+wide+out*.2*going)")
q("clamp(-S.vx*.017,-.06,.06)","clamp(-S.vx*.017,-.06,.06)+S.td*.05*S.hand")
q("1.66-S.skid*.2","1.66-S.td*.07-S.skid*.2")
# ---- demo alternates between the fake and the toe drag
q("function autopilot(){const g=S.pz-gl.z;","function autopilot(){const g=S.pz-gl.z,h=S.hand;if(S.run%2==0){if(g>8.5){S.tx=Math.sin(S.t*4.6)*.4;S.ty=0}else if(!S.auto){S.tx=-.62*h;S.ty=.34;if((S.px-S.bx)*h<-.5)S.auto=S.t}else{const a=S.t-S.auto;S.tx=mix(-.6,.34,smooth(.1,.55,a))*h;S.ty=mix(.34,-.72,smooth(0,.42,a));if(a>.62)shoot(.55)}return}")
q("Drag to stickhandle. Fake one way, pull it back, let go to shoot.","Drag to stickhandle, let go to shoot. For a toe drag, reach wide, then pull down and in.")
q("Drag to stickhandle. Fake one way, pull it back, let go to shoot.","Drag to stickhandle, let go to shoot. For a toe drag, reach wide, then pull down and in.")
open('index.html','w').write(s)
