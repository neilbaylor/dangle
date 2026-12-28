import math,base64
b64=lambda f:'data:image/jpeg;base64,'+base64.b64encode(open(f,'rb').read()).decode()
INK={'m':'#101a24','v':'#1d130c'}
def rg(i,st,cx=.5,cy=.5,r=.5): return f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}">'+''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o,c,a in st)+'</radialGradient>'
def lg(i,st,v=True): return f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">'+''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o,c,a in st)+'</linearGradient>'
def defs():
  d=rg('mhalo',[(0,'#ff4a36',.95),(.35,'#ff3324',.5),(.7,'#ff2a1e',.13),(1,'#ff2a1e',0)])+rg('vhalo',[(0,'#ffc76a',.95),(.32,'#ffa53a',.48),(.7,'#ff9426',.13),(1,'#ff9426',0)])
  d+=lg('mglass',[(0,'#3d0810',1),(.2,'#8c1a23',1),(.46,'#b3262d',1),(.8,'#7a141c',1),(1,'#350710',1)],False)+rg('mlit',[(0,'#fff0dc',1),(.2,'#ffb49a',1),(.5,'#ff4b38',1),(1,'#d3141d',1)],.5,.6,.72)
  d+=lg('medge',[(0,'#23030a',.75),(.16,'#23030a',0),(.84,'#23030a',0),(1,'#23030a',.75)],False)
  d+=lg('chrome',[(0,'#f7fbff',1),(.28,'#b9c7d4',1),(.5,'#5c6f82',1),(.58,'#dfe9f2',1),(1,'#7f93a6',1)])+lg('steel',[(0,'#40566c',1),(.12,'#2a3d50',1),(1,'#17232f',1)])
  d+=rg('mirror',[(0,'#ffffff',1),(.3,'#fff3dc',1),(.62,'#ffb48c',1),(1,'#e0483a',1)])+rg('back',[(0,'#a5262c',1),(.7,'#861a22',1),(1,'#6a121b',1)])
  d+=lg('band',[(0,'#fff',0),(.5,'#fff1e2',.92),(1,'#fff',0)],False)
  d+=rg('vglass',[(0,'#8a5f30',.18),(.62,'#6e4a24',.42),(.9,'#d09a52',.5),(1,'#3a2412',.75)],.5,.45,.56)+rg('vlit',[(0,'#fff0b8',.95),(.3,'#ffc863',.85),(.7,'#ee9230',.68),(1,'#b0601c',.75)],.5,.52,.6)
  d+=lg('brass',[(0,'#6b4a1c',1),(.16,'#d8ab58',1),(.34,'#fbe6ae',1),(.52,'#c79a4b',1),(.82,'#8a6128',1),(1,'#5a3c15',1)],False)+lg('brassv',[(0,'#f6dc9c',1),(.3,'#cfa252',1),(1,'#80591f',1)])
  d+=lg('wood',[(0,'#a5683a',1),(.18,'#7d4a26',1),(1,'#462511',1)])+rg('mb',[(0,'#fffbe6',1),(.35,'#ffd05a',1),(1,'#ff9a1e',1)],.4,.35,.75)+rg('vb',[(0,'#fffdf0',1),(.35,'#ffe19a',1),(1,'#f0a53a',1)],.4,.35,.75)
  d+=rg('mg',[(0,'#ffb02e',.85),(.5,'#ffb02e',.32),(1,'#ffb02e',0)])+rg('vg',[(0,'#ffb85a',.85),(.5,'#ffa840',.3),(1,'#ffa840',0)])+rg('silver',[(0,'#ffffff',1),(.25,'#dbe4ec',1),(.62,'#8b9bab',1),(.86,'#d6e0e8',1),(1,'#66788a',1)])
  d+=rg('sb',[(0,'#c5d2de',1),(1,'#5f7488',1)],.4,.32,.8)+rg('svb',[(0,'#cbb58e',1),(1,'#7a6340',1)],.4,.32,.8)
  d+=lg('bezel',[(0,'#ffffff',1),(.3,'#aebccb',1),(.52,'#4c5f72',1),(.7,'#c9d6e2',1),(1,'#6e8296',1)])
  return f'<svg width="0" height="0" style="position:absolute"><defs>{d}</defs></svg>'
def bulbs(e,x,y,gap,r=4.3,pts=None):
  s=''
  for i in range(5):
    cx,cy=pts[i] if pts else (x+i*gap,y)
    rim='url(#chrome)' if e=='m' else 'url(#brassv)'
    s+=f'<g class="b b{i}"><circle cx="{cx}" cy="{cy}" r="{r+1.9}" fill="{INK[e]}"/><circle cx="{cx}" cy="{cy}" r="{r+.9}" fill="{rim}"/><circle cx="{cx}" cy="{cy}" r="{r-.3}" fill="{"#0e1720" if e=="m" else "#22150b"}"/><circle class="sv" cx="{cx}" cy="{cy}" r="{r-.3}" fill="url(#{"sb" if e=="m" else "svb"})"/><circle class="gl" cx="{cx}" cy="{cy}" r="{r*2.15}" fill="url(#{e}g)"/><circle class="on" cx="{cx}" cy="{cy}" r="{r-.3}" fill="url(#{e}b)"/><path d="M{cx-r*.45} {cy-r*.2}a{r*.55} {r*.55} 0 0 1 {r*.4} -{r*.35}" stroke="#fff" stroke-opacity=".75" stroke-width=".9" fill="none" stroke-linecap="round"/></g>'
  return s
def num(e,x,y,size,small,sw=6.2,tiny=None,wash=False):
  f='#fff' if e=='m' else '#fff4da';t=lambda c,z='':f'<text class="{c}" x="{x}" y="{y}" font-size="{size}" {z}></text>'
  k=f'fill="{f}" stroke="{INK[e]}" stroke-width="{sw}"'
  return f'<g class="num" data-s="{size},{small},{tiny or round(small*.78)},{round((tiny or small*.78)*.76)}" data-y="{y}">{t("xo",k)}{t("xn",k)}{t("xw",'fill="#ff8f74"') if wash else ""}</g>'
def of(e,x,y): return f'<text class="xs" x="{x}" y="{y}" data-s="{14 if e=="m" else 13}" fill="{"#fff" if e=="m" else "#fff4da"}" stroke="{INK[e]}" stroke-width="4.6"></text>'
def plate(): return f'<path d="M17 74V87.5Q17 93 22.5 93H73.5Q79 93 79 87.5V74Z" fill="url(#steel)" stroke="{INK["m"]}" stroke-width="3.2" stroke-linejoin="round"/><text class="xs" x="48" y="89.2" data-s="11.5" fill="#fff" stroke="none"></text>' # the shot count, on a plate under the lamp
def brass(): return f'<rect x="24" y="57" width="97" height="37" rx="7.5" fill="url(#brassv)" stroke="{INK["v"]}" stroke-width="2.8"/><path d="M30 60.2H115" stroke="#fff3c8" stroke-opacity=".7" stroke-width="1.2" stroke-linecap="round"/><text class="xs" x="72.5" y="89.6" data-s="15.5" fill="#2b1c13" stroke="none"></text>' # one bright brass plate: five bulbs for the last five shots, the shot count under them
def halo(*a): return ''
def dome(k,x0,x1,y0,y1):       # glass beacon with a mirror turning inside it
  w=x1-x0;r=w/2;cx=(x0+x1)/2;D=f'M{x0} {y1}V{y0+r}a{r} {r} 0 0 1 {w} 0V{y1}Z';cy=y0+r+(y1-y0-r)*.42
  s=f'<clipPath id="c{k}"><path d="{D}"/></clipPath><path d="{D}" fill="url(#mglass)"/><g clip-path="url(#c{k})"><path class="xl" d="{D}" fill="url(#mlit)"/>'
  s+=f'<rect x="{cx-2.2}" y="{cy}" width="4.4" height="{y1-cy}" fill="#2a0a0f" fill-opacity=".7"/>'
  q=r*.6
  s+=f'<g class="dish" style="transform-origin:{cx}px {cy}px"><circle cx="{cx}" cy="{cy}" r="{q}" fill="url(#silver)" stroke="#2a060b" stroke-width="1.5"/><circle cx="{cx}" cy="{cy}" r="{q*.55}" fill="none" stroke="#5d6f80" stroke-opacity=".55" stroke-width=".9"/><circle class="fr" cx="{cx}" cy="{cy}" r="{q}" fill="url(#mirror)"/><circle cx="{cx}" cy="{cy}" r="{q*.2}" fill="#fffaf0" stroke="#7a2a20" stroke-width=".9"/><circle class="bk" cx="{cx}" cy="{cy}" r="{q+.4}" fill="url(#back)" stroke="#560e16" stroke-width="1.4"/></g>'
  s+=f'<g class="sw"><rect class="band" x="{cx-r*.62}" y="{y0}" width="{r*1.24}" height="{y1-y0}" fill="url(#band)" style="--w:{w*.92}px"/></g>'
  y=y0+r*.62
  while y<y1-2:
    s+=f'<path d="M{x0} {y}Q{cx} {y+r*.16} {x1} {y}" fill="none" stroke="#2a040a" stroke-opacity=".34" stroke-width="1.5"/><path d="M{x0} {y+1.5}Q{cx} {y+1.5+r*.16} {x1} {y+1.5}" fill="none" stroke="#ffd9cc" stroke-opacity=".3" stroke-width="1"/>';y+=5.4
  s+=f'<path d="{D}" fill="url(#medge)"/></g><path d="{D}" fill="none" stroke="{INK["m"]}" stroke-width="3.4" stroke-linejoin="round"/>'
  s+=f'<path d="M{x0+r*.2} {y0+r*1.1}C{x0+r*.2} {y0+r*.6} {x0+r*.42} {y0+r*.32} {x0+r*.74} {y0+r*.16}C{x0+r*.62} {y0+r*.42} {x0+r*.44} {y0+r*.62} {x0+r*.42} {y0+r*1.1}Z" fill="#fff" fill-opacity=".62"/><path d="M{x1-r*.19} {y0+r*1.0}V{y1-r*.32}" stroke="#ffd6ca" stroke-opacity=".5" stroke-width="1.7" stroke-linecap="round"/>'
  return s
def collar(x0,x1,y): return f'<rect x="{x0}" y="{y}" width="{x1-x0}" height="7.4" rx="2.4" fill="url(#chrome)" stroke="{INK["m"]}" stroke-width="2.6"/>'
def base(e,x0,x1,y,h):
  I=INK[e]
  if e=='m': return f'<rect x="{x0}" y="{y}" width="{x1-x0}" height="{h}" rx="6.5" fill="url(#steel)" stroke="{I}" stroke-width="3.2"/><path d="M{x0+6} {y+2.9}H{x1-6}" stroke="#8fb0cc" stroke-opacity=".75" stroke-width="1.3" stroke-linecap="round"/>'
  g=''.join(f'<path d="M{x0+5} {y+h*q}q{(x1-x0)*.25} {a} {(x1-x0)*.5} 0t{(x1-x0)*.5-10} 0" stroke="#2c1508" stroke-opacity=".4" stroke-width="1" fill="none"/>' for q,a in((.3,1.6),(.55,-1.8),(.8,1.3)))
  return f'<path d="M{x0+5} {y}H{x1-5}Q{x1-3} {y+4} {x1} {y+5.500}V{y+h-3}Q{x1} {y+h} {x1-3} {y+h}H{x0+3}Q{x0} {y+h} {x0} {y+h-3}V{y+5.5}Q{x0+3} {y+4} {x0+5} {y}Z" fill="url(#wood)" stroke="{I}" stroke-width="3.2" stroke-linejoin="round"/>{g}<path d="M{x0+7} {y+2.500}H{x1-7}" stroke="#e3a56c" stroke-opacity=".7" stroke-width="1.2" stroke-linecap="round"/>'
def bulb(k,cx,y0,R,yn,nw,loops=3,flip=False,H=None):   # pear bulb: round top radius R, neck half-width nw ending at yn
  cy=y0+R
  B=f'M{cx} {y0}C{cx+R*1.33} {y0} {cx+R*1.22} {cy+R*.62} {cx+R*.72} {cy+R*.95}C{cx+nw*1.35} {yn-R*.3} {cx+nw} {yn-R*.12} {cx+nw} {yn}H{cx-nw}C{cx-nw} {yn-R*.12} {cx-nw*1.35} {yn-R*.3} {cx-R*.72} {cy+R*.95}C{cx-R*1.22} {cy+R*.62} {cx-R*1.33} {y0} {cx} {y0}Z'
  # squirrel-cage filament: hairpins on a round cage, seen from the front
  n=loops*2;yt=y0+R*.42;yb=yn-R*.42;P='';xs=[]
  for i in range(n+1):
    a=-1+2*i/n;s=math.sin(a*math.pi/2);xs.append((cx+s*R*.44,cx+s*R*.74,cx+s*nw*.72))
  P=f'M{xs[0][2]:.1f} {yb+4:.1f}'
  for i,(t,m,b) in enumerate(xs):
    up=i%2==0;ym=(yt+yb)/2
    if up:
      P+=f'C{m:.1f} {ym+R*.35:.1f} {m:.1f} {ym-R*.3:.1f} {t:.1f} {yt:.1f}'
      if i<n: t2=xs[i+1][0];P+=f'Q{(t+t2)/2:.1f} {yt-R*.17:.1f} {t2:.1f} {yt:.1f}'
    else:
      P+=f'C{m:.1f} {ym-R*.3:.1f} {m:.1f} {ym+R*.35:.1f} {b:.1f} {yb:.1f}'
      if i<n: b2=xs[i+1][2];P+=f'Q{(b+b2)/2:.1f} {yb+R*.15:.1f} {b2:.1f} {yb:.1f}'
  P+=f'C{xs[-1][1]:.1f} {ym-R*.3:.1f} {xs[-1][1]:.1f} {ym+R*.35:.1f} {xs[-1][2]:.1f} {yb+4:.1f}' if n%2 else ''
  h=yn-y0;w=R*.05
  s=f'<clipPath id="c{k}"><path d="{B}"/></clipPath><path d="{B}" fill="#2a1a0e" fill-opacity=".45"/><path d="{B}" fill="url(#vglass)"/><g clip-path="url(#c{k})"><path class="xl" d="{B}" fill="url(#vlit)"/>'
  s+=f'<path d="M{cx-nw*.5} {yn}L{cx-nw*.2} {yb-R*.1}V{yt+R*.1}H{cx+nw*.2}V{yb-R*.1}L{cx+nw*.5} {yn}Z" fill="#ffe9bd" fill-opacity=".16"/>'
  s+=f'<path d="{P}" fill="none" stroke="#3a2010" stroke-opacity=".5" stroke-width="{w*1.9}" stroke-linecap="round"/><path d="{P}" fill="none" stroke="#c08a50" stroke-width="{w}" stroke-linecap="round"/>'
  s+=f'<g class="xl slow"><path d="{P}" fill="none" stroke="#ff8f1f" stroke-opacity=".55" stroke-width="{w*3}" stroke-linecap="round"/></g><g class="xl fast"><path d="{P}" fill="none" stroke="#fff1c4" stroke-width="{w*1.25}" stroke-linecap="round"/></g>'
  s+=f'<clipPath id="k{k}"><rect x="{cx-R*1.3}" y="{y0}" width="{R*2.6}" height="{h}"/></clipPath><g class="rise" clip-path="url(#k{k})" style="--r:{h}px"><g class="risein" style="--r:{h}px"><rect x="{cx-R*1.3}" y="{y0}" width="{R*2.6}" height="{h}" fill="url(#vlit)" fill-opacity=".45"/><path d="{P}" fill="none" stroke="#ffb23a" stroke-opacity=".8" stroke-width="{w*3.8}" stroke-linecap="round"/><path d="{P}" fill="none" stroke="#fffdf0" stroke-width="{w*1.7}" stroke-linecap="round"/></g></g></g>'
  s=s.replace('class="rise"',f'class="rise" clip-path="url(#c{k})"') if 0 else s
  s+=f'<path d="{B}" fill="none" stroke="{INK["v"]}" stroke-width="3.2" stroke-linejoin="round"/><path d="M{cx-2} {y0+.6}q2 -3.6 4 0" fill="#d9a65c" stroke="{INK["v"]}" stroke-width="1.6"/>'
  s+=f'<path d="M{cx-R*.86} {cy+R*.12}C{cx-R*.86} {cy-R*.42} {cx-R*.55} {cy-R*.76} {cx-R*.2} {cy-R*.82}C{cx-R*.48} {cy-R*.56} {cx-R*.62} {cy-R*.28} {cx-R*.64} {cy+R*.12}Z" fill="#fff8e6" fill-opacity=".6"/><path d="M{cx+R*.86} {cy+R*.02}C{cx+R*.84} {cy+R*.36} {cx+R*.7} {cy+R*.62} {cx+R*.52} {cy+R*.84}" stroke="#ffe3ac" stroke-opacity=".6" stroke-width="1.6" fill="none" stroke-linecap="round"/>'
  return s
def screw(cx,y,w,h,n=2):
  s=f'<rect x="{cx-w/2}" y="{y}" width="{w}" height="{h}" rx="1.8" fill="url(#brass)" stroke="{INK["v"]}" stroke-width="2.4"/>'
  for i in range(n): yy=y+(i+1)*h/(n+1);s+=f'<path d="M{cx-w/2+1.2} {yy-.6}L{cx+w/2-1.2} {yy+.6}" stroke="#4d3210" stroke-opacity=".75" stroke-width="1.2"/>'
  return s
def motes(x,y,w): return ''.join(f'<circle class="mote" style="animation-delay:{.35+i*.17}s;--dx:{(-1)**i*(3+i)}px" cx="{x+w*((i*37%100)/100-.5)}" cy="{y}" r="{1+.35*(i%3)}" fill="#ffd584"/>' for i in range(7))
A={}
S='<svg viewBox="0 0 96 82">'
A['m1']=S+halo('m',48,34,56)+dome('m1',19,77,3,57)+num('m',48,48,34,27)+plate()+collar(14,82,55)+base('m',4,92,61.5,17.500)+bulbs('m',16,70.4,16)+'</svg>'
A['m2']=S+halo('m',26,34,48)+dome('m2',4,48,3,57)+collar(1.8,50.2,55)+num('m',73,50,46,31,7,22,True)+base('m',2,94,61.5,17.5)+bulbs('m',15,70.4,16.5)+'</svg>'
# round lamp: faceted lens, ring in five parts
cx,cy=48,41;fac=''
for r0,r1,n in((0,9.5,8),(9.5,18,14),(18,26.5,20)):
  for i in range(n):
    a0=2*math.pi*(i+(r0>9)*.5)/n;a1=2*math.pi*(i+1+(r0>9)*.5)/n;am=(a0+a1)/2;p=lambda r,a:f'{cx+r*math.cos(a):.1f} {cy+r*math.sin(a):.1f}'
    k=.5-.5*math.sin(am+.7);fac+=f'<path d="M{p(r0,a0)}L{p(r1,a0)}L{p(r1,a1)}L{p(r0,a1)}Z" fill="{"#fff" if k>.5 else "#22030a"}" fill-opacity="{abs(k-.5)*.7+.05+(.09 if i%2 else 0):.2f}"/>'
def arc(r,a0,a1): 
  p=lambda a:f'{cx+r*math.sin(math.radians(a)):.2f} {cy-r*math.cos(math.radians(a)):.2f}';return f'M{p(a0)}A{r} {r} 0 0 1 {p(a1)}'
seg=''
for i in range(5):
  d=arc(32.6,-144+i*57.6+5.500,-144+(i+1)*57.6-5.5)
  seg+=f'<g class="b b{i}"><path d="{d}" stroke="#0a121a" stroke-width="7"/><path d="{d}" stroke="#1c2b39" stroke-width="4.6"/><path class="sv" d="{d}" stroke="#8499ac" stroke-width="4.6"/><path class="gl" d="{d}" stroke="#ffae2e" stroke-opacity=".35" stroke-width="10"/><path class="on" d="{d}" stroke="#ffb52e" stroke-width="4.6"/><path class="on" d="{d}" stroke="#fff3c4" stroke-width="1.7"/></g>'
A['m3']=S+halo('m',cx,cy,58)+f'<circle cx="{cx}" cy="{cy}" r="39.6" fill="{INK["m"]}"/><circle cx="{cx}" cy="{cy}" r="38" fill="url(#bezel)"/><circle cx="{cx}" cy="{cy}" r="36" fill="#16222e"/><g fill="none" stroke-linecap="round">{seg}</g><g class="comet" fill="none" stroke-linecap="round" style="transform-origin:{cx}px {cy}px">'+''.join(f'<path d="{arc(32.6,-96+q*24,-96+(q+1)*24+(0 if q==3 else 1))}" stroke="#fff" stroke-opacity="{(.18,.4,.7,1)[q]}" stroke-width="{(3.4,4,4.6,5.2)[q]}" stroke-linecap="{"round" if q==3 else "butt"}"/>' for q in range(4))+f'</g><circle cx="{cx}" cy="{cy}" r="28" fill="{INK["m"]}"/><circle cx="{cx}" cy="{cy}" r="26.500" fill="url(#mglass)"/><circle class="xl" cx="{cx}" cy="{cy}" r="26.5" fill="url(#mlit)"/>{fac}<g clip-path="url(#cm3)"><path class="comet wedge" d="M{cx} {cy}L{cx-15} {cy-34}H{cx+7}Z" fill="#fff" fill-opacity=".34" style="transform-origin:{cx}px {cy}px"/></g><clipPath id="cm3"><circle cx="{cx}" cy="{cy}" r="26.5"/></clipPath><circle class="flash" cx="{cx}" cy="{cy}" r="26.5" fill="url(#mirror)" style="transform-origin:{cx}px {cy}px"/><path d="M28 36C29 28 36 20 45 18.500C38 23 33.500 29 33 37Z" fill="#fff" fill-opacity=".55"/>'+num('m',cx,53,34,28)+'</svg>'
A['v1']=S+halo('v',48,30,54)+bulb('v1',48,3,22.5,56,8.8,4)+motes(48,40,40)+num('v',48,38.5,25,21,5.4)+screw(48,53.500,23,8.5)+base('v',4,92,61.5,17.5)+bulbs('v',16,70.6,16)+'</svg>'
A['v2']=S+halo('v',26,30,48)+bulb('v2',26,3,21,54,8.2,4)+motes(26,40,34)+screw(26,52,20,10,2)+num('v',73,50,46,31,7,22)+base('v',2,94,61.5,17.5)+bulbs('v',15,70.6,16.5)+'</svg>'
# hanging bulb: drawn standing up, then turned over
cord=lambda c,w,z='':f'<path d="M26 -120V9" stroke="{c}" stroke-width="{w}" {z}/>'
A['v3']=S.replace('<svg','<svg class="cord"')+cord(INK['v'],5)+cord('#8c5a30',2.2)+cord('#e0b070',2.2,'stroke-dasharray="1.6 2.6"')+'<g class="joint" style="transform-origin:26px 6px"><g transform="matrix(1 0 0 -1 0 82)">'+bulb('v3',26,3.5,20.5,55,8.2,4)+'</g>'+motes(26,60,30)+f'<path d="M16.5 15.5Q16.5 7.5 26 7.5T35.5 15.5V27.5H16.5Z" fill="url(#brass)" stroke="{INK["v"]}" stroke-width="2.6" stroke-linejoin="round"/><path d="M17 20.5H35M17 24H35" stroke="#4d3210" stroke-opacity=".7" stroke-width="1.2"/><path d="M35.5 17h4.5" stroke="{INK["v"]}" stroke-width="5" stroke-linecap="round"/><path d="M35.5 17h4.5" stroke="#e4bd70" stroke-width="2.4" stroke-linecap="round"/></g></svg>'+S+num('v',72,52,46,31,7,22)+brass()+bulbs('v',39.5,69,16.5,5.2)+'</svg>'

# the hanging bulb hangs in the middle with the number in front of it; small bulbs and the shots plate under it
def _v4():
  a=A['v3'];i=a.index('</svg>')+6;lamp,rest=a[:i],a[i:]
  lamp=lamp.replace('<svg class="cord"','<svg class="cord" style="transform-origin:50% -86%"',1)
  j=lamp.index('>')+1;inner=lamp[j:-6];assert inner.endswith('</g>')
  n=num('v',26,68.5,31,26,6,20) # the number rides on the bulb, so it swings with it
  lamp=lamp[:j]+'<g transform="translate(22 -13)">'+inner[:-4]+n+'</g></g></svg>'
  k=rest.index('<rect x="24" y="57"')
  return lamp+S+'<g transform="translate(-24.5 11.5)">'+rest[k:-6]+'</g></svg>'
A['v3']=_v4()
