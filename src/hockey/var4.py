s=open('index.html').read()
def mk(n,rp):
    o=s
    for a,b in rp:
        assert a in o,(n,a); o=o.replace(a,b,1)
    open(n+'.html','w').write(o)
import re
i=s.index("setGlove(gTop,");print(s[i:i+260]);j=s.index("setGlove(gLow,");print(s[j:j+330])
eT="V(bx+0.5,0.78,bz-(0.02)+pull*.1),V(bx+0.38,1.1,bz+0.36)";eL="V(bx-0.52+Math.max(0,ox)*.25,0.64-ar*.2,bz-(0.42)+ar*.3),V(bx-0.44,0.95-ar*.3,bz+0.34+ar*.2)"
base=[("r0=.072,r1=.06","r0=.1,r1=.078"),("const GS=1.24","const GS=1.36")]
mk('v_a',base+[(eT,"V(bx+.48,.74,bz+.06+pull*.1),V(bx+.42,1.0,bz+.4)"),(eL,"V(bx-.4+Math.max(0,ox)*.25,.62-ar*.2,bz-.3+ar*.3),V(bx-.36,.9-ar*.3,bz+.36+ar*.2)")])
mk('v_b',base+[("mix(A<.8?-.55:-.52","mix(A<.8?-.49:-.5"),(eT,"V(bx+.48,.74,bz+.06+pull*.1),V(bx+.42,1.0,bz+.4)"),(eL,"V(bx-.4+Math.max(0,ox)*.25,.62-ar*.2,bz-.3+ar*.3),V(bx-.36,.9-ar*.3,bz+.36+ar*.2)")])
mk('v_c',[("r0=.072,r1=.06","r0=.112,r1=.086"),("const GS=1.24","const GS=1.44"),("mix(A<.8?-.55:-.52","mix(A<.8?-.49:-.5"),(eT,"V(bx+.46,.7,bz+.1+pull*.1),V(bx+.44,.9,bz+.44)"),(eL,"V(bx-.32+Math.max(0,ox)*.2,.62-ar*.2,bz-.24+ar*.3),V(bx-.34,.8-ar*.3,bz+.4+ar*.2)")])
