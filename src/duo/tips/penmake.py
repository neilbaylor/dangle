# the pen that writes the title (test link #title-b). Run by hand when the logo's lettering changes: python3 tips/penmake.py [picture.png]  -> tips/pen.json (read by gen.py and build.py)
# The logo is an outline, so the pen is a hidden centreline: the lettering is rasterised and thinned to a skeleton, the skeleton is walked in writing order (ROUTE, by hand),
# every pixel of the logo (letters, red and ink borders, shadow) is given the place along the pen's way where it should appear, the way is cut into short runs, and each run
# becomes a fat white stroke in an SVG mask, clipped to the pixels that belong to it, so a letter never shows before the pen gets there. Needs numpy, opencv, scikit-image.
import re,sys,json,heapq,math,numpy as np,cv2
from skimage.morphology import skeletonize
HERE=__file__.rsplit('/',1)[0]
SC=0.4;OX,OY=130,960;W,H=int(3793*SC)+1,int(1640*SC)+1 # raster: px=(unit+O)*SC
INK,RED,SHW=70,42,(12,26,75) # half-widths of the ink and red borders, and the shadow's offset and half-width (see the logo's layers)
def parse(d,n=16):
  t=re.findall(r'[A-Za-z]|-?\d+\.?\d*',d);subs=[];i=0;f=lambda k:float(t[k])
  while i<len(t):
    c=t[i]
    if c=='M': cur=[(f(i+1),f(i+2))];i+=3
    elif c=='Q':
      a,b,e=cur[-1],(f(i+1),f(i+2)),(f(i+3),f(i+4));cur+=[tuple((1-u)**2*a[j]+2*u*(1-u)*b[j]+u*u*e[j] for j in(0,1)) for u in(k/n for k in range(1,n+1))];i+=5
    elif c=='C':
      a,b,g,e=cur[-1],(f(i+1),f(i+2)),(f(i+3),f(i+4)),(f(i+5),f(i+6));cur+=[tuple((1-u)**3*a[j]+3*u*(1-u)**2*b[j]+3*u*u*(1-u)*g[j]+u**3*e[j] for j in(0,1)) for u in(k/n for k in range(1,n+1))];i+=7
    elif c in 'Zz': subs.append(np.array(cur));i+=1
    else: raise Exception(c)
  return subs
src=open('/home/claude/hockey/index.html').read()
D=re.search(r'<h1[^>]*><svg class="logo".*?<path d="([^"]+)"',src,re.S)[1]
fill=np.zeros((H,W),np.uint8);cv2.fillPoly(fill,[np.round((s+[OX,OY])*SC).astype(np.int32) for s in parse(D)],255)
sk=skeletonize(fill>0);dt=cv2.distanceTransform(fill,cv2.DIST_L2,5)
ys,xs=np.nonzero(sk);idx={(int(x),int(y)):i for i,(x,y) in enumerate(zip(xs,ys))};pts=np.stack([xs,ys],1).astype(float)
def near(p): return int(np.argmin(((pts-p)**2).sum(1)))
def walk(a,b):
  dist={a:0};prev={};q=[(0,a)]
  while q:
    d,u=heapq.heappop(q)
    if u==b: break
    if d>dist[u]: continue
    x,y=int(pts[u][0]),int(pts[u][1])
    for dx in(-1,0,1):
      for dy in(-1,0,1):
        v=idx.get((x+dx,y+dy))
        if v is None or v==u: continue
        nd=d+math.hypot(dx,dy)
        if nd<dist.get(v,1e9): dist[v]=nd;prev[v]=u;heapq.heappush(q,(nd,v))
  o=[b]
  while o[-1]!=a: o.append(prev[o[-1]])
  return o[::-1]
# the pen's way: one list per stroke (the pen lifts between them), each a run of places on the skeleton in logo units; the way between two places is the shortest along the skeleton
ROUTE=[
 [(602,-642),(261,-112),(60,-277)],                                   # D: down the stem, out to the tail
 [(261,-112),(500,-80),(870,-480),(600,-740),(240,-620),(230,-502)],  #    round the bowl to the curl
 [(1385,-385),(1150,-390),(1010,-150),(1050,-85),(1298,-130)],        # a: bowl
 [(1445,-435),(1385,-385),(1298,-130),(1466,-127),(1636,-270),(1745,-422)], #    stem, across to the n and up to its top
 [(1745,-422),(1636,-270),(1607,-60)],                                # n: down its first leg
 [(1696,-287),(1940,-363),(1972,-392)],                               #    over the shoulder
 [(1940,-363),(1880,-110),(2034,-116),(2193,-274)],                   #    down the second leg, across to the g
 [(2530,-395),(2380,-400),(2193,-274),(2186,-87),(2385,-115)],        # g: bowl
 [(2592,-437),(2530,-395),(2403,-112),(2403,-82),(2290,130),(2170,153),(2070,60)], #    stem and tail
 [(2403,-82),(2588,-127),(2736,-321),(2746,-277),(2950,-420),(3019,-606),(2982,-628),(2805,-470),(2736,-321),(2746,-277),(2746,-105),(2975,-130)], # l: up, round the loop, down, across to the e
 [(2975,-130),(3140,-282),(3145,-186),(3175,-215),(3393,-355),(3351,-402),(3160,-326),(3140,-282),(3145,-186),(3137,-105),(3351,-85),(3537,-252)], # e
 [(3351,-85),(3470,58),(3260,190),(1500,310),(150,372)],              # the line under it, back to the puck
]
strokes=[]
for st in ROUTE:
  ids=[near(np.array([(x+OX)*SC,(y+OY)*SC])) for x,y in st];path=[ids[0]]
  for a,b in zip(ids,ids[1:]): path+=walk(a,b)[1:]
  p=pts[path].copy();n=len(p);k=np.exp(-np.arange(-6,7)**2/8.);k/=k.sum() # smooth the staircase, ends held
  pp=np.pad(p,((6,6),(0,0)),mode='edge');sm=np.stack([np.convolve(pp[:,j],k,'valid') for j in(0,1)],1);strokes.append((sm,np.array([dt[int(y),int(x)] for x,y in p])))
# samples along the way: position, place along it (px), stroke, half-width of the letter there
Q=[];s=0
for k,(p,r) in enumerate(strokes):
  for i in range(len(p)):
    if i: s+=float(np.hypot(*(p[i]-p[i-1])))
    Q.append((p[i][0],p[i][1],s,k,r[i]))
  s+=1
Q=np.array(Q);TOTAL=s;print('strokes',len(strokes),'way',round(TOTAL/SC),'units')
# when each pixel should appear: a letter pixel with the pass of the pen nearest to it; a border or shadow pixel with the letter pixel nearest to it
big=1e9;S=np.full((H,W),big,np.float64)
from scipy.spatial import cKDTree
fy,fx=np.nonzero(fill>0);dd,ii=cKDTree(Q[:,:2]).query(np.stack([fx,fy],1),k=500,distance_upper_bound=60) # the nearest pass of the pen; where two passes are about as near (a crossing, a retrace), the earlier
sq=np.append(Q[:,2],big)[ii];dd=dd-np.append(Q[:,4],0)[ii];n0=np.argmin(dd,1)[:,None];d0=np.take_along_axis(dd,n0,1);s0=np.take_along_axis(sq,n0,1);S[fy,fx]=np.minimum(s0[:,0],np.where((dd<=d0+3)&(sq<s0-60),sq,big).min(1)) # nearest counted from the edge of the pen's own width there, so a fat stroke keeps its own pixels beside a thin one; an earlier pass is one at least 60 px back along the way, not just round the same bend
disc=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*int(round(r))+1,)*2)
far,lab=cv2.distanceTransformWithLabels(255-fill,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);at=np.zeros(lab.max()+1);at[lab[fill>0]]=S[fill>0];WHEN=at[lab]
from scipy.ndimage import median_filter;WHEN=median_filter(WHEN,footprint=disc(7)>0) # thin slivers that would show before or after their neighbours go with their neighbours
LOGO=(far<=INK*SC+5)|(np.roll(cv2.dilate(fill,disc(SHW[2]*SC+5)),(int(round(SHW[1]*SC)),int(round(SHW[0]*SC))),(0,1))>0) # everything the logo paints: letters, borders, shadow
# cut the way into runs: at every lift, and so that none is longer than RUN
RUN=700*SC;runs=[]
for k in range(len(strokes)):
  q=Q[Q[:,3]==k];a,b=q[0,2],q[-1,2];n=max(1,math.ceil((b-a)/RUN))
  for j in range(n): runs.append((k,a+(b-a)*j/n,a+(b-a)*(j+1)/n,j==0))
# time: the pen keeps an even pace through the word, is quicker along the line under it, and takes a short breath at each lift
WORD,LINE,LIFT=1.1,.34,.02;lw=Q[Q[:,3]==len(strokes)-1][0,2]
WARP=lambda t:t
def tm(s_,k): return float(WARP(tm0(s_,k)))
def tm0(s_,k):
  t=LIFT*k+(min(s_,lw)/lw)*WORD
  if s_>lw: u=(s_-lw)/(TOTAL-lw);t+=LINE*(1-(1-u)**1.6) # quick off the e, easing to a stop at the puck
  return t
DUR=tm(TOTAL,len(strokes)-1);print('runs',len(runs),'time',round(DUR,3))
u2=lambda x,y:(x/SC-OX,y/SC-OY)
def emit():
  global out,css,CHK,lead_tot
  out=[];css=[];CHK=np.zeros((H,W),np.float32)+big;lead_tot=0
  for n,(k,a,b,first) in enumerate(runs):
    reg=(WHEN>=a-1e-6)&(WHEN<(b if n+1<len(runs) and runs[n+1][0]==k else b+.5))&LOGO
    if not reg.any(): continue
    q=Q[Q[:,3]==k];s0=q[0,2];core=q[(q[:,2]>=a)&(q[:,2]<=b)]
    ry,rx=np.nonzero(reg);d=np.sqrt(((rx[:,None]-core[None,::3,0])**2+(ry[:,None]-core[None,::3,1])**2).min(1));R=float(d.max())+2 # fat enough to reach every pixel of its own
    lead=min(R,a-s0);pp=q[(q[:,2]>=a-lead-1e-6)&(q[:,2]<=b+1e-6)] # it starts a pen's width back, so its round tip comes into its own pixels already moving
    P=[u2(*v[0]) for v in cv2.approxPolyDP(pp[:,None,:2].astype(np.float32),.7,False)];L=sum(math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]) for i in range(1,len(P))) # a fat stroke with round joins: a few straight pieces will do
    d_='M'+' '.join('%d %d'%tuple(map(round,v)) for v in P)
    rd=(cv2.dilate(reg.astype(np.uint8),disc(3))&((WHEN<b+.5)|~LOGO)).astype(np.uint8);cs,_=cv2.findContours(rd,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE) # its pixels, and a little of those already written, so runs overlap rather than leave a seam; never any of those still to come (holes filled: cheaper, and harmless)
    cd=''.join('M'+' '.join('%d %d'%tuple(map(round,u2(*v[0]))) for v in (cv2.approxPolyDP(c,1.0,True) if cv2.contourArea(c)>40 else cv2.boxPoints(((lambda x,y,w,h:((x+w/2-.5,y+h/2-.5),(w+3,h+3),0))(*cv2.boundingRect(c))))[:,None]))+'Z' for c in cs) # (a speck: a small box round it)
    t0,t1=tm(pp[0,2],k),tm(pp[-1,2],k)
    out.append(f'<clipPath id="pc{n}"><path d="{cd}"/></clipPath><g clip-path="url(#pc{n})"><path class="pn" style="--l:{math.ceil(L)+2}px;--t:{t0:.3f}s;--d:{t1-t0:.3f}s" stroke-width="{math.ceil(2*R/SC)}" stroke-dasharray="{math.ceil(L)+2}" d="{d_}"/></g>')
    # for the check below: when this run's fat stroke first covers each of its pixels
    rdm=rd>0;ry,rx=np.nonzero(rdm);dd=((rx[:,None]-pp[None,::2,0])**2+(ry[:,None]-pp[None,::2,1])**2)<=R*R;hit=dd.any(1);firsti=dd.argmax(1)*2
    tt=np.array([tm(pp[min(i,len(pp)-1),2],k) for i in firsti]);tt[~hit]=big;CHK[ry,rx]=np.minimum(CHK[ry,rx],tt)
emit()
# no dead air: wherever nothing new would show for a moment (the pen lifting, or going back over what is written), that time is cut out
_t=CHK[LOGO&(CHK<big)];_b=.01;_c=np.bincount(np.clip((_t/_b).astype(int),0,int(DUR/_b)+2),minlength=int(DUR/_b)+3);_live=_c>.12*np.median(_c[_c>0]);_live[:1]=True
_cum=np.concatenate([[0],np.cumsum(_live*_b)])
WARP=lambda t:np.interp(t,np.arange(len(_cum))*_b,_cum)
print('cut out',round(DUR-float(WARP(DUR)),3),'s of dead air');DUR=tm(TOTAL,len(strokes)-1)
emit()
svg='<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs><mask id="pen" maskUnits="userSpaceOnUse" x="-200" y="-1000" width="4000" height="1800"><g fill="none" stroke="#fff" stroke-linecap="round" stroke-linejoin="round">'+''.join(out)+'</g></mask></defs></svg>'
# the puck is pushed along ahead of the pen's tip on the last straight run of the line, and stops where it lives
last=Q[Q[:,3]==len(strokes)-1];rest=np.array([95,372.]);kf=[]
ux=np.array([u2(x,y) for x,y in last[:,:2]]);on=np.nonzero(ux[:,0]<2900)[0][0]
for i in np.linspace(on,len(last)-1,9).astype(int):
  t=tm(last[i,2],len(strokes)-1);tip=ux[i]+[-55,0];u=(i-on)/(len(last)-1-on);off=tip-rest if i<len(last)-1 else np.zeros(2);kf.append((t,off,min(1,u*5)))
t0=kf[0][0];T1=kf[-1][0]
pk='@keyframes ppk{'+''.join(f'{(t-t0)/(T1-t0)*100:.1f}%{{transform:translate({o[0]:.0f}px,{o[1]:.0f}px);opacity:{a:.2f}}}' for t,o,a in kf)+'}'
json.dump(dict(svg=svg,pk=pk,t0=round(t0,3),d=round(T1-t0,3),dur=round(DUR,3)),open(HERE+'/pen.json','w'))
print('svg bytes',len(svg),'of which clips',sum(len(o[:o.index('</clipPath>')]) for o in out),'puck from',round(t0,3),'for',round(T1-t0,3))
# checks: every pixel of the logo is covered at the end; and how early or late each appears against where the pen is
un=LOGO&(CHK>=big);print('CHECK pixels of the logo never revealed:',int(un.sum()),'of',int(LOGO.sum()))
kq=np.clip(np.searchsorted(Q[:,2],WHEN[LOGO]),0,len(Q)-1);ideal=np.array([tm(Q[i,2],int(Q[i,3])) for i in kq]);early=ideal-CHK[LOGO];early=early[CHK[LOGO]<big]
print('CHECK revealed before the pen is due there: worst %.0f ms, 99th centile %.0f ms; later than due: worst %.0f ms'%(early.max()*1e3,np.percentile(early,99)*1e3,-early.min()*1e3))
if len(sys.argv)>1:
  im=cv2.cvtColor(fill//4+60,cv2.COLOR_GRAY2BGR);w=np.where(LOGO,WHEN/TOTAL,0);im[LOGO]=cv2.applyColorMap((w*255).astype(np.uint8),cv2.COLORMAP_TURBO)[LOGO];im=cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST)
  for k,(p,r) in enumerate(strokes):
    cv2.polylines(im,[np.round(p*2).astype(np.int32)],False,(255,255,255),1);cv2.putText(im,str(k),tuple(np.round(p[0]*2).astype(int)),cv2.FONT_HERSHEY_SIMPLEX,.7,(255,255,255),2)
  ea=np.zeros((H,W),bool);ea[LOGO]=(CHK[LOGO]<big)&(ideal-CHK[LOGO]>.1);im[cv2.resize(ea.astype(np.uint8),None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST)>0]=(255,255,255)
  im[cv2.resize(un.astype(np.uint8),None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST)>0]=(255,0,255);cv2.imwrite(sys.argv[1],im)
