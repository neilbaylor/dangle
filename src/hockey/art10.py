h=open('index.html').read()
def r(a,b):
    global h
    assert a in h,a[:100]; h=h.replace(a,b,1)
r("stickTex.offset.y=h>0?.5:0;","")
r("blade.updateMatrix();blade.matrix.extractBasis","{const g=S.mode=='play'?(S.bx*S.hand-hos.x-dir.x*.6)*sx.x+(1.7-hos.y-dir.y*.6)*sx.y+(S.bz-hos.z-dir.z*.6)*sx.z:1;stickTex.offset.y=(g>0)==(S.hand>0)?.5:0} // the name always reads the right way on the side you can see\n blade.updateMatrix();blade.matrix.extractBasis")
i=h.index("  for(let i=0;i<34;i++){const a=P(.80");j=h.index("  x.restore()}});stickTex",i)
h=h[:i]+"""  for(let i=0;i<14;i++){const a=P(.81+.13*((i*.618)%1)),b=95+75*((i*.377)%1),q=30+34*((i*.29)%1),g=x.createRadialGradient(0,0,0,0,0,q);g.addColorStop(0,'rgba(60,72,84,.2)');g.addColorStop(1,'rgba(60,72,84,0)');x.save();x.translate(a,b);x.scale(1.5,.8);x.fillStyle=g;x.fillRect(-q,-q,2*q,2*q);x.restore()}
"""+h[j:]
open('index.html','w').write(h)
s=open('sculpt_legs.py').read()
def q(a,b):
    global s
    assert a in s,a; s=s.replace(a,b,1)
q("(q*.0462,.158,-.012),(.0062,.0075,.088)","(q*.0472,.162,-.002),(.0062,.0078,.07)");q("(q*.0462,.134,-.022),(.0058,.004,.07)","(q*.0472,.1385,-.008),(.0058,.0042,.056)")
open('sculpt_legs.py','w').write(s)
