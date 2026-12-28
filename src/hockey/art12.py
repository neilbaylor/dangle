import re
h=open('index.html').read()
def r(a,b,n=1):
    global h
    assert a in h,a[:110]; h=h.replace(a,b,n)
r("function dangle(dt){","""// a spring that builds up speed and settles without overshoot: nothing on screen starts moving at full speed
function sp(o,k,to,w,dt){const n='_'+k,v=o[n]||0,d=o[k]-to,m=(v+w*d)*dt,e=Math.exp(-w*dt);o[k]=to+(d+m)*e;o[n]=(v-w*m)*e;return o[k]}
function dangle(dt){""")
r("S.td+=((S.dm=='drag'?1:0)-S.td)*E(S.dm=='drag'?17:8);","sp(S,'td',S.dm=='drag'?1:0,S.dm=='drag'?27:15,dt);")
# post-shot
r("S.bx+=((S.stopX||S.veer*1.6)-S.bx)*ease(S.sk0?3.4:1.5)*(S.v>.3?1:0);","if(S.v>.3||Math.abs(S._bx||0)>.02)sp(S,'bx',S.v>.3?S.stopX||S.veer*1.6:S.bx+(S._bx||0)*.12,S.v>.3?S.sk0?5.2:2.6:9,dt);")
r("S.by+=((sq?clamp(S.ya||0,-1.25,1.25)*.9+S.veer*.1:0)-S.by)*ease(sq?12:4);S.br+=((on?1:0)-S.br)*ease(on?16:3.2);","sp(S,'by',sq?clamp(S.ya||0,-1.25,1.25)*.9+S.veer*.1:0,sq?15:7,dt);sp(S,'br',on?1:0,on?17:5.5,dt);")
r("S.skid+=((on?1:sq?.86:0)-S.skid)*ease(on?17:3);","sp(S,'skid',on?1:sq?.86:0,on?19:6,dt);")
# visuals for hands and blade
r("function poseGear(dt){const h=S.hand;","""function poseGear(dt){const h=S.hand,sk=S.phase=='skate',p_=S.px-S.bx;
 if(S.vrun!=S.run){S.vrun=S.run;S.vo=S.ox-p_;S.vs=S.side;S.vy=S.oy;S.go=1;S._vo=S._vs=S._vy=S._go=0}
 if(dt>0){if(sk){sp(S,'vo',S.ox-p_,52,dt);S.gx=p_+S.vo;sp(S,'vy',S.oy,30,dt)}sp(S,'vs',S.side,46,dt);sp(S,'go',S.mode=='play'?(sk?1:S.v>.5&&!S.sk0?.25:0):0,11,dt)}
 """)
r("let ox=mix(S.ox,S.px-S.bx,skating?S.td:0)*h,oy=mix(S.oy,S.pf,skating?S.td:0),","if(skating){S.fx=mix(S.gx??S.ox,p_,S.td);S.fy=mix(S.vy,S.pf,S.td)}let ox=S.fx*h,oy=S.fy,")
r("const side=S.side*h,","const side=S.vs*h,")
r("const going=S.mode=='play'?(skating?1:S.v>.5&&!S.sk0?.25:0):0;","const going=S.go;")
r("if(going==1&&p>.93","if(going>.95&&p>.93")
# camera focus
r("foc=S.foc=live?mix(S.foc,1,ez(10.5)):0","foc=live?sp(S,'foc',1,14,S.dt||.0167):(S._foc=0,S.foc=0)")
# goalie body: smooth copies of the decisions
r("const d=gl.d,q=gl.reach,b=","const VG=gl.vis??={d:0,reach:0,kick:0,push:0,hunch:0,sad:0,yay:0,lean:0},dt_=Math.min(S.dt||0,.05);if(gl.vrun!=S.run||S.mode=='goalie'){gl.vrun=S.run;for(const k in VG)delete VG['_'+k];for(const k of['d','reach','kick','push','hunch','sad','yay'])VG[k]=gl[k];VG.lean=0}else if(dt_>0){sp(VG,'d',gl.d,34,dt_);sp(VG,'reach',gl.reach,26,dt_);sp(VG,'kick',gl.kick,30,dt_);sp(VG,'push',gl.push,26,dt_);sp(VG,'hunch',gl.hunch,17,dt_);sp(VG,'sad',gl.sad,12,dt_);sp(VG,'yay',gl.yay,14,dt_)}\n const d=VG.d,q=VG.reach,b=")
i=h.index("const d=VG.d,q=VG.reach,b=");j=h.index("// ---------- puck trail",i);seg=h[i:j]
for k in('push','kick','hunch','sad','yay'): seg=re.sub(r'gl\.'+k+r'\b','VG.'+k,seg)
h=h[:i]+seg+h[j:]
# clean start every shot
r("function reset(){S.wait=false;","function reset(){for(const o of[S,gl])for(const k in o)if(k[0]=='_')delete o[k];S.wait=false;")
open('index.html','w').write(h)
