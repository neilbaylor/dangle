import sys
s=open('v36.html').read()
def q(a,b):
    global s
    assert a in s,a[:100]; s=s.replace(a,b,1)
P=dict(bl=.95,hp=13,rch=.85,ang=1.3,tr=.2,tf=.3,pp=.44,eye=20,sp=3.3,ac=12,poke=.8,shs=3.4,lean=.2,pat=.13,rec=3)
for a in sys.argv[2:]:
    k,v=a.split('=');P[k]=float(v)
# plays the angle: stands on the line from the puck to the middle of the net, so a wide puck doesn't drag him out of it
q("let want;const back","const ang=clamp(gl.z/Math.max(S.pz,.5)*%g,.16,.8);let want;const back"%P['ang'])
q("(gl.eye*.62+gl.lean","(gl.eye*Math.min(ang*1.2,.6)+gl.lean")
q("clamp((gl.eye*.75-gl.x)*4.2","clamp((gl.eye*ang-gl.x)*4.2")
# reading a move means staying patient on the angle with a lean, not parking on the far side and hoping
q("clamp(((gl.eye*gl.read>0?gl.eye*.5:0)+gl.read*.28-gl.x)*7,-2.4,2.4)","clamp((gl.eye*ang+gl.read*.1-gl.x)*8,-2.6,2.6)")
# in tight he drives across on his knees instead of drifting
q("(gl.set>0?15:gap<4?12:8.5)","(gl.set>0?17:gap<4.5?%g:9)"%P['eye'])
q("gap<3.4&&gl.set<=0)want=clamp((gl.eye*.72-gl.x)*6,-2.1,2.1)","gap<4)want=clamp((gl.eye*ang-gl.x)*9,-%g,%g)"%(P['sp'],P['sp']))
q("gl.v+=(want-gl.v)*(1-Math.exp(-dt*7))","gl.v+=(want-gl.v)*(1-Math.exp(-dt*(S.phase=='shot'?16:gap<4?%g:7)))"%P['ac'])
q("gl.set>0?-2.8:-2.2,gl.set>0?2.8:2.2","-%g,%g"%(P['shs'],P['shs']))
q('let p=(0.44+','let p=(%g+'%P['pp'])
import re
m=re.search(r"back=1\.95\+lv\*\.09",s);assert m;s=s.replace(m.group(0),"back=%g+lv*.09"%P['rec'])
# patience: one good fake can sell him; by the third he just waits
q("(S.moves.length?.08*S.moves.length:0)","[0,.06,.02,%g,%g][Math.min(4,S.moves.length)]"%(-P['pat'],-P['pat']*2))
q("gl.lean*.07","gl.lean*%g"%P['lean'])
# the poke check is real: he lunges as you get in tight, and takes the puck unless you pull it wide of his stick in time
q("if(gd<2.6&&gd>1.2&&dx<.6&&gl.bite<=0&&gl.poke<=0&&!S.pokeTry&&S.mode=='play'){S.pokeTry=true;if(S.pf>.1||S.free||Math.random()<.45)gl.poke=1}",
  "if(gd<(S.pokeTry?2:2.95)&&gd>.9&&gl.bite<=0&&gl.poke<=0&&(S.pokeTry|0)<2&&S.mode=='play'){S.pokeTry=(S.pokeTry|0)+1;if(Math.random()<%g){gl.poke=1;gl.pt=0}}\n  if(gl.poke>0&&!gl.pt&&gl.poke<.55){gl.pt=1;if(dx<%g&&gd<2.05&&S.mode=='play'){S.kn=true;finish('miss','Poke checked','#8fd0ff');gl.st=S.t;S.spin=8;spray(S.px,0,S.pz,(S.px>gl.x?2:-2),1.4,1,16);S.shot={a:V(S.px,.02,S.pz),b:V(S.px+3.2*(S.px>gl.x?1:-1),.02,S.pz+2.6),T:.8,t:0,done:true}}}"%(P['poke'],P['rch']))
q("gl.poke=Math.max(0,gl.poke-dt*3.2)","gl.poke=Math.max(0,gl.poke-dt*3)")
q("B=V(-.17+pk*clamp(S.px-gl.x+.1,-.25,.45),.035,mix(.52,.46,d)+pk*.62)","B=V(-.17+pk*clamp(S.px-gl.x+.17,-.6,.85),.035,mix(.52,.46,d)+pk*.95)")
q(".36+pq*.42)",".36+pq*.62)")
# late fakes barely fool him: he has no time to go anywhere
q("mix(1,.5,tight)","mix(1,%g,tight)"%P['tr']);q("mix(1,.62,tight)","mix(1,%g,tight)"%P['tf'])
# in tight his glove or blocker is already out on the puck's side
q("// flight\n","if(S.phase=='skate'&&S.mode=='play'){const r=S.px-gl.x,w=gap<3.4&&gl.bite<=0;gl.tL=w&&r>.22?V(clamp(r,.36,.74),.52,.42):null;gl.tR=w&&r<-.22?V(clamp(r,-.74,-.36),.5,.42):null}\n // flight\n")
q("gl.cover?17:9)","gl.cover?17:gl.tL||gl.tR?%g:9)"%P['hp'])
# he remembers toe drags, sold or not, and waits for the shot off the next one
q("if(S.phase=='skate'&&S.dm=='drag'&&!S.sold&&gap<10&&gl.bite>0","if(S.phase=='skate'&&S.dm=='drag'&&!S.dg&&gap<10&&S.t-S.dt0>.05){S.dg=1;const n=gl.mem.slice(-5).filter(m=>/[Dd]/.test(m)).length;if(!S.sold&&Math.abs(S.px)<=.28)S.moves+='d';if(n&&Math.random()<.3+n*.2){S.sold=true;S.moves+='d';gl.bite=0;gl.set=1.1;gl.cool=1;gl.read=S.hand}}\n if(S.phase=='skate'&&S.dm=='drag'&&!S.sold&&gap<10&&gl.bite>0")
q("dragged:false,sold:false,pv","dragged:false,sold:false,dg:0,pv")
# he can still get a pad or stick on you when you try to walk around him
q("S.pz<gl.z+.62&&dx<.72","S.pz<gl.z+.62&&dx<(gl.bite>0?.72:.98)")
q("(kind=='D'?.82:.74)-tight*.14","(kind=='D'?.8:%g)-tight*.3"%P['bl'])
open(sys.argv[1],'w').write(s)
