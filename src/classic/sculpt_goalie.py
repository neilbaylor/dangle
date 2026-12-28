import numpy as np, base64, fast_simplification as fs
from skimage.measure import marching_cubes
H=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],float)
RED,DK,CREAM,TAN,INK,GOLD=map(H,('#d92f35','#a51f2b','#fff4e0','#c98f55','#26313c','#ffb02e'))
def rot(rx,ry,rz):
    c,s=np.cos,np.sin
    X=np.array([[1,0,0],[0,c(rx),-s(rx)],[0,s(rx),c(rx)]]);Y=np.array([[c(ry),0,s(ry)],[0,1,0],[-s(ry),0,c(ry)]]);Z=np.array([[c(rz),-s(rz),0],[s(rz),c(rz),0],[0,0,1]])
    return X@Y@Z
class Sculpt:
    def __init__(s,k=.004,warp=None): s.p=[];s.k=k;s.w=warp or (lambda q:q)
    def box(s,c,h,r,col,R=(0,0,0),k=None): s.p.append((np.array(c),np.array(h),r,col,rot(*R),k or s.k));return s
    def ell(s,c,h,r,col,k=None): s.p.append((np.array(c),np.array(h),r,col,None,k or s.k));return s
    def cut(s,c,r): s.p[-1]=s.p[-1]+((np.array(c),r),);return s
    def tor(s,c,R,r,col,rz=0,k=None): s.p.append((np.array(c),np.array(R),r,col,('t',rot(0,0,rz)),k or s.k));return s
    def dist(s,P):
        P=s.w(P);D=[]
        for p in s.p:
            c,h,r,_,R,_k=p[:6]
            if len(p)>6:
                q=np.abs((P-c)@R)-(h-r);d=np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r;D.append(np.maximum(d,p[6][1]-np.linalg.norm(P-p[6][0],axis=-1)));continue
            if isinstance(R,tuple):
                q=(P-c)@R[1];e=np.hypot(q[...,0]/h[0],q[...,1]/h[1])+1e-9;D.append(np.hypot((e-1)*np.hypot(q[...,0],q[...,1])/e,q[...,2])-r);continue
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
            deep=np.stack([q[1].field(v) for q in parts if q[0]!=col]).min(0)<-.008 if len(parts)>1 else np.zeros(len(v),bool)
            f=f[~deep[f].all(1)];u,inv=np.unique(f,return_inverse=True);v=v[u];f=inv.reshape(-1,3)
            e=8e-4;n=np.stack([t.field(v+e*np.eye(3)[i])-t.field(v-e*np.eye(3)[i]) for i in range(3)],-1);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
            a=v[f];fn=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
            if ((fn*n[f].mean(1)).sum(1)<0).mean()>.5: f=f[:,::-1]
            D=np.sort(np.stack(s.dist(v),-1),1);ao=np.clip((D[:,1]-D[:,0])/.004,0,1) if col not in(tuple(INK),tuple(CREAM)) else np.ones(len(v))
            V.append(v);N.append(n);C.append(np.array(col)*(.55+.45*ao)[:,None]);F.append(f+o);o+=len(v)
        V,N,C,F=map(np.concatenate,(V,N,C,F));print(len(V),len(F));return V,N,C,F
def pack(m):
    v,n,C,f=m;b=lambda a:base64.b64encode(a.tobytes()).decode()
    S=int(32000/np.abs(v).max());return '{s:%d,p:"%s",n:"%s",c:"%s",i:"%s"}'%(S,b(np.round(v*S).astype('<i2')),b(np.round(n*127).astype('i1')),b(np.clip(C,0,255).astype('u1')),b(f.astype('<u2')))

BLUE,DB,BROWN=map(H,('#2a5bd7','#1c3f9e','#8d5c34'))
# leg pad (left leg; mirrored for the right). y runs down from the knee
def pw(q):
    x,y,z=q[...,0],q[...,1],q[...,2];return np.stack([x,y,z+.032*np.sin(np.clip((-y-.12)/.62,0,1)*np.pi)+1.1*x*x*(z>-.2)],-1)
p=Sculpt(.006,pw)
p.box((0,-.49,.07),(.146,.33,.058),.042,CREAM,k=.012).box((0,-.08,.082),(.135,.17,.052),.046,CREAM,(.12,0,0),.02).box((0,-.81,.112),(.142,.105,.062),.05,CREAM,(-.55,0,0),.015)
p.box((-.126,-.5,.135),(.017,.33,.026),.0165,CREAM,k=.004)
p.box((-.004,-.036,.134),(.112,.01,.012),.0095,GOLD,(.1,0,0),.003)
for i in range(3): p.box((-.006,-.17-.069*i,.146),(.124,.033,.031),.029,GOLD if i==1 else BLUE,k=.003)
p.box((.134,-.43,.118),(.033,.42,.052),.032,BLUE,k=.004).box((.17,-.43,.09),(.011,.38,.04),.0105,DB)
for y,h,c in((-.425,.04,BLUE),(-.525,.024,GOLD),(-.62,.04,BLUE)): p.box((.006,y,.134),(.128,h,.02),.015,c,(0,0,.42),.003)
p.box((-.004,-.775,.186),(.108,.03,.026),.022,BLUE,(-.55,0,0)).box((0,-.86,.165),(.1,.02,.03),.018,INK,(-.55,0,0))
p.box((-.135,-.13,.02),(.028,.09,.085),.024,DB).box((0,-.4,-.0),(.115,.26,.045),.036,DB)
for y in(-.32,-.52,-.7): p.box((0,y,-.01),(.135,.014,.05),.012,INK)
Pd=p.mesh((-.2,-.98,-.1),(.22,.14,.27),.0045,5600)
# catching glove
t=Sculpt(.004)
t.box((0,.05,0),(.112,.132,.05),.048,CREAM,(0,0,.25)).cut((.018,.066,.098),.088)
t.box((0,.05,.0015),(.106,.126,.047),.045,TAN,(0,0,.25)).cut((.018,.066,.098),.082)
t.tor((.004,.052,.037),(.101,.121),.0165,BLUE,.25)
t.box((.02,.06,.012),(.032,.04,.006),.005,BROWN)
t.box((-.108,.055,.03),(.03,.088,.04),.028,BLUE,(0,0,.16),.006).box((-.112,.055,.066),(.012,.06,.008),.007,GOLD,(0,0,.16))
t.box((-.05,.186,.036),(.056,.038,.009),.008,TAN,(0,0,-.12))
for i in range(4): t.box((-.088+i*.026,.19-i*.003,.042),(.0045,.036,.0085),.0042,CREAM,(0,0,-.12))
for i in range(2): t.box((-.05,.172+i*.026,.044),(.055,.004,.0085),.0038,CREAM,(0,0,-.12))
for i in range(4): t.box((.045+i*.024,.178-i*i*.009-i*.012,.0),(.0155,.036,.03),.014,BLUE if i%2 else DB,(0,0,-.2-i*.24),.003)
t.box((-.02,-.105,.0),(.098,.062,.046),.042,BLUE,(0,0,.1),.008).box((-.026,-.076,.006),(.104,.012,.044),.0115,GOLD,(0,0,.1)).box((-.014,-.16,0),(.103,.011,.045),.0105,CREAM,(0,0,.1))
Tr=t.mesh((-.19,-.2,-.08),(.19,.27,.13),.0027,5200)
# blocker
bw=lambda q:np.stack([q[...,0],q[...,1],q[...,2]+2.2*q[...,0]**2+.35*np.maximum(q[...,1]-.12,0)],-1)
b=Sculpt(.004,bw)
b.box((0,.03,.058),(.125,.2,.021),.019,CREAM,k=.003).box((0,.03,.038),(.121,.196,.016),.014,DB)
b.box((-.08,.03,.077),(.026,.17,.017),.012,BLUE).box((.034,.135,.077),(.064,.025,.016),.012,GOLD,(0,0,.4)).box((.034,.06,.077),(.064,.035,.016),.012,BLUE,(0,0,.4)).box((.03,-.09,.077),(.056,.028,.016),.012,BLUE,(0,0,0))
b.box((0,-.03,0),(.055,.06,.045),.03,DB,k=.008)
for i in range(4): b.box((.062,-.075+i*.03,.004),(.022,.0145,.034),.0135,BLUE,(0,.3,0),.003)
b.box((0,-.13,.0),(.062,.05,.045),.03,BLUE,k=.01).box((0,-.175,0),(.066,.01,.049),.0095,CREAM)
Bl=b.mesh((-.16,-.22,-.08),(.16,.27,.12),.0028,3600)
open('goalie.js','w').write('// Sculpted goalie equipment, same format as gloves.js\nconst GOALIE={\npad:'+pack(Pd)+',\nmitt:'+pack(Tr)+',\nblock:'+pack(Bl)+'};\n')
