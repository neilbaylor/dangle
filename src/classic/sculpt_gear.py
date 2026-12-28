# Leg pad and blocker, built from clean panels (see meshkit.py). x across, y up, z toward the shooter.
from meshkit import *
BLUE,DB,CREAM,GOLD,INK,TAN=map(H,('#2a5bd7','#1c3f9e','#fff4e0','#ffb02e','#26313c','#b9793f'))
def finish(m,name,far,lo=.45,rays=64):
    m.done();clean(m);N=normals(m.V,m.F,m.G);o=ao(m.V,N,m.F,rays,far,occ=(m.V,m.F[m.T[m.F[:,0]]!=2]))   # panels laid on a face don't smudge it
    C=m.C*(lo+(1-lo)*np.clip((o-.12)/.7,0,1)**.9)[:,None]
    print(name,len(m.V),len(m.F),m.V.min(0).round(3),m.V.max(0).round(3));store(name,pack(m.V,N*m.W[:,None],C,m.F))   # short normals: fine work that gets less outline
# ---------------- pad (left leg; mirrored for the right)
ky=[-.93,-.9,-.83,-.755,-.715,-.66,-.5,-.34,-.2,-.1,-.02,.05,.1];kz=[.150,.146,.124,.088,.062,.052,.04,.05,.07,.088,.086,.066,.044]
Z=lambda y:np.interp(y,ky,kz)
_y=np.linspace(-.93,.1,104);_z=np.convolve(np.pad(Z(_y),4,'edge'),np.ones(9)/9,'valid');_z=.55*Z(_y)+.45*_z
Zc=lambda y:np.interp(y,_y,_z)
S=lambda x,y:Zc(y)-1.0*x*x                                                      # middle of the slab; the face is .05 in front
m=Mesh()
hw=lambda t:np.interp(t,[0,.12,.3,.72,.8,.9,1],[.126,.14,.146,.142,.139,.146,.138])
m.ribbon([(0,.09),(0,-.2),(0,-.5),(0,-.912)],hw,lambda t:np.interp(t,[0,.15,.75,.82,1],[.034,.05,.047,.044,.05]),CREAM,lambda a,b,t:S(a,b),n=26,m=16,sq=.36,end=.045,rnd=4)
def loft(m,R,c,sq=.6,n=12,tag=0):
    # a body lofted along z: R rows of (z, bottom, top, half width at the top, half width at the bottom)
    A=(np.arange(n)+.5)/n*2*np.pi;ca,sa=np.cos(A),np.sin(A);X=np.sign(ca)*np.abs(ca)**sq;Y=np.sign(sa)*np.abs(sa)**sq
    m.grid([np.c_[X*(wt+(wb-wt)*(1-Y)/2),(y0+y1)/2+Y*(y1-y0)/2,np.full(n,z)] for z,y0,y1,wt,wb in R],c,tag)
def skate(m,boot,cap,hold,steel,old=False):
    # the goalie's skate under the pad: boot with a toe cap out in front of the pad, the blade holder (two towers and a rail; an old tube skate has posts and a tube), a long flat blade
    B=[(-.094,-.89,-.84,.026,.022),(-.08,-.896,-.805,.04,.034),(-.03,-.898,-.795,.046,.04),(.06,-.898,-.80,.048,.042),(.13,-.898,-.83,.05,.044),(.178,-.898,-.852,.0505,.045),(.205,-.898,-.86,.0505,.045),(.236,-.897,-.863,.047,.042),(.256,-.895,-.868,.037,.033),(.266,-.892,-.876,.022,.02)]
    loft(m,B,np.array([boot]*5+[cap]*5),sq=.62,n=12)
    if old:
        for z0,z1 in((-.05,-.005),(.15,.195)): loft(m,[(z0-.004,-.936,-.897,.02,.006),(z0+.006,-.938,-.896,.024,.008),(z1-.006,-.938,-.896,.024,.008),(z1+.004,-.936,-.897,.02,.006)],steel,sq=.8,n=8)
        m.tube([(0,-.915,-.108),(0,-.932,-.092),(0,-.934,0),(0,-.934,.17),(0,-.928,.228),(0,-.905,.25)],.0085,steel,n=9,m=6,up=(1,0,0))
        T=[(-.1,-.944,-.932,.0042,.0042),(-.08,-.957,-.932,.0042,.0042),(-.04,-.961,-.932,.0042,.0042),(.19,-.961,-.932,.0042,.0042),(.228,-.955,-.93,.0042,.0042),(.244,-.944,-.925,.0042,.0042)]
    else:
        loft(m,[(-.088,-.93,-.899,.016,.008),(-.078,-.94,-.896,.03,.0085),(-.01,-.94,-.896,.031,.0085),(.03,-.94,-.918,.014,.0085),(.04,-.94,-.928,.009,.008)],hold,sq=.8,n=8)
        loft(m,[(.085,-.94,-.928,.009,.008),(.098,-.94,-.918,.014,.0085),(.14,-.94,-.896,.031,.0085),(.24,-.94,-.896,.031,.0085),(.264,-.937,-.897,.024,.008),(.274,-.931,-.904,.012,.007)],hold,sq=.8,n=8)
        loft(m,[(.02,-.942,-.927,.0085,.008),(.1,-.942,-.927,.0085,.008)],hold,sq=.8,n=8)
        T=[(-.108,-.947,-.936,.0042,.0042),(-.092,-.957,-.936,.0042,.0042),(-.05,-.961,-.936,.0042,.0042),(.21,-.961,-.936,.0042,.0042),(.255,-.956,-.934,.0042,.0042),(.28,-.945,-.93,.0042,.0042)]
    loft(m,T,steel,sq=.9,n=4)
def across(y,x0,x1,h,th,c,o,sl=0,n=9,end=None,sq=.5,mm=10): m.ribbon([(x0,y+sl*x0),((x0+x1)/2,y+sl*(x0+x1)/2),(x1,y+sl*x1)],h,th,c,lambda a,b,t:S(a,b)+o,n=n,m=mm,sq=sq,end=end,tag=2)
for i in range(3): across(-.168-.071*i,-.121,.119,.0335,.029,GOLD if i==1 else BLUE,.052,end=.024,sq=.72,mm=12)          # knee rolls
across(-.036,-.108,.112,.0075,.006,GOLD,.05,end=.006)
for y,h,c in((-.44,.037,BLUE),(-.532,.02,GOLD),(-.622,.037,BLUE)): across(y,-.106,.108,h,.012,c,.047,.42,end=.011,sq=.42)     # shin panels
across(-.716,-.135,.135,.007,.012,INK,.043,end=.004)                                                                       # the break above the boot
across(-.8,-.1,.098,.034,.013,BLUE,.049,end=.013,sq=.42);across(-.856,-.1,.098,.008,.009,GOLD,.047,end=.007)
m.ribbon([(.142,.005),(.146,-.3),(.143,-.6),(.139,-.845)],.0265,.036,BLUE,lambda a,b,t:Zc(b)+.022,n=20,m=12,sq=.8,end=.03)              # outer roll
m.ribbon([(.172,-.05),(.175,-.4),(.168,-.81)],.0105,.034,DB,lambda a,b,t:Zc(b)-.004,n=14,m=8,sq=.6,end=.02)
m.ribbon([(-.131,-.05),(-.136,-.4),(-.13,-.7)],.0165,.024,CREAM,lambda a,b,t:Zc(b)+.026,n=16,m=10,sq=.8,end=.02)                       # inner roll
m.ribbon([(-.136,-.05),(-.138,-.21)],.03,.066,DB,lambda a,b,t:Zc(b)-.07,n=9,m=10,sq=.6,end=.025)                                       # knee block
m.ribbon([(0,-.12),(0,-.4),(0,-.66)],.112,.034,DB,lambda a,b,t:Zc(b)-.05-.4*a*a,n=12,m=12,sq=.5,end=.03)                                # back
for y in(-.33,-.53,-.69): m.ribbon([(-.14,y),(0,y),(.15,y)],.013,.052,INK,lambda a,b,t:Zc(b)-.034,n=8,m=8,sq=.4,end=.004)
m.ribbon([(0,-.878),(0,-.9),(0,-.932)],.036,.012,INK,lambda a,b,t:Zc(b)+.043,n=6,m=8,sq=.45,end=.008,rnd=1)                               # toe bridge
m.tube([(-.059,-.9,.18),(-.05,-.868,.212),(-.027,-.852,.226),(0,-.849,.229),(.027,-.852,.226),(.05,-.868,.212),(.059,-.9,.18)],.009,CREAM,n=9,m=5)   # toe strap
skate(m,H('#26313c'),H('#333f4b'),H('#eef1f2'),H('#b7c4ce'))
finish(m,'pad',.1,.55)
# ---------------- blocker: board on the back of the hand, covering it (the hand is a third of the way in from the board's inner edge)
m=Mesh();CX=-.045
B=lambda x,y:.062-1.9*(x-CX)**2-.32*np.maximum(y-.11,0)-.25*np.maximum(-y-.12,0)
m.ribbon([(CX,.228),(CX,.1),(CX,-.04),(CX,-.182)],lambda t:np.interp(t,[0,.3,1],[.118,.125,.12]),.0165,CREAM,lambda a,b,t:B(a,b),n=16,m=14,sq=.3,end=.028)
m.ribbon([(CX,.222),(CX,.1),(CX,-.04),(CX,-.176)],lambda t:np.interp(t,[0,.3,1],[.116,.123,.118]),.013,DB,lambda a,b,t:B(a,b)-.024,n=10,m=10,sq=.4,end=.028)
def pan(P,h,c,o=.0175,**k): m.ribbon(P,h,.0085,c,lambda a,b,t:B(a,b)+o,n=k.pop('n',8),m=8,sq=.38,tag=2,rnd=2,**k)
pan([(-.127,.17),(-.13,0),(-.127,-.115)],.0235,BLUE,n=13,end=.014)
pan([(-.065,.118),(.05,.162)],.022,GOLD,end=.011);pan([(-.065,.032),(.05,.078)],.032,BLUE,end=.013)
pan([(-.065,-.028),(.05,.0)],.0085,GOLD,n=8,end=.007);pan([(-.066,-.105),(.048,-.105)],.029,BLUE,end=.013)
m.ribbon([(-.172,.16),(-.176,0),(-.172,-.13)],.011,.036,DB,lambda a,b,t:B(a,b)-.03,n=10,m=8,sq=.6,end=.02)                              # side board
# hand: back of the hand, four fingers rolled round the shaft, thumb across the back
HX=-.065   # the whole hand sits this far over, behind the board (it was at the board's inner edge, the stick beside the board instead of behind it)
_p=m.put;m.put=lambda v,*a,**k:_p(np.asarray(v,float)+[HX,0,0],*a,**k)
m.ribbon([(-.03,-.004),(.02,-.004),(.066,-.004)],.056,.026,DB,.012,n=9,m=10,sq=.6,end=.02)
FING,KNUC=BLUE,DB
# fingers of one glove, not four sausages: one colour, close together, thick at the knuckle and tapering to the tip, the outer two a little shorter
for i in range(4):
    y=-.055+.032*i;k=(.0,.006,.007,.002)[i];L=(.93,1.,1.,.95)[i]
    m.tube([(.03,y,.028),(.066,y,.039+k*.4),(.1*L+k,y,.031),(.117*L+k,y-.002,.0),(.103*L+k,y-.003,-.026),(.074,y-.004,-.034)],lambda t:(.0166+.0026*np.exp(-((t-.3)/.14)**2)-.0042*max(0,t-.55)/.45)*np.sqrt(1-(.985*max(0,t-.78)/.22)**2),FING,n=10,m=7,up=(0,1,0))
m.ribbon([(.068,-.068),(.073,-.006),(.069,.056)],.0135,.007,KNUC,.05,n=7,m=8,sq=.6,end=.012)       # a padded bar over the knuckles
m.tube([(.0,.045,.004),(.035,.068,-.016),(.078,.066,-.031),(.108,.052,-.022)],.0175,DB,n=9,m=8)
ax=np.array([-.12,-.62,-.78]);ax/=np.linalg.norm(ax);sx=np.array([1,-.05,0.]);sx-=ax*(sx@ax);sx/=np.linalg.norm(sx);sz=np.cross(ax,sx);sz*=np.sign(sz[2]);O=np.array([-.005,-.035,-.012]);A=np.arange(16)/16*2*np.pi
ring=lambda l,a,b:O+ax*l+(np.sign(np.cos(A))*np.abs(np.cos(A))**.7*a)[:,None]*sx+(np.sign(np.sin(A))*np.abs(np.sin(A))**.7*b)[:,None]*sz
m.grid([ring(.0,.05,.035),ring(.035,.058,.046),ring(.085,.076,.06),ring(.125,.084,.068),ring(.13,.08,.064),ring(.12,.07,.056)],np.array([BLUE]*4+[INK*.7]*2))
m.tube(ring(.127,.083,.067),.0088,CREAM,n=18,m=6,closed=True);m.tube(ring(.045,.0605,.049),.0065,GOLD,n=18,m=5,closed=True)
finish(m,'block',.07,.5)
