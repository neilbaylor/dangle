exec(open('glib.py').read())
# Hockey glove: one padded fist sculpted round the shaft (radius RH, axis y through 0,0), thumb and first finger at -y (the blade side),
# x runs back to the wrist, z is the back of the hand. Four padded rolls run from the cuff down each finger; one thumb lies across them.
RED=H('#db3037');DEEP=H('#64121d');PALM=H('#2b2f38');BLK=H('#262f3a');BLKD=H('#0f151c');WH=H('#fff4e0');GOLD=H('#ffb02e')
RH=.0172;rad=np.pi/180
pol=lambda r,a:(r*np.cos(a*rad),r*np.sin(a*rad))
def smin(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
def cap(P,a,b,r0,r1,puff=0):      # a padded sausage: fuller in the middle, nipped at the seams
    a,b=np.array(a),np.array(b);d=b-a;t=np.clip(((P-a)@d)/(d@d),0,1);return np.linalg.norm(P-a-t[...,None]*d,axis=-1)-(r0+(r1-r0)*t)*(1+puff*(np.sin(np.pi*t)-.35))
def box(P,c,h,r,R=(0,0,0)): q=np.abs((P-np.array(c))@rot(*R))-(np.array(h)-r);return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
# The top hand holds the butt end with the wrist cocked over (TURN, about z, round PIV): its fist is turned on the heel of the hand so the fingers still close square round the shaft.
TURN=0.;PIV=np.zeros(3)
def toF(P): c,s_=np.cos(TURN),np.sin(TURN);Q=P-PIV;return np.stack([Q[...,0]*c-Q[...,1]*s_,Q[...,0]*s_+Q[...,1]*c,Q[...,2]],-1) if TURN else P
def toW(p): c,s_=np.cos(TURN),np.sin(TURN);p=np.array(p,float);return np.array([p[0]*c+p[1]*s_,-p[0]*s_+p[1]*c,p[2]])+PIV if TURN else p
FG=[(-.0438,.0152,.97),(-.0145,.0158,1.03),(.0148,.0154,1.02),(.0428,.0142,.98)]
def finger(P,i):
    P=toF(P);y,r,m=FG[i];c=RH+r-.0012
    J=[pol(c/np.cos(38*rad),97),pol(c/np.cos(39*rad),97+80*m),pol(c/np.cos(31*rad),97+146*m),pol(c*1.02,97+202*m)]
    Q=[(a,y*(1.0-.02*j),b) for j,(a,b) in enumerate(J)]
    f=cap(P,Q[0],Q[1],r*1.04,r*1.02,.10);f=smin(f,cap(P,Q[1],Q[2],r*1.02,r*.98,.08),.0022);return smin(f,cap(P,Q[2],Q[3],r*.98,r*.88,.06),.0022)
def roll(P,i):                     # the padding on the back of the hand, in two pieces per finger
    y,r,m=FG[i];k=pol((RH+r)/np.cos(38*rad),97);a=toW((k[0],y,k[1]-.0002));b=np.array((.082,y*.80,.0225));c=a+(b-a)*.52
    return smin(cap(P,a,c,r*1.10,r*1.14,.09),cap(P,c+(b-a)*.03,b,r*1.14,r*1.08,.07),.0022)
def heel(P): return box(P,(.052,.002,.0085),(.0335,.0500,.0205),.0185)   # the palm lies flat on the shaft (it stood 29 mm proud of it, a ball between cuff and fingers)
THUMB=TH=[((.078,-.014,.004),.0215),((.050,-.0400,-.0240),.0205),((.0200,-.0440,-.0520),.0185),((-.0140,-.0290,-.0585),.0158)]
def thumb(P):
    TH=THUMB
    f=cap(P,TH[0][0],TH[1][0],TH[0][1],TH[1][1]);f=smin(f,cap(P,TH[1][0],TH[2][0],TH[1][1],TH[2][1],.07),.0045);return smin(f,cap(P,TH[2][0],TH[3][0],TH[2][1],TH[3][1],.08),.0025)
BORE=RH   # how wide the fist is hollowed out for the shaft
def hole(P): P=toF(P);return BORE-np.hypot(P[...,0],P[...,2])
FILL=None  # (from, to, radius) along the shaft: the palm itself, closed round the shaft between the heel of the hand and the fingers
def palm(P): P=toF(P);y=P[...,1]-np.clip(P[...,1],FILL[0],FILL[1]);return np.sqrt(P[...,0]**2+P[...,2]**2+y*y)-FILL[2]
def parts(P): return [finger(P,i) for i in range(4)]+[thumb(P)]+[roll(P,i) for i in range(4)]+[heel(P)]
def field(P):
    F=parts(P);f=None
    for i in range(4): g=smin(F[i],F[5+i],.0030);f=g if f is None else smin(f,g,.0024)
    f=smin(f,F[9],.0070);tb=smin(F[4],F[9],.012);f=smin(f,tb,.0016)
    if FILL: f=smin(f,palm(P),.006)
    return -smin(-f,-hole(P),.004)   # (the lip of the bore is rounded: leather turning in round the shaft, not a knife edge)
class S: pass
GUSSET=0;CPAN='band';SEAMS=0   # 1: the padding is in separate blocks and their seams are painted; 0: the plain smooth glove
exec(open('glovepaint.py').read())
def mesh(f,lo,hi,step,tris,e=.0030):
    s=S();s.field=f;v,n,_,t=one(s,lo,hi,step,tris)
    n=np.stack([f(v+e*np.eye(3)[i])-f(v-e*np.eye(3)[i]) for i in range(3)],-1);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;return v,n,t
def glove(LO=(-.085,-.078,-.092),HI=(.118,.076,.082),TRIS=6900,PAD=True):
    v,n,t=mesh(field,LO,HI,.0021,TRIS)
    F=np.stack(parts(v),0);dig=np.stack([np.minimum(F[i],F[5+i]) for i in range(4)]+[F[4]],0);o=np.sort(dig,0);gap=o[1]-o[0]
    ao=np.ones(len(v))
    for h,w in((.003,.45),(.008,.35),(.016,.2)): ao-=w*np.clip(1-field(v+n*h)/h,0,1)
    cr=np.clip(gap/.0050,0,1)*.72+.28;near=np.clip((dig.min(0)-F[9]+.004)/.004,0,1);cr=np.maximum(cr,near)
    sh=np.clip(ao,0,1)**1.2*cr
    vF=toF(v);rr=np.hypot(vF[:,0],vF[:,2]);pm=np.clip((BORE+(.0055 if BORE==RH else .0025)-rr)/.003,0,1)
    # dark leather on the heel of the palm, red padding everywhere else
    hl=np.zeros(len(v))
    base=RED*(1-hl[:,None])+BLK*hl[:,None];deep=DEEP*(1-hl[:,None])+BLKD*hl[:,None]
    C=deep+(base-deep)*np.clip(sh*1.12-.08,0,1)[:,None];C=C*(1-pm[:,None])+PALM*pm[:,None]
    C=paint(v,n,F,sh,t)
    hand0=(v,n,C,t)
    global join
    def join(*M):
        o=0;V=[];N=[];C=[];T=[]
        for a,b,c,d in M: V.append(a);N.append(b);C.append(c);T.append(d+o);o+=len(a)
        return tuple(map(np.concatenate,(V,N,C,T)))
    # leather on the heel of the palm: a raised piece of its own, so its edge stays crisp (the cream flash that crossed the knuckles is gone: the back of the hand never faces the player)
    def piece(f,up,lo,hi,tris,col,dk):
        g=lambda P:np.maximum(field(P)-up,f(P));a,b,d=mesh(g,lo,hi,.0014,tris,.0018);k=field(a)>up*.35;d=d[k[d].any(1)];u,inv=np.unique(d,return_inverse=True);a=a[u];b=b[u]
        e=np.clip(-f(a)/.0028,0,1);return a,b,dk+(col-dk)*(.35+.65*e)[:,None],inv.reshape(-1,3)
    heelcut=lambda P:np.maximum(np.maximum(heel(P)-.0024,hole(P)-.001),box(P,(.052,.008,-.040),(.0290,.0350,.034),.014,(0,-.12,.10)))
    a,b,d=mesh(heelcut,(.010,-.045,-.080),(.092,.055,.006),.0016,620,.0018);k=heel(a)>.0014;d=d[k[d].any(1)];u,inv=np.unique(d,return_inverse=True);a=a[u];b=b[u]
    sh2=np.clip(field(a+b*.006)/.006,0,1);leather=(a,b,BLKD+(BLK-BLKD)*(.3+.7*sh2)[:,None],inv.reshape(-1,3))
    hand=join(hand0,leather) if PAD else hand0
    return hand,len(hand0[3])
# the lower hand: the shaft lies a little across the palm, so its fist is turned a little too
TH0=THUMB
def turned(a,piv): 
    global TURN,PIV,THUMB
    TURN=a;PIV=np.array(piv);THUMB=TH0[:2]+[(tuple(toW(p)),r) for p,r in TH0[2:]]
turned(.35,(0.,0.,0.))
# closed on the shaft like the top one, the hollow between thumb, heel and fingertips filled with palm, and no leather pad: it sat in the middle of the hand like a square button
BORE=.0176;FILL=None   # the fist is bored for the shaft and the hollow is left open: the shaft lies on the palm in plain sight where the hand opens (it ran through a solid plug of palm)
hand,nh=glove(PAD=False);TWH=THUMBW
# gauntlet: short flared cuff, dark, padded in long rolls on the back, bound in cream where the sleeve goes in
def tube(P,x0,x1,ry,rz,r,fl=0,f0=None,p=2.7):
    e=1+fl*np.clip(P[...,0]-(x0 if f0 is None else f0),0,.2);L=((np.abs(P[...,1])/(ry*e))**p+(np.abs(P[...,2])/(rz*e))**p)**(1/p);a=(L-1)*min(ry,rz)+r;b=np.abs(P[...,0]-(x0+x1)/2)-(x1-x0)/2+r
    return np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r
CF,C2=4.6,(.0995,.1150,.0705,.0595,.0068)   # the gauntlet opens out toward the sleeve (it ran 1.9: a straight pipe narrower than the hand and the forearm), bound in a slim cream rim (was a fat ring: .0985,.1185,.0585,.0505,.0092)
CZ=np.array([0,0,.007])   # the front of the cuff sits low, over the wrist and the heel of the hand
# and it is flat padded panels, not a roll: flat faces (a squarer section), short, flaring toward the sleeve, with a slit either side of the middle panel on the back and on the front
C0=(-.030,.024,.0435,.0375,.010,3.0);P0=4.5;SL=.0195;slit=lambda y:.0045*np.exp(-((np.abs(y-SL))/.0024)**2)
c0=lambda P:tube(P+CZ,*C0,p=P0)+slit(np.abs((P+CZ)[...,1])/(1+C0[5]*np.clip((P+CZ)[...,0]-C0[0],0,.2)))
gfade=lambda x:np.clip((x-.018)/.022,0,1)*np.clip(np.abs(x-.075)/.009-1,0,1)   # the long seams fade out before the front edge (which they used to notch) and under the gold band (which showed a nick at each)
def c1(P):
    f=tube(P,.004,.104,.0445,.0370,.012,CF)
    y=P[...,1]/(1+CF*np.clip(P[...,0]-.004,0,.2));g=np.minimum(np.abs(np.abs(y)-.0150),9)   # two long seams, back and front
    return f+.0030*np.exp(-(g/.0022)**2)*gfade(P[...,0])   # (the seams fade out before the front edge, which they used to notch)
band=lambda P:tube(P,.070,.080,.0463,.0388,.0045,CF,.004)
c2=lambda P:tube(P,*C2)
# Each piece of the cuff is laid out as a clean grid of rings (the same surfaces as the fields above, which still give the normals and the shading): cut out of a block of cubes and thinned,
# they met each other in ragged lines (the black ran into the red in drips, the gold band came out lumpy), right under the player's eyes on the near hand.
def rings(x0,x1,ry,rz,r,fl=0,f0=None,A=32,mid=(),groove=None,p=2.7,fade=None):
    m=min(ry,rz);ph=np.linspace(0,np.pi/2,4);k=r*(1-np.sin(ph[::-1]))                     # rounded ends: three steps round each corner
    xs=np.r_[x0+k,[q for q in mid if x0+r<q<x1-r],(x1-k)[::-1]];Lr=np.r_[1+(r*np.cos(ph[::-1])-r)/m,[1]*sum(x0+r<q<x1-r for q in mid),1+(r*np.cos(ph)-r)/m]
    th=np.sort(np.asarray(A,float)) if np.ndim(A) else np.arange(A)/A*2*np.pi;c,s_=np.cos(th),np.sin(th);py=np.sign(c)*np.abs(c)**(2/p);pz=np.sign(s_)*np.abs(s_)**(2/p);R=[]
    for x,L in zip(xs,Lr):
        e=1+fl*np.clip(x-(x0 if f0 is None else f0),0,.2);Lq=L-(groove(ry*np.abs(py))*(fade or gfade)(x)/m if groove else 0)
        R.append(np.stack([np.full(len(th),x),ry*e*Lq*py,rz*e*Lq*pz],1))
    R=np.array(R);n,k_=R.shape[:2];v=R.reshape(-1,3);f=[]
    for i in range(n-1):
        for j in range(k_):
            a=i*k_+j;b_=i*k_+(j+1)%k_;f+=[(a,a+k_,b_),(b_,a+k_,b_+k_)]
    for i,fl_ in((0,0),(n-1,1)):                                                           # flat ends
        q=len(v);v=np.r_[v,R[i].mean(0)[None]];f+=[(q,i*k_+j,i*k_+(j+1)%k_) if fl_==0 else (q,i*k_+(j+1)%k_,i*k_+j) for j in range(k_)]
    f=np.array(f);t=v[f];vol=np.einsum('ij,ij->i',t[:,0]-v.mean(0),np.cross(t[:,1]-v.mean(0),t[:,2]-v.mean(0))).sum()
    return v,(f if vol>0 else f[:,::-1])
ga=np.arccos((.0150/.0445)**1.35);GA=np.r_[np.arange(24)/24*2*np.pi,[q+d for q in(ga,np.pi-ga,np.pi+ga,2*np.pi-ga) for d in(-.11,-.05,0,.05,.11)]]   # points packed round the four long seams
ga0=np.arccos((SL/C0[2])**(P0/2));GA0=np.r_[np.arange(24)/24*2*np.pi,[q+d for q in(ga0,np.pi-ga0,np.pi+ga0,2*np.pi-ga0) for d in(-.09,-.045,0,.045,.09)]]
import os;BANDD=H('#8a5a14')
CUFF='A'   # A: front panels in the glove's colour, gold band kept (chosen); B: dark panels, band in the glove's colour
BX=(-.013,.003)   # the pale band across the cuff's front panels: from, to (m along the wrist)
C0COL=(RED,DEEP) if CUFF=='A' else (BLK,BLKD)   # the cuff's front panels
BANDC=(GOLD,BANDD) if CUFF=='A' else (RED,DEEP)
M=[]
for f,c,d,g in((c0,C0COL[0],C0COL[1],(lambda g:(g[0]-CZ,g[1]))(rings(*C0,A=GA0,p=P0,groove=slit,fade=lambda x:1.,mid=(BX[0]-.0006,BX[0]+.0006,BX[1]-.0006,BX[1]+.0006) if CPAN=='band' else ()))),(c1,BLK,BLKD,rings(.004,.104,.0445,.0370,.012,CF,A=GA,mid=(.018,.029,.04,.066,.084,.095),groove=lambda y:.0030*np.exp(-((np.abs(y-.0150))/.0022)**2))),
                (band,BANDC[0],BANDC[1],rings(.070,.080,.0463,.0388,.0045,CF,.004,A=32)),(c2,WH,H('#c9bfae'),rings(*C2,A=32))):
    a,tt=g;e=.0022;b=np.stack([f(a+e*np.eye(3)[i])-f(a-e*np.eye(3)[i]) for i in range(3)],-1);b/=np.linalg.norm(b,axis=1,keepdims=True)+1e-9
    k=np.linalg.norm(a[:,1:],axis=1)<1e-6;b[k]=np.array([1.,0,0])*np.sign(a[k,0]-(a[:,0].min()+a[:,0].max())/2)[:,None]                              # the middle of each flat end faces along the wrist
    h=.005;s_=np.clip(np.min([f(a+b*h) for f in(c0,c1,band,c2)],0)/h,0,1)
    col=d+(c-d)*(.25+.75*s_)[:,None]
    if f is c0 and CPAN:   # the cuff's front panels (they lie over the back of the hand, and are what shows of it): a pale band across them, or the middle panel in a second colour
        aa=a+CZ;yy=np.abs(aa[:,1])/(1+C0[5]*np.clip(aa[:,0]-C0[0],0,.2));pc=WH if CPAN in('band','midpale') else H('#262f3a')
        q=(aa[:,0]>BX[0])&(aa[:,0]<BX[1]) if CPAN=='band' else yy<SL*.98
        col[q]=(pc*(.5+.5*s_)[:,None])[q]
    if f is c2: col[a[:,0]>a[:,0].max()-1e-6]=BLKD   # the mouth of the cuff, inside the cream rim, is in shadow: the sleeve goes into a dark opening (it was a flat cream plate round the sleeve)
    M.append((a.astype(np.float32),b,col,tt));print('cuff piece',len(a),len(tt),'worst miss of the field %.4f'%np.abs(f(a)).max())
cuff=join(*M)
# the top hand: fist turned on the heel, thumb led round under the shaft where the turned fist now is
turned(.8,(-.006,-.004,0.));THUMB=[((.076,-.020,.003),.0215),((.050,-.047,-.022),.0205)]+THUMB[2:]
# its fist closes right down on the shaft (the shaft is slimmer in there than the hollow was, and the eye looks straight down it: the butt end sat in a ragged dark socket), and it has no leather pad: seen from the wrist the pad stuck out past the heel of the hand like a loose flap
BORE=.0176;FILL=None   # the fist is bored for the shaft and the hollow is left open: the shaft lies on the palm in plain sight where the hand opens (it ran through a solid plug of palm)
top,_=glove((-.098,-.088,-.092),(.118,.088,.082),5400,False);TWT=THUMBW   # nearer the edge of the picture and mostly seen end on: fewer triangles
open('gloves.js','w').write('// Sculpted glove and cuff meshes: positions, normals, colours, triangles (base64)\nconst GLOVES={\nhand:'+packw(hand,TWH)+',\ntop:'+packw(top,TWT)+',\ncuff:'+pack(cuff)+'};\n')
print('total',nh,len(hand[3]),len(cuff[3]))
