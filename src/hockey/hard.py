import sys
s=open('v35.html').read()
def q(a,b):
    global s
    assert a in s,a[:100]; s=s.replace(a,b,1)
P=dict(over=1.7,hb=7,hs=12,p0=.36,fr=.52,back=1.95,lv=.02,drag=0,hset=26)
for a in sys.argv[2:]:
    k,v=a.split('=');P[k]=float(v)
# reach for where the puck passes him, not where it crosses the line behind him
q("if(S.phase=='shot'&&S.shot){const lx=S.shot.b.x-gl.x,y=clamp(S.shot.b.y,.25,1.15);if(lx>.03)gl.tL=V(clamp(lx,.14,.72),y,.35)",
  "if(S.phase=='shot'&&S.shot){const s=S.shot,k=clamp((s.a.z-gl.z-.2)/(s.a.z-s.b.z),0,1),lx=mix(s.a.x,s.b.x,k)-gl.x,y=clamp(mix(s.a.y,s.b.y,Math.sin(k*1.57)),.25,1.15);if(lx>.03)gl.tL=V(clamp(lx,.14,.72),y-.05,.35)")
q("gl.dir*1.7:","gl.dir*%g:"%P['over']);q("back=1.95+lv*.07","back=%g+lv*.09"%P['back'])
q("(gl.set>0?26:gl.bite>0?7:12)","(gl.set>0?%g:gl.bite>0?%g:%g)"%(P['hset'],P['hb'],P['hs']))
q("(.36+force*.2)*range-same*.2-lv*.02","(%g+force*.2+(kind=='D'?%g:0))*range-same*.2-lv*%g"%(P['p0'],P['drag'],P['lv']))
q("Math.max(p,.52*mix","Math.max(p,(kind=='D'?.38:%g)*mix"%P['fr'])
# a drag that sells him keeps him going the wrong way, and the shot off it goes across to the open side
q("if(S.phase=='skate'&&S.dm=='drag'&&!S.sold&&gap<10&&gl.bite<=0&&S.t-S.dt0>.06){S.sold=true;","if(S.phase=='skate'&&S.dm=='drag'&&!S.sold&&gap<10&&gl.bite>0&&gl.dir==Math.sign(S.px)&&S.t-S.dt0>.06){S.sold=true;S.moves+='D';if(Math.random()<.5-gl.mem.slice(-5).filter(m=>m.includes('D')).length*.15)gl.bite=Math.max(gl.bite,.62),gl.bt=.2}\n if(S.phase=='skate'&&S.dm=='drag'&&!S.sold&&gap<10&&gl.bite<=0&&S.t-S.dt0>.06){S.sold=true;")
q("want=gl.bite>gl.bt?gl.dir*%g:"%P['over'],"want=gl.bite>gl.bt?gl.dir*(S.dm=='drag'?2.3:%g):"%P['over'])
q("const x=clamp(S.px*.72+S.vx*.05,-.8,.8)","const dg=S.dragged&&S.t-S.dt0<.85?S.hand*%g:0,x=clamp(S.px*.72+S.vx*.05+dg,-.82,.82)"%P.get('aim',.36))
# real contact: the puck's path is tested against what you see, every frame of the flight
q("const x=S.px-gl.x,y=S.py,a=Math.abs(x),d=gl.d,hit=","const x=S.px-gl.x,y=S.py,a=Math.abs(x),d=gl.d,hit=!!touch||")
q("if(S.phase=='shot'&&!s.done&&z0>=(s.pl??=Math.min(gl.z+.2,s.a.z-.05))&&S.pz<s.pl){","const touch=S.phase=='shot'&&S.pz<gl.z+1.1&&S.pz>gl.z-1.3?solid(x0,y0,z0):null;if(touch){S.px=touch.x;S.py=Math.max(.02,touch.y);S.pz=touch.z+.03}\n  if(S.phase=='shot'&&(touch||!s.done&&z0>=(s.pl??=Math.min(gl.z+.2,s.a.z-.05))&&S.pz<s.pl)){")
q("const s=S.shot,z0=S.pz;s.t+=dt;const u=","const s=S.shot,x0=S.px,y0=S.py,z0=S.pz;s.t+=dt;const u=")
q("function step(raw){","""const solids=[],RAY=new T.Raycaster();RAY.layers.enableAll();
function solid(x,y,z){if(!solids.length)G.traverse(o=>{if(o.isMesh&&o.material!==ink)solids.push(o)});G.updateMatrixWorld(true);const a=V(x,y,z),b=V(S.px,S.py,S.pz).sub(a),l=b.length();if(l<1e-4)return null;RAY.set(a,b.divideScalar(l));RAY.far=l;let n=null;for(const o of solids)if(o.visible)for(const h of RAY.intersectObject(o,false))if(!n||h.distance<n.distance)n=h;return n&&n.point}
function step(raw){""")
# ease time down for a beat as the puck gets to him, so you can see whether it beat him
q("if(S.slow>0){S.slow-=raw;S.ts=.42}else S.ts=mix(S.ts,1,1-Math.exp(-raw*9.75));","{const w=S.shot,near=S.mode=='play'&&(S.phase=='shot'&&!(w?.w>0)&&S.pz<gl.z+2.6||(S.phase=='save'||S.phase=='goal')&&S.t-S.end+2.1<.1);S.ts=mix(S.ts,near?.42:1,1-Math.exp(-raw*(near?26:7)))}")
open(sys.argv[1],'w').write(s)
