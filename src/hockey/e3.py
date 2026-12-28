s=open('index.html').read()
def r(a,b):
    global s
    assert a in s,a[:80]
    s=s.replace(a,b,1)
a=s.index("function glove(){");b=s.index("const sleeve=()=>")
s=s[:a]+"""// Glove space: y runs up the shaft, x runs back to the wrist, z is the back of the hand. Thumb sits on the blade side (-y).
function glove(){const p=new Part();
 p.add(box(.115,.12,.06,.028),TAN,[.022,0,.03]);for(const s of[-1,1])p.add(box(.12,.034,.05,.02),s>0?RED:DKRED,[.026,s*.058,.052]);
 p.add(box(.046,.14,.042,.02),RED,[.078,0,.075],[0,.1,0]).add(box(.04,.142,.044,.02),CREAM,[.036,0,.082]).add(box(.044,.14,.042,.02),RED,[-.006,0,.08],[0,-.15,0]);
 for(let i=0;i<4;i++){const y=-.051+i*.034,o=(i==0||i==3)?.006:0; // fingers wrap right round the shaft
  p.add(box(.05,.033,.038,.016),RED,[-.046+o,y,.062],[0,-.5,0]).add(box(.034,.033,.05,.016),i%2?RED:DKRED,[-.07+o,y,.018]).add(box(.046,.033,.034,.016),i%2?DKRED:RED,[-.047+o,y,-.026],[0,.5,0]).add(box(.034,.031,.032,.015),TAN,[-.01+o,y,-.036],[0,-.15,0])}
 // thumb crosses the palm side, over the shaft, beside the index finger
 p.add(box(.07,.042,.046,.02),RED,[.046,-.074,.006],[0,.5,.2]).add(box(.062,.04,.036,.017),CREAM,[.006,-.09,-.034],[0,.15,.06]).add(box(.034,.038,.034,.016),RED,[-.034,-.092,-.034],[0,-.2,0]);
 return p}
function cuff(){const p=new Part(),fl=k=>(x,y,z)=>{const t=1+k*(x+.05)/.1;return[x,y*t,z*t]};
 p.add(ball(.056,16,12),RED,[.005,0,0],[0,0,0],[1,1.12,.86]).add(box(.1,.122,.096,.03,fl(.24)),RED,[.06,0,0]).add(box(.03,.162,.132,.014),CREAM,[.102,0,0]).add(box(.028,.168,.138,.013),DKRED,[.128,0,0]);
 p.add(box(.05,.07,.01,.005),INK,[.056,0,.057],[0,-.13,0]).add(box(.036,.012,.012,.004),GOLD,[.056,.014,.061],[0,-.13,0]).add(box(.036,.012,.012,.004),GOLD,[.056,-.014,.061],[0,-.13,0]);return p}
const held=p=>{const g=p.build();g.matrixAutoUpdate=false;gear.add(g);return g};
const gTop={h:held(glove()),c:held(cuff())},gLow={h:held(glove()),c:held(cuff())};
"""+s[b:]
a=s.index("function setGlove(");b=s.index("let stride=0;")
s=s[:a]+"""// side: +1 right hand, -1 left hand. That sign decides which way the wrist lies, so each glove is always the correct hand.
const GS=1.18,put=(g,x,y,z,o)=>{mx.makeBasis(x,y,z).scale(V(GS,GS,GS)).setPosition(o);g.matrix.copy(mx);g.matrixWorldNeedsUpdate=true};
function setGlove(g,sl,at,shaft,back,side,elbow){const b=back.clone().addScaledVector(shaft,-back.dot(shaft)).normalize(),w=shaft.clone().cross(b).multiplyScalar(side);
 put(g.h,w,shaft,b,at);const j=V(.088,0,.036).applyMatrix4(g.h.matrix),x=elbow.clone().sub(j).normalize().multiplyScalar(1.5).add(w).normalize(),z=b.clone().addScaledVector(x,-b.dot(x)).normalize();
 put(g.c,x,z.clone().cross(x).multiplyScalar(side),z,j);stretch(sl,j.clone().addScaledVector(x,.13*GS),elbow)}
const lerp3=(t,a,b,c)=>{t=clamp(t,-1,1);return t<0?V(...b).lerp(V(...a),-t):V(...b).lerp(V(...c),t)};
"""+s[b:]
a=s.index(" const eye=V(bx,1.66,bz)");b=s.index(" // skates\n")
s=s[:a]+""" const a=heel.clone().addScaledVector(dir,L-.1),b=heel.clone().addScaledVector(dir,L-.5-oy*.1),u=ox/.85;
 setGlove(gTop,sTop,a,dir,lerp3(u,[0,1,.1],[.75,.6,-.1],[.6,-.1,.6]),1,V(bx+.5-ox*.06,1.02,bz+.02));
 setGlove(gLow,sLow,b,dir,lerp3(u,[-.35,-.6,.5],[-.75,-.45,.4],[-.8,-.45,-.2]),-1,V(bx-.42+ox*.12,.98,bz-.02));
"""+s[b:]
open('index.html','w').write(s)
