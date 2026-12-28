import numpy as np, base64, fast_simplification as fs
from skimage.measure import marching_cubes
own=lambda c,n:c+np.array([0,0,.02*n])
H=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],float)
RED,DK,CREAM,TAN,INK,GOLD=map(H,('#d92f35','#a51f2b','#fff4e0','#7a2b2c','#26313c','#ffb02e'))
def rot(rx,ry,rz):
    c,s=np.cos,np.sin
    X=np.array([[1,0,0],[0,c(rx),-s(rx)],[0,s(rx),c(rx)]]);Y=np.array([[c(ry),0,s(ry)],[0,1,0],[-s(ry),0,c(ry)]]);Z=np.array([[c(rz),-s(rz),0],[s(rz),c(rz),0],[0,0,1]])
    return X@Y@Z
class Sculpt:
    def __init__(s,k=.004,warp=None): s.p=[];s.k=k;s.w=warp or (lambda q:q)
    def box(s,c,h,r,col,R=(0,0,0),k=None): s.p.append((np.array(c),np.array(h),r,col,rot(*R),k or s.k));return s
    def ell(s,c,h,r,col,k=None): s.p.append((np.array(c),np.array(h),r,col,None,k or s.k));return s
    def dist(s,P):
        P=s.w(P);D=[]
        for c,h,r,_,R,_k in s.p:
            if R is None:
                L=np.abs(P-c);e=((L[...,1]/h[1])**2.6+(L[...,2]/h[2])**2.6)**(1/2.6);a=(e-1)*min(h[1],h[2])+r;b=L[...,0]-h[0]+r
                D.append(np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r);continue
            q=np.abs((P-c)@R)-(h-r);D.append(np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r)
        return D
    def field(s,P):
        D=s.dist(P);f=D[0]
        for d,p in zip(D[1:],s.p[1:]):
            k=p[5];h=np.maximum(k-np.abs(f-d),0)/k;f=np.minimum(f,d)-h*h*k*.25
        return f
    def mesh(s,lo,hi,step,tris):
        groups={}
        for p in s.p: groups.setdefault(tuple(p[3]),[]).append(p)
        parts=[]
        for col,ps in groups.items():
            t=Sculpt(s.k,s.w);t.p=ps;ax=[np.arange(a,b,step) for a,b in zip(lo,hi)];g=np.stack(np.meshgrid(*ax,indexing='ij'),-1)
            v,f,_,_=marching_cubes(t.field(g),0,spacing=(step,)*3);parts.append((col,t,v+np.array(lo),f))
        tot=sum(len(p[3]) for p in parts);V=[];N=[];C=[];F=[];o=0
        for col,t,v,f in parts:
            v,f=fs.simplify(v.astype(np.float32),f.astype(np.int32),target_count=max(260,int(tris*len(f)/tot)),agg=3)
            # drop triangles buried inside the other colours
            deep=np.stack([q[1].field(v) for q in parts if q[0]!=col]).min(0)<-.0035 if len(parts)>1 else np.zeros(len(v),bool)
            f=f[~deep[f].all(1)];u,inv=np.unique(f,return_inverse=True);v=v[u];f=inv.reshape(-1,3)
            e=8e-4;n=np.stack([t.field(v+e*np.eye(3)[i])-t.field(v-e*np.eye(3)[i]) for i in range(3)],-1);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
            a=v[f];fn=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
            if ((fn*n[f].mean(1)).sum(1)<0).mean()>.5: f=f[:,::-1]
            D=np.stack([d for d,q in zip(s.dist(v),s.p) if tuple(q[3])!=col] or [np.ones(len(v))]).min(0);ao=np.clip(D/.004,0,1) if col not in(tuple(INK),tuple(GOLD),tuple(CREAM),tuple(own(CREAM,2))) else np.ones(len(v))
            V.append(v);N.append(n);C.append(np.array(col)*(.7+.3*ao)[:,None]);F.append(f+o);o+=len(v)
        V,N,C,F=map(np.concatenate,(V,N,C,F));print(len(V),len(F));return V,N,C,F
def pack(m):
    v,n,C,f=m;b=lambda a:base64.b64encode(a.tobytes()).decode()
    S=int(32000/np.abs(v).max());return '{s:%d,p:"%s",n:"%s",c:"%s",i:"%s"}'%(S,b(np.round(v*S).astype('<i2')),b(np.round(n*127).astype('i1')),b(np.clip(C,0,255).astype('u1')),b(f.astype('<u2')))
g=Sculpt(.005)
g.box((.022,0,.032),(.054,.054,.016),.014,TAN)
g.box((.03,0,.05),(.056,.056,.014),.013,DK)
for q in(-1,1): g.box((.03,q*.056,.043),(.045,.0095,.018),.0092,RED,(q*.25,0,0),.003)
own=lambda c,n:c+np.array([0,0,.02*n])
for n,(x,z,c,r) in enumerate(((.077,.062,RED,.14),(.0475,.069,INK,.05),(.018,.070,RED,-.05),(-.0115,.065,RED,-.22))): g.box((x,0,z),(.0147,.0585,.0145),.0098,own(c,n+1),(0,r,0),.003)
for i,y in enumerate((-.0468,-.0156,.0156,.0466)):
    t=(.004,-.001,.001,.008)[i]; w=(.0156,.016,.0158,.0144)[i]; c=own(RED,10+i)
    g.box((-.036+t,y,.055),(.021,w,.0155),.0145,c,(0,-.6,0),.022)
    g.box((-.0615+t,y,.028),(.0148,w,.0225),.0143,c,(0,-.1,0),.024)
    g.box((-.0545+t,y,-.006),(.0148,w*.99,.0205),.0142,c,(0,.5,0),.024)
    g.box((-.031+t,y,-.0275),(.02,w*.97,.0138),.0132,c,(0,.16,0),.022)
    g.box((-.001+t,y,-.0295),(.0175,w*.93,.0126),.0122,c,(0,-.42,0),.022)
g.box((.036,.012,.002),(.026,.046,.022),.017,TAN,(0,-.25,0),.02)
T_=own(RED,20)
g.box((.05,-.046,.008),(.03,.021,.022),.0195,T_,(0,.6,.45),.03).box((.031,-.0625,-.013),(.025,.0185,.0185),.0172,T_,(0,.62,.42),.03).box((.006,-.0745,-.029),(.0215,.0168,.0152),.0148,T_,(0,.3,.24),.026).box((-.021,-.0775,-.0315),(.0165,.0155,.0136),.013,T_,(0,-.3,.02),.022)
G=g.mesh((-.09,-.13,-.06),(.115,.075,.1),.002,6500)
fl=lambda q:np.stack([q[...,0],q[...,1]/(1+.34*np.clip(q[...,0]/.12,0,1.2)),q[...,2]/(1+.34*np.clip(q[...,0]/.12,0,1.2))],-1)
c=Sculpt(.004,fl)
c.ell((.0,0,-.004),(.046,.041,.035),.03,DK,k=.008)
for x,z,col,r in((-.026,.028,RED,-.25),(.0,.035,RED,0),(.026,.036,RED,.1)): c.box((x,0,z),(.0138,.043,.0145),.0135,col,(0,r,0),.003)
for q in(-1,1):
    for x in(-.018,.014): c.box((x,q*.041,.004),(.0155,.0125,.027),.012,RED,(q*-.12,0,0),.003)
c.ell((.062,0,0),(.056,.045,.036),.012,DK,k=.004)
for y,r in((-.0165,.16),(.0165,-.16)): c.box((.06,y,.037),(.05,.0165,.012),.0115,RED,(r,0,0),.003)
for q in(-1,1): c.box((.06,q*.0425,.012),(.05,.0118,.0245),.0112,RED,(q*-.22,0,0),.003)
for y in(-.0165,.0165): c.box((.058,y,-.034),(.05,.0165,.011),.0105,RED,(0,0,0),.003)
c.ell((.109,0,.0015),(.0105,.0575,.0505),.0095,CREAM)
c.ell((.114,0,.0015),(.0075,.0475,.0405),.0055,INK)
c.box((.057,0,.0465),(.022,.0175,.0055),.003,INK,k=.0006)
for q in(-1,1): c.box((.057,q*.0062,.051),(.0135,.0034,.003),.002,GOLD,k=.0004)
C=c.mesh((-.05,-.085,-.07),(.135,.085,.085),.0019,3300)
open('gloves.js','w').write('// Sculpted glove and cuff meshes: positions in 1/100000 m, normals, colours, triangles (base64)\nconst GLOVES={\nhand:'+pack(G)+',\ncuff:'+pack(C)+'};\n')
