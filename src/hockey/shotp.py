s=open('v33.html').read()
def q(a,b):
    global s
    assert a in s,a[:110]; s=s.replace(a,b,1)
# --- load the shot: blade turns square to the net behind the puck, sweeps it forward, then it goes
q("S.phase='shot';S.swing=1;gl.st=S.t;gl.caught=false;","const near=clamp((S.pz-gl.z-1)/1.6,0,1),p0=S.px-S.bx,bh=p0*S.hand>.3,fc=bh?S.hand:-S.hand,far=Math.abs(S.side-fc)>.6,W=(far?.15:.1)*near;S.p0=p0;S.bh=bh;S.face=fc;S.far=far;S.tw=S.t+W;S.phase='shot';S.swing=1;gl.st=S.tw;gl.caught=false;")
q("T:d/sp,t:0,done:false};gl.sx","T:d/sp,t:-W,w:W,f:S.pf,done:false};gl.sx")
q(" if(S.shot){const s=S.shot,z0=S.pz;s.t+=dt;"," if(S.shot&&!(S.shot.w>0)){const s=S.shot,z0=S.pz;s.t+=dt;")
q("S.phase=='shot')want=S.t-gl.st<","S.phase=='shot')want=S.t-gl.st<")
q("||S.phase=='shot'||(S.phase=='save'&&(gl.cover","||S.phase=='shot'&&S.t>=gl.st||(S.phase=='save'&&(gl.cover")
q("{const sh=S.phase=='shot'||","{const sh=S.phase=='shot'&&S.t>=gl.st||")
q("function tracer(dt){const on=S.phase=='shot';","function tracer(dt){const on=S.phase=='shot'&&!(S.shot?.w>0);")
q("const live=S.phase!='skate'","const live=S.phase!='skate'&&!(S.shot?.w>0)")
# carried on the blade until release; runs after the body has moved
q(" S.swing=Math.max(0,S.swing-dt*2.6);",""" if(S.phase=='shot'&&S.shot.w>0){const s=S.shot;s.t+=dt;const k=clamp(1+s.t/s.w,0,1),j=S.far?clamp((k-.4)/.6,0,1):k,e=j*j,c=Math.min(1,s.w/.1);S.px=S.bx+S.p0*(1-.12*e);S.pf=s.f+c*(.24*j*j*(1.5-.5*j)-.07*Math.sin(j*3.1416)*(1-j));S.pz=S.bz-1.82-S.pf;s.a.set(S.px,.02,S.pz);s.T=Math.hypot(S.px-s.b.x,S.pz)/23;if(s.t>=0){s.w=0;s.t=0;spray(S.px,0,S.pz+.1,(s.b.x-S.px)*1.5,1.3,-2.6,14,.35)}}
 S.swing=Math.max(0,S.swing-dt*2.6);""")
# --- pose
q("if(!skating){const tuck=S.foc;ox=mix(ox,-.12,tuck);oy=mix(oy,-.12,tuck);const f=Math.sin(sw*Math.PI)*.5+(1-sw)*.1;oy+=f*.55;lift=f*.42}",
"""if(!skating){const r=S.t-S.tw,tuck=S.shot&&S.tw?S.foc*smooth(.17,.46,r):S.foc;if(S.shot?.w>0&&S.phase=='shot'){S.fx=p_;S.fy=S.pf;ox=p_*h;oy=S.pf}
  // follow through: up and at the target, blade still square, then bring it back
  const g_=clamp(r/.14,0,1),f=S.tw?1-(1-g_)*(1-g_):0,up=S.tw?smooth(-.02,.18,r):0;ox=mix(ox-f*.1*(S.bh?-1:1),-.12,tuck);oy=mix(oy+f*.17,-.12,tuck);lift=up*(1-tuck)*.4}
 {const sq=!skating&&S.tw&&S.t-S.tw<.3,fh=S.face*h<0;sp(S,'yw',sq?(S.bh?-1.25:1.3):skating?(fh?.5+clamp(-ox,0,.6)*.2:-.4-clamp(ox,0,.6)*.3):.3,sq?46:30,dt)}""")
q("applyAxisAngle(Y,-td*S.aim-S.ld*h*(1-td))","applyAxisAngle(Y,(S.yw-S.ld*h)*(1-td)-td*S.aim)")
q("(v,k=.75)=>v.applyAxisAngle(dir,td*k)","(v,k=.75)=>v.applyAxisAngle(dir,k*(td-S.yw*(1-td)*.4))")
q("ld:0,cup:1","ld:0,cup:1,yw:.5,tw:0,bh:false,p0:0")
q("sp(S,'vs',S.side,46,dt)","sp(S,'vs',S.side,sk?46:80,dt)")
q('hop=(1-side*side)*.1','hop=(1-side*side)*(skating?.1:.13)')
open('index.html','w').write(s)
