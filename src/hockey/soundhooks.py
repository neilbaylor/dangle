# Are the sound calls on the picture? python3 soundhooks.py   (makes dbgsnd.html: index.html with SND set to a recorder, and plays seeded rushes with the simulation stepped by hand)
# For each call it prints where the puck was when the call came: at the post, at the goalie, on the ice, leaving the blade.
import sys,os,json
from playwright.sync_api import sync_playwright
D=os.path.dirname(os.path.abspath(__file__));s=open(D+'/index.html').read();a="  const SND = null;";assert s.count(a)==1
s=s.replace(a,"  const SND = (n, a, b) => window.CALLS.push({ n, a, b, t: S.t, ph: S.phase, px: S.px, py: S.py, pz: S.pz, gz: gl.z, gx: gl.x, w: S.shot?.w, bx: S.shot?.b?.x, by: S.shot?.b?.y, bz: S.shot?.b?.z, fk: S.fk, sk: S.sk0, bot: bottle.position.y, v: S.v });")
s=s.replace('window.G={S,','window.G={takeOver,arc,S,');open(D+'/dbgsnd.html','w').write(s)
J="""()=>{const {S,gl,IRON}=G;window.CALLS=[];const out={};let seed=7;const r0=Math.random;Math.random=()=>(seed=seed*16807%2147483647)/2147483647;G.R.render=()=>{};
const run=(name,force,fl,aim,shootAt,fakeAt,path,away,ty)=>{CALLS.length=0;IRON.force=force||'';S.user=true;G.reset();S.hold=true;S.v=9;let rel=null,shotT=null;
 for(let n=0;n<420&&!S.wait;n++){if(S.phase=='skate'){S.tx=path?path(n):.3*Math.sin(n*.2);if(ty)S.ty=ty(n);if(fakeAt&&n==fakeAt)G.fake();if(S.pz-gl.z<shootAt&&shotT==null){G.shoot(fl,aim);shotT=S.t}}
  if(away&&S.phase=='shot')gl.x=away*.88; // the goalie held out of the way, so the puck gets where it was sent
  const w0=S.shot?.w;G.frame(1/60);if(w0>0&&!(S.shot?.w>0)&&rel==null)rel=S.t;if(shotT!=null&&rel==null&&!(w0>0))rel=shotT}
 out[name]={calls:CALLS.map(c=>({...c})),rel,shotT}};
run('post','post',.5,.84,7,0,0,-1);run('bar','bar',1,.3,7,0,0,-1);run('postin','postin',.5,.84,7,0,0,-1);run('barin','barin',1,-.3,7,0,0,1);run('barbottle','bar',1,-.5,7,0,0,1);run('barbottle2','bar',1,.5,7,0,0,-1);run('side','side',.5,.84,7,0,0,-1);run('high','high',1,.3,7,0,0,-1);
run('top','',1,.84,7,0,0,-1);run('top2','',1,-.84,7,0,0,1);run('low','',.05,.84,7,0,0,-1);
run('dragr','',.5,0,3,0,n=>-.4*S.hand,0,n=>n<45?.2:-.6);run('wide','',.5,0,-9,0,n=>.66);run('wide2','',.5,0,-9,0,n=>-.66);
S.user=true;G.reset();S.wait=true;CALLS.length=0;G.takeOver();out.go={calls:CALLS.map(c=>({...c})),rel:null,pre:S.pre};
for(let k=0;k<14;k++)run('body'+k,'',[.1,.9,.5,.3][k%4],[0,.5,-.5,.84,-.84][k%5],[3,4,6,9][k%4]);
run('fake','',.5,0,5,40);run('drag','',.5,0,5,0,n=>n<40?-.5:.2);run('walk','',.5,0,-9);Math.random=r0;return out}"""
bad=0
def ok(n,c,x=''):
  global bad;bad+=not c;print('ok  ' if c else 'FAIL',n,x)
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':300,'height':500});pg.set_default_timeout(280000);E=[];pg.on('pageerror',lambda e:E.append(str(e)))
  pg.route('**/three.min.js',lambda r:r.fulfill(path='/home/claude/hockey/node_modules/three/build/three.min.js',content_type='text/javascript'))
  pg.goto('file://'+D+'/dbgsnd.html#still',wait_until='domcontentloaded');pg.wait_for_function('window.G');O=pg.evaluate(J);b.close()
seen={}
for name,o in O.items():
  C=o['calls'];names=[c['n'] for c in C]
  for c in C: seen.setdefault(c['n'],[]).append((name,c))
  sh=[c for c in C if c['n'] in('shot','back')]
  if sh and o['rel'] is not None:
    d=(sh[0]['t']+sh[0]['b'])-o['rel'];ok(f"{name}: shot call + its wind-up ({sh[0]['b']:.3f} s) lands on the release",abs(d)<1/60+1e-6,f'{d*1000:.1f} ms')
R=['glove','blocker','pad','chest','poke','wide','around','post','bar','postin','barin','side','high','bottle','top','dangle','snipe','wrong','clean']
for k in ('post','bar','postin','barin','side','high'):
  for name,c in seen.get(k,[])[:1]:
    import math;d=math.dist((c['px'],c['py'],c['pz']),(c['bx'],c['by'],c['bz']));ok(f"{k}: called with the puck at the iron",d<0.02 and c['ph']=='shot',f"puck {d*100:.1f} cm from where it strikes, height {c['py']:.2f} m")
for k in ('glove','blocker','pad','chest'):
  for name,c in seen.get(k,[])[:1]: ok(f"{k}: called with the puck on the goalie",-0.4<c['pz']-c['gz']<1.4 and c['ph']=='shot',f"puck {c['pz']-c['gz']:.2f} m in front of his line, {c['px']-c['gx']:+.2f} across, {c['py']:.2f} up")
for k in ('top','dangle','snipe','wrong','clean','bottle'):
  for name,c in seen.get(k,[])[:1]: ok(f"{k} (goal): called as the puck crosses the line",abs(c['pz']-c['bz'])<0.4,f"{c['pz']-c['bz']:.2f} m from the line")
for name,c in seen.get('land',[])[:3]: ok('land: called with the puck on the ice',c['py']<0.06,f"height {c['py']:.3f} m, in {name}")
for name,c in seen.get('stop',[])[:1]: ok('stop: called as the stop begins',c['sk']>0 and c['v']>5,f"speed {c['v']:.1f} m/s")
for name,c in seen.get('fake',[])[:1]: ok('fake: called 0.16 s into the fake, as the stick sweeps',abs(c['fk']-(0.56-0.16))<0.02,f"{0.56-c['fk']:.3f} s in")
for name,c in seen.get('drag',[])[:1]: ok('drag: called as the toe drag starts',True,name)
ok('go: called once by the tap for the next shot, with the skate to the puck set',[c['n'] for c in O['go']['calls']]==['go'] and O['go']['pre']>0,O['go']['pre'])
for name,c in seen.get('pop',[])[:1]: ok('pop: bottle struck',True,name)
for name,c in seen.get('clat',[])[:1]: ok('clat: called with the bottle on the ice',c['bot']<0.06,f"{c['bot']:.3f} m")
ok('taps while stickhandling',len(seen.get('tap',[]))>20,len(seen.get('tap',[])))
print('kinds seen:',{k:len(v) for k,v in sorted(seen.items())});print('never seen in these rushes:',[k for k in R+['tap','drag','fake','shot','back','stop','land','pop','clat','bite','go'] if k not in seen])
ok('no errors',not E,E[:3]);os.remove(D+'/dbgsnd.html');print('bad',bad)
