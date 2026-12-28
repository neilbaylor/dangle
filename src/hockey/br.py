s=open('index.html').read()
def q(a,b):
    global s
    assert a in s,a[:100]; s=s.replace(a,b,1)
q("S.dragged?'Toe drag':S.py>.75?","S.py>.75?")
# ---------- arms: thickness follows length, hands stay nearer the body, elbows out
q("const near=Math.exp(-Math.pow((t-.52)/.2,2)),cuff=smooth(.8,.97,t),r0=mix(.09,.066,smooth(.1,.95,t))+.007*Math.sin(t*3.1)-cuff*.004;","const near=Math.exp(-Math.pow((t-.52)/.2,2)),cuff=smooth(.8,.97,t),r0=mix(.112,.074,smooth(.15,1,t))*mix(fat,1,smooth(.62,1,t))+.016*Math.sin(Math.pow(t,1.25)*3.14)*fat-cuff*.006;")
q("C=E;let n=V(0,1,0);","C=E,fat=clamp((S0.distanceTo(E)+E.distanceTo(W))/1.02,.95,1.42);let n=V(0,1,0);")
q("L-.52-oy*.1)","L-.47-oy*.08)")
q("V(bx-.6,.78,bz-.2)","V(bx-.56+S.td*.06,.86,bz-.3-S.td*.06)")
q(".72+bob,bz-.78-oy*.6)",".75+bob,bz-.74-oy*.6)")
# stop: hands tuck in to the body instead of trailing across the view
q("if(!skating){const f","if(!skating){const tuck=smooth(0,1,S.look);ox*=1-tuck*.75;oy=mix(oy,-.3,tuck);const f")
q("S.veer*S.look*.62","S.veer*S.look*.44")
# ---------- goalie brain
i=s.index(" if(S.phase=='skate'&&gap<10&&gl.bite<=0&&gl.cool<=0");j=s.index("\n",i);s=s[:i]+""" gl.eye+=(S.px-gl.eye)*(1-Math.exp(-dt*(gl.set>0?15:8.5)));gl.set-=dt; // he sees the puck a beat late, so quick hands leave him behind
 if(S.phase=='skate'&&gap<10&&gl.bite<=0&&gl.cool<=0&&Math.abs(S.vx)>1.6&&Math.abs(S.px-S.ox0)>.42&&gl.seen!=S.ox0){gl.seen=S.ox0;sell(S.vx>0?'R':'L',Math.sign(S.vx),clamp((Math.abs(S.vx)-1.6)/2.4,0,1),gap,lv)}"""+s[j:]
i=s.index("if(S.phase=='skate'&&S.dm=='drag'&&!S.sold");j=s.index("\n",i);s=s[:i]+"if(S.phase=='skate'&&S.dm=='drag'&&!S.sold&&gap<10&&gl.bite<=0&&S.t-S.dt0>.06){S.sold=true;if(Math.abs(S.px)>.28)sell('D',Math.sign(S.px),.9,gap,lv)}"+s[j:]
i=s.index("let want;if(gl.bite>0)");j=s.index("\n",i);s=s[:i]+"""let want;const back=1.15+lv*.06;
 if(gl.bite>0){gl.bite-=dt;want=gl.bite>.42?gl.dir*1.75:clamp((gl.eye*.75-gl.x)*3.2,-back,back)}   // sold, then scrambles back across on his knees
 else if(S.phase=='shot')want=S.t-gl.st<.09?gl.v:clamp((S.shot.b.x-gl.x)*6,-1.7,1.7);                 // reaction time
 else if(S.phase=='skate')want=clamp((gl.eye*.62+gl.lean*.07-gl.x)*(gl.set>0?6:4.5),-1.6,1.6);else want=0;"""+s[j:]
q("gl.x+gl.v*dt,-.9,.9","gl.x+gl.v*dt,-.88,.88")
q("function step(raw){","""// Does he buy it? Speed, distance and layered moves sell a fake; repeating yourself doesn't. He remembers your last five rushes.
function sell(kind,dir,force,gap,lv){const M=gl.mem,same=M.slice(-5).reduce((a,r,i)=>a+(r.includes(kind)?.5+i*.12:0),0),fresh=M.length<2,range=gap>8?.72:gap<2.2?.8:1;
 let p=(.74+force*.24)*range-same*.15-lv*.018+(S.moves.length?.16*S.moves.length:0);p=fresh?Math.max(p,.94):clamp(p,.16,.96);S.moves+=kind;
 if(Math.random()<p){gl.bite=kind=='D'?.95:.9;gl.dir=dir;gl.cool=1.05;spray(gl.x,0,gl.z,dir*-1.5,1.6,.6,20)}else{gl.set=.55;gl.cool=.32}}
function learn(){gl.mem.push(S.moves||'-');if(gl.mem.length>8)gl.mem.shift();const a=S.shot?.b;if(a){gl.lean=clamp(gl.lean*.7+Math.sign(a.x)*.3,-1,1);gl.high=gl.high*.7+(a.y>.55?.3:0)}}
function step(raw){""")
q("poke:0}","poke:0,eye:0,set:0,seen:null,lean:0,high:0,mem:[]}")
q("caught:false,sx:0,poke:0});","caught:false,sx:0,poke:0,eye:0,set:0,seen:null});S.moves='';S.pokeTry=false;")
q("run:0,","run:0,moves:'',pokeTry:false,") if "run:0," in s else q("sold:false,run:0","sold:false,run:0,moves:'',pokeTry:false")
q("function shoot(flick){if(S.phase!='skate')return;","function shoot(flick){if(S.phase!='skate')return;")
q("gl.sx=x-gl.x;","gl.sx=x-gl.x;if(S.user)learn();")
q("gl.bite<=0&&gl.poke<=0&&S.mode=='play')gl.poke=1;","gl.bite<=0&&gl.poke<=0&&!S.pokeTry&&S.mode=='play'){S.pokeTry=true;if(S.pf>.1||S.free||Math.random()<.45)gl.poke=1}")
# ready hands show what he expects
q("mix(.5,.54,d)-gl.sad*.1,mix(.78,.62,d)","mix(.5,.54,d)-gl.sad*.1,mix(.78,.62,d)+gl.high*.13*(1-gl.sad)")
# ---------- crowd: rounder up close, only the seats in front of the camera, shaded bodies
q("const bodyG=new T.SphereGeometry(.25,6,4).scale(1,1.7,.9),headG=new T.SphereGeometry(.15,6,4)","fans.sort((a,b)=>a[2]-b[2]);const dim=(g,a,b)=>{const p=g.attributes.position,c=[];g.computeBoundingBox();const y0=g.boundingBox.min.y,h=g.boundingBox.max.y-y0;for(let i=0;i<p.count;i++){const v=mix(a,b,smooth(0,1,(p.getY(i)-y0)/h));c.push(v,v,v)}g.setAttribute('color',new T.Float32BufferAttribute(c,3));return g},bodyG=dim(new T.SphereGeometry(.25,9,6).scale(1,1.7,.9),.42,1.12),headG=dim(new T.SphereGeometry(.15,8,6),.7,1.1)")
q("const m=new T.MeshBasicMaterial();m.onBeforeCompile=s=>{Object.assign(s.uniforms,crowdU)","const m=new T.MeshBasicMaterial({vertexColors:true});m.onBeforeCompile=s=>{Object.assign(s.uniforms,crowdU)")
q("function cheer(t,amp){","function cheer(t,amp){let n=fans.length;if(S.mode=='play'){let a=0,b=n;const z=S.bz+(S.sk0?4:-1.5);while(a<b){const m=a+b>>1;fans[m][2]<z?a=m+1:b=m}n=a}bodies.count=heads.count=n;")
open('index.html','w').write(s)
