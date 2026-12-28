s=open('index.html').read()
def r(a,b):
    global s
    assert a in s,a[:90]
    s=s.replace(a,b,1)
r("[-.6,-.25,.6],[-.8,-.1,.45],[-.85,.25,.2]","[-.1,-.9,.45],[-.25,-.85,.45],[-.55,-.7,.3]")
r("(ox>0?ox*.36:-ox*.02),.76+bob","(ox>0?ox*.22:-ox*.02),.84+bob")
r("V(bx-.4+ox*.1,.8,bz+.02)","V(bx-.52+ox*.08,.86,bz-.05)")
r("V(bx+.52-Math.max(0,ox)*.1,.8,bz+.1)","V(bx+.54,.84,bz+.08)")
open('index.html','w').write(s)
