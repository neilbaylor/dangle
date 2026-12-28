import re
s=open('index.html').read()
def r(a,b):
    global s
    assert a in s,a[:90]
    s=s.replace(a,b,1)
# ---- rig group so the body can turn after the shot
r("const gear=new T.Group();world.add(gear);","const rig=new T.Group(),inner=new T.Group();world.add(rig);rig.add(inner);const gear=new T.Group();inner.add(gear);")
r("world.add(a,b);return{s,a,b}","inner.add(a,b);return{s,a,b}")
# ---- blade: one lofted piece, toe curves toward the forehand face
a=s.index("const blade=(()=>");b=s.index("// Glove space:")
s=s[:a]+"""// Blade space: heel at the origin, toe along -z, forehand face on +x (left shot). The toe curves toward the forehand.
function loft(t0,t1,n,grow){const P=[],I=[],M=10;for(let i=0;i<=n;i++){const t=mix(t0,t1,i/n),z=-.33*t,cx=.055*Math.pow(clamp((t-.25)/.75,0,1),1.8),toe=Math.sqrt(Math.max(0,1-Math.pow(clamp((t-.8)/.2,0,1),2.4))),top=(.084-.006*t)*(.42+.58*toe),bot=.003+.012*Math.pow(clamp((t-.72)/.28,0,1),2)+.024*(1-toe),w=(.0085-.003*t)+grow,mid=(top+bot)/2,h=(top-bot)/2+grow;
  for(let j=0;j<M;j++){const q=j/M*6.2832,c=Math.cos(q),d=Math.sin(q);P.push(cx+Math.sign(c)*Math.pow(Math.abs(c),.35)*w,mid+Math.sign(d)*Math.pow(Math.abs(d),.35)*h,z)}
  if(i)for(let j=0;j<M;j++){const k=(j+1)%M,o=i*M;I.push(o-M+j,o+j,o-M+k,o-M+k,o+j,o+k)}}
 for(let j=1;j<M-1;j++){I.push(0,j,j+1);const o=n*M;I.push(o,o+j+1,o+j)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setIndex(I);return soften(g)}
const LIE=.6,blade=(()=>{const p=new Part();p.add(loft(-.02,1,22,0),BLACK).add(loft(.3,.985,20,.0016),CREAM);for(let i=0;i<5;i++)p.add(loft(.4+i*.12,.412+i*.12,1,.0026),'#cfd3d2');
 p.add(box(.021,.036,.2,.009,(x,y,z)=>[x,y*(1+Math.max(0,-z)*2.2),z]),BLACK,[0,.045+Math.sin(LIE)*.085,Math.cos(LIE)*.085-.012],[-LIE,0,0]).add(box(.0225,.04,.03,.009),RED,[0,.045+Math.sin(LIE)*.13,Math.cos(LIE)*.13-.012],[-LIE,0,0]);return p.build()})();gear.add(blade);
"""+s[b:]
# ---- stick pose: rigid plane through shaft and blade, blade cups the puck and hops over it
a=s.index(" const side=S.side*h,heel=");b=s.index(" const a=heel.clone().addScaledVector(dir,L-.1)")
s=s[:a]+""" const side=S.side*h,bob=Math.sin(stride*2)*(.012+S.kick*.012),hop=(1-side*side)*.05;
 const t0=V(bx+.29-(ox>0?ox*.36:-ox*.02),.76+bob,bz-.7-oy*.6),pk=V(bx+ox,0,bz-1.82-oy),fw=pk.clone().sub(t0).setY(0).normalize(),rt=V(-fw.z,0,fw.x);
 const heel=pk.clone().addScaledVector(fw,-.19).addScaledVector(rt,side*.056-.012);heel.y=.004+lift+hop;
 const hos=heel.clone().add(V(0,.045,0)),dir=t0.clone().sub(hos).normalize();
 const sx=V(0,1,0).cross(dir).normalize(),lean=side*.2;sx.applyAxisAngle(dir,lean);stick.quaternion.setFromRotationMatrix(mx.makeBasis(sx,dir,sx.clone().cross(dir)));stick.position.copy(hos).addScaledVector(dir,.1);
 blade.position.copy(heel);blade.rotation.set(lift*.9,Math.atan2(-fw.x,-fw.z),side*.24,'YXZ');
"""+s[b:]
r("S.side+=(clamp(-S.vx*.8,-1,1)-S.side)*(1-Math.exp(-dt*16));","if(Math.abs(S.vx)>.3&&S.phase=='skate')S.face=S.vx>0?-1:1;S.side+=(S.face-S.side)*(1-Math.exp(-dt*20));")
r("side:0,swing:0","side:-1,face:-1,by:0,swing:0")
# ---- grip: V of thumb and index on top of the shaft for both hands
r("[0,1,.1],[.3,.95,0],[.55,.8,.1]","[.1,1,.1],[.5,.85,0],[.8,.6,.1]")
r("[-.35,-.5,.6],[-.6,-.45,.45],[-.7,-.4,.3]","[-.72,.3,.6],[-.78,.55,.3],[-.6,.8,.1]")
r("V(.06,.05,.034).applyMatrix4","V(.05,.062,.03).applyMatrix4")
# ---- constant speed, no slow motion, carry past the net
r("const top=mix(3.3,11.5,smooth(4.5,14,g));S.v+=(top-S.v)*(1-Math.exp(-dt*(top>S.v?2.2:9)));","S.v+=(9-S.v)*(1-Math.exp(-dt*2.6));")
r("gl.cool=1.5;S.slow=.5;","gl.cool=1.5;")
r("sp=15;","sp=27;");r("done:false};S.slow=.55;","done:false};")
r("gap<4.8&&","gap<10&&")
r("S.v*=Math.exp(-dt*1.1);S.bz=Math.max(2.3,S.bz-dt*S.v);","S.veer=S.veer||(S.bx>=gl.x?1:-1);S.v=Math.min(S.v,Math.max(0,(S.bz-.2)*3.2));S.bz-=dt*S.v;S.bx+=(S.veer*2.5-S.bx)*(1-Math.exp(-dt*4.2));S.by+=(clamp(Math.atan2(S.bx,S.bz+.9),-1.15,1.15)-S.by)*(1-Math.exp(-dt*5));")
r("py:0,vx:0,shot:null","py:0,vx:0,veer:0,by:0,side:-1,face:-1,shot:null")
r("if(g>4.6){","if(g>9.5){");r("else if(g>2.6){S.tx=S.auto","else if(g>2.4){S.tx=S.auto")
r("cam.rotation.set(A<.8?-.5:-.52,yaw,","cam.rotation.set(A<.8?-.5:-.52,yaw+S.by,")
r("const h=S.hand;gear.scale.x=h;","const h=S.hand;gear.scale.x=h;rig.position.set(S.bx,0,S.bz);rig.rotation.y=S.by;inner.position.set(-S.bx,0,-S.bz);")
open('index.html','w').write(s)
h=open('hands.py').read()
h=h.replace("([2.55,.5],[.3,1.0],[-.9,.4])","([2.55,.5],[1.5,.15],[-.9,.4])");open('hands.py','w').write(h)
t=open('sim.py').read().replace("g<4.6","g<9").replace("g<3&&","g<6&&").replace("m.t>24+n%12","m.t>20+n%8").replace("m.t>24)","m.t>20)");open('sim.py','w').write(t)
