# on every goal: did the puck's path cut through any visible part of the goalie?   thru.py FILE [SEED...]  (a seed makes the run repeat exactly)
# The path is turned from the table into the rink first: without that, a swing round him gave false cut-throughs.
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for f in [a for a in sys.argv[1:] if not a.isdigit()]:
    s=open(f).read().replace('window.G={S,','window.G={T,outX,outZ,arc,pads,mitt,block,torso,head,ink,GG:G,poseGoalie,S,');open('dbgo.html','w').write(s)
    pg=b.new_page(viewport={'width':300,'height':500});pg.on('pageerror',lambda e:print('ERR',e));pg.route('**/three.min.js',lambda r:r.fulfill(path='node_modules/three/build/three.min.js',content_type='text/javascript'))
    pg.goto('file:///home/claude/hockey/dbgo.html#still',wait_until='domcontentloaded')
    print('=====',f);print(pg.evaluate("""(seeds)=>{const {S,gl,T}=G,out=[];let R="";for(const seed of seeds){let sd=seed;if(seed)Math.random=()=>(sd=sd*16807%2147483647)/2147483647;S.user=true;const ray=new T.Raycaster();ray.layers.enableAll();
     const nm=o=>{while(o&&o!==G.GG){if(o===G.mitt)return 'glove';if(o===G.block)return 'blocker';if(o===G.torso)return 'torso';if(o===G.head)return 'head';if(G.pads.includes(o))return 'pad';o=o.parent}return 'arms/stick/other'};
     const parts=[];G.GG.traverse(o=>{if(o.isMesh&&o.material!==G.ink&&o.visible)parts.push(o)});
     let goals=0,thru=0,saves=0,air=0;const by={},ex=[];const M=[[-.35,.62],[-.6,.6,-.62],[.2],[.6,-.6,.62]];
     for(let q=0;q<520;q++){S.hand=q%2?1:-1;if(q%5==0){gl.mem.length=0;gl.lean=0;S.goals=0}G.reset();S.hold=true;const mv=M[q%4],d=Math.random()<.5?1:-1;let k=0,t=0;const g0=4+Math.random()*4;let hitp=null,det=null,n=0,pv=null,near=9;
      while((S.phase=='skate'||S.phase=='shot'||S.phase=='goal')&&n++<700){if(S.phase=='skate'){if(S.pz-gl.z<g0||k){t++;k=1+Math.floor(t/15);if(k>mv.length){if(!S.shot)G.shoot(Math.random())}else S.tx=mv[k-1]*d}else S.tx=mv[0]*d*-.6}
       const live=S.shot&&!(S.shot.w>0)&&(S.phase=='shot'||S.phase=='goal'),a=new T.Vector3(S.px,S.py,S.pz);G.step(1/60);G.poseGoalie(S.t);
       if(live&&S.phase!='save'){const e=new T.Vector3(S.px,S.py,S.pz),l=e.distanceTo(a);if(l>.001&&a.z>gl.z-1.2){G.GG.updateMatrixWorld(true);const A=new T.Vector3(G.outX(a.x,a.z),a.y,G.outZ(a.x,a.z)),E=new T.Vector3(G.outX(e.x,e.z),e.y,G.outZ(e.x,e.z));ray.set(A,E.sub(A).normalize());ray.far=l;const h=ray.intersectObjects(parts,false).filter(z=>z.object.visible);if(h.length&&!hitp){hitp=nm(h[0].object)+' y'+h[0].point.y.toFixed(1);const f=v=>[v.x,v.y,v.z].map(x=>+x.toFixed(2));det={q,phase:S.phase,a:f(a),e:f(e),hit:f(h[0].point),glx:+gl.x.toFixed(2),glz:+gl.z.toFixed(2),d:+gl.d.toFixed(2),done:!!S.shot.done,pl:S.shot.pl&&+S.shot.pl.toFixed(2),arc:+G.arc.a.toFixed(3)}}}}
       if(S.phase=='goal'&&S.pz<gl.z-1)break;if(S.phase=='goal'&&S.t-gl.st>.8)break}
      if(S.phase=='goal'){goals++;if(hitp){thru++;by[hitp]=(by[hitp]||0)+1;ex.push(det)}}else if(S.phase=='save'){saves++}}
     R+=goals+' goals, '+thru+' cut through him; saves '+saves+'  '+JSON.stringify(by)+' '+JSON.stringify(ex)+'\\n'}return R}""",[int(a) for a in sys.argv[1:] if a.isdigit()] or [0]));pg.close()
  b.close()
