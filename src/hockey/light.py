s=open('index.html').read()
def q(a,b):
    global s
    assert a in s,a[:100]; s=s.replace(a,b,1)
def cut(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
q("// ---------- toon + ink kit","// ---------- show lighting, shared by every shader: time, spotlight spots (you, goalie), goal pulse\nconst LU={uT:{value:0},uP:{value:new T.Vector4(0,18,0,1.5)},uGoal:{value:0}};\n// ---------- toon + ink kit")
q("new T.HemisphereLight('#ffffff','#a9c4dd',1.5)","new T.HemisphereLight('#dbe6ff','#8fa9d6',1.28)")
q("new T.DirectionalLight('#fff',2.1)","new T.DirectionalLight('#fff3dc',2.25)")
# characters: cyan rim from one side, magenta-amber from the other
q("outgoingLight+=vec3(.62,.8,1.)*pow(e,3.)*up*.3;","vec3 rc=mix(vec3(.25,.8,1.),vec3(1.,.5,.62),smoothstep(-.7,.7,normal.x));outgoingLight+=(rc*(1.+uGoal*.6)+uGoal*vec3(.7,0.,0.))*pow(e,2.6)*(.35+up*.65)*.42;")
q("q.uniforms.uG={value:gloss};q.fragmentShader='uniform float uG;","q.uniforms.uG={value:gloss};q.uniforms.uGoal=LU.uGoal;q.fragmentShader='uniform float uG,uGoal;")
# ice: dim blue house light, warm pools on you and the goalie, two roaming colour spots
q("q.uniforms.uR=iceU.uR;q.vertexShader='varying vec3 vE;","q.uniforms.uR=iceU.uR;Object.assign(q.uniforms,LU);q.vertexShader='varying vec3 vE;varying vec2 vW;")
q("\\nvE=mvPosition.xyz;'","\\nvE=mvPosition.xyz;vW=(modelMatrix*vec4(transformed,1.)).xz;'")
q("'varying vec3 vE;uniform float uR;\\n'","'varying vec3 vE;varying vec2 vW;uniform float uR,uT,uGoal;uniform vec4 uP;\\n'")
q("outgoingLight*=mix(vec3(1.02),vec3(.9,.96,1.),gz*.6);","float pa=smoothstep(5.2,1.4,distance(vW,uP.xy)),pb=smoothstep(3.9,1.3,distance(vW,uP.zw));vec2 c1=vec2(sin(uT*.55)*6.5,7.+sin(uT*.38)*7.),c2=vec2(-sin(uT*.47+1.)*7.,8.+cos(uT*.33)*8.);float m1=smoothstep(2.9,1.5,distance(vW,c1)),m2=smoothstep(2.9,1.5,distance(vW,c2));vec3 li=mix(vec3(.60,.71,.93),vec3(.50,.58,.86),smoothstep(3.,20.,abs(vW.x)+max(vW.y-uP.y,0.)))+vec3(.5,.36,.13)*max(pa,pb)+vec3(-.12,.2,.2)*m1*(1.-pa)+vec3(.3,-.08,.14)*m2*(1.-pa);li=mix(li,li*vec3(1.35,.62,.62),uGoal*.75);outgoingLight*=li;")
q("R.setClearColor('#9fc6de')","R.setClearColor('#5f86b4')")
# boards brighten toward the net
q("P.push(x+a*o0,y0,z+b*o0,x+a*o1,y1,z+b*o1);","P.push(x+a*o0,y0,z+b*o0,x+a*o1,y1,z+b*o1);const k=.5+.52*Math.exp(-(x*x+(z+3)*(z+3))/62);K.push(k*.93,k*.97,k*1.06,k*.93,k*.97,k*1.06);")
q("function strip(y0,y1,o0,o1,mat){const P=[],I=[];","function strip(y0,y1,o0,o1,mat){const P=[],I=[],K=[];mat.vertexColors=true;")
i=s.index("function strip(");j=s.index("g.setIndex(I);",i);s=s[:j]+"g.setAttribute('color',new T.Float32BufferAttribute(K,3));"+s[j:]
# crowd: colour washes roll across the bowl
q("m.onBeforeCompile=s=>{Object.assign(s.uniforms,crowdU);s.vertexShader='uniform float uT,uA,uF;\\n'+s.vertexShader.replace(","m.onBeforeCompile=s=>{Object.assign(s.uniforms,crowdU,{uL:LU.uT,uGoal:LU.uGoal});s.fragmentShader='varying vec3 vI;uniform float uL,uGoal;\\n'+s.fragmentShader.replace('#include <opaque_fragment>','float w1=smoothstep(.35,1.,sin(vI.x*.34+uL*.7)),w2=smoothstep(.35,1.,sin(vI.x*.27-uL*.55+2.+vI.z*.12));outgoingLight*=vec3(.55,.62,.86)+vec3(.1,.75,1.1)*w1*.8+vec3(1.2,.25,.75)*w2*.8+uGoal*vec3(2.1,.2,.2);\\n#include <opaque_fragment>');s.vertexShader='varying vec3 vI;uniform float uT,uA,uF;\\n'+s.vertexShader.replace(")
q("+instanceMatrix[3].z*5.7))*uA;'","+instanceMatrix[3].z*5.7))*uA;vI=instanceMatrix[3].xyz;'")
# roof: lamps plus real beams
i=s.index("const cone=new T.Mesh(");j=s.index("stands.add(cone)",i)+len("stands.add(cone)");s=s[:i]+s[j:]
q("const sheen=new T.Group();","""// beams: one locked on the goalie, two roaming, two fixed on the net corners
const beams=[['#fff0cc',1.5,.2],['#35c8ff',1.7,.2],['#ff4f8f',1.7,.2],['#7fa8ff',.9,.12],['#7fa8ff',.9,.12]].map(([c,r,a],i)=>{const g=new T.CylinderGeometry(.07,1,1,20,1,true).translate(0,-.5,0),p=g.attributes.position,C=[],k=new T.Color(c);for(let j=0;j<p.count;j++)C.push(k.r,k.g,k.b,p.getY(j)>-.5?a:0);g.setAttribute('color',new T.Float32BufferAttribute(C,4));const m=new T.Mesh(g,new T.MeshBasicMaterial({vertexColors:true,transparent:true,depthWrite:false,side:T.DoubleSide,blending:T.AdditiveBlending}));m.renderOrder=5;m.frustumCulled=false;m.userData={r,from:V([0,-8,8,-6,6][i],10.2,[-1.5,-3,-3,-6,-6][i])};stands.add(m);return m});
const DOWN=V(0,-1,0);function aim(m,x,z){const d=V(x,0,z).sub(m.userData.from),l=d.length();m.position.copy(m.userData.from);m.quaternion.setFromUnitVectors(DOWN,d.divideScalar(l));m.scale.set(m.userData.r,l,m.userData.r)}
function lights(t,goal){LU.uT.value=t;LU.uP.value.set(S.bx,S.bz-1.7,gl.x,gl.z+.2);LU.uGoal.value=goal;aim(beams[0],gl.x,gl.z);aim(beams[1],Math.sin(t*.55)*6.5,7+Math.sin(t*.38)*7);aim(beams[2],-Math.sin(t*.47+1)*7,8+Math.cos(t*.33)*8);aim(beams[3],-2.6+Math.sin(t*.8)*.5,-.5);aim(beams[4],2.6-Math.sin(t*.8)*.5,-.5)}
const sheen=new T.Group();""")
q("// board signs (invented sponsors)","""// phone lights
{const P=[],H=[];fans.forEach((f,i)=>{if(i%4==1){P.push(f[0]+.12,f[1]+.98,f[2]);H.push(f[5],1+(i%7)*.22)}});const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('h',new T.Float32BufferAttribute(H,2));
 const m=new T.Points(g,new T.ShaderMaterial({uniforms:LU,transparent:true,depthWrite:false,blending:T.AdditiveBlending,vertexShader:`attribute vec2 h;uniform float uT,uGoal;varying float a;void main(){vec4 p=modelViewMatrix*vec4(position+vec3(sin(uT*1.3+h.x)*.06,0.,0.),1.);a=(.25+.75*pow(.5+.5*sin(uT*h.y*1.7+h.x*3.),6.))*(1.-uGoal*.3)+uGoal*step(.6,fract(uT*3.+h.x));gl_PointSize=clamp(95./-p.z,2.5,13.);gl_Position=projectionMatrix*p;}`,fragmentShader:`varying float a;void main(){float d=length(gl_PointCoord-.5);gl_FragColor=vec4(.85,.93,1.,1.)*a*(smoothstep(.5,.0,d)*.55+smoothstep(.16,.05,d));}`}));m.frustumCulled=false;stands.add(m)}
// board signs (invented sponsors)""")
q("cheer(S.t,S.cheer);led","lights(S.t,S.lamp>0?Math.min(1,S.lamp*2)*(.55+.45*Math.sin(S.t*13)):0);cheer(S.t,S.cheer);led")
q("#0a162455 100%","#060d1866 100%")
open('index.html','w').write(s)
