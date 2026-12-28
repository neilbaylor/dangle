# Catching glove. Built flat (u across from the break, + is the finger side; v up; w toward the shooter), and folded along the break by the game (foldMitt) or fold() here.
import sys
from meshkit import *
BLUE,DB,CREAM,GOLD,TAN,BROWN,DEEP,INK,LACE=map(H,('#2a5bd7','#1c3f9e','#fff4e0','#ffb02e','#c08347','#8a5530','#43261a','#26313c','#fff8ea'))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
RIG=-.118                                     # below this it is the cuff, which never folds
def D(u,v):                                   # front of the leather: a channel that deepens up the break and is deepest just under the web
    g=.18+.82*ss(-.1,.075,v)-.42*ss(.12,.215,v);return -.058*np.exp(-((u-.004+.02*(v-.1))/.062)**2)*g+.10*np.maximum(np.abs(u)-.1,0)*.6
def Bk(u,v): return D(u,v)-.034-.004*np.exp(-(u/.09)**2)
def lerpC(a,b,k): return a[None]*(1-k[:,None])+b[None]*k[:,None]
m=Mesh()
OUT=spline([(.004,-.086),(.055,-.112),(.122,-.1),(.172,-.034),(.188,.055),(.172,.145),(.128,.208),(.078,.226),(.044,.208),(-.006,.222),(-.056,.2),(-.082,.18),(-.112,.186),(-.147,.152),(-.156,.07),(-.146,-.02),(-.122,-.09),(-.052,-.108)],52,True)
c0=np.array([.008,.062])
# leather shell: front and back meet inside the binding
S=[1,.9,.75,.6,.45,.3,.14]
R=[np.c_[p:=c0+(OUT-c0)*s,D(p[:,0],p[:,1])] for s in S];v=np.concatenate(R);k=ss(.006,.05,-v[:,2]);web=ss(.1,.125,v[:,1])*ss(-.075,-.05,v[:,0])*ss(.06,.04,v[:,0])
col=lerpC(TAN,BROWN,k);col=col*(1-ss(.55,1,k)[:,None])+DEEP*ss(.55,1,k)[:,None];col=col*(1-web[:,None]*.75)+DEEP*.8*web[:,None]*.75
m.grid(R[::-1],col.reshape(len(S),len(OUT),3)[::-1].reshape(-1,3)[:len(S)*len(OUT):len(OUT)],caps=True) if 0 else None
def disc(R,col,flip):
    n,q=len(R),len(R[0]);V=np.r_[np.concatenate(R),R[-1].mean(0)[None]];f=[]
    for i in range(n-1):
        for j in range(q): a=i*q+j;b=i*q+(j+1)%q;f+=[(a,b,a+q),(b,b+q,a+q)]
    for j in range(q): f.append(((n-1)*q+j,(n-1)*q+(j+1)%q,n*q))
    if flip:f=[(a,c,b) for a,b,c in f]
    m.put(V,f,np.r_[col,col[-1:]] if col.ndim==2 else col)
disc(R,col,False)
S2=[1,.84,.64,.44,.22];disc([np.c_[p:=c0+(OUT-c0)*s,Bk(p[:,0],p[:,1])+(.012 if s==1 else 0)] for s in S2],CREAM*.97,True)
# the break: a stitched crease from the heel up into the pocket
m.ribbon([(.012,-.098),(.004,-.04),(.0,.02),(.0,.075)],lambda t:.0062*(1-.35*t),.003,DEEP,lambda a,b,t:D(a,b)+.0035,n=11,m=4)
# binding, thick and rounded
e=np.c_[OUT,D(OUT[:,0],OUT[:,1])-.0125]
m.tube(e,.0148,BLUE,n=52,m=6,closed=True)
# finger slab, longer and curved; thumb slab, short and broad
fp=[(.05,-.083),(.1,-.071),(.134,-.012),(.142,.066),(.126,.136),(.094,.192)];fw=lambda t:.025+.0185*np.sin(np.clip(t*1.12,0,1)*np.pi)**.8
m.ribbon(fp,fw,.0125,CREAM,lambda a,b,t:D(a,b)+.0065,n=16,m=10,sq=.42,end=.024)
tp=[(-.078,-.088),(-.104,-.03),(-.115,.04),(-.112,.1),(-.099,.16)];tw=lambda t:.037-.005*t
m.ribbon(tp,tw,.0135,CREAM,lambda a,b,t:D(a,b)+.008,n=13,m=10,sq=.38,end=.022)
# bold panels
F=spline(fp,60);T=spline(tp,60)
def bar(P,a,b,hw,c,th=.006,h=.019,n=7,**k): m.ribbon(P[int(a*59):int(b*59)+1],hw,th,c,lambda x,y,t:D(x,y)+h,n=n,m=8,sq=.4,tag=2,rnd=2,**k)
bar(F,.08,.34,.0235,BLUE,n=9,end=.012);bar(F,.39,.47,.031,GOLD,n=6,end=.009);bar(F,.52,.78,.029,BLUE,n=9,end=.014)
bar(T,.09,.6,.0215,BLUE,h=.021,n=9,end=.012);bar(T,.67,.77,.021,GOLD,h=.021,n=6,end=.008)
# T web: dark leather behind, a leather T, and skate lace threaded thumb to fingers
wz=lambda a,b,t:D(a,b)+.0085
m.ribbon([(-.062,.18),(-.02,.2),(.036,.2)],.0125,.0075,TAN,lambda a,b,t:D(a,b)*.72+.004,n=8,m=7,sq=.5,end=.006,rnd=2)
m.ribbon([(-.008,.092),(-.01,.14),(-.012,.19)],.0095,.006,TAN,lambda a,b,t:D(a,b)*.95+.005,n=6,m=6,sq=.5,end=.006,rnd=1)
for i,y in enumerate((.1,.128,.156)):
    m.tube([(x,y+(x+.01)*.12,D(x,y)*(.93)+(.014 if abs(x+.01)<.012 else .009)) for x in np.linspace(-.074+.004*i,.07-.004*i,9)],.0052,LACE,n=9,m=4)
for x in(-.041,.022): m.tube([(x*(1-.0*t),.086+.1*t,D(x,.086+.1*t)*.93+.0125) for t in np.linspace(0,1,6)],.0052,LACE,n=6,m=4)
for q,P in((1,F),(-1,T)):                      # lace ends knotted over the edge of each slab
    for i,y in enumerate((.1,.128,.156)):
        x0=(.072-.004*i) if q>0 else (-.076+.004*i);yy=y+(x0+.01)*.12;m.ribbon([(x0-.004*q,yy,0),(x0+.013*q,yy+.001,0)],.0058,.0045,LACE,lambda a,b,t:D(a,b)+.019,n=4,m=5,end=.004,rnd=1)
# back of the hand: stitched finger rolls, a plate, a thumb guard
for i,(u0,u1,v0,v1) in enumerate(((.046,.052,.03,.196),(.078,.084,.024,.186),(.109,.115,.018,.164),(.139,.145,.012,.132))):
    m.ribbon([(u0,v0),((u0+u1)/2+.004,(v0+v1)/2),(u1,v1)],.0158,.0135,BLUE if i!=2 else GOLD,lambda a,b,t:Bk(a,b)-.004,n=8,m=7,sq=.75,end=.014,rnd=2)
m.ribbon([(.03,-.05),(.09,-.052),(.142,-.03)],.034,.011,BLUE,lambda a,b,t:Bk(a,b)-.004,n=9,m=8,sq=.45,end=.018,rnd=2)
m.ribbon([(.045,-.05),(.09,-.052),(.128,-.036)],.008,.006,GOLD,lambda a,b,t:Bk(a,b)-.015,n=6,m=6,sq=.5,end=.006,rnd=2)
m.ribbon([(-.088,-.075),(-.104,.02),(-.09,.14)],.038,.012,CREAM,lambda a,b,t:Bk(a,b)-.003,n=11,m=8,sq=.42,end=.02)
m.ribbon([(-.094,-.04),(-.104,.02),(-.097,.085)],.017,.006,BLUE,lambda a,b,t:Bk(a,b)-.0165,n=8,m=6,sq=.45,end=.01,rnd=2)
# cuff: runs on from the thumb side, tipped back along the forearm; a strap closes the gap at the wrist
ax=np.array([-.06,-.74,-.67]);ax/=np.linalg.norm(ax);sx=np.array([1,-.1,0.]);sx-=ax*(sx@ax);sx/=np.linalg.norm(sx);sz=np.cross(ax,sx);sz*=np.sign(sz[2])
O=np.array([-.045,-.124,-.02]);A=np.arange(18)/18*2*np.pi
def ring(l,a,b,sq=.55,o=0,k=1.): ca,sa=np.cos(A),np.sin(A);return O+ax*l+sz*o+(np.sign(ca)*np.abs(ca)**sq*a)[:,None]*sx+(np.sign(sa)*np.abs(sa)**sq*b)[:,None]*sz
m.grid([ring(.0,.078,.036),ring(.006,.084,.042),ring(.05,.091,.052),ring(.098,.1,.063),ring(.104,.098,.061),ring(.101,.09,.054),ring(.07,.084,.048)],np.array([CREAM]*5+[INK*.7]*2),tag=1)
for l,a,b,c,r in((.012,.0845,.0435,GOLD,.0075),(.1,.1005,.0635,BLUE,.0098)):
    q=ring(l,a,b);m.tube(q,r,c,n=18,m=5,tag=1,closed=True)
def plate(x0,x1,l0,l1,c,h=.006,r=.009):                                    # flat panel on the front of the cuff
    n=9;R=[]
    for i in range(n):
        t=i/(n-1);x=x0+(x1-x0)*t;q=np.sqrt(max(0,1-(1-min(1,min(t,1-t)*(x1-x0)/r))**2));P=[]
        for a in np.arange(8)/8*2*np.pi:
            y=np.sign(np.cos(a))*abs(np.cos(a))**.45*((l1-l0)/2-r*(1-q)*.8)+(l0+l1)/2;z=np.sign(np.sin(a))*abs(np.sin(a))**.45*h*(.4+.6*q);bb=.044+.0105*(y/.05);P.append(O+ax*y+sx*x+sz*(bb*(1-.28*(abs(x)/.09)**3)+z+.002))
        R.append(P)
    m.grid(R,c,tag=1)
plate(-.071,.012,.027,.083,BLUE);plate(.027,.043,.027,.083,GOLD);plate(.056,.074,.027,.083,BLUE)
m.done();clean(m)
# the strap collar sits right on the split between folding part and cuff, so keep it on the cuff side
m.V[m.T==1,1]=np.minimum(m.V[m.T==1,1],RIG-1e-4);m.V[m.T!=1,1]=np.maximum(m.V[m.T!=1,1],RIG+1e-3)
def angle(u,k): return np.where(u<0,-(.30+.42*k)*ss(0,.07,-u),(.34+1.98*k)*ss(0,.078-.012*k,u))
def fold(V,N,k):
    g=np.linspace(-.22,.22,441);a=angle(g,k);X=np.r_[0,np.cumsum((np.cos(a[1:])+np.cos(a[:-1]))/2*.001)];Z=np.r_[0,np.cumsum((np.sin(a[1:])+np.sin(a[:-1]))/2*.001)];X-=X[220];Z-=Z[220]
    rig=V[:,1]<RIG;t=np.interp(V[:,0],g,a);c,s=np.where(rig,1,np.cos(t)),np.where(rig,0,np.sin(t));x,z=np.where(rig,V[:,0],np.interp(V[:,0],g,X)),np.where(rig,0,np.interp(V[:,0],g,Z));w=V[:,2]
    return np.c_[x-s*w,V[:,1],z+c*w],np.c_[N[:,0]*c-N[:,2]*s,N[:,1],N[:,0]*s+N[:,2]*c]
if __name__=='__main__':
    N=normals(m.V,m.F,m.G);P,Q=fold(m.V,N,0);o=ao(P,Q,m.F,64,.07,occ=(P,m.F[m.T[m.F[:,0]]!=2]));o=.42+.58*ss(.1,.8,o);C=m.C*o[:,None]
    print('verts',len(m.V),'tris',len(m.F),'size',P.min(0).round(3),P.max(0).round(3));store('mitt',pack(m.V,N,C,m.F))
