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
INK2=H('#22303c')
LEATH=H('#54616c')
g=Sculpt(.005)
# palm and heel: solid behind the shaft, closing the fist from the wrist side
g.box((.02,0,.030),(.05,.054,.016),.014,TAN)
g.box((.034,0,.046),(.054,.056,.016),.014,DK)
# the heel of the hand is grey leather, like the fingertips that close on it
g.box((.047,.018,.004),(.027,.044,.030),.018,LEATH,(0,-.12,0),.012)
for q in(-1,1): g.box((.03,q*.056,.043),(.045,.0095,.018),.0092,RED,(q*.25,0,0),.003)
# back of the hand: flat padded rolls that narrow toward the wrist, the middle one dark, the knuckle roll thickest and bowed like a real knuckle line
for n,(x,z,h,t_,r) in enumerate(((.073,.0585,.047,.0125,.2),(.0405,.0675,.0535,.0145,.04),(.006,.0685,.058,.0165,-.16))):
    for q in(-1,1): g.box((x+(.004 if n==2 else 0),q*h*.5,z-.002),(.0178,h*.56,t_),.0088,INK if n==1 else own(RED,n+1),(q*-.09,r,q*(.1 if n==2 else .05)),.012)
# four fingers, middle one longest, little one smallest: one padded back that bends twice, then a slim leather tip closing on the heel of the hand
for i,(y,w,t,m) in enumerate(((-.0462,.0156,.0015,.98),(-.0155,.0162,-.0045,1.04),(.0152,.0158,-.0025,1.0),(.0440,.0136,.005,.88))):
    c=own(RED,10+i); c2=own(LEATH,30+i)
    g.box((-.0365+t,y,.0535),(.0225,w,.0165*m),.0105,c,(0,-.66,0),.03)
    g.box((-.0610+t,y,.0215),(.0158*m,w,.0270),.0105,c,(0,-.04,0),.03)
    g.box((-.0560+t,y,-.0120),(.0156*m,w*.98,.0215),.0105,c,(0,.45,0),.03)
    g.box((-.0290+t,y*.985,-.0325),(.0225,w*.93,.0122*m),.0098,c2,(0,.16,0),.03)
    g.box((.0030+t,y*.97,-.0325),(.0225,w*.90,.0112*m),.0098,c2,(0,-.2,0),.03)
# thumb: broad base pad, a bend, and the end pad laid along the shaft over the first finger
T_=own(RED,20); T2=own(RED,21)
g.box((.060,-.046,.004),(.030,.023,.026),.017,T_,(0,.5,.4),.03).box((.036,-.0645,-.016),(.0255,.0185,.0190),.0145,T_,(0,.5,.42),.03)
g.box((.0045,-.0745,-.0365),(.0265,.0168,.0150),.0122,T2,(0,.3,.16),.02).box((-.0165,-.0760,-.0420),(.0125,.0152,.0135),.0125,T2,(0,.05,-.1),.02)
G=g.mesh((-.095,-.13,-.08),(.115,.085,.105),.002,7000)
fl=lambda q:np.stack([q[...,0],q[...,1]/(1+.16*np.clip(q[...,0]/.12,0,1.2)),q[...,2]/(1+.16*np.clip(q[...,0]/.12,0,1.2))],-1)
c=Sculpt(.004,fl)
c.ell((.0,0,-.004),(.046,.041,.035),.03,LEATH,k=.008)
for x,z,col,r in((-.026,.028,RED,-.25),(.0,.035,RED,0),(.026,.036,RED,.1)): c.box((x,0,z),(.0138,.043,.0145),.0115,col,(0,r,0),.003)
for q in(-1,1):
    for x in(-.018,.014): c.box((x,q*.041,.004),(.0155,.0125,.027),.0105,RED,(q*-.12,0,0),.003)
# the gauntlet: dark panels all round, one red panel on the back that carries the mark
c.ell((.062,0,0),(.056,.045,.036),.012,DK,k=.004)
c.box((.054,0,.037),(.044,.0335,.012),.0095,RED,k=.003)
for q in(-1,1): c.box((.054,q*.0425,.012),(.044,.0118,.0245),.0095,INK2,(q*-.22,0,0),.003)
for y in(-.0165,.0165): c.box((.054,y,-.034),(.044,.0165,.011),.0085,INK2,(0,0,0),.003)
c.ell((.109,0,.0015),(.0105,.0575,.0505),.0095,CREAM)
for x in(.045,.063):
    for q in(-1,1): c.box((x,q*.0085,.0495),(.0036,.0125,.0022),.0016,CREAM if x<.05 else GOLD,(0,0,q*.55),k=.0006)
C=c.mesh((-.05,-.085,-.07),(.135,.085,.085),.0019,3300)
open('gloves.js','w').write('// Sculpted glove and cuff meshes: positions in 1/100000 m, normals, colours, triangles (base64)\nconst GLOVES={\nhand:'+pack(G)+',\ncuff:'+pack(C)+'};\n')
