s=open('index.html').read()
def r(a,b):
    global s
    assert a in s,a[:100]
    s=s.replace(a,b,1)
def cut(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
r('<script src="gloves.js"></script>\n','<script src="gloves.js"></script>\n<script src="legs.js"></script>\n<script src="goalie.js"></script>\n')
# move the sculpt helpers up so everything can use them
i=s.index("function sculpted(d){");j=s.index("const handG=sculpted(");H=s[i:j];s=s[:i]+s[j:]
r("// ---------- gear: puck","""// Meshes sculpted outside the page (gloves.js, legs.js, goalie.js)
"""+H+"""// A tube re-skinned every frame. cuts: [end, colour] along 0..1; rings double at colour edges so they stay crisp.
function tube2(cuts,M,per){const ST=[],K=[];let q=0;for(const[c,k]of cuts){const n=Math.max(1,Math.round((c-q)*per));for(let i=0;i<=n;i++){ST.push(mix(q,c,i/n));K.push(k)}q=c}
 const g=new T.BufferGeometry(),I=[],C=[],k=new T.Color(),R=ST.length;for(let i=0;i<R;i++){k.set(K[i]);for(let j=0;j<M;j++){C.push(k.r,k.g,k.b);if(i<R-1&&ST[i]!==ST[i+1]){const a=i*M+j,b=i*M+(j+1)%M;I.push(a,b,a+M,b,b+M,a+M)}}}
 for(let j=1;j<M-1;j++){I.push(0,j+1,j);const o=(R-1)*M;I.push(o,o+j,o+j+1)}
 g.setAttribute('position',new T.BufferAttribute(new Float32Array(R*M*3),3));g.setAttribute('color',new T.Float32BufferAttribute(C,3));g.setIndex(I);const o=inked(g);
 o.shape=ring=>{const p=g.attributes.position.array;for(let i=0;i<R;i++)ring(ST[i],i,(j,x,y,z)=>{const a=(i*M+j)*3;p[a]=x;p[a+1]=y;p[a+2]=z},M);g.attributes.position.needsUpdate=true;g.computeVertexNormals();
  const n=g.attributes.normal.array;for(let i=0;i<R-1;i++)if(ST[i]===ST[i+1])for(let j=0;j<M*3;j++){const a=i*M*3+j,b=a+M*3;n[a]=n[b]=(n[a]+n[b])/2}};return o}
const sq=(a,e)=>Math.sign(a)*Math.pow(Math.abs(a),e);

// ---------- gear: puck""")
# ---- stick: one continuous mesh, knob to toe
cut("const L=1.42" if "const L=1.42" in s else "const L=1.5","// Glove space" if "// Glove space" in s else "// Gloves are sculpted","""const L=1.5,blade=new T.Object3D();gear.add(blade);
// 0-.62 shaft (knob to hosel), .62-.68 heel, .68-1 blade
const stickM=(()=>{const c=[[.012,CREAM]];for(let i=1;i<=8;i++)c.push([.012+i*.0115,i%2?'#e6ddcb':CREAM]);c.push([.30,BLACK],[.31,CREAM],[.325,GOLD],[.335,CREAM],[.50,RED],[.51,CREAM],[.56,BLACK],[.566,RED],[.76,BLACK]);
 for(let i=0;i<9;i++){c.push([.76+i*.0255+.0225,CREAM],[.76+i*.0255+.0255,'#c9cdca'])}c.push([1,BLACK]);const o=tube2(c,16,70);gear.add(o);return o})();
function poseStick(hos,dir,sx){const sz=sx.clone().cross(dir),bx=V(),by=V(),bz=V(),O=blade.position,P=V(),A=V(),B=V();blade.updateMatrix();blade.matrix.extractBasis(bx,by,bz);
 stickM.shape((t,i,put,M)=>{let w,h,e=.42;
  if(t<.62){const k=t/.62,l=mix(L+.012,.06,k),knob=t<.105?(t<.013?.006:.0022+.0011*Math.sin(t*546)):0,tp=smooth(.78,1,k);w=mix(.0118,.0098,tp)+knob;h=mix(.0165,.0195,tp)+knob;P.copy(hos).addScaledVector(dir,l);A.copy(sx);B.copy(sz)}
  else{const k=(t-.62)/.38,u=clamp((k-.14)/.86,0,1),z=-.335*u,cx=.058*Math.pow(clamp((u-.22)/.78,0,1),1.75),toe=Math.sqrt(Math.max(.0004,1-Math.pow(clamp((u-.8)/.2,0,1),2.5))),top=(.082-.007*u)*(.4+.6*toe),bot=.003+.013*Math.pow(clamp((u-.7)/.3,0,1),2)+.025*(1-toe),m=(top+bot)/2,tape=t>.76&&t<.992?.0014:0;
   w=(.0086-.0034*u)+tape;h=(top-bot)/2+tape*.7;P.copy(O).addScaledVector(bx,cx).addScaledVector(by,m).addScaledVector(bz,z);
   const q=1-smooth(0,.14,k);if(q>0){const Q=hos.clone().addScaledVector(dir,.06*(1-k/.14));P.lerp(Q,q);A.copy(bx).lerp(sx,q).normalize();B.copy(by).lerp(sz.clone().multiplyScalar(sz.dot(by)<0?-1:1),q).normalize();h=mix(h,.02,q);w=mix(w,.0098,q)}else{A.copy(bx);B.copy(by)}
   if(sz.dot(by)<0)B.negate()}
  for(let j=0;j<M;j++){const a=j/M*6.28319,c=sq(Math.cos(a),e)*w,d=sq(Math.sin(a),e)*h;put(j,P.x+A.x*c+B.x*d,P.y+A.y*c+B.y*d,P.z+A.z*c+B.z*d)}})}
""")
r("stick.quaternion.setFromRotationMatrix(mx.makeBasis(sx,dir,sx.clone().cross(dir)));stick.position.copy(hos).addScaledVector(dir,.1);","")
r("side*.24,'YXZ');\n","side*.24,'YXZ');poseStick(hos,dir,sx);\n")
# ---- skates, shins, hockey pants
cut("function skate(){","// ---------- goalie ----------","""const skateG=sculpted(LEGS.skate),shinG=sculpted(LEGS.shin);
const legs=[1,-1].map(s=>{const a=inked(skateG),b=inked(shinG),c=tube2([[.16,'#1d2731'],[.2,CREAM],[1,'#26313c']],20,22);inner.add(a,b,c);return{s,a,b,c}});
function poseLeg(o,ank,knee,hip){o.b.position.copy(ank);const u=knee.clone().sub(ank),l=u.length();u.normalize();const f=V(0,0,-1).applyQuaternion(o.a.quaternion);f.addScaledVector(u,-f.dot(u)).normalize();o.b.quaternion.setFromRotationMatrix(mx.makeBasis(u.clone().cross(f.clone().negate()),u,f.clone().negate()));o.b.scale.set(1.05,l/.46,1.05);
 const D=hip.clone().sub(knee).normalize(),N=f.clone().addScaledVector(D,-f.dot(D)).normalize(),B=D.clone().cross(N),P=V();
 o.c.shape((t,i,put,M)=>{P.copy(knee).lerp(hip,t*1.0-.04);const w=mix(.105,.14,t),fl=t<.03?-.014:0;for(let j=0;j<M;j++){const a=j/M*6.28319,r=w+fl+.005*Math.sin(a*3+t*14)+.004*Math.sin(t*38+a*2),c=Math.cos(a)*r,d=Math.sin(a)*r*.92;put(j,P.x+N.x*c+B.x*d,P.y+N.y*c+B.y*d,P.z+N.z*c+B.z*d)}})}

""")
cut(" legs.forEach(({s,a,b})=>{const p=","\n const sh=S.mode" if "\n const sh=S.mode" in s else " const sh=S.mode","""XX""")
""" """
s=s.replace("XX",""" legs.forEach(o=>{const{s,a}=o,k=S.skid,ph=stride+(s>0?0:Math.PI),p=(1-k)*Math.sin(ph),q=(1-k)*Math.max(0,Math.cos(ph)),out=Math.max(0,p),lead=s==S.veer?1:-1;
  // stride: glide, push out and back, recover. stop: both skates swing square to the slide, set side by side, dug into their edges
  const x=mix(S.bx+s*(.2+out*.2*going),S.bx+s*.17+S.veer*.16,k),y=q*.06*going,z=mix(bz-.8+out*.24*going-q*.06*going,bz-.8-lead*.09,k);
  a.position.set(x,y,z);a.rotation.set(-q*.18*going+out*.16*going,mix(-s*(.1+out*.5*going),0,k),-s*out*.16*going+S.veer*k*.5,'YXZ');a.scale.setScalar(1.04);
  const ank=V(0,.2,.075).applyQuaternion(a.quaternion).add(a.position),hip=V(S.bx+s*.13,.92-k*.12,bz+.1),knee=V(mix(S.bx+s*(.17+out*.07*going),S.bx+s*.15-S.veer*.05,k),.6-k*.07+q*.05*going,bz-.6+out*.12*going-k*.03);
  poseLeg(o,ank,knee,hip);
  if(going==1&&p>.93&&Math.random()<.35)spray(x,0,z,s*.8,1,.6,1)});
""",1)
r("legs.forEach(l=>l.b.visible=sh);","legs.forEach(l=>l.b.visible=l.c.visible=sh);")
# ---- hockey stop: hard, sideways, leaning back against the slide, eyes down to the snow
r("BR=won?3.9:5.3,END=won?1.05:2.3,","BR=won?3.5:4.7,END=won?1.0:2.2,")
r("S.by+=((S.bz<BR+.5?face:face*.35)-S.by)*ease(S.bz<BR+.5?9:4);","const sq=on||S.sk0&&S.skid>.3;S.by+=((sq?S.veer*1.5:S.sk0?face:0)-S.by)*ease(sq?15:S.sk0?6:4);S.look+=((sq?1:0)-S.look)*ease(sq?11:3.5);")
r("S.skid+=((on?1:0)-S.skid)*ease(on?16:7);","S.skid+=((on||S.rest&&S.t-S.rest<.45?1:0)-S.skid)*ease(on?19:4);if(on&&!S.sk0)snd('stop',1);")
r("for(const q of[-.3,-.75])spray(S.bx+q*S.veer*.6,0,S.bz+q*.5-.2,-S.veer*.5,2.2+w*1.6,-S.v*.75-1.2,Math.ceil(w*11),.55+w*.55)","for(const q of[-.15,.15])spray(S.bx-S.veer*(.72+Math.random()*.3),0,S.bz+q-.22,(Math.random()-.5)*1.2,1.7+w*2.1,-S.v*.7-1.6,Math.ceil(w*13),.5+w*.6)")
r("skid:0,sk0:0","skid:0,look:0,sk0:0")
r("rig.rotation.y=S.by;","rig.rotation.set(0,S.by,S.veer*S.skid*.1,'YXZ');")
r("cam.rotation.set(A<.8?-.5:-.52,yaw+S.by,","cam.rotation.set((A<.8?-.5:-.52)-S.look*.3,yaw+S.by,")
r("-S.veer*S.skid*.15+S.veer*bump*.05,","+S.veer*S.skid*.2-S.veer*bump*.05,")
r("S.bz);cam.rotation","S.bz+S.skid*.16);cam.rotation")
r("skidM.position.set(S.bx-S.veer*.45,.004,(a+b)/2);skidM.scale.set(1.15,1,Math.max(.01,a-b))","skidM.position.set(S.bx-S.veer*.8,.004,(S.sk0+S.sk1)/2);skidM.scale.set(.42,1,Math.max(.01,S.sk0-S.sk1+.5))")
# ---- puck: a free body the blade can only push, chase and catch
cut(" if(S.phase=='skate'){const k=1-Math.exp(-dt*17),o=S.ox;","  if(S.mode=='play'){const l=trail[0]"," if(S.phase=='skate'){dangle(dt);\n")
cut(" if(Math.abs(S.vx)>.3&&S.phase=='skate')S.face="," // goalie brain"," S.side+=(S.face-S.side)*(1-Math.exp(-dt*30));S.wob*=Math.exp(-dt*5);\n")
r("function step(raw){","""/* The thumb asks for a puck position; the hands get it there by tapping. Three states:
   push  - blade is behind the puck and drives it, then lets go
   catch - puck slides free across the ice while the blade hops over and waits on the far side
   hold  - puck has landed on the blade and rides there until the next move */
function dangle(dt){if(!dt)return;const b0=S.bx,E=k=>1-Math.exp(-dt*k);
 S.idle=Math.abs(S.tx-S.txo)<.004?S.idle+dt:0;S.txo=S.tx;const X=clamp(S.tx+(S.idle>.22?.075*(Math.sin(S.t*11.5)>0?1:-1):0),-.72,.72);
 S.bx+=(S.tx*1.05-S.bx)*E(3);const vb=(S.bx-b0)/dt;S.oy+=(S.ty-S.oy)*E(16);
 let p=S.px-S.bx;const err=X-p,dir=Math.sign(err)||1,rel=S.pv-vb,on=Math.abs(S.side-S.face)<.4;let touch=false;
 if(S.dm=='push'){if(dir!=S.dd&&Math.abs(err)>.05)S.dd=dir;S.face=-S.dd;S.ox+=(p-S.ox)*E(38);touch=on&&Math.abs(p-S.ox)<.035;
  if(touch){const want=S.dd*clamp(Math.abs(err)*9+.55,0,6);if(!S.tch){S.tch=true;tapped(Math.abs(want-rel))}S.pv+=(vb+want-S.pv)*E(48);if((S.pv-vb)*S.dd>Math.abs(want)*.88){S.dm='catch';S.ct=0;S.tch=false}}}
 else if(S.dm=='catch'){S.ct+=dt;S.face=S.dd;const ahead=S.dd>0?Math.max(X,p+.01):Math.min(X,p-.01);S.ox+=(ahead-S.ox)*E(26);
  if(on&&(p-S.ox)*S.dd>-.014){tapped(Math.abs(rel)*.7);S.pv=vb-rel*.07;S.dm='hold'}
  else if(dir!=S.dd&&Math.abs(err)>.09&&on){S.dd=dir;S.dm='push'}
  else if(S.ct>.12&&rel*S.dd<Math.min(.35,Math.abs(err)*2)){S.dd=dir;S.dm='push'}}
 else{touch=true;S.pv+=(vb-S.pv)*E(30);if(Math.abs(err)>.055){S.dd=dir;S.dm='push';S.tch=false}}
 S.pv-=(S.pv-vb)*Math.min(1,dt*.45);S.px+=S.pv*dt;p=S.px-S.bx;if(Math.abs(p)>.86){S.px=S.bx+Math.sign(p)*.86;S.pv=vb;S.dm='push'}
 if(S.dm=='hold'||touch&&S.dm=='push')S.ox=S.px-S.bx;
 S.pf+=(S.oy-S.pf)*E(touch?18:4);S.pz=S.bz-1.82-S.pf;S.py=0;S.free=!touch;
 S.vx=mix(S.vx,S.pv,.5);if(Math.abs(S.pv-vb)>.5&&Math.sign(S.pv-vb)!=S.rev){if(S.rev&&Math.abs(S.px-S.ox0)>.4)spray(S.px,0,S.pz,-S.rev*1.2,1.4,-1.5,9,.8);S.rev=Math.sign(S.pv-vb);S.ox0=S.px}}
function tapped(v){S.wob=Math.min(1,S.wob*.4+v*.17);S.spin=(Math.random()-.5)*v*5;if(S.user||S.sndT)snd('tap',clamp(v*.16,.08,.8));if(S.user&&v>2.2)try{navigator.vibrate?.(7)}catch{}}
// ---------- sound, made on the spot; starts after the first touch
let AC=null,NB=null,mute=false;try{mute=localStorage.getItem('dangle-mute')=='1'}catch{}
function wake(){try{AC=AC||new(window.AudioContext||window.webkitAudioContext)();AC.resume();if(!NB){NB=AC.createBuffer(1,AC.sampleRate,AC.sampleRate);const d=NB.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1}}catch{}}
function hiss(f,q,len,v,type='bandpass',f2=f){const t=AC.currentTime,n=AC.createBufferSource(),b=AC.createBiquadFilter(),g=AC.createGain();n.buffer=NB;b.type=type;b.Q.value=q;b.frequency.setValueAtTime(f,t);b.frequency.exponentialRampToValueAtTime(f2,t+len);g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.0008,t+len);n.connect(b).connect(g).connect(AC.destination);n.start(t,Math.random()*.4,len+.02)}
function tone(f,len,v,type='sine',f2=f){const t=AC.currentTime,o=AC.createOscillator(),g=AC.createGain();o.type=type;o.frequency.setValueAtTime(f,t);o.frequency.exponentialRampToValueAtTime(f2,t+len);g.gain.setValueAtTime(v,t);g.gain.setValueAtTime(v,t+len*.5);g.gain.exponentialRampToValueAtTime(.0008,t+len);o.connect(g).connect(AC.destination);o.start(t);o.stop(t+len+.02)}
function snd(k,v){if(!AC||!NB||mute||!S.user||AC.state!='running')return;try{
 if(k=='tap'){hiss(1500+Math.random()*500,2.5,.045,v*.8);tone(430+Math.random()*60,.04,v*.22,'triangle',250)}
 else if(k=='shot'){hiss(1100,1.4,.09,.9);tone(210,.09,.35,'triangle',90)}
 else if(k=='stop')hiss(3800,.7,.55,.4,'bandpass',1500);
 else if(k=='save'){hiss(420,1,.13,.9,'lowpass');tone(120,.12,.4,'sine',60)}
 else if(k=='goal'){for(const f of[233,294,349])tone(f,1.5,.045,'sawtooth');hiss(900,.5,1.6,.16)}}catch{}}
function step(raw){""")
r("S.side:-1" if "S.side:-1" in s else "side:-1,face:-1,by:0,swing:0","side:-1,face:-1,by:0,look:0,skid:0,swing:0,pv:0,pf:0,dm:'hold',dd:1,ct:0,tch:false,txo:0,idle:0,wob:0,spin:0,free:false,pr:0")
r("S.px=0;S.pz=S.bz-1.82;","Object.assign(S,{pv:0,pf:0,dm:'hold',dd:1,tch:false,idle:0,wob:0,spin:0,txo:0});S.px=0;S.pz=S.bz-1.82;")
r("puck.rotation.y-=S.vx*dt*4;puck.rotation.x=S.phase=='shot'?.25:0;","S.pr+=S.spin*dt*3;const wb=S.wob*(S.phase=='skate'?1:.3);puck.rotation.set(S.phase=='shot'?.3:Math.sin(S.t*41)*wb*.2,S.pr,Math.cos(S.t*37)*wb*.24);puck.position.y+=wb*.014;")
r("clamp(-S.vx*.014,-.05,.05)","clamp(-S.vx*.017,-.06,.06)")
r("S.phase='shot';S.swing=1;","S.phase='shot';S.swing=1;snd('shot',1);")
r("call(t,c);if(k=='goal'){","call(t,c);snd(k=='goal'?'goal':'save',1);if(k=='goal'){")
r("if(S.mode=='play'){takeOver();S.hold=true;","wake();if(S.mode=='play'){takeOver();S.hold=true;")
r("dx/w*2.4","dx/w*2.7")
# carry it around a beaten goalie, or lose it to his stick
r("if(S.pz<gl.z+.62){finish('miss','Poke check','#8fd0ff');","const gd=S.pz-gl.z,dx=Math.abs(S.px-gl.x);if(gd<2.6&&gd>1.2&&dx<.6&&gl.bite<=0&&gl.poke<=0&&S.mode=='play')gl.poke=1;\n  if(S.mode=='play'&&S.pz<.02&&Math.abs(S.px)<.86){const x=S.px,z=S.pz;finish('goal','Walked him','#ffb02e');if(S.user){S.shots++;score()}gl.st=S.t;gl.side=Math.sign(x-gl.x)||1;S.bul=.7;S.bx2=x;S.by2=.1;S.shot={a:V(x,.02,z),b:V(x*.7,.02,-.8),T:.22,t:0,done:true,r:1}}\n  else if(S.pz<gl.z+.62&&dx<.72||S.pz<.02){if(S.pz<.02&&dx>=.72)finish('miss','Wide','#8fd0ff');else finish('miss','Poke check','#8fd0ff');gl.st=S.t;")
# ---- goalie: sculpted gear, poke check, tougher as you score
cut("const pads=[1,-1].map(","const torso=new T.Group()","const padG=sculpted(GOALIE.pad),pads=[1,-1].map(s=>{const o=inked(padG),k=new Part().add(box(.1,.1,.29,.04),BLACK,[0,-.88,.05]).add(box(.03,.035,.3,.01),CREAM,[0,-.925,.06]).add(box(.012,.03,.32,.005),STEEL,[0,-.947,.06]).build(),h=new T.Group();o.scale.x=s;h.add(o,k);h.rotation.order='YZX';G.add(h);return h});\n")
cut("const mitt=(()=>","const gStick=(","const mitt=inked(sculpted(GOALIE.mitt)),block=inked(sculpted(GOALIE.block));mitt.scale.setScalar(1.08);G.add(mitt,block);\n")
r("push:0,caught:false}","push:0,caught:false,poke:0}");r("push:0,caught:false,sx:0});","push:0,caught:false,sx:0,poke:0});")
r("const B=V(-.17,.035,mix(.52,.46,d));gBlade.position.set(-.18,0,B.z);","const pk=Math.sin(clamp(gl.poke,0,1)*Math.PI),B=V(-.17+pk*clamp(S.px-gl.x+.1,-.25,.45),.035,mix(.52,.46,d)+pk*.62);gBlade.position.set(B.x-.01,0,B.z);")
r("const want=[gl.tL||","const pq=Math.sin(clamp(gl.poke,0,1)*Math.PI);const want=[gl.tL||")
r("mix(.66,.46,d)+b*2-tw,.36)]","mix(.66,.46,d)+b*2-tw,.36+pq*.42)]")
r("gl.cool-=dt;","gl.cool-=dt;gl.poke=Math.max(0,gl.poke-dt*3.2);")
r("Math.abs(S.vx)>1.7&&Math.abs(S.px-S.ox0)>.5)","Math.abs(S.vx)>1.6+lv*.09&&Math.abs(S.px-S.ox0)>.42+lv*.025)")
r(" const gap=S.pz-gl.z;"," const gap=S.pz-gl.z,lv=Math.min(S.goals,8);")
# sound switch
r('<div id="score">','<button id="snd" aria-pressed="false">Sound on</button><div id="score">')
r("$('hand').onclick","const sb=()=>$('snd').textContent=mute?'Sound off':'Sound on';sb();$('snd').onclick=()=>{mute=!mute;wake();sb();try{localStorage.setItem('dangle-mute',mute?'1':'0')}catch{}};\n$('hand').onclick")
open('index.html','w').write(s)
