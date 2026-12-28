# Glove paint (glove15). The fist's three colour bytes do not hold a colour: they hold what the page's glove paint (fine[1] in index.html) needs to draw crisp edges at any distance:
#   red   = shade (0 deep in a crease .. 1 open)
#   green = leather field: above half on the inside of the hand (whatever touches the stick: the palm, the underside of each finger to its tip, the underside of the thumb), half exactly on its edge
#   blue  = SEAMS=1: a checkerboard that crosses half on every seam between two pads; on the plain glove (SEAMS=0) the back's panels: above half in the dark gussets between the finger rolls (if any)
# and one more byte per point (w, read by the page into aW): thumb field, above half on the thumb from its first joint out.
# All are signed distances, 10 mm from 0 to 1, blended softly from part to part so that every edge is one smooth line. Colour bytes are written so that the page reads the plain number.
import base64 as _b64
LIP=.013;TROOT=.004
GUS=.0024   # half the width of a gusset (m)
def _enc(x): x=np.clip(x,0,1);return 255*np.where(x<=.0031308,x*12.92,1.055*x**(1/2.4)-.055)
def _lin(c): c=c/255;return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def packw(m,w): return pack(m)[:-1]+',w:"%s"}'%_b64.b64encode(np.clip(np.round(w),0,255).astype('u1').tobytes()).decode()
def _ss(x,a,b): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def _near(P,Q):       # nearest point on a polyline, and how far along it (in segments)
    best=np.full(len(P),9.);q=np.zeros_like(P)
    for k in range(len(Q)-1):
        a,b=np.array(Q[k]),np.array(Q[k+1]);d=b-a;t=np.clip(((P-a)@d)/(d@d),0,1);c=a+t[:,None]*d;e=np.linalg.norm(P-c,axis=1);m=e<best;q[m]=c[m];best[m]=e[m]
    return q
def _inside(vF,qF,t0): # how far a point lies to the shaft's side of its finger's own middle line (m), less t0
    e=vF-qF;inw=np.stack([-qF[:,0],0*qF[:,0],-qF[:,2]],1);inw/=np.linalg.norm(inw,axis=1,keepdims=True)+1e-9;return (e*inw).sum(1)-t0
def _smooth(f,t,n=4,k=.6):   # the field evened out over the mesh, so its edge is one smooth line and not a string of triangle corners
    N=len(f);e=np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]];e=np.r_[e,e[:,::-1]];c=np.bincount(e[:,0],minlength=N)+1e-9
    for _ in range(n): f=f*(1-k)+k*np.bincount(e[:,0],weights=f[e[:,1]],minlength=N)/c
    return f
def paint(v,n,F,sh,t):
    global THUMBW
    F=np.stack(F,0);N=len(v);R=.010   # 0-3 fingers, 4 thumb, 5-8 rolls on the back, 9 heel
    vF=toF(v);a=(np.degrees(np.arctan2(vF[:,2],vF[:,0]))-97)%360;a=np.where(a>300,a-360,a);rr=np.hypot(vF[:,0],vF[:,2])
    lit=np.clip(sh*1.12-.08,0,1);old=_lin(DEEP+(RED-DEEP)*lit[:,None])[:,0];d0,d1=_lin(DEEP)[0],_lin(RED)[0];shade=(old-d0)/(d1-d0)
    shade=shade*(.32+.68*_ss(rr,BORE,BORE+.011))   # a contact shade on whatever lies beside the shaft
    # leather: each part says how far inside the hand a point is; the parts' answers are blended softly where parts meet
    sub=[]
    for i in range(4):
        y,r,m=FG[i];c=RH+r-.0012;J=[pol(c/np.cos(38*rad),97),pol(c/np.cos(39*rad),97+80*m),pol(c/np.cos(31*rad),97+146*m),pol(c*1.02,97+202*m)]
        sub.append(_inside(vF,_near(vF,[(p,y*(1.0-.02*j),q) for j,(p,q) in enumerate(J)]),.15*r))
    T_=[np.array(p) for p,_ in THUMB];sub.append(_inside(vF,toF(_near(v,T_)),.004))
    sub+=[np.full(N,-.004)]*4
    sub.append((np.maximum(-n[:,2],-n[:,0]*.8)-.2)*.015)
    parts=list(F)
    if FILL: parts.append(palm(v));sub.append(np.full(N,.004))
    P_=np.stack(parts,0);w=np.exp(-(P_-P_.min(0))/.0012);leather=(w*np.clip(np.stack(sub,0),-.005,.005)).sum(0)/w.sum(0)
    leather=_smooth(np.maximum(leather,BORE+LIP-rr),t)   # and the leather turns in round the shaft: whatever lies within LIP of the bore is leather
    # seams between pads
    dig=np.stack([np.minimum(F[i],F[5+i]) for i in range(4)]+[F[4]],0);o=np.sort(dig,0);gap=(o[1]-o[0])*.5;who=np.argmin(dig,0)
    if SEAMS:
        sg=np.where(who==4,-1.,np.where(who%2==0,1.,-1.));along=np.full(N,9.);seg=np.ones(N)
        for i in range(4):
            y,r,m=FG[i];k=pol((RH+r)/np.cos(38*rad),97);A=toW((k[0],y,k[1]-.0002));B=np.array((.082,y*.80,.0225));d=B-A;L=np.sqrt(d@d);t=((v-A)@d)/(d@d)
            ro=(who==i)&(F[5+i]<F[i]);fi=(who==i)&~ro
            along[ro]=np.minimum.reduce([np.abs(t-RB[0]),np.abs(t-RB[1]),np.abs(t)])[ro]*L;seg[ro]=np.where(t<RB[0],1.,np.where(t<RB[1],-1.,1.))[ro]
            arc=np.minimum.reduce([np.abs(a),np.abs(a-80*m),np.abs(a-146*m)])*np.pi/180*rr;along[fi]=arc[fi];seg[fi]=np.where(a<80*m,-1.,np.where(a<146*m,1.,-1.))[fi]
        pads=sg*seg*np.minimum(gap,along)
    else:
        # the plain glove's back (BACK): above half where the dark second colour goes: the gussets, the valleys between the finger rolls and beside the thumb
        pads=_smooth(np.clip(GUS-gap,0,R*.5),t,2) if GUSSET else np.zeros(N)
    d=T_[2]-T_[1];u=((v-T_[1])@d)/np.sqrt(d@d);thumb=_smooth(np.minimum(np.delete(F[:9],4,0).min(0)-F[4],F[9]-F[4]+TROOT),t,3)   # dark from where the thumb leaves the heel of the hand to its tip
    THUMBW=255*np.clip(.5+thumb/R,0,1)
    return np.stack([_enc(shade),_enc(.5+leather/R),_enc(.5+pads/R)],1)
