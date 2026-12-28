s=open('index.html').read()
def r(a,b):
    global s
    assert s.count(a)>=1,a[:70]
    s=s.replace(a,b,1)
r("const L=1.56","const L=1.5")
r("V(bx+.3+ox*.5,.98+bob,bz-.5-oy*.45)","V(bx+.27-ox*.24,.76+bob,bz-.62-oy*.6)")
r("L-.56-oy*.1","L-.5-oy*.1")
r("V(bx+.47+ox*.12,.93,bz+.06),eye)","V(bx+.45-ox*.1,.8,bz+.1),eye)");r("V(bx-.36+ox*.22,.88,bz+.02),eye)","V(bx-.34+ox*.16,.74,bz+.05),eye)")
r("stands.add(strip(6.8,16,10.8,9,flat(INK)));","stands.add(strip(6.8,16,10.8,9,flat(INK)));{const m=new T.Mesh(new T.SphereGeometry(60,12,8),flat(INK));m.renderOrder=-9;stands.add(m)}")
r(".add(tube([[-.05,.66,.19],[0,.56,.222],[.05,.66,.19]],.009,10),BLUE)","")
r("p.add(box(.022,.17,.16,.01),BLUE,[s*.143,.13,.0],[0,0,s*-.12]);p.add(box(.03,.05,.17,.012),GOLD,[s*.142,.18,0],[.3,0,s*-.25]);","p.add(ball(.09,16,12),BLUE,[s*.115,.14,-.01],[0,0,0],[.52,1.15,1.1]);p.add(ball(.045,14,10),GOLD,[s*.15,.145,0],[0,0,0],[.42,1,1]);")
r("add(ball(.021),'#fff',[-.045,.15,.158],[0,0,0],[1.2,.75,.6]).add(ball(.021),'#fff',[.045,.15,.158],[0,0,0],[1.2,.75,.6]).add(ball(.01),INK,[-.043,.147,.171]).add(ball(.01),INK,[.043,.147,.171])","add(ball(.03),'#fff',[-.044,.142,.155],[0,0,0],[1.1,.85,.6]).add(ball(.03),'#fff',[.044,.142,.155],[0,0,0],[1.1,.85,.6]).add(ball(.0135),INK,[-.04,.138,.17]).add(ball(.0135),INK,[.04,.138,.17])")
r("for(const y of[.075,.12,.175])","for(const y of[.07,.103,.187])")
r("else if(g>3.1){S.tx=.95;S.ty=.1}else if(g>1.55){S.tx=-.95;S.ty=-.05}else shoot(.55)}","else if(gl.bite>0){S.tx=-gl.dir*.88;S.ty=-.05;if((S.px-gl.x)*-gl.dir>1.0)shoot(.8)}else if(g>2.6){S.tx=S.auto?.88:-.5;S.ty=.1;if(S.px<-.35)S.auto=1}else shoot(.55)}")
r("(cam.aspect<.8?1.3:1)","(cam.aspect<.8?(g?1.3:1.6):1)");r("V(S.bx,.4,S.bz-1.1)","V(S.bx+.04*S.hand,.38,S.bz-1.12)")
r("$('msg').remove();","$('msg').remove();")
open('index.html','w').write(s)
