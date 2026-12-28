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
    def cap(s,a,b,r0,r1,col,k=None): s.p.append((np.array(a,float),np.array(b,float),r0,col,('c',r1),k or s.k));return s
    def cut(s,c,r): s.p[-1]=s.p[-1]+((np.array(c),r),);return s
    def tor(s,c,R,r,col,rz=0,k=None): s.p.append((np.array(c),np.array(R),r,col,('t',rot(0,0,rz)),k or s.k));return s
    def dist(s,P):
        P=s.w(P);D=[]
        for p in s.p:
            c,h,r,_,R,_k=p[:6]
            if len(p)>6:
                q=np.abs((P-c)@R)-(h-r);d=np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r;D.append(np.maximum(d,p[6][1]-np.linalg.norm(P-p[6][0],axis=-1)));continue
            if isinstance(R,tuple) and R[0]=='c':
                a,b,r1=c,h,R[1];d=b-a;t=np.clip(((P-a)@d)/(d@d),0,1);D.append(np.linalg.norm(P-a-t[...,None]*d,axis=-1)-(r+(r1-r)*t));continue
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
            V.append(v);N.append(n);C.append(np.array(col)*(.74+.26*ao)[:,None]);F.append(f+o);o+=len(v)
        V,N,C,F=map(np.concatenate,(V,N,C,F));print(len(V),len(F));return V,N,C,F
def pack(m):
    v,n,C,f=m;b=lambda a:base64.b64encode(a.tobytes()).decode()
    S=int(32000/np.abs(v).max());return '{s:%d,p:"%s",n:"%s",c:"%s",i:"%s"}'%(S,b(np.round(v*S).astype('<i2')),b(np.round(n*127).astype('i1')),b(np.clip(C,0,255).astype('u1')),b(f.astype('<u2')))

BLUE,DB,BROWN=map(H,('#2a5bd7','#1c3f9e','#8d5c34'))

own=lambda c,n:np.clip(c,1,253)+np.array([0,0,.02*n])
W=H('#ffffff')
def one(s,lo,hi,step,tris,col=None,cf=None):
    ax=[np.arange(a,c,step) for a,c in zip(lo,hi)];g=np.stack(np.meshgrid(*ax,indexing='ij'),-1);v,f,_,_=marching_cubes(s.field(g),0,spacing=(step,)*3);v=v+np.array(lo)
    v,f=fs.simplify(v.astype(np.float32),f.astype(np.int32),target_count=tris,agg=3);e=1.2e-3
    n=np.stack([s.field(v+e*np.eye(3)[i])-s.field(v-e*np.eye(3)[i]) for i in range(3)],-1);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    a=v[f];fn=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])
    if ((fn*n[f].mean(1)).sum(1)<0).mean()>.5:f=f[:,::-1]
    print(len(v),len(f));return v,n,(np.tile(W if col is None else col,(len(v),1)) if cf is None else cf(v)),f
def save(fn,name,d):
    open(fn,'w').write('// Sculpted meshes: positions, normals, colours, triangles (base64)\nconst '+name+'={\n'+',\n'.join(k+':'+pack(m) for k,m in d.items())+'};\n')
