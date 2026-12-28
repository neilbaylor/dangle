s=open('index.html').read()
def q(a,b):
    global s
    assert a in s,a[:100]; s=s.replace(a,b,1)
def cut(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
# ---------- vectors made while posing come from a ring, so a frame leaves almost nothing to clean up
q("V=(x,y,z)=>new T.Vector3(x,y,z);","RING=Array.from({length:3000},()=>new T.Vector3());let HOT=false,rn=0;\nconst V=(x=0,y=0,z=0)=>HOT?RING[rn=(rn+1)%3000].set(x,y,z):new T.Vector3(x,y,z);\n{const own=T.Vector3.prototype.clone;T.Vector3.prototype.clone=function(){return HOT?RING[rn=(rn+1)%3000].copy(this):own.call(this)}}")
q("function frame(dt){S.dt=dt;step(dt);poseGear(dt);poseCam();draw()}","function frame(dt){S.dt=dt;step(dt);HOT=true;poseGear(dt);poseCam();HOT=false;draw()}")
q("poseGoalie(S.t);pocket();","HOT=true;poseGoalie(S.t);HOT=false;pocket();")
# meshes re-skinned every frame are flagged as such for the driver
s=s.replace("new T.BufferAttribute(new Float32Array(R*M*3),3))","new T.BufferAttribute(new Float32Array(R*M*3),3).setUsage(T.DynamicDrawUsage))",1)
s=s.replace("new T.BufferAttribute(new Float32Array((SR+1)*SM*3),3))","new T.BufferAttribute(new Float32Array((SR+1)*SM*3),3).setUsage(T.DynamicDrawUsage))",1)
# ---------- snow: soft sprites, only the live ones are sent
cut("snowM=new T.InstancedMesh(","let sn=0;","""snowA=new T.BufferAttribute(new Float32Array(SN*4),4).setUsage(T.DynamicDrawUsage),snowM=(()=>{const g=new T.BufferGeometry();g.setAttribute('position',snowA);g.setDrawRange(0,0);return new T.Points(g,new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{uH:{value:800}},vertexShader:`uniform float uH;varying float a;void main(){vec4 p=modelViewMatrix*vec4(position.xyz,1.);float k=SIZE;a=min(1.,k*1.4);gl_PointSize=clamp(uH*k*.034/-p.z,1.5,uH*.03);gl_Position=projectionMatrix*p;}`.replace('SIZE','aK').replace('uniform','attribute float aK;uniform'),fragmentShader:`varying float a;void main(){float d=length(gl_PointCoord-.5)*2.;float s=1.-smoothstep(.25,1.,d);if(s<.02)discard;gl_FragColor=vec4(mix(vec3(.80,.89,.98),vec3(1.),1.-gl_PointCoord.y*.8),s*a*.92);}`}))})();
snowM.renderOrder=2;snowM.frustumCulled=false;scene.add(snowM);""")
q("snowA=new T.BufferAttribute(new Float32Array(SN*4),4)","snowA=new T.BufferAttribute(new Float32Array(SN*3),3)")
q("g.setAttribute('position',snowA);g.setDrawRange(0,0);","g.setAttribute('position',snowA);g.setAttribute('aK',snowK);g.setDrawRange(0,0);")
q("snowA=new T.BufferAttribute(","snowK=new T.BufferAttribute(new Float32Array(SN),1).setUsage(T.DynamicDrawUsage),snowA=new T.BufferAttribute(")
q("if(k){fmx.makeScale(k,k,k).setPosition(s.p);snowM.setMatrixAt(i++,fmx)}}snowM.count=i;snowM.instanceMatrix.needsUpdate=true}","if(k){snowA.setXYZ(i,s.p.x,s.p.y+.01,s.p.z);snowK.setX(i++,k)}}snowM.geometry.setDrawRange(0,i);if(i){for(const[a,n]of[[snowA,3],[snowK,1]]){a.updateRange.offset=0;a.updateRange.count=i*n;a.needsUpdate=true}}}")
q("snowM.count=1;","snowM.geometry.setDrawRange(0,1);")
q("const w=innerWidth,h=innerHeight;R.setSize(w,h,false);","const w=innerWidth,h=innerHeight;R.setSize(w,h,false);snowM.material.uniforms.uH.value=h*R.getPixelRatio();")
# ---------- shadows: smooth edges, and only the patch of ice that can have any
q("T.PCFShadowMap","T.PCFSoftShadowMap")
q("new T.PlaneGeometry(26,37).rotateX(-Math.PI/2).translate(0,.002,14.5),new T.ShadowMaterial","new T.PlaneGeometry(6,10).rotateX(-Math.PI/2).translate(0,.002,0),new T.ShadowMaterial")
q("sun.position.copy(sun.target.position)","shade.position.set(sun.target.position.x,0,sun.target.position.z);sun.position.copy(sun.target.position)")
# ---------- fans: shoulders, necks, hair
q("const groups=[","""const person=(n,cap)=>{const r=[[.0,-.42],[.2,-.42],[.215,-.2],[.25,.08],[.262,.2],[.225,.3],[.1,.365],[.075,.42]],g=new T.LatheGeometry(r.map(p=>new T.Vector2(p[0],p[1])),n).scale(1,1,.66),p=g.attributes.position,c=[];for(let i=0;i<p.count;i++){const y=p.getY(i),v=mix(.36,1.1,smooth(-.4,.25,y));c.push(v,v,v)}g.setAttribute('color',new T.Float32BufferAttribute(c,3));return g},
noggin=(a,b)=>{const g=new T.SphereGeometry(.135,a,b).scale(.92,1.12,1),p=g.attributes.position,c=[];for(let i=0;i<p.count;i++){const hair=p.getY(i)>.045||p.getZ(i)<-.03,v=hair?.2:mix(.8,1.1,smooth(-.1,.06,p.getY(i)));c.push(v,hair?v*.85:v,hair?v*.8:v)}g.setAttribute('color',new T.Float32BufferAttribute(c,3));return g};
const groups=[""")
q("dim(new T.SphereGeometry(.25,a,b).scale(1,1.7,.9),.42,1.12)","person(a)");q("dim(new T.SphereGeometry(.15,c,d),.7,1.1)","noggin(c,d)")
q("[f=>f[6]>.9,9,6,8,6],[f=>f[6]<=.9,6,4,7,4]","[f=>f[6]>.9,10,0,10,8],[f=>f[6]<=.9,6,0,7,5]")
# ---------- centre-ice crest and dasher seams
q("const shade=new T.Mesh(","""{const t=canvasTex(768,768,(x,W)=>{const c=W/2,C=(X,Y,r,f)=>{x.fillStyle=f;x.beginPath();x.arc(X,Y,r,0,7);x.fill()};C(c,c,370,'#2a5bd7');C(c,c,340,'#eaf5fb');C(c,c,322,'#ffb02e');C(c,c,300,'#1c3f9e');
 x.fillStyle='#f4f8fb';x.beginPath();x.moveTo(c-190,c-215);x.quadraticCurveTo(c-120,c-150,c,c-158);x.quadraticCurveTo(c+120,c-150,c+190,c-215);x.quadraticCurveTo(c+235,c+30,c+120,c+165);x.quadraticCurveTo(c,c+250,c-120,c+165);x.quadraticCurveTo(c-235,c+30,c-190,c-215);x.fill();
 for(const s of[-1,1]){C(c+s*84,c-30,82,'#ffb02e');C(c+s*80,c-30,42,'#14202b');x.strokeStyle='#14202b';x.lineWidth=22;x.lineCap='round';x.beginPath();x.moveTo(c+s*28,c-88);x.lineTo(c+s*165,c-138);x.stroke()}
 x.fillStyle='#14202b';x.beginPath();x.moveTo(c-24,c+16);x.lineTo(c+24,c+16);x.lineTo(c,c+78);x.fill();x.strokeStyle='#2a5bd7';x.lineWidth=13;for(const[X,Y]of[[-62,112],[0,112],[62,112],[-32,154],[32,154]]){x.beginPath();x.moveTo(c+X-22,c+Y-10);x.lineTo(c+X,c+Y+10);x.lineTo(c+X+22,c+Y-10);x.stroke()}
 x.globalCompositeOperation='destination-out';for(let i=0;i<90;i++){x.strokeStyle='rgba(0,0,0,.35)';x.lineWidth=1+rnd()*2;const a=rnd()*W,b=rnd()*W,q=rnd()*6.3,l=60+rnd()*200;x.beginPath();x.moveTo(a,b);x.lineTo(a+Math.cos(q)*l,b+Math.sin(q)*l);x.stroke()}});
 const m=new T.Mesh(new T.PlaneGeometry(6.2,6.2).rotateX(-Math.PI/2).translate(0,.0012,21.9),new T.MeshBasicMaterial({map:t,transparent:true,opacity:.62,depthWrite:false}));m.renderOrder=-4.6;scene.add(m)}
const shade=new T.Mesh(""")
q("const o=g.build(false);o.children[0].castShadow=false;world.add(o)}","path.forEach(([x,z,a,b],i)=>{if(i%2)g.add(new T.BoxGeometry(.02,.84,.02),'#9fb2c6',[x-a*.012,.62,z-b*.012])});const o=g.build(false);o.children[0].castShadow=false;world.add(o)}")
open('index.html','w').write(s)
