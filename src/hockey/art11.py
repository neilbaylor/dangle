h=open('index.html').read()
def r(a,b):
    global h
    assert a in h,a[:100]; h=h.replace(a,b,1)
# black shaft, bold graphics
r("g.addColorStop(0,'#d92f35');g.addColorStop(.72,'#d92f35');g.addColorStop(1,'#8f1d28');","g.addColorStop(0,'#1b252f');g.addColorStop(.62,'#1b252f');g.addColorStop(.63,'#d92f35');g.addColorStop(1,'#d92f35');")
r("[.585,.010,'#fff4e0'],[.6,.005,'#ffb02e']]","[.487,.012,'#fff4e0'],[.504,.006,'#ffb02e'],[.585,.010,'#fff4e0'],[.6,.005,'#ffb02e']]")
r("x.fillStyle='#fff4e0';x.fillRect(P(.345),0,P(.225),15);x.fillStyle='#1d2731';","x.fillStyle='#ffb02e';x.fillRect(P(.345),0,P(.135),17);x.fillStyle='#1b252f';")
r("i<9;i++){x.beginPath();x.moveTo(P(.36+i*.023),0)","i<5;i++){x.beginPath();x.moveTo(P(.36+i*.023),0)")
r("[[.455,'#fff4e0'],[.215,'#5b6d7e']]","[[.412,'#fff4e0'],[.215,'#5b6d7e']]")
# skates peek in, knees stay out of the way
r("bz-.33+out*.2*going","bz-.47+out*.2*going")
r("bz-.36+out*.1*going-k*(.1+lead*.1))","bz-.2+out*.1*going-k*(.26+lead*.1))")
# goalie
r("let p=(.47+force*.24)*range-same*.17-lv*.02+(S.moves.length?.09*S.moves.length:0);p=fresh?Math.max(p,.74*mix(1,.62,tight)):clamp(p,.1,.9)",
  "let p=(.36+force*.2)*range-same*.2-lv*.02+(S.moves.length?.08*S.moves.length:0);p=fresh?Math.max(p,.52*mix(1,.62,tight)):clamp(p,.06,.72)")
r("gl.bite=(kind=='D'?.86:.82)-tight*.16;gl.bt=gl.bite-mix(.32,.2,tight)","gl.bite=(kind=='D'?.82:.74)-tight*.14;gl.bt=gl.bite-mix(.27,.18,tight)")
r("back=1.7+lv*.07","back=1.95+lv*.07")
open('index.html','w').write(h)
b=open('brain.py').read().replace("g<60","g<150").replace("first/60","first/150").replace("rep/120","rep/300").replace("g<30","g<60")
open('brain.py','w').write(b)
