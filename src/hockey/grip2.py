s=open('index.html').read()
def q(a,b):
    global s
    assert a in s,a[:100]; s=s.replace(a,b,1)
q("const GS=1.44","const GS=1.3")
q("L-0.535-oy*.08","L-0.575-oy*.05")
# a stick with some heft
q("w=mix(.0148,.0125,tp)+knob;h=mix(.0205,.0235,tp)+knob","w=mix(.0168,.0145,tp)+knob;h=mix(.0232,.0262,tp)+knob")
q("w=(.0098-.0034*u)+tape","w=(.0122-.0042*u)+tape")
q("w=mix(w,.0125,q)","w=mix(w,.0145,q)")
q("side*(.13+td*.42+S.cup*.07)","side*(.2+td*.16+S.cup*.08)")
q("hop=(1-side*side)*.05","hop=(1-side*side)*.085")
q("hop*(1-td)+td*.075","hop*(1-td*.5)+td*.05")
open('index.html','w').write(s)
