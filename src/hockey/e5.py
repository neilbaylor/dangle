s=open('index.html').read()
def r(a,b):
    global s
    assert a in s,a
    s=s.replace(a,b,1)
r("GS=1.18","GS=1.32")
r("limb(.07,.092,RED,[[.2,.07,CREAM],[.3,.06,INK],[.4,.07,CREAM]])","limb(.066,.08,RED,[[.26,.08,CREAM],[.37,.06,INK],[.48,.08,CREAM]])")
r("V(bx+.56,.86,bz+.12)","V(bx+.6,.62,bz+.02)")
r("V(bx-.36+ox*.12,.84,bz+.12)","V(bx-.5+ox*.2,.5,bz-.1)")
r("[-.7,.1,.7],[-.85,.4,.3],[-.6,.75,0]","[-.35,-.5,.6],[-.6,-.45,.45],[-.7,-.4,.3]")
r("u=ox/.85","u=ox/.66")
r("[.5,.85,0],[.85,.5,.1]","[.3,.95,0],[.6,.8,0]")
r("S.tx+dx/w*2.9,-.95,.95),","S.tx+dx/w*2.4,-.66,.66),") if "S.tx+dx/w*2.9,-.95,.95)," in s else r("S.tx=clamp(S.tx+dx/w*2.9,-.88,.88)","S.tx=clamp(S.tx+dx/w*2.4,-.66,.66)") if "-.88,.88);S.ty" in s else r("S.tx=clamp(S.tx+dx/w*2.9,-.95,.95)","S.tx=clamp(S.tx+dx/w*2.4,-.66,.66)")
r("S.bx+=(S.ox*.55-S.bx)*(1-Math.exp(-dt*2.2))","S.bx+=(S.ox*1.05-S.bx)*(1-Math.exp(-dt*3))")
r("ArrowLeft:[-.95,0],ArrowRight:[.95,0]","ArrowLeft:[-.66,0],ArrowRight:[.66,0]")
s=s.replace("-gl.dir*.88","-gl.dir*.66").replace("S.auto?.88:-.5","S.auto?.66:-.45").replace("if(S.px<-.35)S.auto=1","if(S.px<-.35)S.auto=1")
# hand: fingers read as fingers, padded to the tips, thumb long along the top of the shaft
a=s.index(" for(let i=0;i<4;i++){const y=-.051");b=s.index(" return p}\nfunction cuff")
s=s[:a]+""" for(let i=0;i<4;i++){const y=-.051+i*.034,o=(i==0||i==3)?.006:0,A=i%2?RED:DKRED;
  p.add(box(.05,.033,.038,.016),RED,[-.044+o,y,.06],[0,-.5,0]).add(box(.034,.033,.05,.016),A,[-.066+o,y,.018]).add(box(.05,.033,.032,.015),RED,[-.042+o,y,-.024],[0,.45,0]).add(box(.036,.032,.03,.014),A,[-.006+o,y,-.032],[0,-.1,0])}
 p.add(box(.07,.05,.05,.022),RED,[.046,-.05,.004],[0,.5,.25]).add(box(.05,.056,.036,.017),RED,[.024,-.092,-.026],[0,.2,.5]).add(box(.036,.06,.034,.016),CREAM,[.002,-.128,-.03],[0,0,.3]);
"""+s[b:]
open('index.html','w').write(s)
h=open('hands.py').read().replace("(-.85,-.4,0,.4,.85)","(-.66,-.33,0,.33,.66)");open('hands.py','w').write(h)
