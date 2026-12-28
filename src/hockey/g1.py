s=open('index.html').read()
def r(a,b):
    global s
    assert a in s,a[:90]
    s=s.replace(a,b,1)
def cut(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
# kit: colour functions, bending, smooth ring lofts
r("this.l.push([g,new T.Color(c)]);return this}","this.l.push([g,typeof c=='function'?c:new T.Color(c)]);return this}\n bend(f){for(const e of this.l)warp(e[0],f);return this}")
r("C.push(c.r,c.g,c.b)}","const k=c.isColor?c:tint(c(p.getX(i),p.getY(i),p.getZ(i)));C.push(k.r,k.g,k.b)}")
r("class Part{","const tints={},tint=c=>tints[c]||(tints[c]=new T.Color(c));\nclass Part{")
r("class Part{","""// rings: [y, half width, half depth, centre z]; smooth body shapes (chest, mask) from a few measurements
function rings(R0,y0,y1,n,grow=0,M=40,fold=0){const at=y=>{let i=0;while(i<R0.length-2&&y>R0[i+1][0])i++;const a=R0[i],b=R0[i+1],p=R0[i-1]||a,q=R0[i+2]||b,t=clamp((y-a[0])/(b[0]-a[0]),0,1);return[1,2,3].map(k=>{const m0=(b[k]-p[k])/2,m1=(q[k]-a[k])/2,t2=t*t,t3=t2*t;return(2*t3-3*t2+1)*a[k]+(t3-2*t2+t)*m0+(3*t2-2*t3)*b[k]+(t3-t2)*m1})};
 const P=[],I=[];for(let i=0;i<=n;i++){const y=mix(y0,y1,i/n),[w,d,c]=at(y);for(let j=0;j<M;j++){const q=j/M*6.28319,C=Math.cos(q),D=Math.sin(q),f=1+fold*Math.sin(q*7+y*9)*clamp((.42-y)*3,0,1);P.push(Math.sign(C)*Math.pow(Math.abs(C),.86)*(w+grow)*f,y,Math.sign(D)*Math.pow(Math.abs(D),.86)*(d+grow)*f+c)}
  if(i)for(let j=0;j<M;j++){const k=(j+1)%M,o=i*M;I.push(o-M+j,o+j,o-M+k,o-M+k,o+j,o+k)}}
 for(const[o,f]of[[0,1],[n*M,0]])for(let j=1;j<M-1;j++)f?I.push(o,o+j,o+j+1):I.push(o,o+j+1,o+j);
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setIndex(I);return soften(g)}
class Part{""")
# ---------- goalie model
cut("function pad(s){","const pads=[1,-1]","""function pad(s){const p=new Part(),W=.3;
 p.add(box(W,.6,.12,.045),CREAM,[0,-.5,.07]).add(box(W+.01,.3,.13,.05,(x,y,z)=>[x*(1-(y>0?y*.25:0)),y,z+(y>0?-y*.3:0)]),CREAM,[0,-.09,.075]);
 for(let i=0;i<3;i++)p.add(box(W-.045,.064,.06,.028),i==1?GOLD:BLUE,[0,-.16-i*.067,.145]);                  // knee rolls
 p.add(box(.07,.8,.1,.034),BLUE,[s*.132,-.43,.12]).add(box(.026,.72,.075,.013),DKBLUE,[s*.172,-.43,.1]);       // outer roll + flap
 p.add(box(.034,.64,.06,.016),CREAM,[-s*.13,-.47,.13]).add(box(.05,.16,.16,.022),DKBLUE,[-s*.14,-.14,.02]);     // inner edge + knee block
 for(const[y,h,c]of[[-.43,.085,BLUE],[-.53,.05,GOLD],[-.625,.085,BLUE]])p.add(box(.21,h,.032,.013,(x,Y,z)=>[x,Y+s*x*.5,z]),c,[-s*.012,y,.134]);
 for(const y of[-.3,-.72])p.add(box(W+.03,.022,.15,.01),INK,[0,y,.03]);                                         // straps
 p.add(box(W-.012,.19,.13,.05),CREAM,[0,-.8,.115],[-.6,0,0]).add(box(W-.09,.055,.04,.018),BLUE,[0,-.775,.195],[-.6,0,0]).add(box(.012,.1,.03,.005),STEEL,[0,-.83,.19],[-.6,0,0]);
 p.bend((x,y,z)=>[x,y,z-.03*Math.sin(clamp((-y-.12)/.62,0,1)*Math.PI)+(z>.05?-.9*x*x:0)]);                      // shin curve, wrapped face
 p.add(box(.1,.1,.29,.04),BLACK,[0,-.87,.06]).add(box(.105,.05,.1,.02),CREAM,[0,-.885,.15]).add(box(.03,.035,.3,.01),CREAM,[0,-.918,.07]).add(box(.012,.03,.32,.005),STEEL,[0,-.94,.07]);return p.build()}
""")
cut("const torso=new T.Group();","const head=new T.Group();","""const torso=new T.Group();G.add(torso);
{const p=new Part(),B=[[-.06,.27,.19,0],[0,.315,.225,.005],[.1,.3,.22,.02],[.24,.305,.225,.035],[.4,.335,.235,.045],[.53,.34,.215,.04],[.61,.285,.175,.03],[.67,.17,.13,.025],[.71,.11,.105,.02],[.74,.1,.095,.02]];
 p.add(box(.5,.26,.34,.12),INK,[0,-.07,0]);
 p.add(rings(B,-.05,.74,34,0,48,.03),(x,y)=>y>.705?INK:y>.535+Math.abs(x)*.16?CREAM:BLUE);
 p.add(rings(B,-.052,-.012,2,.006,48,.03),CREAM).add(rings(B,.035,.1,3,.005,48,.03),CREAM).add(rings(B,.052,.083,2,.009,48,.03),GOLD);
 p.add(tube([[-.33,.592,.06],[-.2,.572,.215],[0,.538,.262],[.2,.572,.215],[.33,.592,.06]],.0095,30),GOLD).add(tube([[-.075,.7,.115],[0,.63,.195],[.075,.7,.115]],.011,14),GOLD);
 // crest: a snow owl, invented for this team
 const z=.268;p.add(ball(.125,26,14),GOLD,[0,.36,z-.012],[.02,0,0],[1,1.06,.17]).add(ball(.112,26,14),CREAM,[0,.36,z-.004],[.02,0,0],[1,1.06,.19]);
 for(const q of[-1,1])p.add(box(.045,.05,.02,.009),CREAM,[q*.07,.465,z],[0,0,q*-.5]).add(ball(.04,18,10),GOLD,[q*.044,.392,z+.016],[0,0,0],[1,1,.25]).add(ball(.02,14,8),INK,[q*.042,.392,z+.024],[0,0,0],[1,1,.35]).add(box(.05,.012,.02,.005),INK,[q*.048,.43,z+.016],[0,0,q*.35]);
 p.add(box(.026,.042,.024,.011),INK,[0,.35,z+.02]);for(let i=0;i<3;i++)p.add(box(.03,.012,.012,.005),BLUE,[-.036+i*.036,.3,z+.013]);
 for(const q of[-1,1])p.add(ball(.135,22,16),CREAM,[q*.3,.55,.03],[0,0,q*-.35],[1.12,.86,1.05]);torso.add(p.build())}
""")
cut("{const p=new Part();p.add(ball(.158,24,16)","const arm=()=>","""{const p=new Part(),M=[[-.035,.04,.045,.1],[-.01,.082,.08,.082],[.05,.118,.122,.05],[.12,.14,.155,.018],[.19,.146,.168,0],[.25,.132,.157,-.006],[.3,.095,.118,-.012],[.325,.05,.065,-.014],[.332,.02,.03,-.014]];
 p.add(rings(M,-.035,.332,44,0,72),(x,y,z)=>{const t=z+.75*(y-.17);return y<.035?BLUE:Math.abs(x)<.017&&y>.2?GOLD:Math.abs(x)<.04&&y>.2?BLUE:t<-.055?BLUE:t<-.03?GOLD:CREAM});
 p.add(ball(.1,26,16),INK,[0,.128,.105],[-.08,0,0],[1.04,.84,.78]);                                          // face opening
 for(const q of[-1,1])p.add(ball(.029,16,12),'#fff',[q*.04,.15,.163],[0,0,0],[1.1,.85,.5]).add(ball(.0135,12,8),INK,[q*.036,.147,.177]).add(box(.05,.013,.016,.006),SKIN,[q*.041,.18,.166],[0,0,q*.28]);
 const e=[];for(let i=0;i<=20;i++){const a=i/20*6.2832;e.push([Math.cos(a)*.108,.125+Math.sin(a)*.086,.142+.035*(1-Math.pow(Math.cos(a),2))-.012])}p.add(tube(e,.009,48),STEEL);
 for(const y of[.075,.108,.193])p.add(tube([[-.098,y,.145],[-.05,y,.2],[0,y,.212],[.05,y,.2],[.098,y,.145]],.0052,16),STEEL);
 for(const x of[-.078,0,.078])p.add(tube([[x,.2-Math.abs(x)*.2,.165],[x,.125,.212-Math.abs(x)*.35],[x*.9,.05,.17]],.0052,12),STEEL);
 p.add(box(.15,.085,.018,.008),CREAM,[0,-.06,.17],[.25,0,0]).add(box(.15,.02,.02,.008),BLUE,[0,-.085,.177],[.25,0,0]);  // throat guard
 for(const q of[-1,1])p.add(box(.012,.028,.2,.005),INK,[q*.146,.12,-.02]);head.add(p.build());head.position.set(0,.735,.07)}
const thigh=[1,-1].map(()=>{const t=limb(.13,.115,INK,[[.55,.5,DKBLUE,1.02]]);G.add(t);return t});
""")
# ---------- goalie pose
r("bite:0,dir:0,cool:0,stun:0}","bite:0,dir:0,cool:0,stun:0,reach:0,sad:0,yay:0,kick:0,push:0,caught:false}")
cut("function poseGoalie(t){"," mitt.position.copy(gl.hL)","""function poseGoalie(t){
 if(S.mode=='goalie'){const c=t%7.5,on=(a,b)=>smooth(a,a+.22,c)*(1-smooth(b,b+.45,c));gl.d=on(1.9,3.3)+on(5,6.5);gl.reach=on(1.9,3.1)*.9-on(5,6.3)*.8;gl.kick=gl.reach;gl.tL=c>1.95&&c<3.3?V(.74,.8,.35):null;gl.tR=c>5&&c<6.4?V(-.74,.55,.35):null;gl.v=0;gl.push=Math.sin(c*3)*.25*(1-gl.d)}
 const d=gl.d,q=gl.reach,b=(Math.sin(t*2.6)*.01-Math.abs(gl.push)*.05)*(1-d),lean=clamp(gl.v*.07,-.2,.2)+q*mix(.16,.42,d),near=S.mode=='play'&&S.phase=='skate'?smooth(12,4,S.pz-gl.z)*.05*(1-d):0;
 G.position.set(gl.x,0,gl.z);G.rotation.y=clamp((S.px-gl.x)*.16,-.35,.35)*(1-d*.6);
 pads.forEach((o,i)=>{const s=i?-1:1,k=clamp(gl.kick*s,0,1),pu=clamp(-gl.push*s,0,1)*(1-d);           // trailing leg pushes, near leg kicks out
  o.position.set(s*(mix(.19,.13,d)+k*.2*d+pu*.06),mix(.94-near,.2,d)+b*.5-pu*.05,mix(.1,.1,d)-pu*.05);o.rotation.set(mix(.02+near,-.06,d),s*mix(.16+pu*.25,.06,d),s*(mix(.26,1.42,d)+pu*.42+k*.07*d))});
 torso.position.set(q*mix(.05,.16,d),mix(.84,.42,d)+b-near-Math.abs(q)*.05,mix(-.16,-.06,d));torso.rotation.set(mix(.4+near*2,.14,d)+gl.sad*.34-gl.yay*.15,q*-.12,-lean);
 head.rotation.set(mix(-.3,-.02,d)+gl.sad*.3-gl.yay*.12,clamp((S.px-gl.x)*.35,-.6,.6)*(1-gl.sad)+gl.sad*1.1*(gl.side||1),lean*.7);
 torso.updateMatrix();pads.forEach((o,i)=>{o.updateMatrix();const s=i?-1:1;stretch(thigh[i],V(s*.14,-.06,.0).applyMatrix4(torso.matrix),V(0,-.06,.0).applyMatrix4(o.matrix))});
 const tw=Math.sin(t*5.2)*.018*(1-d);
 const want=[gl.tL||V(mix(.5,.54,d)-gl.sad*.1,mix(.78,.62,d)+b*2+tw-gl.sad*.3,.32),gl.tR||V(mix(-.44,-.5,d)+gl.sad*.05,mix(.66,.46,d)+b*2-tw,.36)];
 [[gl.hL,1],[gl.hR,-1]].forEach(([h,s],i)=>{const sh=V(s*.31,.52,.04).applyMatrix4(torso.matrix),m=sh.clone().lerp(h,.5).add(V(s*.12,-.1,-.07));stretch(arms[i][0],sh,m);stretch(arms[i][1],m,h);gl['w'+i]=want[i]});
""")
r("mitt.rotation.set(-.12,-.2,-.2)","mitt.rotation.set(-.12,-.2,-.2-clamp(gl.hL.x-.6,0,.3)*3)")
# ---------- goalie behaviour
r("clamp(.45+S.bz*.13,.6,1.7)-gl.z)*dt*1.5","clamp(.42+S.bz*.12,.75,2.2)-gl.z)*dt*2.4")
r(" if(S.phase=='shot'&&S.shot){const lx"," {const sh=S.phase=='shot'||S.phase=='goal'||S.phase=='save',tx=gl.sx||0,rq=gl.bite>0?gl.dir*.75:sh&&S.t-gl.st<1.1?clamp(tx*1.6,-1,1):0,e=k=>1-Math.exp(-dt*k);if(S.mode=='play'){gl.reach+=(rq-gl.reach)*e(9);gl.kick+=((sh?rq:gl.bite>0?-gl.dir*.3:0)-gl.kick)*e(13);gl.push+=(clamp(gl.v*.75,-1,1)-gl.push)*e(10)}\n  gl.sad+=((S.phase=='goal'&&S.t-gl.st>.75?1:0)-gl.sad)*e(3.5);gl.yay+=((S.phase=='save'&&S.t-gl.st>.6?1:0)-gl.yay)*e(5)}\n if(S.phase=='save'&&S.t-gl.st>.55){gl.tR=null;gl.tL=gl.caught?V(.5,1.42,.18):null}else if(S.phase=='goal'&&S.t-gl.st>.6)gl.tL=gl.tR=null;\n if(S.phase=='shot'&&S.shot){const lx")
r("const D=gl.bite>0||S.phase=='shot'||S.phase=='save'||(S.phase=='goal')?1:0","const D=gl.bite>0||S.phase=='shot'||(S.phase=='save'&&S.t-gl.st<.7)||S.phase=='goal'?1:0")
r("S.phase='shot';S.swing=1;","S.phase='shot';S.swing=1;gl.st=S.t;gl.caught=false;")
r("if(S.user)S.shots++;score()}","gl.sx=x-gl.x;gl.side=gl.sx>0?1:-1;if(S.user)S.shots++;score()}")
cut("   if(hit){finish('save'","  if(S.phase=='shot'&&u>=1)","""   if(hit){const gv=Math.hypot(x-gl.hL.x,y-gl.hL.y-.05)<.2,bl=Math.hypot(x-gl.hR.x,y-gl.hR.y)<.2;gl.st=S.t;gl.caught=gv;finish('save',gv?'Glove save':bl?'Blocker save':y<.34&&a>.3?'Kick save':'Stoned','#8fd0ff');
    const o=a<.2?(x<0?-1:1)*.8:Math.sign(x)*1.9;S.shot={a:V(S.px,S.py,gl.z+.32),b:V(S.px+o,.02,gl.z+1.3),T:.5,t:0,done:true,r:1,hold:gv};spray(S.px,S.py,gl.z+.3,x*2,1,1.5,gv?3:12)}}
""")
r("if(S.shot.r){","if(S.shot.hold){S.px=gl.x+gl.hL.x+.03;S.py=gl.hL.y+.09;S.pz=gl.z+gl.hL.z+.13}else if(S.shot.r){")
r("tL:null,tR:null});$('call')","tL:null,tR:null,reach:0,sad:0,yay:0,kick:0,push:0,caught:false,sx:0});$('call')")
# ---------- hockey stop
r("S.v=Math.min(S.v,Math.max(0,(S.bz-.2)*3.2));S.bz-=dt*S.v;S.bx+=(S.veer*2.5-S.bx)*(1-Math.exp(-dt*4.2));S.by+=(clamp(Math.atan2(S.bx,S.bz+.9),-1.15,1.15)-S.by)*(1-Math.exp(-dt*5));",
"""const BR=3.9,END=1.05,on=S.bz<BR&&S.v>0;if(on)S.v=Math.max(0,S.v-dt*81/(2*(BR-END)));S.bz-=dt*S.v;S.bx+=(S.veer*2.45-S.bx)*(1-Math.exp(-dt*4.2))*(S.v>.3?1:0);
  const ease=k=>1-Math.exp(-dt*k),face=clamp(Math.atan2(S.bx,S.bz+.5),-1.2,1.2);S.by+=((S.bz<BR+.5?face:face*.35)-S.by)*ease(S.bz<BR+.5?9:4);
  S.skid+=((on?1:0)-S.skid)*ease(on?16:7);if(on&&S.v>.5){if(!S.sk0)S.sk0=S.bz;const w=S.v/9;for(const q of[-.3,-.75])spray(S.bx+q*S.veer*.6,0,S.bz+q*.5-.2,-S.veer*.5,2.2+w*1.6,-S.v*.75-1.2,Math.ceil(w*5),1+w*1.6);S.sk1=S.bz}
  if(!on&&S.v==0&&!S.rest)S.rest=S.t;""")
r("if(S.t>S.end&&S.end)reset()","if(S.end&&S.t>S.end&&S.rest&&S.t>S.rest+1.1)reset()")
r("veer:0,by:0,","veer:0,by:0,skid:0,sk0:0,sk1:0,rest:0,")
r("const SN=140","const SN=520");r("function spray(x,y,z,vx,vy,vz,n){","function spray(x,y,z,vx,vy,vz,n,k=1){");r("s.l=.35+Math.random()*.4;","s.l=.35+Math.random()*.4;s.k=k*(.7+Math.random()*.8);")
r("Math.min(1.5,s.l*4):0","Math.min(1.5,s.l*4)*s.k:0")
r("// ---------- state + rules","""// shaved strip the skates leave in a hockey stop
const skidM=new T.Mesh(new T.PlaneGeometry(1,1).rotateX(-Math.PI/2),new T.MeshBasicMaterial({transparent:true,depthWrite:false,map:canvasTex(256,256,x=>{let q=5;const n=()=>(q=(q*16807)%2147483647)/2147483647;for(let i=0;i<260;i++){const X=n()*256,e=Math.min(X,256-X)/50;x.strokeStyle='rgba(255,255,255,'+Math.min(.9,e*.6)+')';x.lineWidth=1+n()*3;x.beginPath();const y=n()*60;x.moveTo(X,y);x.lineTo(X+(n()-.5)*14,256-n()*30);x.stroke()}})}));skidM.renderOrder=-2.5;skidM.visible=false;scene.add(skidM);

// ---------- state + rules""")
r("function draw(){","function draw(){skidM.visible=S.mode=='play'&&S.sk0>0;if(skidM.visible){const a=S.sk0-.6,b=S.sk1-1;skidM.position.set(S.bx-S.veer*.45,.004,(a+b)/2);skidM.scale.set(1.15,1,Math.max(.01,a-b))}")
r("a.position.set(x,y,z);a.rotation.set(-q*.12*going,-s*(.12+Math.max(0,p)*.38*going),s*Math.max(0,p)*-.12*going,'YXZ')","const k=S.skid,le=s==S.veer?1:.6;a.position.set(x+s*k*.05,y,z-(s==S.veer?-1:1)*k*.12);a.rotation.set(-q*.12*going,-s*(.12+Math.max(0,p)*.38*going)*(1-k),s*Math.max(0,p)*-.12*going-S.veer*k*.42*le,'YXZ')")
r("const p=Math.sin(stride+(s>0","const p=(1-S.skid)*Math.sin(stride+(s>0")
r("(skating?1:.25):0;stride","(skating?1:S.v>.5&&!S.sk0?.25:0):0;stride")
r("cam.position.set(S.bx,1.66+","const bump=S.rest?Math.exp(-(S.t-S.rest)*5)*Math.sin((S.t-S.rest)*15):0,jit=S.skid*S.v*.0012;cam.position.set(S.bx+(Math.random()-.5)*jit,1.66-S.skid*.2+bump*.035+(Math.random()-.5)*jit+")
r("roll+Math.sin(stride)*.012*S.kick,","roll+Math.sin(stride)*.012*S.kick-S.veer*S.skid*.15+S.veer*bump*.05,")
open('index.html','w').write(s)
