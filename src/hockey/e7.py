s=open('index.html').read()
def r(a,b):
    global s
    assert a in s,a[:90]
    s=s.replace(a,b,1)
r("GS=1.32","GS=1.2")
r("addScaledVector(dir,L-.1),b=","addScaledVector(dir,L-.03),b=")
r("L-.5-oy*.1)","L-.42-oy*.1)")
r("V(.05,.062,.03).applyMatrix4","V(.078,.03,.03).applyMatrix4")
r("[-.72,.3,.6],[-.78,.55,.3],[-.6,.8,.1]","[-.6,-.25,.6],[-.8,-.1,.45],[-.85,.25,.2]")
r("V(bx-.58+ox*.12,.74,bz-.12)","V(bx-.4+ox*.1,.8,bz+.02)")
r("V(bx+.56-Math.max(0,ox)*.1,.68,bz+.04)","V(bx+.52-Math.max(0,ox)*.1,.8,bz+.1)")
r("[.1,1,.1],[.5,.85,0],[.8,.6,.1]","[.1,1,.1],[.4,.9,0],[.75,.55,.25]")
r("S.bx+s*.2,.56,bz-.3","S.bx+s*.2,.5,bz-.3")
open('index.html','w').write(s)
