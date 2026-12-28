# modern goalie mask, finer than before, with a jaw, cheek channels and a chin that pushes forward. Only replaces mask in body.js
src=open('sculpt_body.py').read();src=src[:src.index("Bo=one(")]+src[src.index("# ---- mask shell"):src.index("Mk=one(")];exec(src)
m=Sculpt(.05)
m.box((0,.19,-.006),(.139,.15,.158),.136,W,k=.05).box((0,.075,.05),(.106,.085,.104),.074,W,k=.06)
m.box((0,.008,.108),(.052,.042,.064),.036,W,(-.12,0,0),.05)                               # chin, forward and squared off
m.box((0,.246,.08),(.094,.046,.082),.04,W,(.35,0,0),.045)                                # brow over the opening
for s in(-1,1):
    m.box((s*.114,.11,.03),(.028,.088,.078),.022,W,(0,s*.25,s*.1),.03)                    # cheek flares over the ears
    m.box((s*.07,.036,.098),(.034,.026,.05),.02,W,(0,s*.5,s*-.35),.03)                    # jaw line
g0=m.field
def cut(P):
    x,y,z=P[...,0],P[...,1],P[...,2];ax=np.abs(x);d=g0(P)
    d=d+.0042*np.exp(-((y-(.155+.35*(-z+.06)))/.0075)**2)*np.clip((ax-.09)/.03,0,1)*np.clip((.075-z)/.03,0,1)   # channel sweeping back over the ear
    d=d-.004*np.exp(-(x/.016)**2)*np.clip((y-.25)/.03,0,1)                                # ridge up the forehead
    return d
m.field=cut
Mk=one(m,(-.2,-.07,-.2),(.2,.38,.24),.0044,5200)
s=open('body.js').read();import re
s,k=re.subn(r'\nmask:\{[^}]*\}',lambda _:'\nmask:'+pack(Mk),s,count=1);assert k==1;open('body.js','w').write(s)
v=Mk[0]
from scipy.spatial import cKDTree
f=v[v[:,2]>.02];T=cKDTree(f[:,:2])
for a in np.arange(0,361,30):
    c,d=np.cos(np.radians(a)),np.sin(np.radians(a));x=np.sign(c)*abs(c)**.8*.103;y=.135+np.sign(d)*abs(d)**.8*.087;_,i=T.query([x,y],k=6);print(a,round(x,3),round(y,3),'front z',f[i][:,2].max().round(3))
