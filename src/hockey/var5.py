s=open('index.html').read()
def mk(n,rp):
    o=s
    for a,b in rp:
        assert a in o,(n,a); o=o.replace(a,b,1)
    open(n+'.html','w').write(o)
SK="bz-.47+out*.2*going";KN="bz-.2+out*.1*going-k*(.26+lead*.1))";KY="S.bx+s*.19,k),.47+k*.1";XW="S.bx+s*(.2+wide+out*.2*going)"
BL=[("side*(.15+td*.42)","side*(.34+td*.3)"),("z=-.335*u,cx=.058*","z=-.365*u,cx=.075*"),("top=(.082-.007*u)","top=(.096-.006*u)")]
W=[("w=mix(.0135,.0108,tp)+knob;h=mix(.0185,.0205,tp)+knob","w=mix(.0148,.0125,tp)+knob;h=mix(.0205,.0235,tp)+knob"),("w=mix(w,.0108,q)","w=mix(w,.0125,q)"),("w=(.0086-.0034*u)+tape","w=(.0098-.0034*u)+tape")]
mk('v_a',BL+W+[(SK,"bz-.68+out*.22*going"),(KN,"bz-.5+out*.12*going-k*(-.04+lead*.1))"),(KY,"S.bx+s*.19,k),.5+k*.07")])
mk('v_b',BL+W+[(SK,"bz-.76+out*.24*going"),(KN,"bz-.56+out*.12*going-k*(-.1+lead*.1))"),(KY,"S.bx+s*.19,k),.52+k*.05"),(XW,"S.bx+s*(.15+wide+out*.22*going)")])
mk('v_c',[("side*(.15+td*.42)","side*(.5+td*.2)")]+BL[1:]+W+[(SK,"bz-.84+out*.26*going"),(KN,"bz-.6+out*.12*going-k*(-.14+lead*.1))"),(KY,"S.bx+s*.17,k),.5+k*.07"),(XW,"S.bx+s*(.13+wide+out*.24*going)")])
