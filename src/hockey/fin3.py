exec(open("var2.py").read().split("\nR=")[0])
R="r0=.072,r1=.06"
mk('v_f',(.85,.38),"[.3,.95,.1],[.45,.88,.12],[.55,.75,.2]","[-.5,-.75,.3],[-.55,-.72,.3],[-.75,-.55,.25]",(.5,.78,.02),(.38,1.1,.36),(.52,.64,.42),(.44,.95,.34),.535,1.24,R,'.26+ox*.1,1.0+bob,bz-.28')
cam('v_f',1.76,.55)
o=open('v_f.html').read()
def r(a,b):
    global o
    assert a in o,a; o=o.replace(a,b,1)
r("mix(A<.8?-0.55:-0.55","mix(A<.8?-.55:-.52")
r("bz-0.38-oy*.6)" if "bz-0.38-oy*.6)" in o else "bz-.38-oy*.6)","bz-(cam.aspect<.8?.38:.52)-oy*.6)")
r("bz-.4+out*.2*going","bz-.33+out*.2*going")
r("spray(x,0,z,s*.8,1,.6,1,.55)","spray(x,0,z,s*.8,1,.6,1,.28)")
open('index.html','w').write(o)
s=open('sculpt.py').read()
def q(a,b):
    global s
    assert a in s,a; s=s.replace(a,b,1)
q("c.ell((.123,0,.0015),(.0065,.051,.044),.006,INK)","c.ell((.114,0,.0015),(.0075,.0475,.0405),.0055,INK)")
q("(.0,.035,CREAM,0)","(.0,.035,RED,0)")
open('sculpt.py','w').write(s)
