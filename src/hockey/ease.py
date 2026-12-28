import sys
s=open('v38.html').read()
def q(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
P=dict(rt=.12,sh=2.7,hs=9,sp=3.1,ac=12,poke=.6,bl=1.1,same=.15,ey=16,rec=1.1)
for a in sys.argv[2:]:
    k,v=a.split('=');P[k]=float(v)
q("(gl.set > 0 ? 0.05 : 0.08) ? gl.v","(gl.set > 0 ? 0.06 : %g) ? gl.v"%P['rt'])
q("* 7, -3.3, 3.3)","* 7, -%g, %g)"%(P['sh'],P['sh']))
q("(gl.set > 0 ? 26 : gl.bite > 0 ? 7 : 12)","(gl.set > 0 ? %g : gl.bite > 0 ? 6 : %g)"%(P['hs']*1.9,P['hs']))
q("* 9, -3.6, 3.6)","* 9, -%g, %g)"%(P['sp'],P['sp']))
q("gap < 4 ? 14 : 7)","gap < 4 ? %g : 7)"%P['ac'])
q("if (Math.random() < 0.8) {","if (Math.random() < %g) {"%P['poke'])
q("(kind == 'D' ? 0.8 : 1) - tight","(kind == 'D' ? 0.8 : %g) - tight"%P['bl'])
q("- same * 0.2 -","- same * %g -"%P['same'])
q("gap < 4.5 ? 19 : 9)","gap < 4.5 ? %g : 9)"%P['ey'])
q("const back = 1.3 +","const back = %g +"%P['rec'])
open(sys.argv[1],'w').write(s)
