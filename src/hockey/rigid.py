s=open('v34.html').read()
def q(a,b):
    global s
    assert a in s,a[:110]; s=s.replace(a,b,1)
i=s.index(" const pull=smooth(.05,.55,-oy),td=S.td;"); j=s.index("poseStick(hos,dir,sx);",i)+len("poseStick(hos,dir,sx);")
s=s[:i]+r''' // One rigid stick. The hands pick the line of the shaft and roll it; the blade can only go where that takes it.
 const pull=smooth(.05,.6,-oy),td=S.td,sh_=S.reach,t0=V(bx+(cam.aspect<.8?.33:.4)+(ox>0?-ox*.1:ox*.38),0,bz-.6);if(!skating)t0.lerp(V(bx+.46-S.skid*.1,0,bz-.6),S.foc);t0.lerp(V(bx+.4+ox*.1,0,bz-.36),pull);t0.x+=sh_*(S.bh?-.27:.1);t0.z-=Math.abs(sh_)*.1;
 const pk=V(bx+ox,0,bz-1.82-oy),fw=pk.clone().sub(t0).setY(0).normalize(),rt=V(-fw.z,0,fw.x),el=LIE-td*.04-lift*.7,ce=Math.cos(el),se=Math.sin(el),dir=fw.clone().multiplyScalar(-ce);dir.y=se;
 const f=dir.clone().multiplyScalar(-Math.cos(LIE)).addScaledVector(fw,Math.sin(LIE)*Math.cos(S.yw)*se).addScaledVector(Y,Math.sin(LIE)*Math.cos(S.yw)*ce).addScaledVector(rt,-Math.sin(LIE)*Math.sin(S.yw));f.y*=.35;f.normalize().applyAxisAngle(Y,sh_*(S.bh?-.28:.34)-td*.5);
 const yb=dir.clone().addScaledVector(f,-dir.dot(f)).normalize().lerp(V(0,1,0),mix(.45,.88,td));yb.addScaledVector(f,-yb.dot(f)).normalize();const zb=f.clone().negate(),sx=yb.clone().cross(zb),at_=.185+S.sl*.085,heel=pk.clone().addScaledVector(f,-at_).addScaledVector(sx,side*.066-.066*Math.pow(clamp((at_/.36-.22)/.78,0,1),1.75));
 heel.y=.004+lift+hop*(1-td*.5)+Math.max(0,-f.y)*.35;blade.position.copy(heel);blade.quaternion.setFromRotationMatrix(mx.makeBasis(sx,yb,zb));
 const hos=heel.clone().addScaledVector(yb,.045);poseStick(hos,dir,sx);'''+s[j:]
q("function poseGear(dt){","const LIE=.55; // angle between shaft and ice when the blade sits flat\nfunction poseGear(dt){")
# roll of the shaft, and how far the hands come across for a shot
i=s.index("sp(S,'yw',sq?");j=s.index("sq?46:30,dt)}",i)+len("sq?46:30,dt)}")
s=s[:i]+"const d_=skating&&S.dm=='drag';sp(S,'yw',sq?(S.bh?-1.25:1.25):d_?-1.2:skating?(fh?.95:-.85-clamp(ox,0,.6)*.3)-S.ld*h:.3,sq?40:26,dt);sp(S,'reach',sq?1:0,sq?26:9,dt)}"+s[j:]
q("(v,k=.75)=>v.applyAxisAngle(dir,k*(td-S.yw*(1-td)*.4))","(v,k=.5)=>v.applyAxisAngle(dir,-k*S.yw)")
q("yw:.5,","yw:.5,reach:0,")
q('top=(.087-.006*u)','top=(.1-.006*u)')
q('const L=1.5,blade','const L=1.57,blade');q('L-0.575-oy*.05','L-.59-oy*.05');q('[-.7,-.5,.35],[-.74,-.48,.35],[-.88,-.34,.3]','[-.82,-.06,.36],[-.88,0,.32],[-.95,.06,.3]');q('r0=.11,r1=.077','r0=.105,r1=.067');q('oy+f*.17,','oy+f*.08,')
q('V(bx+0.56,.7,bz+.1+pull*.1),V(bx+0.56,.9,bz+.44)','V(bx+0.56,.7,bz+.1+pull*.1-sh_*.3),V(bx+0.56,.9,bz+.44-sh_*.42)')
q('bz-.24+ar*.3),V(bx-0.4,.8-ar*.3,bz+.4+ar*.2)','bz-.24+ar*.3-sh_*.3),V(bx-0.4,.8-ar*.3,bz+.4+ar*.2-sh_*.42)')
open('index.html','w').write(s)
