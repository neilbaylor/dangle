s=open('index.html').read()
def q(a,b):
    global s
    assert a in s,a[:100]; s=s.replace(a,b,1)
def cut(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
# ---------- lighting: no spotlights or beams, an evenly lit sheet that falls off toward the boards
cut("// beams: one locked on the goalie","const sheen=new T.Group();","function lights(t,goal){LU.uT.value=t;LU.uGoal.value=goal}\n")
cut("float pa=(1.-smoothstep","li=mix(li,","vec3 li=mix(vec3(.96,.985,1.03),vec3(.5,.62,.88),smoothstep(3.5,13.,abs(vW.x)+max(vW.y-22.,0.)*.4));")
q("uniform float uR,uT,uGoal;uniform vec4 uP;","uniform float uR,uGoal;")
q(",uP:{value:new T.Vector4(0,18,0,1.5)}","");q("time, spotlight spots (you, goalie), goal pulse","time and goal pulse")
q("const k=.2+.62*Math.exp(-(x*x+(z+3)*(z+3))/40)","const k=.5+.46*Math.exp(-(x*x+(z+3)*(z+3))/70)")
q("R.setClearColor('#35557f')","R.setClearColor('#7d9fc8')")
q("vec3(.3,.38,.66)+vec3(.05,1.1,1.7)*w1+vec3(1.9,.2,1.1)*w2","vec3(.5,.58,.82)+vec3(.05,.5,.8)*w1+vec3(.75,.12,.45)*w2")
q("mix(vec3(.62,.7,.95),vec3(1.),up)","mix(vec3(.76,.83,1.),vec3(1.),up)")
q("#060d1866 100%","#060d1840 100%")
# ---------- the finish: words, edge glow, running tally
q("#msg{position:fixed","#call b{display:block;font-weight:400}#call span{display:block;font:600 19px/1.2 Barlow,sans-serif;color:#fff;-webkit-text-stroke:5px #14202b;paint-order:stroke fill}\n#edge{position:fixed;inset:0;pointer-events:none;opacity:0;box-shadow:inset 0 0 90px 26px #ffb02e;transition:opacity .5s;will-change:opacity}#edge.on{opacity:.95;transition:none}\n#tally{display:flex;justify-content:flex-end;gap:5px;margin-top:6px;-webkit-text-stroke:0}#tally i{width:13px;height:13px;border-radius:50%;border:2.5px solid #14202b;background:#6d7f92}#tally i.g{background:#ffb02e}\n#msg{position:fixed")
q("goals / shots</small></div>","goals / shots</small><div id=\"tally\" aria-hidden=\"true\"></div></div>")
q('<div id="vig"></div>','<div id="vig"></div><div id="edge"></div>')
cut("function call(t,c){","function reset(){","""function call(big,small,c){const e=$('call');e.innerHTML='<b></b><span></span>';e.firstChild.textContent=big;e.lastChild.textContent=small;e.style.color=c;e.classList.toggle('on',S.user)}
const tally=[];function mark(g){tally.push(g);if(tally.length>5)tally.shift();$('tally').innerHTML=tally.map(x=>x?'<i class="g"></i>':'<i></i>').join('')}
""")
q("call(t,c);if(k=='goal'){","call(k=='goal'?'Goal!':k=='save'?'Save':'No goal',t,c);if(S.user)mark(k=='goal');S.won=k=='goal';if(k=='goal'){if(S.user){$('edge').classList.add('on');setTimeout(()=>$('edge').classList.remove('on'),260)}")
q("Blocker save'","Blocker'") if "Blocker save'" in s else None
s=s.replace("'Glove save'","'Glove'").replace("'Pad save'","'Pad'").replace("'Stoned'","'Off the chest'").replace("S.py>.75?'Top shelf':gl.x*s.b.x<-.05?'Undressed':'Goal'","S.py>.75?'Top shelf':gl.x*s.b.x<-.05?'He went the wrong way':'Beat him clean'").replace("'Walked him'","'Walked right around him'").replace("'Poke check'","'Poke checked'").replace("'Wide'","'Went wide'")
q("if(S.end&&S.t>S.end-1)","if(S.end&&S.t>S.end-(S.won?.35:.7))")
# ---------- shot tracer: shows the path from your blade to where it ended up
q("// ---------- state + rules","""const TR=new T.Mesh(new T.CylinderGeometry(1,.35,1,8,1,true).translate(0,.5,0),new T.MeshBasicMaterial({color:'#fff',transparent:true,opacity:0,depthWrite:false}));TR.frustumCulled=false;TR.renderOrder=3;scene.add(TR);
const halo=new T.Mesh(new T.RingGeometry(.075,.1,32),new T.MeshBasicMaterial({color:'#ffb02e',transparent:true,opacity:0,depthTest:false}));halo.renderOrder=8;scene.add(halo);
function tracer(dt){const on=S.phase=='shot';if(on&&S.shot)S.tr={a:S.shot.a.clone(),b:V(S.px,S.py+.02,S.pz),t:0,c:'#ffffff'};const r=S.tr;if(!r){TR.material.opacity=halo.material.opacity=0;return}
 r.t+=dt;if(!on){r.c=S.won?'#ffb02e':'#8fd0ff'}const o=on?.75:Math.max(0,.8-r.t*.75);TR.material.opacity=o;TR.material.color.set(r.c);const d=r.b.clone().sub(r.a),l=Math.max(.01,d.length());TR.position.copy(r.a);TR.quaternion.setFromUnitVectors(Y,d.divideScalar(l));TR.scale.set(.03,l,.03);
 const h=S.phase=='goal'?clamp(2-r.t,0,1):0;halo.material.opacity=h;if(h){halo.position.set(S.px,S.py+.03,S.pz);halo.quaternion.copy(cam.quaternion);halo.scale.setScalar(1+.35*Math.sin(r.t*9)+Math.max(0,.5-r.t)*5)}}

// ---------- state + rules""")
q("S.veer=0" if "S.veer=0" in s else "veer:0,by:0,look:0" if "veer:0,by:0,look:0" in s else "veer:0,by:0,","veer:0,foc:0,tr:null,won:false,by:0,")
q("sp=27;","sp=23;")
# ---------- camera: eyes on the puck from the moment it leaves the blade
i=s.index("cam.rotation.set((A<.8?-.5:-.52)");j=s.index("'YXZ')",i)+6
old=s[i:j];print(old)
s=s[:i]+"""const live=S.phase!='skate',foc=S.foc=live?mix(S.foc,1,.16):0,F=S.eye;
  // on a goal look at the puck in the net; on a save split the view between the puck and the goalie
  const w=S.phase=='save'||S.phase=='miss'?.5:0,fx=mix(S.px,gl.x,w),fy=mix(S.py+.12,.75,w),fz=mix(S.pz,gl.z,w);if(!live||!F.set3){F.x=fx;F.y=fy;F.z=fz;F.set3=true}else{F.x+=(fx-F.x)*.3;F.y+=(fy-F.y)*.3;F.z+=(fz-F.z)*.3}
  const dx=F.x-cam.position.x,dz=F.z-cam.position.z,ya=Math.atan2(-dx,-dz),pi=Math.atan2(F.y-cam.position.y,Math.hypot(dx,dz))-(A<.8?.1:.06);
  cam.fov-=foc*(S.won?24:12)*smooth(0,.5,S.t-gl.st);
  cam.rotation.set(mix(A<.8?-.5:-.52,pi,foc),mix(yaw,ya,foc),roll*(1-foc)+Math.sin(stride)*.012*S.kick*(1-foc)+S.veer*S.skid*.1-S.veer*bump*.04,'YXZ')"""+s[j:]
q("side:-1,face:-1,by:0,look:0","eye:{},foc:0,tr:null,won:false,side:-1,face:-1,by:0,look:0")
# ---------- glide to a spot with the whole net in view; body opens toward it, skates finish the turn
q("BR=won?3.5:4.7,END=won?1.0:2.2,","BR=5.2,END=2.75,");q("(S.veer*2.5-S.bx)","(S.veer*1.75-S.bx)") if "(S.veer*2.5-S.bx)" in s else q("(S.veer*2.45-S.bx)","(S.veer*1.75-S.bx)")
q("(sq?S.veer*1.5:S.sk0?face:0)","(sq?S.veer*.95:S.sk0?face*.8:0)")
q("mix(-s*(.1+out*.5*going),0,k)","mix(-s*(.1+out*.5*going),S.veer*.55,k)")
q("lights(S.t,","tracer(S.dt||.016);lights(S.t,")
q("function frame(dt){","function frame(dt){S.dt=dt;")
open('index.html','w').write(s)
