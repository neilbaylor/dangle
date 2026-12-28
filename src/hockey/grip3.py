s=open('index.html').read()
def q(a,b):
    global s
    assert a in s,a[:100]; s=s.replace(a,b,1)
q("[-.5,-.75,.3],[-.55,-.72,.3],[-.75,-.55,.25]","[-.7,-.5,.35],[-.74,-.48,.35],[-.88,-.34,.3]")
q("const rollW=v=>v.applyAxisAngle(dir,td*.75);","const rollW=(v,k=.75)=>v.applyAxisAngle(dir,td*k);")
i=s.index("setGlove(gLow,sLow,b,dir,rollW(");j=s.index(".normalize())",i);s=s[:j]+".normalize(),LOWROLL)"+s[j+len(".normalize())"):]
q("addScaledVector(rt,side*.064-.006)","addScaledVector(rt,side*.066-.066*Math.pow(clamp(((.185+S.sl*.085)/.36-.22)/.78,0,1),1.75))")
q("-.185-S.sl*.095","-.185-S.sl*.085")
q("_=t0.lerp(V(bx+.26+ox*.1,1.0+bob,bz-.28),pull)","_=t0.lerp(V(bx+.42+ox*.12,.97+bob,bz-.3),pull)")
open('grip3b.html','w').write(s)
