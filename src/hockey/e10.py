s=open('index.html').read()
def r(a,b):
    global s
    assert a in s,a[:90]
    s=s.replace(a,b,1)
r('three.min.js"></script>\n','three.min.js"></script>\n<script src="gloves.js"></script>\n')
i=s.index("function glove(){");j=s.index("function skate(){")
s=s[:i]+"""// Gloves are sculpted meshes from gloves.js.
function sculpted(d){const b=(t,A)=>{const q=atob(t),u=new Uint8Array(q.length);for(let i=0;i<q.length;i++)u[i]=q.charCodeAt(i);return new A(u.buffer)},g=new T.BufferGeometry(),c=b(d.c,Uint8Array),k=new T.Color(),C=new Float32Array(c.length);
 for(let i=0;i<c.length;i+=3){k.setRGB(c[i]/255,c[i+1]/255,c[i+2]/255,T.SRGBColorSpace);C.set([k.r,k.g,k.b],i)}
 g.setAttribute('position',new T.BufferAttribute(Float32Array.from(b(d.p,Int16Array),v=>v/1e5),3));g.setAttribute('normal',new T.BufferAttribute(Float32Array.from(b(d.n,Int8Array),v=>v/127),3));g.setAttribute('color',new T.BufferAttribute(C,3));g.setIndex(new T.BufferAttribute(b(d.i,Uint16Array),1));return g}
function inked(g){const G=new T.Group(),m=new T.Mesh(g,toon),k=new T.Mesh(g,ink);m.castShadow=true;m.frustumCulled=k.frustumCulled=false;G.add(m,k);return G}
const handG=sculpted(GLOVES.hand),cuffG=sculpted(GLOVES.cuff),held=g=>{const o=inked(g);o.matrixAutoUpdate=false;gear.add(o);return o};
const gTop={h:held(handG),c:held(cuffG)},gLow={h:held(handG),c:held(cuffG)};
// Jersey sleeve: a cloth tube re-skinned every frame along shoulder, elbow, wrist, with folds that bunch at the bend
const SR=44,SM=26;
function sleeve(){const g=new T.BufferGeometry(),I=[],C=[],k=new T.Color();for(let i=0;i<=SR;i++){const t=i/SR,c=t>.945?DKRED:t>.70&&t<.745||t>.80&&t<.845?CREAM:t>=.745&&t<=.80?INK:RED;k.set(c);for(let j=0;j<SM;j++){C.push(k.r,k.g,k.b);if(i<SR){const a=i*SM+j,b=i*SM+(j+1)%SM;I.push(a,b,a+SM,b,b+SM,a+SM)}}}
 g.setAttribute('position',new T.BufferAttribute(new Float32Array((SR+1)*SM*3),3));g.setAttribute('color',new T.Float32BufferAttribute(C,3));g.setIndex(I);const o=inked(g);o.g=g;gear.add(o);return o}
const sTop=sleeve(),sLow=sleeve();
function skin(sl,S0,E,W){const p=sl.g.attributes.position,P=V(),D=V(),N=V(),B=V(),C=E;let n=V(0,1,0);
 const bend=clamp(1-S0.clone().sub(C).normalize().dot(C.clone().sub(W).normalize()),0,1.4);
 for(let i=0;i<=SR;i++){const t=i/SR,u=1-t;P.set(0,0,0).addScaledVector(S0,u*u).addScaledVector(C,2*u*t).addScaledVector(W,t*t);D.set(0,0,0).addScaledVector(S0,-u).addScaledVector(C,u-t).addScaledVector(W,t).normalize();
  n.addScaledVector(D,-n.dot(D)).normalize();N.copy(n);B.crossVectors(D,N);
  const near=Math.exp(-Math.pow((t-.52)/.2,2)),cuff=smooth(.8,.97,t),r0=mix(.098,.071,smooth(.1,.95,t))+.007*Math.sin(t*3.1)-cuff*.004;
  for(let j=0;j<SM;j++){const a=j/SM*6.28319,c=Math.cos(a),d=Math.sin(a);
   const f=Math.sin(t*44+Math.sin(a*2+.7)*1.5)*.0055*near*(.5+bend)+Math.sin(t*27-a*2+1)*.0035*(1-near*.5)+Math.sin(t*88+a)*.0022*cuff,r=r0+f;
   p.setXYZ(i*SM+j,P.x+N.x*c*r+B.x*d*r,P.y+N.y*c*r+B.y*d*r-.006*near*(d*d),P.z+N.z*c*r+B.z*d*r)}}
 p.needsUpdate=true;sl.g.computeVertexNormals()}
"""+s[j:]
r("function setGlove(g,sl,at,shaft,back,side,elbow){","function setGlove(g,sl,at,shaft,back,side,elbow,shoulder){")
r("stretch(sl,j.clone().addScaledVector(x,.112*GS),elbow)}","skin(sl,shoulder,elbow,j.clone().addScaledVector(x,.1*GS))}")
r("GS=1.2","GS=1.12")
r("V(bx+.29-(ox>0?ox*.52:-ox*.02),.84+bob,bz-.7-oy*.6)","V(bx+.36-(ox>0?ox*.66:ox*.02),.72+bob,bz-.78-oy*.6)")
r("L-.42-oy*.1)","L-.52-oy*.1)")
r("V(bx+.54,.84,bz+.08))","V(bx+.62,.74,bz-.1),V(bx+.36,1.3,bz+.32))");r("V(bx-.52+ox*.04,.86-Math.max(0,ox)*.12,bz-.05))","V(bx-.6,.78,bz-.2),V(bx-.4,1.3,bz+.3))")
open('index.html','w').write(s)
