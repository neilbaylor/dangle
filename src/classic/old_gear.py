# Old-school leg pad and waffle blocker. Same frame and size as sculpt_gear.py, so saves are the same.
src=open('sculpt_gear.py').read();exec(src[:src.index("def across")])
BR,DBR,TN,LT,FELT,BRASS,HOLE=map(H,('#8a5530','#5a341c','#b07a45','#c99558','#cdb68c','#c9a04a','#2a1a10'))
m=Mesh()
m.ribbon([(0,.09),(0,-.2),(0,-.5),(0,-.912)],hw,lambda t:np.interp(t,[0,.15,.75,.82,1],[.036,.05,.047,.044,.05]),BR,lambda a,b,t:S(a,b),n=26,m=16,sq=.42,end=.045,rnd=4)
def across(y,x0,x1,h,th,c,o,sl=0,n=9,end=None,sq=.5,mm=10): m.ribbon([(x0,y),((x0+x1)/2,y),(x1,y)],h,th,c,lambda a,b,t:S(a,b)+o,n=n,m=mm,sq=sq,end=end,tag=2)
for i in range(3): across(.022-.058*i,-.118,.118,.0285,.026,(TN,LT,TN)[i],.046,end=.022,sq=.8,mm=12)                    # stuffed rolls over the knee
for i,x in enumerate((-.096,-.049,0,.049,.096)):                                                                       # the long stuffed ribs down the shin
    m.ribbon([(x,-.142),(x,-.32),(x,-.5),(x*.98,-.698)],.0235,.026,(TN,BR,LT,BR,TN)[i] if 0 else (LT if i%2==0 else TN),lambda a,b,t:S(a,b)+.040,n=16,m=10,sq=.85,end=.02,tag=2)
for i,x in enumerate((-.084,-.028,.028,.084)): m.ribbon([(x,-.745),(x*.98,-.80),(x*.95,-.885)],.0265,.021,(TN,LT,LT,TN)[i],lambda a,b,t:S(a,b)+.040,n=7,m=9,sq=.85,end=.018,tag=2)
across(-.72,-.137,.137,.0125,.012,DBR,.050,end=.005)
m.ribbon([(.144,.03),(.149,-.3),(.147,-.6),(.143,-.87)],.0285,.042,BR,lambda a,b,t:Zc(b)+.020,n=20,m=12,sq=.85,end=.03)
m.ribbon([(-.137,.0),(-.142,-.4),(-.137,-.80)],.0215,.034,BR,lambda a,b,t:Zc(b)+.020,n=16,m=10,sq=.85,end=.02)
m.ribbon([(-.136,-.05),(-.138,-.21)],.03,.066,DBR,lambda a,b,t:Zc(b)-.07,n=9,m=10,sq=.6,end=.025)
m.ribbon([(0,-.12),(0,-.4),(0,-.66)],.112,.034,FELT,lambda a,b,t:Zc(b)-.05-.4*a*a,n=12,m=12,sq=.5,end=.03)
for y in(-.33,-.53,-.69):                                                                                              # leather straps, brass buckles on the outside
    m.ribbon([(-.147,y),(0,y),(.176,y)],.0145,.056,DBR,lambda a,b,t:Zc(b)-.034,n=8,m=8,sq=.4,end=.004)
    m.tube([(.183,y-.017,Zc(y)-.012),(.183,y+.017,Zc(y)-.012),(.183,y+.017,Zc(y)-.046),(.183,y-.017,Zc(y)-.046)],.0052,BRASS,n=12,m=4,closed=True)
m.tube([(-.059,-.9,.18),(-.05,-.868,.212),(-.027,-.852,.226),(0,-.849,.229),(.027,-.852,.226),(.05,-.868,.212),(.059,-.9,.18)],.0095,DBR,n=9,m=5)   # leather toe strap over the skate
m.tube([(.03,-.868,.221),(.03,-.846,.236),(.052,-.862,.224),(.052,-.884,.209)],.0045,BRASS,n=10,m=4,closed=True)                                           # its buckle
skate(m,H('#2c1d14'),H('#3d281a'),None,H('#a8a598'),True)
finish(m,'pad',.1,.42)
# blocker: a flat board faced in felt and punched like a waffle
B=lambda x,y:.062-1.9*(x-CX)**2-.32*np.maximum(y-.11,0)-.25*np.maximum(-y-.12,0)
m=Mesh();CX=-.045
m.ribbon([(CX,.228),(CX,.1),(CX,-.04),(CX,-.182)],lambda t:np.interp(t,[0,.3,1],[.118,.125,.12]),.0165,BR,lambda a,b,t:B(a,b),n=16,m=14,sq=.3,end=.022)
m.ribbon([(CX,.222),(CX,.1),(CX,-.04),(CX,-.176)],lambda t:np.interp(t,[0,.3,1],[.116,.123,.118]),.013,DBR,lambda a,b,t:B(a,b)-.024,n=10,m=10,sq=.4,end=.028)
m.ribbon([(CX,.206),(CX,.1),(CX,-.04),(CX,-.160)],lambda t:np.interp(t,[0,.3,1],[.098,.104,.100]),.0085,FELT,lambda a,b,t:B(a,b)+.0145,n=13,m=12,sq=.3,end=.014,tag=2)
m.ink=.25                                     # the punched holes are fine work: a hair of outline, so the board stays a waffle from up the ice
for j in range(8):
    for i in range(4):
        x=CX-.069+.046*i;y=-.137+.0455*j;m.ribbon([(x-.0105,y),(x,y),(x+.0105,y)],.0118,.0035,HOLE,lambda a,b,t:B(a,b)+.0218,n=4,m=6,sq=.9,end=.009,rnd=1,tag=2)
m.ink=1
hand=src[src.index("# hand: back of the hand"):src.index("finish(m,'block'")]
assert 'FING,KNUC=BLUE,DB' in hand;hand=hand.replace('FING,KNUC=BLUE,DB','FING,KNUC=TN,GOLD').replace('DB','BR').replace('[BLUE]','[BR]').replace('CREAM','LT').replace('GOLD','DBR')
exec(hand);finish(m,'block',.07,.42)
# trapper: a big brown first-baseman's mitt
s=open('sculpt_mitt.py').read();import re
cl=re.search(r"\n([A-Z,0-9]+)=map\(H,\(([^)]*)\)\)",s);print(cl[0][:200])
names=cl[1].split(',');pal=dict(BLUE='#7a4a28',GOLD='#b07a45',CREAM='#96602f',TAN='#5f3a1f',DEEP='#3a2212',LACE='#d9c08d',INK='#241a14',DB='#5a341c',DBLUE='#5a341c')
s=s.replace(cl[0],"\n"+cl[1]+"=map(H,("+','.join("'"+pal.get(n,'#8a5530')+"'" for n in names)+"))");open('old_mitt.py','w').write(s)
# player's gloves and skates
g=open('sculpt4.py').read()
for a,b in(("RED=H('#db3037')","RED=H('#a9713c')"),("DEEP=H('#64121d')","DEEP=H('#4a2a14')"),("PALM=H('#2b2f38')","PALM=H('#3a2417')"),("BLK=H('#262f3a')","BLK=H('#7a4a27')"),("BLKD=H('#0f151c')","BLKD=H('#38200f')"),("WH=H('#fff4e0')","WH=H('#ddc79a')"),("GOLD=H('#ffb02e')","GOLD=H('#d2b479')"),("H('#8a5a14')","H('#7c6234')")):
    assert a in g,a;g=g.replace(a,b)
open('old_gloves.py','w').write(g)
