s=open('index.html').read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:70]
    s=s.replace(a,b) if n==0 else s.replace(a,b,n)
# reflection clear + hide stands/lights
r("const flat=(c,o)","const stands=new T.Group();world.add(stands);const flat=(c,o)")
r("for(let r=0;r<10;r++){strip(.8+r*.55,1.35+r*.55,1.2+r*.95,1.2+r*.95,flat(r%2?'#25384a':'#213242'));strip(1.35+r*.55,1.35+r*.55,1.2+r*.95,2.15+r*.95,flat('#1b2a38'))}\nstrip(6.8,16,10.8,9,flat(INK));",
"for(let r=0;r<10;r++)stands.add(strip(.8+r*.55,1.35+r*.55,1.2+r*.95,1.2+r*.95,flat(r%2?'#1d3040':'#1a2a39')),strip(1.35+r*.55,1.35+r*.55,1.2+r*.95,2.15+r*.95,flat('#152330')));\nstands.add(strip(6.8,16,10.8,9,flat(INK)));")
r("multiplyScalar(f[6]*.75)","multiplyScalar(f[6]*.5)");r("multiplyScalar(f[6]*.8)","multiplyScalar(f[6]*.55)")
r("l.rotation.x=.75;world.add(l)","l.rotation.x=.75;stands.add(l)")
r("cone.renderOrder=5;world.add(cone)}}","cone.renderOrder=5;stands.add(cone)}}\nconst sheen=new T.Group();world.add(sheen);{const m=new T.MeshBasicMaterial({map:canvasTex(128,128,x=>{const g=x.createRadialGradient(64,64,0,64,64,64);g.addColorStop(0,'#ffffff');g.addColorStop(.35,'#ffffffb0');g.addColorStop(1,'#ffffff00');x.fillStyle=g;x.fillRect(0,0,128,128)}),transparent:true,depthWrite:false,side:T.DoubleSide});for(let x=-9;x<=9;x+=4.5)for(const z of[-9,-2,5]){const l=new T.Mesh(new T.PlaneGeometry(4.4,2.6).rotateX(Math.PI/2),m);l.position.set(x,9.5,z);sheen.add(l)}}")
r("R.setClearColor(INK);R.clear();","R.setClearColor('#9fc6de');R.clear();")
r("ice.visible=shade.visible=trM.visible=crowd.visible=false;","ice.visible=shade.visible=trM.visible=crowd.visible=stands.visible=false;sheen.visible=true;")
r("R.clearDepth();\n","R.setClearColor(INK);R.clear();\n".replace("R.setClearColor(INK);R.clear();","R.clearDepth();"))
r("ice.visible=shade.visible=crowd.visible=true;","ice.visible=shade.visible=crowd.visible=stands.visible=true;sheen.visible=false;")
r("opacity:.84}","opacity:.8}")
r("mapSize.set(1024,1024)","mapSize.set(1536,1536)")
# gear
r("const L=1.42","const L=1.56")
r("cyl(b,a,1,16)","cyl(b,a,1,28)");r("*w,h,16)","*w,h,28)")
r("p.add(box(.12,.128,.07,.03),TAN,[.02,0,.03]);","p.add(box(.115,.12,.066,.03),TAN,[.02,0,.022]);for(const s of[-1,1])p.add(box(.13,.034,.062,.02),s>0?RED:DKRED,[.022,s*.058,.05]);")
r("limb(.066,.095,RED,[[.28,.09,CREAM],[.4,.07,INK],[.52,.09,CREAM]])","limb(.06,.092,RED,[[.2,.07,CREAM],[.3,.06,INK],[.4,.07,CREAM]])")
r("limb(.062,.09,RED,[[.45,.12,CREAM],[.45,.05,INK,1.06]])","limb(.058,.078,CREAM,[[.3,.1,RED],[.46,.05,INK],[.62,.1,RED]])")
r("S.pz=S.bz-1.52-S.oy","S.pz=S.bz-1.82-S.oy");r("S.pz=S.bz-1.55;","S.pz=S.bz-1.82;")
r("bz-1.36-oy)","bz-1.66-oy)")
r("V(bx+.24+ox*.34,1.08+bob,bz-.42-oy*.4)","V(bx+.3+ox*.5,.98+bob,bz-.5-oy*.45)")
r("L-.52-oy*.06","L-.56-oy*.1")
r("V(bx+.5,1.2,bz+.02),eye)","V(bx+.47+ox*.12,.93,bz+.06),eye)");r("V(bx-.4+ox*.1,1.17,bz-.06),eye)","V(bx-.36+ox*.22,.88,bz+.02),eye)")
r("s*(.2+Math.max(0,p)*.16*going),z=bz-.86+p*.2*going","s*(.25+Math.max(0,p)*.18*going),z=bz-.84+p*.22*going")
r("V(S.bx+s*.17,.66,bz-.42)","V(S.bx+s*.2,.55,bz-.42)")
r("S.bz=9;S.pz=7.48","S.bz=9;S.pz=7.18")
r("puck.position.set(","const sh=S.mode!='gear';sTop.visible=sLow.visible=sh;legs.forEach(l=>l.b.visible=sh);puck.position.set(")
r("V(gl.x,.72,gl.z):V(S.bx,.56,S.bz-.85),r=(g?2.35:2.05)*(cam.aspect<.8?1.22:1)","V(gl.x,.74,gl.z+.1):V(S.bx,.4,S.bz-1.1),r=(g?2.6:2.15)*(cam.aspect<.8?1.3:1)")
# goalie
r("gl.dir*(gl.bite>.35?2.3:.5)","gl.dir*(gl.bite>.4?1.75:.2)");r("gl.x+gl.v*dt,-1.25,1.25","gl.x+gl.v*dt,-.9,.9")
r("mix(.95,.2,d)+b*.5,mix(.02,.1,d)","mix(.94,.2,d)+b*.5,mix(.1,.1,d)");r("mix(-.1,-.06,d),s*mix(.12,.06,d),s*mix(.14,1.42,d)","mix(.02,-.06,d),s*mix(.16,.06,d),s*mix(.26,1.42,d)")
r("mix(.93,.42,d)+b,mix(-.1,-.04,d)","mix(.84,.4,d)+b,mix(-.16,-.06,d)");r("mix(.24,.1,d),0,-lean","mix(.4,.14,d),0,-lean");r("mix(-.12,.02,d),clamp((S.px","mix(-.3,-.02,d),clamp((S.px")
r("mix(.46,.5,d),mix(.8,.62,d)","mix(.5,.52,d),mix(.78,.6,d)");r("mix(-.45,-.5,d),mix(.74,.48,d)+b*2,.32","mix(-.44,-.5,d),mix(.66,.46,d)+b*2,.36")
a=s.index("const mitt=(");b=s.index("const block=(")
s=s[:a]+"""const mitt=(()=>{const p=new Part(); // catching glove: cuff, palm, deep pocket, laced web
 p.add(box(.19,.15,.09,.035),BLUE,[-.03,-.13,-.005],[0,0,.12]).add(box(.194,.03,.094,.014),GOLD,[-.035,-.1,-.005],[0,0,.12]);
 p.add(ball(.15,26,16),CREAM,[.01,.05,-.01],[0,0,-.3],[1,1.22,.5]).add(soften(new T.TorusGeometry(.112,.027,10,28)),BLUE,[.015,.06,.045],[0,0,-.3],[.98,1.2,1]);
 p.add(ball(.1,22,12),TAN,[.015,.06,.036],[0,0,-.3],[1.02,1.24,.34]).add(ball(.062,18,10),'#8d5c34',[.02,.05,.06],[0,0,-.3],[1,1.25,.2]);
 p.add(box(.062,.17,.075,.03),CREAM,[-.115,.08,.03],[0,0,.18]).add(box(.036,.13,.02,.009),GOLD,[-.117,.08,.07],[0,0,.18]);
 p.add(box(.12,.085,.03,.013),TAN,[-.045,.175,.035],[0,0,-.1]);for(let i=0;i<4;i++)p.add(box(.012,.09,.036,.005),CREAM,[-.09+i*.03,.177-i*.003,.035],[0,0,-.1]);return p.build()})();G.add(mitt);
"""+s[b:]
a=s.index("const gStick=(");b=s.index("const gl={x")
s=s[:a]+"""const gStick=(()=>{const p=new Part();p.add(box(.03,.62,.024,.008),CREAM,[0,.92,0]).add(box(.09,.62,.026,.012),CREAM,[0,.33,0]).add(box(.093,.12,.029,.012),BLUE,[0,.42,0]).add(box(.093,.045,.029,.012),GOLD,[0,.31,0]);for(let i=0;i<4;i++)p.add(box(.036,.03,.03,.01),INK,[0,1.12+i*.035,0]);return p.build()})();G.add(gStick);
const gBlade=(()=>{const p=new Part();p.add(box(.42,.092,.026,.012),CREAM,[.18,.05,0]).add(box(.075,.096,.029,.012),BLUE,[.23,.05,0]).add(box(.03,.096,.029,.012),GOLD,[.295,.05,0]);return p.build()})();G.add(gBlade);
"""+s[b:]
a=s.index(" gStick.position.copy(gl.hR)");b=s.index("// ---------- puck trail")
s=s[:a]+""" const B=V(-.17,.035,mix(.52,.46,d));gBlade.position.set(-.18,0,B.z);gBlade.rotation.set(-.12,-.06,0);const grip=gl.hR.clone().add(V(.05,-.02,.07));gStick.position.copy(B);gStick.quaternion.setFromUnitVectors(Y,grip.sub(B).normalize());}

"""+s[b:]
r("p.add(ball(.105,20,10),CREAM,[0,.4,.2],[.1,0,0],[1,1.1,.22])","p.add(box(.6,.13,.37,.06),CREAM,[0,.615,.028],[.12,0,0]).add(box(.62,.035,.386,.017),GOLD,[0,.545,.02],[.12,0,0]).add(tube([[-.05,.66,.19],[0,.56,.222],[.05,.66,.19]],.009,10),BLUE);\n p.add(ball(.118,24,12),CREAM,[0,.385,.19],[.1,0,0],[1,1.05,.22])")
r("add(ball(.14),BLUE,[.29,.57,0]","add(ball(.14,20,14),CREAM,[.29,.57,0]");r("add(ball(.14),BLUE,[-.29,.57,0]","add(ball(.14,20,14),CREAM,[-.29,.57,0]")
r("[limb(.115,.095,BLUE),","[limb(.118,.1,BLUE,[[.12,.08,GOLD]]),")
r("-.95,.95);S.ty","-.88,.88);S.ty")
open('index.html','w').write(s)
