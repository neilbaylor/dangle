s=open('index.html').read()
def q(a,b):
    global s
    assert a in s,a[:100]; s=s.replace(a,b,1)
# ---- pad save: the leg snaps out, toe turns, puck is steered hard to the corner
q("const ch=!gv&&!bl&&!(y<.36&&a>.06);","const ch=!gv&&!bl&&!(y<.36&&a>.06),pd=!gv&&!bl&&!ch;gl.ks=pd?Math.sign(x)||1:0;if(pd)$('call').lastChild.textContent=a>.3?'Kick save':'Pad';")
q("if(bl){gl.hR.lerp(","if(pd){const e=gl.ks;S.shot.b=V(S.px+e*3.6,.018,gl.z+1.15);S.shot.T=.6;S.spin=e*9;gl.reach=e*.9;spray(gl.x+e*.75,0,gl.z+.2,e*2.6,1.9,.7,26,.9)}if(bl){gl.hR.lerp(")
q("k=clamp(gl.kick*s,0,1)","ek=gl.ks==s&&S.phase=='save'?smooth(0,.07,S.t-gl.st)*(1-smooth(.34,.8,S.t-gl.st)):0,k=clamp(gl.kick*s,0,1)*(gl.ks?.4:1)+ek*1.35")
q("hunch:0,cover:''","hunch:0,ks:0,cover:''");q("hunch:0,cover:''","hunch:0,ks:0,cover:''") if "hunch:0,cover:''" in s else None
# ---- after the shot the arms hang at your sides, below the view
q("setGlove(gLow,sLow,b,dir,","const ar=skating?0:S.foc;setGlove(gLow,sLow,b,dir,")
import re
i=s.index("setGlove(gLow,sLow,b,dir,");j=s.index(";",s.index("V(bx-.4,1.3,bz+.3)",i));seg=s[i:j]
print(seg[-150:])
s=s[:i]+seg.replace(".86,bz-.3-S.td*.06)",".86-ar*.5,bz-.3-S.td*.06+ar*.42)").replace("V(bx-.4,1.3,bz+.3)","V(bx-.36,1.3-ar*.55,bz+.3+ar*.35)")+s[j:]
# ---- tougher
q("let p=(.74+force*.24)*range-same*.15-lv*.018","let p=(.56+force*.24)*range-same*.15-lv*.018") if "same*.15" in s else q("let p=(.74+force*.24)*range-same*.2-lv*.018","let p=(.56+force*.24)*range-same*.17-lv*.02")
q("fresh?Math.max(p,.94):clamp(p,.16,.96)","fresh?Math.max(p,.74):clamp(p,.12,.9)")
q("const back=1.15+lv*.06","const back=1.4+lv*.06")
q("gl.bite=kind=='D'?.95:.9;","gl.bite=kind=='D'?.86:.82;")
open('index.html','w').write(s)
