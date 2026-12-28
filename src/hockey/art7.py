s=open('index.html').read()
def r(a,b,n=1):
    global s
    assert a in s,a[:100]; s=s.replace(a,b,n)
r("+Math.max(0,ox)*.12)","+Math.max(0,ox)*.03)")
# speed flecks: small soft streak-like powder instead of beads
r("S.bz-3.5-Math.random()*2,0,.2,2,1)","S.bz-3.5-Math.random()*2,0,.2,2,1,.3)")
r("S.kick>.2&&Math.random()<S.kick*.8","S.kick>.2&&Math.random()<S.kick*28*dt")
r("Math.random()<.35)spray(x,0,z,s*.8,1,.6,1)","Math.random()<21*dt)spray(x,0,z,s*.8,1,.6,1,.55)")
# puck trail: a light scuff, not a red carpet
r("const w=.03*(1-i/TN)","const w=.013*(1-i/TN)");r("const o=.85*(1-i/TN)","const o=.5*Math.pow(1-i/TN,1.4)")
# goalie's head clears the lettering once he's up
r("1.08-S.br*.33,w)","(S.phase=='save'&&A<.8?1.36:1.08)-S.br*.45,w)")
# cloth shading baked along the folds
r("const CS=[],SN_=[],F1=[],F2=[];","const CS=[],SN_=[],F1=[],F2=[];");
r("function skin(sl,S0,E,W){","""for(const sl of[sTop,sLow]){const c=sl.g.attributes.color;for(let i=0;i<c.count;i++){const f=clamp(1.02+F1[i]*16+F2[i]*20,.74,1.1);c.setXYZ(i,c.getX(i)*f,c.getY(i)*f,c.getZ(i)*f)}}
function skin(sl,S0,E,W){""")
# fans: hair, scarves, striped jerseys, arms in the air
r("s.vertexShader='varying vec3 vI;uniform float uT,uA,uF;","s.vertexShader='varying vec3 vI,vP;uniform float uT,uA,uF;")
r("vI=instanceMatrix[3].xyz;","vI=instanceMatrix[3].xyz;vP=position;")
r("s.fragmentShader='varying vec3 vI;uniform float uL,uGoal;","s.fragmentShader='varying vec3 vI,vP;uniform float uL,uGoal;")
r("outgoingLight*=vec3(.5,.58,.82)","if(uBody>.5){float h=fract(sin(vI.x*12.99+vI.z*78.2)*437.5),y=vP.y;if(h<.34&&y>-.08&&y<.03)outgoingLight=mix(outgoingLight,vec3(.62,.58,.5),.85);if(h>.2&&h<.55&&y>.19)outgoingLight=h<.38?vec3(.62,.1,.12):vec3(.6,.42,.1);}outgoingLight*=vec3(.5,.58,.82)")
r("vec3 vI,vP;uniform float uL,uGoal;","vec3 vI,vP;uniform float uL,uGoal,uBody;")
r("fm=()=>{const m=","fm=(body=0)=>{const m=");r("{uL:LU.uT,uGoal:LU.uGoal})","{uL:LU.uT,uGoal:LU.uGoal,uBody:{value:body}})")
r("new T.InstancedMesh(person(a),fm(),","new T.InstancedMesh(person(a),fm(1),")
open('index.html','w').write(s)
