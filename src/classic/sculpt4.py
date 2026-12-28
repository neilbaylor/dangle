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
FG=[(-.0438,.0152,.97),(-.0145,.0158,1.03),(.0148,.0154,1.02),(.0428,.0142,.98)]
def finger(P,i):
    y,r,m=FG[i];c=RH+r-.0012
    J=[pol(c/np.cos(38*rad),97),pol(c/np.cos(39*rad),97+80*m),pol(c/np.cos(31*rad),97+146*m),pol(c*1.02,97+202*m)]
    Q=[(a,y*(1.0-.02*j),b) for j,(a,b) in enumerate(J)]
    f=cap(P,Q[0],Q[1],r*1.04,r*1.02,.10);f=smin(f,cap(P,Q[1],Q[2],r*1.02,r*.98,.08),.0022);return smin(f,cap(P,Q[2],Q[3],r*.98,r*.88,.06),.0022)
def roll(P,i):                     # the padding on the back of the hand, in two pieces per finger
    y,r,m=FG[i];k=pol((RH+r)/np.cos(38*rad),97);a=np.array((k[0],y,k[1]-.0002));b=np.array((.082,y*.80,.0225));c=a+(b-a)*.52
    return smin(cap(P,a,c,r*1.10,r*1.14,.09),cap(P,c+(b-a)*.03,b,r*1.14,r*1.08,.07),.0022)
def heel(P): return box(P,(.052,.002,.000),(.0335,.0500,.0290),.0215)
TH=[((.078,-.014,-.001),.0255),((.050,-.0400,-.0260),.0215),((.0200,-.0440,-.0520),.0185),((-.0140,-.0290,-.0585),.0158)]
def thumb(P):
    f=cap(P,TH[0][0],TH[1][0],TH[0][1],TH[1][1]);f=smin(f,cap(P,TH[1][0],TH[2][0],TH[1][1],TH[2][1],.07),.0045);return smin(f,cap(P,TH[2][0],TH[3][0],TH[2][1],TH[3][1],.08),.0025)
hole=lambda P:RH-np.hypot(P[...,0],P[...,2])
def parts(P): return [finger(P,i) for i in range(4)]+[thumb(P)]+[roll(P,i) for i in range(4)]+[heel(P)]
def field(P):
    F=parts(P);f=None
    for i in range(4): g=smin(F[i],F[5+i],.0030);f=g if f is None else smin(f,g,.0024)
    f=smin(f,F[9],.0070);tb=smin(F[4],F[9],.012)
    return np.maximum(smin(f,tb,.0016),hole(P))
class S: pass
def mesh(f,lo,hi,step,tris,e=.0030):
    s=S();s.field=f;v,n,_,t=one(s,lo,hi,step,tris)
    n=np.stack([f(v+e*np.eye(3)[i])-f(v-e*np.eye(3)[i]) for i in range(3)],-1);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;return v,n,t
v,n,t=mesh(field,(-.085,-.078,-.092),(.118,.076,.082),.0021,6900)
F=np.stack(parts(v),0);dig=np.stack([np.minimum(F[i],F[5+i]) for i in range(4)]+[F[4]],0);o=np.sort(dig,0);gap=o[1]-o[0]
ao=np.ones(len(v))
for h,w in((.003,.45),(.008,.35),(.016,.2)): ao-=w*np.clip(1-field(v+n*h)/h,0,1)
cr=np.clip(gap/.0050,0,1)*.72+.28;near=np.clip((dig.min(0)-F[9]+.004)/.004,0,1);cr=np.maximum(cr,near)
sh=np.clip(ao,0,1)**1.2*cr
rr=np.hypot(v[:,0],v[:,2]);pm=np.clip((RH+.0055-rr)/.003,0,1)
# dark leather on the heel of the palm, red padding everywhere else
hl=np.zeros(len(v))
base=RED*(1-hl[:,None])+BLK*hl[:,None];deep=DEEP*(1-hl[:,None])+BLKD*hl[:,None]
C=deep+(base-deep)*np.clip(sh*1.12-.08,0,1)[:,None];C=C*(1-pm[:,None])+PALM*pm[:,None]
hand0=(v,n,C,t)
def join(*M):
    o=0;V=[];N=[];C=[];T=[]
    for a,b,c,d in M: V.append(a);N.append(b);C.append(c);T.append(d+o);o+=len(a)
    return tuple(map(np.concatenate,(V,N,C,T)))
# leather on the heel of the palm and a cream flash across the knuckle padding: raised pieces of their own, so their edges stay crisp
def piece(f,up,lo,hi,tris,col,dk):
    g=lambda P:np.maximum(field(P)-up,f(P));a,b,d=mesh(g,lo,hi,.0014,tris,.0018);k=field(a)>up*.35;d=d[k[d].any(1)];u,inv=np.unique(d,return_inverse=True);a=a[u];b=b[u]
    e=np.clip(-f(a)/.0028,0,1);return a,b,dk+(col-dk)*(.35+.65*e)[:,None],inv.reshape(-1,3)
heelcut=lambda P:np.maximum(np.maximum(heel(P)-.0024,RH-.001-np.hypot(P[...,0],P[...,2])),box(P,(.052,.008,-.040),(.0290,.0350,.034),.014,(0,-.12,.10)))
a,b,d=mesh(heelcut,(.010,-.045,-.080),(.092,.055,.006),.0016,620,.0018);k=heel(a)>.0014;d=d[k[d].any(1)];u,inv=np.unique(d,return_inverse=True);a=a[u];b=b[u]
sh2=np.clip(field(a+b*.006)/.006,0,1);leather=(a,b,BLKD+(BLK-BLKD)*(.3+.7*sh2)[:,None],inv.reshape(-1,3))
flash=piece(lambda P:box(P,(.052,.000,.055),(.0085,.062,.030),.004,(0,.22,-.16)),.0013,(.02,-.075,.015),(.085,.075,.085),620,WH,H('#b9ab97'))
hand=join(hand0,leather,flash)
# gauntlet: short flared cuff, dark, padded in long rolls on the back, bound in cream where the sleeve goes in
def tube(P,x0,x1,ry,rz,r,fl=0,f0=None):
    e=1+fl*np.clip(P[...,0]-(x0 if f0 is None else f0),0,.2);L=((np.abs(P[...,1])/(ry*e))**2.7+(np.abs(P[...,2])/(rz*e))**2.7)**(1/2.7);a=(L-1)*min(ry,rz)+r;b=np.abs(P[...,0]-(x0+x1)/2)-(x1-x0)/2+r
    return np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r
c0=lambda P:tube(P,-.034,.030,.041,.034,.014,1.2)
def c1(P):
    f=tube(P,.004,.104,.0445,.0370,.012,1.9)
    y=P[...,1]/(1+1.9*np.clip(P[...,0]-.004,0,.2));g=np.minimum(np.abs(np.abs(y)-.0150),9)   # two long seams, back and front
    return f+.0030*np.exp(-(g/.0022)**2)
band=lambda P:tube(P,.070,.080,.0463,.0388,.0045,1.9,.004)
c2=lambda P:tube(P,.0985,.1185,.0585,.0505,.0092)
M=[]
for f,c,d,q in((c0,RED,DEEP,420),(c1,BLK,BLKD,1500),(band,GOLD,H('#8a5a14'),520),(c2,WH,H('#c9bfae'),700)):
    a,b,tt=mesh(f,(-.055,-.085,-.075),(.135,.085,.075),.0024,q,.0022);h=.005;s_=np.clip(np.min([f(a+b*h) for f in(c0,c1,band,c2)],0)/h,0,1)
    M.append((a,b,d+(c-d)*(.25+.75*s_)[:,None],tt))
cuff=join(*M)
open('gloves.js','w').write('// Sculpted glove and cuff meshes: positions, normals, colours, triangles (base64)\nconst GLOVES={\nhand:'+pack(hand)+',\ncuff:'+pack(cuff)+'};\n')
print('total',len(hand0[3]),len(hand[3]),len(cuff[3]))
