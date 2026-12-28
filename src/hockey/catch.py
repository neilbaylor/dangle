s=open('index.html').read()
def q(a,b):
    global s
    assert a in s,a[:100]; s=s.replace(a,b,1)
# ---- sleeves for both players
q("function sleeve(){","function sleeve(to=gear,[body,cuffC,s1,s2]=[RED,DKRED,CREAM,INK],r0=.095,r1=.071){")
q("c=t>.945?DKRED:t>.70&&t<.745||t>.80&&t<.845?CREAM:t>=.745&&t<=.80?INK:RED;","c=t>.945?cuffC:t>.70&&t<.745||t>.80&&t<.845?s1:t>=.745&&t<=.80?s2:body;")
i=s.index("function sleeve(");j=s.index("gear.add(o);return o}",i);s=s[:j]+"o.r0=r0;o.r1=r1;to.add(o);return o}"+s[j+len("gear.add(o);return o}"):]
q("r0=mix(.095,.071,","r0=mix(sl.r0,sl.r1,")
i=s.index("const arm=()=>[limb(");j=s.index("arms.flat().forEach(a=>G.add(a));",i)+len("arms.flat().forEach(a=>G.add(a));")
s=s[:i]+"const arms=[1,-1].map(()=>sleeve(G,[BLUE,DKBLUE,CREAM,GOLD],.128,.088));"+s[j:]
q("m=sh.clone().lerp(h,.5).add(V(s*.12,-.1,-.07));stretch(arms[i][0],sh,m);stretch(arms[i][1],m,h);","m=sh.clone().lerp(h,.5).add(V(s*.2,-.17,-.13));skin(arms[i],sh,m,h);")
# ---- pants: side stripe
q("inner.add(a,b,c);return{s,a,b,c}","const st=tube2([[.22,CREAM],[.78,RED],[1,CREAM]],8,9);inner.add(a,b,c,st);return{s,a,b,c,st}")
q("o.c.shape((t,i,put,M)=>","const X=V(o.s,0,.12).addScaledVector(D,-D.x*o.s-D.z*.12).normalize(),Wd=D.clone().cross(X);o.st.shape((t,i,put,M)=>{P.copy(knee).lerp(hip,mix(.12,.96,t)).addScaledVector(X,mix(.079,.095,t));for(let j=0;j<M;j++){const a=j/M*6.28319,c=Math.cos(a)*.026,d=Math.sin(a)*.008;put(j,P.x+Wd.x*c+X.x*d,P.y+Wd.y*c+X.y*d,P.z+Wd.z*c+X.z*d)}});\n o.c.shape((t,i,put,M)=>")
q("l.b.visible=l.c.visible=sh","l.b.visible=l.c.visible=l.st.visible=sh")
# ---- a glove that catches: open pocket, give, fold shut round the puck
q("const gStick=(","""const mittG=mitt.children[0].geometry,mP=mittG.attributes.position.array.slice(),mN=mittG.attributes.normal.array.slice();let mK=0;
function foldMitt(k){if(Math.abs(k-mK)<.004)return;mK=k;const p=mittG.attributes.position.array,n=mittG.attributes.normal.array;
 for(let i=0;i<p.length;i+=3){const x=mP[i]-.008,y=mP[i+1],z=mP[i+2]+.03,sg=x<0?-1:1,a=k*(sg>0?1.12:.86)*smooth(-.1,-.01,y)*smooth(0,.055,Math.abs(x))*sg,c=Math.cos(a),d=Math.sin(a);p[i]=x*c-z*d+.008;p[i+1]=y-k*.012*smooth(.05,.2,y);p[i+2]=x*d+z*c-.03;n[i]=mN[i]*c-mN[i+2]*d;n[i+1]=mN[i+1];n[i+2]=mN[i]*d+mN[i+2]*c}
 mittG.attributes.position.needsUpdate=mittG.attributes.normal.needsUpdate=true}
const PK=new T.Vector3(),PQ=new T.Quaternion(),TILT=new T.Quaternion().setFromEuler(new T.Euler(1.35,0,.25));
function pocket(){const on=S.phase=='save'&&S.shot?.hold,t=S.t-gl.st;foldMitt(on?smooth(.035,.17,t):0);if(!on)return;
 mitt.updateWorldMatrix(true,false);PK.set(.012,.07,.012).applyMatrix4(mitt.matrixWorld);mitt.getWorldQuaternion(PQ);const k=smooth(0,.055,t);puck.position.lerpVectors(S.shot.a,PK,k);puck.quaternion.copy(PQ).multiply(TILT);S.px=puck.position.x;S.py=puck.position.y;S.pz=puck.position.z}
const gStick=(""")
q("if(S.shot.hold){S.px=gl.x+gl.hL.x+.03;S.py=gl.hL.y+.09;S.pz=gl.z+gl.hL.z+.13}else if(S.shot.r)","if(S.shot.hold){}else if(S.shot.r)")
q("function draw(){","function draw(){") 
q("poseGoalie(S.t);","poseGoalie(S.t);pocket();")
q("gl.caught=gv;finish(","gl.caught=gv;if(gv){gl.hL.lerp(V(x-.03,y-.12,.27),.85);gl.tL=V(x+.02,y-.2,.08)}finish(") # reach it, then give with the puck
q("gl.tL=gl.caught?V(.5,1.42,.18):null","gl.tL=gl.caught?V(.4,1.02,.42):null")
q("if(S.phase=='save'&&S.t-gl.st>.55)","if(S.phase=='save'&&S.t-gl.st>(gl.caught?.3:.55))")
open('index.html','w').write(s)
