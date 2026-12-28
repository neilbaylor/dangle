# Small modelling kit for the goalie gear: every piece is a clean closed grid, so edges and panels stay crisp.
import numpy as np, base64, re
H=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],float)
def spline(P,n,closed=False):
    # Catmull-Rom through the points, resampled to n evenly spaced points
    P=np.array(P,float);m=len(P);Q=[]
    for i in range(m if closed else m-1):
        g=(lambda k:P[k%m]) if closed else (lambda k:P[min(max(k,0),m-1)])
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        for t in np.linspace(0,1,24,endpoint=False): Q.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    Q.append(P[0] if closed else P[-1]);Q=np.array(Q);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]
    u=np.linspace(0,s[-1],n+1)[:-1] if closed else np.linspace(0,s[-1],n)
    return np.stack([np.interp(u,s,Q[:,k]) for k in range(Q.shape[1])],1)
class Mesh:
    def __init__(s): s.V=[];s.F=[];s.C=[];s.T=[];s.G=[];s.W=[];s.n=0;s.g=0;s.ink=1.   # ink: how much outline the pieces added from here on get (1 = the usual line)
    def put(s,v,f,c,tag=0):
        v=np.array(v,float);f=np.array(f,int);c=np.array(c,float)
        if c.ndim==1:c=np.tile(c,(len(v),1))
        s.V.append(v);s.F.append(f+s.n);s.C.append(c);s.T.append(np.full(len(v),tag));s.G.append(np.full(len(v),s.g));s.W.append(np.full(len(v),s.ink));s.n+=len(v);s.g+=1;return s
    def grid(s,R,c,tag=0,caps=True):
        # R: rings x points x 3, each ring closed; c: one colour or one per ring
        R=np.array(R);n,m=R.shape[:2];f=[]
        for i in range(n-1):
            for j in range(m):
                a=i*m+j;b=i*m+(j+1)%m;f+=[(a,b,a+m),(b,b+m,a+m)]
        v=R.reshape(-1,3);c=np.array(c,float)
        if c.ndim==2: c=np.repeat(c,m,0)
        else: c=np.tile(c,(len(v),1))
        if caps:
            for i,q in((0,1),(n-1,0)):
                k=len(v);v=np.r_[v,R[i].mean(0)[None]];c=np.r_[c,c[i*m][None]]
                f+=[(k,i*m+(j+1)%m,i*m+j) if q else (k,i*m+j,i*m+(j+1)%m) for j in range(m)]
        # outward facing
        a=v[np.array(f)];vol=np.einsum('ij,ij->i',a[:,0],np.cross(a[:,1],a[:,2])).sum()
        if vol<0:f=[(x,z,y) for x,y,z in f]
        return s.put(v,f,c,tag)
    def ribbon(s,path,hw,th,c,W=0,n=14,m=12,tag=0,sq=.55,end=None,closed=False,rnd=3):
        """flat band along a path (x,y). hw, th: half width and half thickness (number or f(t)); W: height of its middle (number or f(x,y,t)); sq: how square the section is"""
        e_=end if end is not None else None
        if closed: P=spline(path,n,True);t=np.linspace(0,1,n)
        else:
            Q=spline(path,160);q_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q[:,:2],axis=0),axis=1))];L=q_[-1]
            if e_ is None: e_=.8*min(hw(x) if callable(hw) else hw for x in np.linspace(0,1,9))
            e_=min(e_,L*.45);k=e_*(1-np.cos(np.linspace(0,np.pi/2,rnd+1)));mid=np.linspace(e_,L-e_,max(2,n-2*rnd))
            u=np.r_[k[:-1],mid,(L-k[:-1])[::-1]] if e_>0 else mid;P=np.stack([np.interp(u,q_,Q[:,j]) for j in range(Q.shape[1])],1);t=u/L;end=e_;n=len(P)
        P2=P[:,:2];d=np.gradient(P2,axis=0) if not closed else np.roll(P2,-1,0)-np.roll(P2,1,0);d/=np.linalg.norm(d,axis=1)[:,None];N=np.stack([-d[:,1],d[:,0]],1)
        ev=lambda q:np.array([q(x) for x in t]) if callable(q) else np.full(len(t),float(q))
        w_,h_=ev(hw),ev(th);R=[];sc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P2,axis=0),axis=1))];L=sc[-1]
        e=end if end is not None else w_.min()*.8
        A=np.arange(m)/m*2*np.pi;ca,sa=np.cos(A),np.sin(A);X=np.sign(ca)*np.abs(ca)**sq;Z=np.sign(sa)*np.abs(sa)**sq
        rows=range(n)
        for i in rows:
            q=1.
            if not closed and e>0:
                k=min(sc[i],L-sc[i])/e;q=np.sqrt(max(0,1-(1-min(k,1))**2))
            ww=w_[i]-min(e,w_[i]*.8)*(1-q);hh=h_[i]*(.45+.55*q);xy=P2[i]+N[i][None]*(X*ww)[:,None]
            z=np.array([W(a,b,t[i]) for a,b in xy]) if callable(W) else np.full(m,float(W))+(P[i,2] if P.shape[1]>2 else 0)
            R.append(np.c_[xy,z+Z*hh])
        if closed:R.append(R[0])
        return s.grid(R,c,tag,caps=not closed)
    def tube(s,path,r,c,n=14,m=6,tag=0,closed=False,up=(0,0,1.)):          # up: any direction the path never runs along (a ring pinches shut where it does)
        P=spline(path,n,closed);n=len(P);d=np.gradient(P,axis=0) if not closed else np.roll(P,-1,0)-np.roll(P,1,0);d/=np.linalg.norm(d,axis=1)[:,None];up=np.array(up,float);R=[]
        A=np.arange(m)/m*2*np.pi
        for i in range(n):
            a=np.cross(d[i],up);a/=np.linalg.norm(a)+1e-9;b=np.cross(a,d[i]);q=r(i/(n-1)) if callable(r) else r
            R.append(P[i]+q*(np.cos(A)[:,None]*a+np.sin(A)[:,None]*b))
        if closed:R.append(R[0])
        return s.grid(R,c,tag,caps=not closed)
    def done(s): s.V,s.F,s.C,s.T,s.G,s.W=map(np.concatenate,(s.V,s.F,s.C,s.T,s.G,s.W));return s
def normals(V,F,G):
    # smooth inside a piece, welded where a closed grid meets itself
    k=np.round(V*2e5).astype(np.int64);k=np.c_[k,G];_,inv=np.unique(k,axis=0,return_inverse=True);inv=inv.reshape(-1)
    a=V[F];fn=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);n=np.zeros((inv.max()+1,3))
    for j in range(3):
        e1=a[:,(j+1)%3]-a[:,j];e2=a[:,(j+2)%3]-a[:,j];an=np.arccos(np.clip((e1*e2).sum(1)/(np.linalg.norm(e1,axis=1)*np.linalg.norm(e2,axis=1)+1e-12),-1,1))
        np.add.at(n,inv[F[:,j]],fn/(np.linalg.norm(fn,axis=1)[:,None]+1e-12)*an[:,None])
    n=n[inv];return n/(np.linalg.norm(n,axis=1)[:,None]+1e-9)
def ao(V,N,F,rays=48,far=.09,seed=3,occ=None):
    # how open the surface is, by casting rays (Blender's BVH)
    import bpy
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    vv,ff=(V,F) if occ is None else occ
    T=BVHTree.FromPolygons([tuple(p) for p in vv],[tuple(int(q) for q in f) for f in ff]);r=np.random.default_rng(seed);D=r.normal(size=(rays,3));D/=np.linalg.norm(D,axis=1)[:,None];O=np.ones(len(V))
    for i,(p,n) in enumerate(zip(V,N)):
        h=0;w=0;o=Vector(p+n*.0016)
        for d in D:
            c=d@n
            if c<0:d=-d;c=-c
            w+=c;q=T.ray_cast(o,Vector(d),far)
            if q[0] is not None:h+=c*(1-.6*q[3]/far)
        O[i]=1-h/w
    return O
def clean(m):
    # drop triangles that collapsed at rounded ends
    a=m.V[m.F];k=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)>1e-9;m.F=m.F[k];u,inv=np.unique(m.F,return_inverse=True);m.F=inv.reshape(-1,3)
    for q in 'VCTGW':setattr(m,q,getattr(m,q)[u])
    return m
def pack(v,n,C,f):
    b=lambda a:base64.b64encode(a.tobytes()).decode();S=int(32000/np.abs(v).max())
    return '{s:%d,p:"%s",n:"%s",c:"%s",i:"%s"}'%(S,b(np.round(v*S).astype('<i2')),b(np.round(n*127).astype('i1')),b(np.clip(C,0,255).astype('u1')),b(f.astype('<u2')))
def store(name,txt,file='goalie.js'):
    s=open(file).read();s,k=re.subn(r'\n%s:\{[^}]*\}'%name,lambda _:'\n'+name+':'+txt,s,count=1);assert k==1,name;open(file,'w').write(s)
