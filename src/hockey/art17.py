s=open('index.html').read()
def q(a,b):
    global s
    assert a in s,a[:110]; s=s.replace(a,b,1)
# ---- fans: shoulders, arms that go up on a goal, hair, hats, faces
i=s.index("const person=n=>{");j=s.index("noggin=(a,b)=>",i)
s=s[:i]+r'''const person=n=>{const lo=n<8,r=lo?[[.17,-.42],[.215,.1],[.235,.22],[.07,.38]]:[[.17,-.42],[.185,-.2],[.215,.06],[.235,.18],[.215,.27],[.12,.345],[.07,.42]],L=new T.LatheGeometry(r.map(p=>new T.Vector2(p[0],p[1])),n).scale(1.06,1,.62),p=L.attributes.position,P=[],U=[],C=[],I=[...L.index.array];
 for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),v=mix(.3,1,smooth(-.42,.22,y))*(1-.25*smooth(.13,.24,Math.abs(x))*(y<.2?1:0));P.push(x,y,z);U.push(x,y,z);C.push(v,v,v)}
 const M=lo?3:7,rad=[.078,.066,.05,.052,.012],a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3();
 for(const s of[-1,1]){const D=[[.2,.25,0],[.3,-.02,.05],[.15,-.13,.21],[.1,-.13,.25],[.06,-.13,.27]],E=[[.2,.27,0],[.33,.5,.05],[.27,.8,.07],[.26,.87,.07],[.26,.93,.07]],o=P.length/3,put=(K,Q)=>K.forEach((k,i)=>{const e=K[Math.min(i+1,4)],f=K[Math.max(i-1,0)];a.set((e[0]-f[0])*s,e[1]-f[1],e[2]-f[2]).normalize();b.set(0,0,1).cross(a).normalize();c.copy(a).cross(b);for(let j=0;j<M;j++){const t=j/M*6.2832,u=Math.cos(t)*rad[i],w=Math.sin(t)*rad[i];Q.push(k[0]*s+b.x*u+c.x*w,k[1]+b.y*u+c.y*w,k[2]+b.z*u+c.z*w)}});put(D,P);put(E,U);
  for(let i=0;i<5;i++)for(let j=0;j<M;j++){const v=i>2?1.5:[.8,.95,1.05][i]*(.82+.18*Math.sin(j/M*6.28+1));C.push(v,v,v);if(i<4){const x=o+i*M+j,y=o+i*M+(j+1)%M;I.push(x,y,x+M,y,y+M,x+M)}}}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('aU',new T.Float32BufferAttribute(U,3));g.setAttribute('color',new T.Float32BufferAttribute(C,3));g.setIndex(I);return g},
'''+s[j:]
q("new T.MeshBasicMaterial({vertexColors:true});m.onBeforeCompile=s=>{","new T.MeshBasicMaterial({vertexColors:true,side:body?T.DoubleSide:T.FrontSide});m.customProgramCacheKey=()=>'fan'+body;m.onBeforeCompile=s=>{")
q("uniform float uL,uGoal,uBody;\\n","uniform float uL,uGoal,uBody,uA;\\n")
q("if(uBody>.5){float h=vH,y=vP.y;","""if(uBody<.5){ float g=fract(vH*7.31),hl=.045+.02*cos(vP.x*26.);bool top=vP.y>hl||vP.z<-.02;vec3 lit_=vec3(dot(diffuseColor.rgb,vec3(.33))); if(top){vec3 hc=g<.3?vec3(.05,.035,.03):g<.55?vec3(.13,.07,.04):g<.68?vec3(.36,.24,.1):g<.76?vec3(.3,.3,.32):g<.9?vec3(.5,.06,.08):vec3(.07,.16,.42);if(g>.76&&vP.y>.1)hc*=1.5;if(g>.76&&vP.y<hl+.022&&vP.z>0.)hc=vec3(.5,.47,.4);outgoingLight=hc*(.55+3.*max(vP.y,0.));} else if(vP.z>.05){vec2 e=vec2(abs(vP.x)-.043,vP.y-.012);if(dot(e,e)<.00022)outgoingLight*=.12;vec2 m=vec2(vP.x/.034,(vP.y+.062)/(.007+uA*.09));if(dot(m,m)<1.)outgoingLight*=mix(.45,.18,uA*3.);}}if(uBody>.5&&abs(vP.x)<.16){float h=vH,y=vP.y;if(h>.62&&h<.8&&abs(vP.x)<.012&&y<.3)outgoingLight*=.4;""")
q("s.vertexShader='varying float vH;varying vec3 vI,vP;uniform float uT,uA,uF;\\n'","s.vertexShader='varying float vH;varying vec3 vI,vP;uniform float uT,uA,uF;\\n'+(body?'attribute vec3 aU;\\n':'')")
q("""transformed.y+=abs(""","""'+(body?'float r_=fract(sin(dot(instanceMatrix[3].xz,vec2(39.3,11.7)))*917.3),up=max(smoothstep(r_*.9,r_*.9+.12,uA*3.2),step(.965,r_));transformed=mix(position,aU,up);transformed.x+=up*max(0.,aU.y-.3)*sin(uT*5.+r_*40.)*.16;':'')+'transformed.y+=abs(""")
# ---- the snow off a stop: soft powder, no rings, no hard line where it meets the ice
q("a=(k-q)*.85;gl_PointSize=min(uH*q*.01/-p.z,uH*.16);soft=1.;}","a=(k-q)*.85;gl_PointSize=min(uH*q*.0125/-p.z,uH*.2);soft=1.;vec4 n=projectionMatrix*vec4(p.xy,p.z+q*.0045,1.);near_=n.z/n.w;}")
q("gl_Position=projectionMatrix*p;}`.replace('SIZE','aK')","gl_Position=projectionMatrix*p;if(soft>.5)gl_Position.z=near_*gl_Position.w;}`.replace('float k=SIZE;','float k=SIZE,near_=0.;').replace('SIZE','aK')")
q("float s=1.-smoothstep(mix(.45,.8,soft),1.,d);if(s<.02)discard;","""if(soft>.5){vec2 u=gl_PointCoord*5.;float n=0.,w=.5;for(int i=0;i<3;i++){vec2 c=floor(u),f=fract(u);f=f*f*(3.-2.*f);
#define H(p) fract(sin(dot(p,vec2(12.9,78.2)))*43758.5)
n+=w*mix(mix(H(c),H(c+vec2(1.,0.)),f.x),mix(H(c+vec2(0.,1.)),H(c+vec2(1.)),f.x),f.y);u*=2.1;w*=.5;}
float k=smoothstep(.16,.52,(1.-d)*(.35+n*1.3));if(k<.01)discard;gl_FragColor=vec4(mix(vec3(.6,.75,.93),vec3(1.),smoothstep(.95,.3,gl_PointCoord.y+(.5-n)*.7)),k*a*.85);return;}
float s=1.-smoothstep(.45,1.,d);if(s<.02)discard;""")
open('index.html','w').write(s)
