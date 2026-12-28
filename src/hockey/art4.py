exec(open('art.py').read().split("s=open('sculpt.py')")[0])
s=open('index.html').read()
def r(a,b):
    global s
    assert s.count(a)>=1,a[:100]; s=s.replace(a,b,1)
# ---- quick normals for the re-shaped tubes
r("const sq=(a,e)=>","""// normals straight from the ring grid: a fraction of the work of the general routine
function gridN(p,n,R,M,ST,cap){for(let i=0;i<R;i++){let a=i-1,b=i+1;if(b<R&&ST[i]===ST[b])b++;if(a>=0&&ST[i]===ST[a])a--;a=Math.max(0,a);b=Math.min(R-1,b);
 const e=cap?(i==0?-1:i==R-1?1:0):0;for(let j=0;j<M;j++){const l=(i*M+(j+M-1)%M)*3,q=(i*M+(j+1)%M)*3,A=(a*M+j)*3,B=(b*M+j)*3,ux=p[q]-p[l],uy=p[q+1]-p[l+1],uz=p[q+2]-p[l+2],vx=p[B]-p[A],vy=p[B+1]-p[A+1],vz=p[B+2]-p[A+2];
  let x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx,k=Math.sqrt(x*x+y*y+z*z);const v=Math.sqrt(vx*vx+vy*vy+vz*vz)||1;if(k<1e-12){x=vx*(e||1);y=vy*(e||1);z=vz*(e||1);k=v}
  x/=k;y/=k;z/=k;if(e){x+=e*vx/v;y+=e*vy/v;z+=e*vz/v;k=Math.sqrt(x*x+y*y+z*z)||1;x/=k;y/=k;z/=k}const o=(i*M+j)*3;n[o]=x;n[o+1]=y;n[o+2]=z}}}
const sq=(a,e)=>""")
i=s.index("g.attributes.position.needsUpdate=true;g.computeVertexNormals();");j=s.index("return o}",i)
s=s[:i]+"gridN(p,g.attributes.normal.array,R,M,ST,true);g.attributes.position.needsUpdate=g.attributes.normal.needsUpdate=true};"+s[j:]
r("g.setAttribute('position',new T.BufferAttribute(new Float32Array(R*M*3),3).setUsage(T.DynamicDrawUsage));","for(const k of['position','normal'])g.setAttribute(k,new T.BufferAttribute(new Float32Array(R*M*3),3).setUsage(T.DynamicDrawUsage));")
r("g.setAttribute('position',new T.BufferAttribute(new Float32Array((SR+1)*SM*3),3).setUsage(T.DynamicDrawUsage));","for(const k of['position','normal'])g.setAttribute(k,new T.BufferAttribute(new Float32Array((SR+1)*SM*3),3).setUsage(T.DynamicDrawUsage));")
# sleeve: folds worked out once
i=s.index("  for(let j=0;j<SM;j++){const a=j/SM*6.28319,c=Math.cos(a),d=Math.sin(a);\n   const f=");j=s.index("const skateG=",i)
s=s[:i]+"""  const bk=.5+bend;for(let j=0;j<SM;j++){const o=i*SM+j,c=CS[j],d=SN_[j],r=r0+F1[o]*bk+F2[o],x=c*r,y=d*r;p[o*3]=P.x+N.x*x+B.x*y;p[o*3+1]=P.y+N.y*x+B.y*y-.006*near*d*d;p[o*3+2]=P.z+N.z*x+B.z*y}}
 const A=sl.g.attributes;gridN(p,A.normal.array,SR+1,SM,ST);A.position.needsUpdate=A.normal.needsUpdate=true}
"""+s[j:]
r("function skin(sl,S0,E,W){const p=sl.g.attributes.position,","""const CS=[],SN_=[],F1=[],F2=[];for(let j=0;j<SM;j++){CS.push(Math.cos(j/SM*6.28319));SN_.push(Math.sin(j/SM*6.28319))}
for(const t of ST){const near=Math.exp(-Math.pow((t-.52)/.2,2)),cuff=smooth(.8,.97,t);for(let j=0;j<SM;j++){const a=j/SM*6.28319;F1.push(Math.sin(t*44+Math.sin(a*2+.7)*1.5)*.011*near);F2.push(Math.sin(t*27-a*2+1)*.0065*(1-near*.5)+Math.sin(t*88+a)*.0045*cuff)}}
function skin(sl,S0,E,W){const p=sl.g.attributes.position.array,""")
# stripe lies on the pants
i=s.index(" const X=V(o.s,0,.12)");j=s.index(" o.c.shape((t,i,put,M)=>",i)
s=s[:i]+""" const pr=(t,a)=>mix(.078,.096,t)+(t<.03?-.014:0)+.005*Math.sin(a*3+t*14)+.004*Math.sin(t*38+a*2),a0=B.x*o.s>0?1.5708:-1.5708;
 o.st.shape((t,i,put,M)=>{const T_=mix(.1,.99,t);P.copy(knee).lerp(hip,T_-.04);for(let j=0;j<M;j++){const out=j<5,a=a0+(out?(j-2)*.15:(6-j)*.26),r=pr(T_,a)+(out?.0045-Math.abs(j-2)*.001:-.012),c=Math.cos(a)*r,d=Math.sin(a)*r*.92;put(j,P.x+N.x*c+B.x*d,P.y+N.y*c+B.y*d,P.z+N.z*c+B.z*d)}});
"""+s[j:]
r("const w=mix(.078,.096,t),fl=t<.03?-.014:0;for(let j=0;j<M;j++){const a=j/M*6.28319,r=w+fl+.005*Math.sin(a*3+t*14)+.004*Math.sin(t*38+a*2),","for(let j=0;j<M;j++){const a=j/M*6.28319,r=pr(t,a),")
# ---- grip
r("function setGlove(g,sl,at,shaft,back,side,elbow,shoulder){const b=back.clone().addScaledVector(shaft,-back.dot(shaft)).normalize(),w=shaft.clone().cross(b).multiplyScalar(side);",
  "function setGlove(g,sl,on,shaft,back,side,elbow,shoulder){const b=back.clone().addScaledVector(shaft,-back.dot(shaft)).normalize(),w=shaft.clone().cross(b).multiplyScalar(side),at=on.clone().addScaledVector(w,.018*GS).addScaledVector(b,-.001*GS); // the shaft runs through the middle of the fist\n")
r("const a=heel.clone().addScaledVector(dir,L-.03),b=heel.clone().addScaledVector(dir,L-.47-oy*.08)","const a=hos.clone().addScaledVector(dir,L-.082),b=hos.clone().addScaledVector(dir,L-.5-oy*.08+Math.max(0,ox)*.12)")
r("bx+.215-(ox>0?ox*.46:ox*.2)","bx+.215+(ox>0?ox*.1:-ox*.2)")
r("[.5,0,.6]).normalize()),1,","[.45,.55,.45]).normalize()),1,")
# ---- colour mode: mirror pass uses the same shader programs as the main pass
r("{colorSpace:T.SRGBColorSpace,samples:0})","{colorSpace:T.SRGBColorSpace,samples:0})");
r("iceU={uR:{value:1}","iceU={uR:{value:1}")
i=s.index("const MIR=");j=s.index(",iceU=",i);s=s[:j]+s[j:].replace(",iceU=",";MIR.isXRRenderTarget=true;MIR.texture.internalFormat='RGBA8'; // same output mode as the screen, so materials aren't re-checked twice a frame\nconst iceU=",1)
r("texture2D(tM,sc-vec2(0.,by)).rgb*.3;","texture2D(tM,sc-vec2(0.,by)).rgb*.3;mr=pow(mr,vec3(2.2));")
r("snowA.updateRange.count=i*3;snowK.updateRange.count=i;","snowA.clearUpdateRanges();snowK.clearUpdateRanges();snowA.addUpdateRange(0,i*3);snowK.addUpdateRange(0,i);")
# ---- per-second easing
r("S.tyv=mix(S.tyv,(S.ty-S.tyo)/dt,.4)","S.tyv=mix(S.tyv,(S.ty-S.tyo)/dt,1-Math.exp(-dt*30.6))");r("Math.abs(S.tx-S.txp)/dt,.4)","Math.abs(S.tx-S.txp)/dt,1-Math.exp(-dt*30.6))")
r("S.vx=mix(S.vx,S.pv,.5)","S.vx=mix(S.vx,S.pv,1-Math.exp(-dt*41.6))");r("S.ts=mix(S.ts,1,.15)","S.ts=mix(S.ts,1,1-Math.exp(-raw*9.75))")
r("function poseCam(){","function poseCam(){const ez=k=>1-Math.exp(-(S.dt||.0167)*k);")
r("S.hand-roll)*.12","S.hand-roll)*ez(7.7)");r("-yaw)*.08","-yaw)*ez(5)");r("mix(S.foc,1,.16)","mix(S.foc,1,ez(10.5))")
r("else{F.x+=(fx-F.x)*.3;F.y+=(fy-F.y)*.3;F.z+=(fz-F.z)*.3}","else{const k=ez(21.4);F.x+=(fx-F.x)*k;F.y+=(fy-F.y)*k;F.z+=(fz-F.z)*k}")
r("jit=S.skid*S.v*.0012;cam.position.set(S.bx+(Math.random()-.5)*jit","jit=S.skid*S.v*.0005;cam.position.set(S.bx+Math.sin(S.t*53)*jit");r("(Math.random()-.5)*jit+Math.sin(stride*2)","Math.sin(S.t*71+1)*jit+Math.sin(stride*2)")
# sharpness changes wait for a break in play
r("if(a<19.5)return;","if(a<19.5||a<40&&S.phase=='skate'&&S.user)return;")
open('index.html','w').write(s)
s=open('sculpt.py').read()
i=s.index("g.box((.05,-.05,.012)");j=s.index("G=g.mesh",i)
s=s[:i]+"""g.box((.048,-.05,.012),(.029,.019,.02),.018,T_,(0,.6,.55),.02).box((.03,-.0675,-.0085),(.024,.0175,.018),.0168,T_,(0,.72,.5),.016).box((.006,-.0795,-.0275),(.0215,.0162,.0152),.0148,T_,(0,.42,.3),.009).box((-.022,-.0815,-.0335),(.017,.0152,.0138),.0132,T_,(0,-.12,.05),.008)
"""+s[j:]
open('sculpt.py','w').write(s)
