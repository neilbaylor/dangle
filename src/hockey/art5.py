s=open('index.html').read()
def r(a,b):
    global s
    assert s.count(a)>=1,a[:110]; s=s.replace(a,b,1)
# motion
i=s.index("S.veer=S.veer||(S.bx>=gl.x?1:-1);const won=");j=s.index("  if(!on&&S.v==0&&!S.rest)S.rest=S.t;",i)
s=s[:i]+"""S.veer=S.veer||(S.bx>=gl.x?1:-1);
  // hockey stop: glide in at full speed, throw the feet sideways, dig in and scrape to a halt
  const BR=7.6,END=4.5,on=S.bz<BR&&S.v>0,ease=k=>1-Math.exp(-dt*k);if(on&&!S.sk0){S.sk0=S.bz;S.skx=S.bx;S.dec=S.v*S.v/(2*Math.max(1.5,S.bz-END));S.stopX=S.veer*mix(2.2,1.05,smooth(2.4,4.3,S.bz-1.5))}
  if(on){const near=smooth(0,1.6,S.v);S.v=Math.max(0,S.v-dt*S.dec*mix(.55,1,near))}S.bz-=dt*S.v;S.bx+=((S.stopX||S.veer*1.6)-S.bx)*ease(S.sk0?3.4:1.5)*(S.v>.3?1:0);
  const sq=!!S.sk0;S.by+=((sq?S.veer*.38:0)-S.by)*ease(sq?13:4);S.br+=((on?1:0)-S.br)*ease(on?16:3.2);
  S.skid+=((on?1:sq?.86:0)-S.skid)*ease(on?17:3);
  if(on&&S.v>.25){const w=S.v/9,c=Math.cos(S.by),d=Math.sin(S.by);S.spr=(S.spr||0)+dt*(500+w*1500);const n=S.spr|0;S.spr-=n;
   for(let q=0;q<n;q++){const lz=-1.42+(q%2?-.2:.14),lx=(Math.random()-.5)*.5,x=S.bx+lx*c+lz*d,z=S.bz-lx*d+lz*c,f=Math.random();
    if(q%9==0)puff(x,z-.1,lx*3.2-S.veer*.5,.5+w*1.1*f,-S.v*.75-1.1-f*1.6,.16+w*.2);else spray(x,0,z-.06,lx*4.4-S.veer*.6,1+w*3.4*f,-S.v*.85-1.2-f*2.4,1,.35+w*.5*f)}}
  if(sq){S.sk1=S.bz;if(on||!S.rest)S.skx1=S.bx}
"""+s[j:]
r("rest:0,side:-1","rest:0,br:0,stopX:0,spr:0,side:-1")
# snow: fine chips plus soft puffs that grow and thin out
r("snow=[...Array(SN)].map(()=>({l:0,","snow=[...Array(SN)].map(()=>({l:0,L:1,g:0,")
r("float k=SIZE;a=min(1.,k*1.4);gl_PointSize=clamp(uH*k*.034/-p.z,1.5,uH*.03);","float k=SIZE;if(k<0.){k=-k;float q=floor(k);a=(k-q)*.6;gl_PointSize=min(uH*q*.01/-p.z,uH*.16);soft=1.;}else{soft=0.;a=min(1.,k*1.4);gl_PointSize=clamp(uH*k*.034/-p.z,1.5,uH*.03);}")
r("vertexShader:`uniform float uH;varying float a;","vertexShader:`uniform float uH;varying float a,soft;")
r("fragmentShader:`varying float a;void main(){float d=length(gl_PointCoord-.5)*2.;float s=1.-smoothstep(.25,1.,d);","fragmentShader:`varying float a,soft;void main(){float d=length(gl_PointCoord-.5)*2.;float s=1.-smoothstep(mix(.25,0.,soft),1.,d);")
r("s.l=.35+Math.random()*.4;s.k=k*(.7+Math.random()*.8);","s.g=0;s.l=.35+Math.random()*.4;s.k=k*(.7+Math.random()*.8);")
r("// shaved strip the skates","""function puff(x,z,vx,vy,vz,k){const s=snow[sn++%SN];s.L=s.l=.5+Math.random()*.45;s.g=k*(.8+Math.random()*.6);s.p.set(x,.05,z);s.v.set(vx+(Math.random()-.5)*.7,vy,vz+(Math.random()-.5)*.7)}
// shaved strip the skates""")
r("s.l-=dt;s.v.y-=7*dt;","s.l-=dt;if(s.g){const k=Math.exp(-dt*3.4);s.v.multiplyScalar(k);s.v.y-=.5*dt}else s.v.y-=7*dt;")
r("const k=s.l>0?Math.min(1.5,s.l*4)*s.k:0;","let k=0;if(s.l>0){if(s.g){const u=s.l/s.L;k=-(Math.max(1,Math.round(100*s.g*(1.7-u)))+.98*Math.min(1,u*1.5)*smooth(0,.12,1-u))}else k=Math.min(1.5,s.l*4)*s.k}")
# scrape marks follow the path
i=s.index("if(skidM.visible){const a=");j=s.index("}poseGoalie(S.t)",i)
s=s[:i]+"""if(skidM.visible){const c=Math.cos(S.by),d=Math.sin(S.by),f=1.5,x0=S.skx-d*f,z0=S.sk0-c*f+.25,x1=S.skx1-d*f,z1=S.sk1-c*f-.12;skidM.position.set((x0+x1)/2,.004,(z0+z1)/2);skidM.rotation.y=Math.atan2(x0-x1,z0-z1);skidM.scale.set(.5,1,Math.max(.01,Math.hypot(x0-x1,z0-z1)))"""+s[j:]
# legs
r("x=mix(S.bx+s*(.2+wide+out*.2*going),S.bx+s*.17+S.veer*.16,k)","x=mix(S.bx+s*(.2+wide+out*.2*going),S.bx+s*.07,k)")
r("bz-.9-lead*.09,k)","bz-1.42-lead*.19,k)")
r("S.veer*.7,k),-s*out*.16*going+S.veer*k*.5,'YXZ')","S.veer*1.02,k),-s*out*.16*going-S.veer*k*(.2+S.br*.34),'YXZ')")
r("hip=V(S.bx+s*.15,.7-k*.08,bz+.12)","hip=V(S.bx+s*.15,.7-k*.06,bz+.12-k*.1)")
r("S.bx+s*.15-S.veer*.05,k),.47-k*.03+q*.05*going,bz-.6+out*.12*going-k*.03)","S.bx+s*.13+S.veer*.07,k),.47+k*.05+q*.05*going,bz-.6+out*.12*going-k*(.36+lead*.1))")
# eyes: drop, look down at the edges, lurch, settle
r("-S.skid*.2+bump*.035","-S.br*.2-S.skid*.1+bump*.03")
r("S.bz+S.skid*.16)","S.bz+S.br*.12)")
r("const live=S.phase!='skate',foc=","const lean=S.br*(A<.8?.17:.13);const live=S.phase!='skate',foc=")
r("smooth(0,.5,S.t-gl.st);","smooth(0,.5,S.t-gl.st)*(1-S.br);")
r("cam.rotation.set(mix(A<.8?-.5:-.52,pi,foc)","cam.rotation.set(mix(A<.8?-.5:-.52,pi-lean-bump*.035,foc)")
r("+S.veer*S.skid*.1-S.veer*bump*.04","+S.veer*S.br*.1-S.veer*bump*.03")
r("S.veer*S.skid*.1,'YXZ')","S.veer*S.br*.1,'YXZ')")
open('index.html','w').write(s)
