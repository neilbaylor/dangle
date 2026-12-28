s=open('index.html').read()
def q(a,b):
    global s
    assert a in s,a[:100]; s=s.replace(a,b,1)
# ---- after the shot: hands drop to the hip, stick follows through toward the net
q("_=t0.lerp(","_0=skating?0:t0.lerp(V(bx+.46,.62+bob,bz-.6),S.foc),_=t0.lerp(")
q("u=ox/.66","u=mix(ox/.66,-.55,skating?0:S.foc)")
q("if(!skating){const tuck=smooth(0,1,S.look);ox*=1-tuck*.75;oy=mix(oy,-.3,tuck);","if(!skating){const tuck=S.foc;ox=mix(ox,-.12,tuck);oy=mix(oy,-.12,tuck);")
# ---- chest saves: smother it against the body, or drop on the rebound
q("const o=a<.2?","const ch=!gv&&!bl&&!(y<.36&&a>.06);gl.cover=ch?(y>.45?'T':'C'):'';if(ch){$('call').lastChild.textContent=gl.cover=='T'?'Smothered it':'Covered up'}\n    const o=a<.2?")
q("hold:gv};spray(","hold:gv};if(ch){S.shot.hold=gl.cover=='T';S.shot.b=V(gl.x+clamp(x*.7,-.2,.24)+.06,.018,gl.z+.66);S.shot.T=.26;const p=V(gl.x+clamp(x*.6,-.16,.18)+.02,.62,gl.z+.24).sub(G.position);gl.chest=p;gl.tR=V(-.3,gl.cover=='T'?.5:.3,.42);gl.tL=gl.cover=='T'?p.clone().add(V(.05,-.1,.13)):V(S.shot.b.x-gl.x+.02,.1,.6)}spray(")
q("const on=S.phase=='save'&&S.shot?.hold,t=S.t-gl.st;foldMitt(on?smooth(.035,.17,t):0);if(!on)return;","const on=S.phase=='save'&&S.shot?.hold,t=S.t-gl.st,T_=on&&gl.cover=='T';foldMitt(on&&!T_?smooth(.035,.17,t):T_?.3*smooth(.05,.2,t):0);if(!on)return;\n if(T_){PK.copy(gl.chest).add(G.position);puck.position.lerpVectors(S.shot.a,PK,smooth(0,.05,t));puck.rotation.set(1.35,0,.2);S.px=puck.position.x;S.py=puck.position.y;S.pz=puck.position.z;return}")
# glove turns its pocket to the chest or the ice
q("block.position.copy(gl.hR)","{const c=S.phase=='save'&&gl.cover?smooth(0,.16,S.t-gl.st):0;if(c){CQ.setFromEuler(CE.set(gl.cover=='T'?.15:1.4,gl.cover=='T'?-2.75:0,gl.cover=='T'?.35:0));mitt.quaternion.slerp(CQ,c)}}block.position.copy(gl.hR)")
q("function poseGoalie(t){","const CQ=new T.Quaternion(),CE=new T.Euler();\nfunction poseGoalie(t){")
q("+gl.sad*.34-gl.yay*.15","+gl.sad*.34+gl.hunch*(gl.cover=='C'?.62:.3)-gl.yay*.15*(1-gl.hunch)")
q("head.rotation.set(","head.position.z=.07+gl.hunch*.03;head.rotation.set(gl.hunch*.25+")
q("sad:0,yay:0,kick:0","sad:0,hunch:0,cover:'',yay:0,kick:0");q("sad:0,yay:0,kick:0","sad:0,hunch:0,cover:'',yay:0,kick:0")
q(" if(S.phase=='save'&&S.t-gl.st>(gl.caught?.3:.55))"," gl.hunch+=((S.phase=='save'&&gl.cover?1:0)-gl.hunch)*(1-Math.exp(-dt*(gl.cover?13:6)));\n if(S.phase=='save'&&!gl.cover&&S.t-gl.st>(gl.caught?.3:.55))")
q("(S.phase=='save'&&S.t-gl.st<.7)","(S.phase=='save'&&(gl.cover||S.t-gl.st<.7))")
q("(S.phase=='shot'?7:9)","(S.phase=='shot'?7:gl.cover?17:9)")
open('index.html','w').write(s)
