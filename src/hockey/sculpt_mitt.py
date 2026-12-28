# Catching glove. `sculpt_mitt.py` makes the modern one, `sculpt_mitt.py old` the brown leather trapper; both write goalie.js in the current folder.
# Built flat (u across from the break, + is the finger side; v up; w toward the shooter), and folded along the break by the game (foldMitt) or fold() here.
import sys
from meshkit import *
OLD='old' in sys.argv
BLUE,DB,CREAM,GOLD,TAN,BROWN,DEEP,INK,LACE=map(H,('#2a5bd7','#1c3f9e','#fff4e0','#ffb02e','#c08347','#8a5530','#43261a','#26313c','#fff8ea'))
if OLD: BLUE,DB,CREAM,GOLD,TAN,BROWN,DEEP,INK,LACE=map(H,('#6b3f20','#4b2b17','#a9692f','#c08a4c','#9a5d2b','#6b3d1d','#2b170c','#241a14','#dcc594'))
import os
OPT=int(os.environ.get('MITT','0' if OLD else '1'))          # which paint (glove15): 0 as it was; modern 1 white face, 2 blue face, 3 navy face with gold; old 1 dark oiled hide with pale lacing, 2 tan hide with dark lacing
TEE=CREAM;SLAB,BAR,FLASH,BIND,WEBV,WEBH,WEBT=CREAM,BLUE,GOLD,BLUE,CREAM,GOLD*.96,BLUE   # the two padded slabs, their long panels, the short flash, the binding; the old web's upright and cross straps and its top bar
if not OLD and OPT==1: TAN,BROWN,DEEP=map(H,('#f6eeda','#ccd4e4','#8493b6'));TEE=BLUE
if not OLD and OPT==2: TAN,BROWN,DEEP=map(H,('#2f62dc','#1c3f9e','#0e2258'))
if not OLD and OPT==3: TAN,BROWN,DEEP=map(H,('#2f3b4a','#1c2531','#0c1118'));BAR,FLASH=GOLD,BLUE
if OLD and OPT==1: BLUE,DB,CREAM,GOLD,TAN,BROWN,DEEP,INK,LACE=map(H,('#3f2413','#24130a','#7c4b26','#d3b071','#56301a','#391f10','#150b05','#1c130e','#e6d3a2'));SLAB,BIND,WEBV,WEBH,WEBT=CREAM,BLUE,H('#c9a468'),H('#dcc189'),H('#8a5a2e')
if OLD and OPT==2: BLUE,DB,CREAM,GOLD,TAN,BROWN,DEEP,INK,LACE=map(H,('#8a5a2e','#3a2010','#c58f4e','#5a341c','#b88044','#7a4a24','#22120a','#241a14','#3a2010'));SLAB,BIND,WEBV,WEBH,WEBT=CREAM,BLUE,H('#4b2b17'),H('#5e381d'),H('#6b3f20')
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
FINE=.3                                       # laces and stitches get a hair of outline, so they stay laces from across the rink instead of clotting into ink
RIG=-.118                                     # below this it is the cuff, which never folds
def D(u,v):                                   # front of the leather: a channel that deepens up the break and is deepest just under the web
    g=.18+.82*ss(-.1,.075,v)-.42*ss(.12,.215,v);return -.058*np.exp(-((u-.004+.02*(v-.1))/.062)**2)*g+.10*np.maximum(np.abs(u)-.1,0)*.6
def Bk(u,v): return D(u,v)-.034-.004*np.exp(-(u/.09)**2)
def lerpC(a,b,k): return a[None]*(1-k[:,None])+b[None]*k[:,None]
m=Mesh()
N_=72
OUT=spline([(.004,-.092),(.06,-.113),(.125,-.097),(.17,-.034),(.186,.05),(.18,.122),(.163,.168),(.138,.19),(.118,.189),(.1,.212),(.074,.218),(.05,.203),(.0,.204),(-.046,.196),(-.078,.206),(-.118,.2),(-.15,.158),(-.16,.08),(-.15,-.015),(-.124,-.09),(-.052,-.112)] if OLD else
 [(.004,-.086),(.055,-.112),(.122,-.1),(.172,-.034),(.188,.055),(.174,.145),(.13,.208),(.078,.226),(.04,.212),(-.006,.216),(-.05,.204),(-.082,.19),(-.115,.187),(-.147,.152),(-.156,.07),(-.146,-.02),(-.122,-.09),(-.052,-.108)],N_,True)
c0=np.array([.008,.062])
# leather shell: front and back meet inside the binding
S=[1,.9,.75,.6,.45,.3,.14]
R=[np.c_[p:=c0+(OUT-c0)*s,D(p[:,0],p[:,1])] for s in S];v=np.concatenate(R);k=ss(.004,.046,-v[:,2]);web=ss(.1,.125,v[:,1])*ss(-.075,-.05,v[:,0])*ss(.06,.04,v[:,0])
col=lerpC(TAN,BROWN,k);col=col*(1-ss(.55,1,k)[:,None])+DEEP*ss(.55,1,k)[:,None];col=col*(1-web[:,None]*.9)+DEEP*.8*web[:,None]*.9
def disc(R,col,flip):
    n,q=len(R),len(R[0]);V=np.r_[np.concatenate(R),R[-1].mean(0)[None]];f=[]
    for i in range(n-1):
        for j in range(q): a=i*q+j;b=i*q+(j+1)%q;f+=[(a,b,a+q),(b,b+q,a+q)]
    for j in range(q): f.append(((n-1)*q+j,(n-1)*q+(j+1)%q,n*q))
    if flip:f=[(a,c,b) for a,b,c in f]
    m.put(V,f,np.r_[col,col[-1:]] if col.ndim==2 else col)
disc(R,col,False)
S2=[1,.84,.64,.44,.22];disc([np.c_[p:=c0+(OUT-c0)*s,Bk(p[:,0],p[:,1])+(.012 if s==1 else 0)] for s in S2],CREAM*.97,True)
# (the break is left to the shading of the channel: a thin dark strip lying on the leather broke up into dashes at a distance)
# binding, thick and rounded, with rawhide whipped over it
e=np.c_[OUT,D(OUT[:,0],OUT[:,1])-.0125];BR=.0128 if OLD else .0135
m.tube(e,BR,BIND,n=N_,m=7,closed=True)
E=spline(e,720,True);dE=np.roll(E,-3,0)-np.roll(E,3,0);dE/=np.linalg.norm(dE,axis=1)[:,None];IN=np.stack([-dE[:,1],dE[:,0]],1);IN*=np.sign(((c0-E[:,:2])*IN).sum(1))[:,None]
def whip(i,r,c,sl=8):
    Q=[]
    for a,q in((-.5,-sl),(.15,-sl*.5),(.8,0),(1.45,sl*.5),(2.0,sl)):       # up from inside and over the top of the roll, slanting; it stops short of the outside, so the silhouette stays one clean line
        j=int(i+q)%720;Q.append([*(E[j,:2]+IN[j]*np.cos(a)*(BR+r*.55)),E[j,2]+np.sin(a)*(BR+r*.55)])
    m.ink=FINE;m.tube(Q,r,c,n=6,m=4);m.ink=1
fp=[(.05,-.083),(.1,-.071),(.134,-.012),(.142,.066),(.126,.136),(.094,.192)]
tp=[(-.078,-.088),(-.104,-.03),(-.115,.04),(-.112,.1),(-.099,.16)]
if OLD:
    for i in range(0,720,30): whip(i,.0044,LACE)
    # soft padded rolls of the same hide: thumb, heel and the finger side in one sweep, worn paler on top
    fw=lambda t:.021+.024*np.sin(np.clip(t*1.05,0,1)*np.pi)**.8;tw=lambda t:.034-.004*t
    m.ribbon(fp,fw,.0135,CREAM,lambda a,b,t:D(a,b)+.003,n=18,m=12,sq=.85,end=.03,rnd=4);m.ribbon(tp,tw,.0145,CREAM,lambda a,b,t:D(a,b)+.003,n=14,m=12,sq=.85,end=.028,rnd=4)
    F=spline(fp,60);T=spline(tp,60)
    def seam(P,off,a=.06,b=.94,h=.0158,c=DB):
        P=P[int(a*59):int(b*59)+1];d=np.gradient(P,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];Q=P+np.stack([-d[:,1],d[:,0]],1)*off;m.ink=.15;m.ribbon(Q[::6],.0019,.0022,c,lambda x,y,t:D(x,y)+h,n=11,m=4,rnd=1,end=.002)
    seam(F,.0);seam(F,.016,.2,.82,.0125);seam(F,-.016,.2,.82,.0125);seam(T,0);seam(T,.017,.1,.9,.0125);seam(T,-.017,.1,.9,.0125)
    m.ink=1
else:
    # finger slab, longer and curved; thumb slab, short and broad
    fw=lambda t:.028+.02*np.sin(np.clip(t*1.12,0,1)*np.pi)**.8;tw=lambda t:.040-.005*t
    m.ink=.6                                  # everything inside the glove is drawn with a finer line than its silhouette
    m.ribbon(fp,fw,.0125,SLAB,lambda a,b,t:D(a,b)+.0065,n=20,m=10,sq=.42,end=.024,rnd=4)
    m.ribbon(tp,tw,.0135,SLAB,lambda a,b,t:D(a,b)+.008,n=16,m=10,sq=.38,end=.022,rnd=4)
    # bold panels: one long sweep, a gold flash, a tip
    F=spline(fp,60);T=spline(tp,60)
    m.ink=.4
    def bar(P,a,b,hw,c,th=.006,h=.0185,n=7,**k): m.ribbon(P[int(a*59):int(b*59)+1],hw,th,c,lambda x,y,t:D(x,y)+h,n=n,m=8,sq=.4,tag=2,rnd=3,**k)
    bar(F,.07,.55,lambda t:.021+.0115*np.sin(np.clip(t*.85,0,1)*np.pi),BAR,n=15,end=.014);bar(F,.59,.665,.032,FLASH,n=8,end=.007);bar(F,.71,.92,lambda t:.028-.008*t,BAR,n=10,end=.014)
    bar(T,.07,.56,.0235,BAR,h=.021,n=12,end=.013);bar(T,.61,.7,.024,FLASH,h=.021,n=8,end=.007);bar(T,.75,.94,.021,BAR,h=.021,n=9,end=.012)
if OLD:
    # basket web: flat leather straps woven over and under, thumb to fingers
    m.ink=.4
    XS=[-.053,-.026,.001,.028,.055];YS=[.092,.114,.136,.158,.18]
    up=lambda i,j:.0052*(1 if (i+j)%2 else -1)
    m.ribbon([(-.07,.196),(-.02,.2),(.046,.203)],.0095,.0085,WEBT,lambda a,b,t:D(a,b)*.75+.003,n=9,m=7,sq=.7,end=.006,rnd=2)
    for i,x in enumerate(XS): m.tube([(x,.08,D(x,.08)*.9+.004)]+[(x+(.002 if j%2 else -.002),y,D(x,y)*.86+.007+up(i,j)) for j,y in enumerate(YS)]+[(x,.197,D(x,.197)*.8+.006)],.0056,WEBV,n=15,m=5)
    for j,y in enumerate(YS): m.tube([(-.078,y-.003,D(-.078,y)+.011)]+[(x,y+(x+.01)*.1,D(x,y)*.86+.007-up(i,j)) for i,x in enumerate(XS)]+[(.078,y+.007,D(.078,y)+.011)],.0056,WEBH,n=17,m=5)
    # rawhide ends tied off and left hanging
    m.tube([(.07,.21,D(.07,.21)+.012),(.084,.222,.02),(.1,.214,.026),(.106,.196,.026)],.003,LACE,n=7,m=4);m.tube([(.07,.21,D(.07,.21)+.012),(.078,.232,.012),(.09,.243,.004)],.003,LACE,n=6,m=4)
else:
    # single T: a broad pale spine with a bar across and a cap along the top, three fat laces a side out to the boards; nothing thin enough to sparkle
    m.ink=.55;z=lambda x,y:D(x,y)*.93+.0085
    m.ribbon([(-.074,.187),(-.02,.201),(.05,.206)],.0165,.0085,TEE,lambda a,b,t:D(a,b)*.72+.004,n=10,m=8,sq=.5,end=.006,rnd=2)
    m.ribbon([(-.006,.066),(-.008,.14),(-.01,.196)],.0165,.007,TEE,lambda a,b,t:z(a,b),n=9,m=8,sq=.5,end=.008,rnd=2)
    m.ink=FINE
    for sgn,X in((-1,-.086),(1,.084)):
        P=[(-.008+sgn*.012,.084),(X,.112),(-.008+sgn*.012,.142),(X*.94,.172)]
        m.tube([(a,b,z(a,b)+.004) for a,b in spline(P,10)],.0054,LACE,n=12,m=5)
# back of the hand
m.ink=1
for i,(u0,u1,v0,v1) in enumerate(((.046,.052,.03,.196),(.078,.084,.024,.19),(.109,.115,.018,.17),(.139,.145,.012,.14))):
    m.ribbon([(u0,v0),((u0+u1)/2+.004,(v0+v1)/2),(u1,v1)],.0158,.0135,(CREAM if OLD else BLUE if i!=2 else GOLD),lambda a,b,t:Bk(a,b)-.004,n=8,m=7,sq=.9 if OLD else .75,end=.014,rnd=2)
m.ribbon([(.03,-.05),(.085,-.051),(.124,-.036)],.03,.011,CREAM if OLD else BLUE,lambda a,b,t:Bk(a,b)-.004,n=9,m=8,sq=.8 if OLD else .45,end=.018,rnd=2)
if not OLD: m.ribbon([(.045,-.05),(.09,-.052),(.128,-.036)],.008,.006,GOLD,lambda a,b,t:Bk(a,b)-.015,n=6,m=6,sq=.5,end=.006,rnd=2)
m.ribbon([(-.083,-.058),(-.099,.02),(-.088,.14)],.032,.012,CREAM,lambda a,b,t:Bk(a,b)-.003,n=11,m=8,sq=.8 if OLD else .42,end=.02)
if not OLD: m.ribbon([(-.094,-.04),(-.104,.02),(-.097,.085)],.017,.006,BLUE,lambda a,b,t:Bk(a,b)-.0165,n=8,m=6,sq=.45,end=.01,rnd=2)
# cuff: runs on from the thumb side, tipped back along the forearm; a strap closes the gap at the wrist
ax=np.array([-.06,-.74,-.67]);ax/=np.linalg.norm(ax);sx=np.array([1,-.1,0.]);sx-=ax*(sx@ax);sx/=np.linalg.norm(sx);sz=np.cross(ax,sx);sz*=np.sign(sz[2])
O=np.array([-.03,-.12,-.012]);A=np.arange(24)/24*2*np.pi
CW=1.17                                      # a real trapper's cuff is a wide board over the wrist, nearly as wide as the glove
def ring(l,a,b,sq=.55,o=0,k=1.): a=a*CW;ca,sa=np.cos(A),np.sin(A);return O+ax*l+sz*o+(np.sign(ca)*np.abs(ca)**sq*a)[:,None]*sx+(np.sign(sa)*np.abs(sa)**sq*b)[:,None]*sz
if OLD:   # a short leather gauntlet, flaring, sewn in panels, buckled at the wrist
    m.grid([ring(.0,.086,.036,.8),ring(.008,.09,.041,.8),ring(.03,.088,.043,.8),ring(.07,.096,.054,.8),ring(.106,.109,.067,.8),ring(.111,.107,.065,.8),ring(.107,.1,.059,.8),ring(.07,.088,.048,.8)],np.array([CREAM*.94,CREAM,CREAM*.96,CREAM,CREAM*1.02,DB,DB,INK*.7]),tag=1)
    m.tube(ring(.108,.109,.0665,.8),.0078,BLUE,n=24,m=6,tag=1,closed=True)
    q=ring(.029,.0885,.0435,.8)
    n_=[q+sz*0+ax*o_+((q-O-ax*.029)/np.linalg.norm(q-O-ax*.029,axis=1)[:,None])*h_ for o_,h_ in((-.012,.001),(-.011,.0055),(.011,.0065),(.012,.001))]
    g_=np.stack(n_,1);g_=np.concatenate([g_,g_[:1]]);m.grid(g_,DB,tag=1,caps=False)                    # wrist strap
    B=O+ax*.029+sz*.0505+sx*.03
    m.tube([B+sx*a_+ax*b_ for a_,b_ in((-.017,-.0165),(.017,-.0165),(.019,0),(.017,.0165),(-.017,.0165),(-.019,0))],.0032,H('#d8b25e'),n=16,m=5,tag=1,closed=True);m.tube([B-ax*.015+sz*.002,B+ax*.0+sz*.004,B+ax*.015+sz*.002],.0026,H('#d8b25e'),n=4,m=5,tag=1)
    for a_ in(-1.05,-.55,.55,1.05): m.tube([O+ax*l_+sx*np.sin(a_)*(wd_*CW+.001)*1.0+sz*(np.cos(a_)**.8*hh_+.0025) for l_,wd_,hh_ in((.046,.09,.046),(.07,.096,.054),(.1,.107,.065))],.0022,DB,n=5,m=4,tag=1)
else:     # one-piece cuff, wide and boxy
    m.grid([ring(.0,.09,.036),ring(.006,.097,.043),ring(.05,.102,.053),ring(.104,.11,.065),ring(.111,.108,.063),ring(.107,.1,.056),ring(.07,.094,.05)],np.array([CREAM]*5+[INK*.7]*2),tag=1)
    for l,a,b,c,r in((.012,.0975,.0445,GOLD,.0066),(.107,.1105,.0655,BLUE,.012)): m.tube(ring(l,a,b),r,c,n=24,m=6,tag=1,closed=True)
def plate(x0,x1,l0,l1,c,h=.006,r=.009):                                    # flat panel on the front of the cuff
    n=9;R=[]
    for i in range(n):
        t=i/(n-1);x=x0+(x1-x0)*t;q=np.sqrt(max(0,1-(1-min(1,min(t,1-t)*(x1-x0)/r))**2));P=[]
        for a in np.arange(8)/8*2*np.pi:
            y=np.sign(np.cos(a))*abs(np.cos(a))**.45*((l1-l0)/2-r*(1-q)*.8)+(l0+l1)/2;z=np.sign(np.sin(a))*abs(np.sin(a))**.45*h*(.4+.6*q);bb=.044+.0105*(y/.05);P.append(O+ax*y+sx*x+sz*(bb*(1-.28*(abs(x)/(.09*CW))**3)+z+.002))
        R.append(P)
    m.grid(R,c,tag=1)
if not OLD: m.ink=.6;plate(-.098,-.016,.026,.09,BLUE);plate(-.002,.02,.026,.09,GOLD);plate(.034,.1,.026,.09,BLUE);m.ink=1
m.done();clean(m)
# the strap collar sits right on the split between folding part and cuff, so keep it on the cuff side
m.V[m.T==1,1]=np.minimum(m.V[m.T==1,1],RIG-1e-4);m.V[m.T!=1,1]=np.maximum(m.V[m.T!=1,1],RIG+1e-3)
def angle(u,k): return np.where(u<0,-(.30+.42*k)*ss(0,.07,-u),(.34+1.98*k)*ss(0,.078-.012*k,u))
def fold(V,N,k):
    g=np.linspace(-.22,.22,441);a=angle(g,k);X=np.r_[0,np.cumsum((np.cos(a[1:])+np.cos(a[:-1]))/2*.001)];Z=np.r_[0,np.cumsum((np.sin(a[1:])+np.sin(a[:-1]))/2*.001)];X-=X[220];Z-=Z[220]
    rig=V[:,1]<RIG;t=np.interp(V[:,0],g,a);c,s=np.where(rig,1,np.cos(t)),np.where(rig,0,np.sin(t));x,z=np.where(rig,V[:,0],np.interp(V[:,0],g,X)),np.where(rig,0,np.interp(V[:,0],g,Z));w=V[:,2]
    return np.c_[x-s*w,V[:,1],z+c*w],np.c_[N[:,0]*c-N[:,2]*s,N[:,1],N[:,0]*s+N[:,2]*c]
if __name__=='__main__':
    N=normals(m.V,m.F,m.G)
    if OPT:   # the floor of the pocket faced the shooter square on and caught the light as a pale streak down the break: its facing is tipped down, the deeper the more, so the pocket reads as a dark hollow
        fl=np.abs(m.V[:,2]-D(m.V[:,0],m.V[:,1]))<1e-6;kk=(.8*ss(.01,.05,-m.V[:,2]))[:,None]*fl[:,None];N=N*(1-kk)+np.array([0,-.92,.38])*kk;N/=np.linalg.norm(N,axis=1)[:,None]
    P,Q=fold(m.V,N,0);o=ao(P,Q,m.F,64,.07,occ=(P,m.F[m.T[m.F[:,0]]!=2]));
    # the leather itself is a few broad rings: let its shade run smoothly between them instead of blotching point by point
    sh=np.where(m.G<2)[0];E=m.F[np.isin(m.F,sh).all(1)];E=np.r_[E[:,[0,1]],E[:,[1,2]],E[:,[2,0]]];E=np.r_[E,E[:,::-1]]
    for _ in range(3):
        a=np.zeros(len(o));c=np.zeros(len(o));np.add.at(a,E[:,0],o[E[:,1]]);np.add.at(c,E[:,0],1);o[sh]=.4*o[sh]+.6*(a[sh]/np.maximum(c[sh],1))
    o=.42+.58*ss(.1,.8,o);C=m.C*o[:,None]
    print('verts',len(m.V),'tris',len(m.F),'size',P.min(0).round(3),P.max(0).round(3));store('mitt',pack(m.V,N*m.W[:,None],C,m.F))   # a normal's length is its share of the outline (see mittInk in the page)
