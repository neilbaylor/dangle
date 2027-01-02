# joins the two looks behind one switch. Sources: /home/claude/hockey (modern), /home/claude/classic (vintage, made by build_classic.py)
import re,os,shutil,subprocess,sys
sys.path.insert(0,'/home/claude/duo/tips');import gen as tips # the coach's board on the opening screen
SRC={'modern':'/home/claude/hockey/','vintage':'/home/claude/classic/'};O='/home/claude/duo/out/'
parts={}
HEAD=lambda era:"DANGLE."+era+""".game = async (host, { GLOVES, LEGS, GOALIE, BODY }, state) => {
// both looks can be alive at once: each has its own part of the page (host.root), and only listens and draws while host.on
const root = host.root,
  breathe = host.breathe,
  addEventListener = (t, f) => window.addEventListener(t, (e) => host.on && f(e)),
  rec = DANGLE.prof?.rec,
  requestAnimationFrame = (f) => {
    const g = (t) => (host.on ? (rec ? rec(host, f, t) : f(t)) : (host.next = () => window.requestAnimationFrame(g)));
    window.requestAnimationFrame(g);
  };
"""
# the 3D library (three.js r160, MIT licence, its notice is at the top of the file) is served with the game, not fetched from a public CDN
import shutil;HINT='' if os.environ.get('DANGLE_NOHINT') else '//# allFunctionsCalledOnLoad\n';open(O+'three.min.js','w').write(HINT+open('/home/claude/hockey/node_modules/three/build/three.min.js' if os.environ.get('DANGLE_THREE_FULL') else '/home/claude/duo/three/three.cut.js').read())

# ---- offline and updates (only where the game is served from its own address, top-level: never inside a frame such as the Claude app's) ----
# sw.js keeps one complete copy of the game per build, so it starts with no network after one visit. On each start the page asks the network which build is
# current (2 s at most): the same, or no answer -> carry on with the kept copy; a newer one -> it is fetched whole behind the loading screen, then the page
# reloads into it once. A build is taken whole or not at all (never some files new and some old).
FRESH = """(()=>{const B='__DANGLE_BUILD__';window.DANGLEBUILD=B;window.DANGLEVER='__DANGLE_VER__';let done;window.DANGLEFRESH=new Promise(r=>done=r);
const sw=navigator.serviceWorker,ok=sw&&window.top===window&&(location.protocol=='https:'||/^(localhost|127[.]0[.]0[.]1)$/.test(location.hostname))&&!/\\bnosw\\b/.test(location.hash);
if(!ok)return done('off');
let tried=null,want=false,REG=null;const G=()=>window.DANGLEGET=window.DANGLEGET||{t:performance.now(),k:0};sw.onmessage=e=>{const d=e.data;if(d&&d.dangle&&d.dangle!=B)G().k=d.k};
window.DANGLEKEPT=()=>new Promise(r=>{const w=REG&&REG.waiting;if(!w||tried==B||window.DANGLEUP)return r();take(w);setTimeout(r,2600)});
try{tried=sessionStorage.getItem('dangle-fresh')}catch(e){}
sw.addEventListener('controllerchange',()=>{if(want&&!window.DANGLEUP){try{sessionStorage.setItem('dangle-ld',parseInt(document.querySelector('#ld em').textContent)||1)}catch(e){}location.reload()}});
const take=w=>{if(window.DANGLEUP)return done('later');want=true;try{sessionStorage.setItem('dangle-fresh',B)}catch(e){}w.postMessage('go');setTimeout(()=>done('slow'),20000)};
// the very first visit: the game's own files go first, the copy for later is made once the opening screen is up
if(!sw.controller){done('first');const go=()=>window.DANGLEUP?setTimeout(()=>sw.register('sw.js').catch(()=>0),1500):setTimeout(go,300);return go()}
sw.register('sw.js').then(async reg=>{REG=reg;
if(tried==B)return done('tried');
let v=null;try{const c=new AbortController();setTimeout(()=>c.abort(),2500);v=(await(await fetch('version.json',{cache:'no-store',signal:c.signal})).json()).build}catch(e){}
if(!v)return reg.waiting?take(reg.waiting):done('offline');
if(v==B)return done('same');
G();
// a build fetched earlier and kept waiting is only taken if it is the current one: an older one is passed over (it used to be taken first, so a phone that had been away went up build by build)
const has=async()=>(await caches.keys()).includes('dangle-'+v);
if(reg.waiting&&!reg.installing&&await has())return take(reg.waiting);
const seen=w=>{if(!w)return;const f=async()=>{if(w.state=='installed'&&await has())take(w);if(w.state=='redundant')done('failed')};w.addEventListener('statechange',f);f()};
reg.addEventListener('updatefound',()=>seen(reg.installing));seen(reg.installing);
reg.update().catch(()=>done('failed'));setTimeout(()=>done('slow'),20000);
}).catch(()=>done('failed'));
// Back after a while without having been closed (a phone keeps the page as it was): ask again, and start afresh into a newer build, on the opening screen only
let gone=0;const back=async()=>{if(!window.DANGLEUP||!sw.controller)return;let v=null;try{v=(await(await fetch('version.json',{cache:'no-store'})).json()).build}catch(e){}
if(!v||v==B)return;try{if(sessionStorage.getItem('dangle-back')==v)return;sessionStorage.setItem('dangle-back',v);sessionStorage.removeItem('dangle-fresh')}catch(e){return}
const go=()=>{if(document.visibilityState=='visible'&&window.DANGLE&&DANGLE.at()=='title')location.reload();else setTimeout(go,2500)};go()};
document.addEventListener('visibilitychange',()=>{if(document.visibilityState=='hidden')gone=Date.now();else if(gone&&Date.now()-gone>(window.DANGLEAWAY||120000))back()})})();"""
for era,d in SRC.items():
  s=open(d+'index.html').read();os.makedirs(O+era,exist_ok=True)
  css=re.search(r'<style>(.*?)</style>',s,re.S)[1].strip();body=re.search(r'<body[^>]*>(.*?)<script src="https',s,re.S)[1].strip();js=re.findall(r'<script>(.*?)</script>',s,re.S)[-1].strip()
  for f in('gloves','legs','goalie','body'):
    t,n=re.subn(r'^const ([A-Z]+)=','DANGLE.'+era+r'.\1=',open(d+f+'.js').read(),flags=re.M);assert n==1,(f,n);open(O+era+'/'+f+'.js','w').write(HINT+t)
  def r(a,b):
    global js
    assert js.count(a)==1,(era,js.count(a),a);js=js.replace(a,b)
  r("  const hot = window.claude?.hot;\n  hot?.snapshot?.(() => ({ g: S.goals, n: S.shots, h: S.hand }));",""" """.strip())
  r("  hot?.ready ? hot.ready(boot) : boot(hot?.data);","  boot(state);")
  # swapped from between shots: straight into a rush from centre ice with this rink's goalie, no tap needed
  r("  $('msg').remove();\n  reset();","  $('msg').remove();\n  await breathe();\n  reset();")
  # the run-through at load stops for breath after each frame, so behind a live game it never holds anything up
  r("    for (const _ of rehearsal());","    const first = host.quick();\n    host.warm = true; // everything is built; what is left is the run-through, which can be cut short\n    for (const _ of rehearsal()) {\n      if (!first && host.quick()) break; // someone has flipped to this rink and is waiting\n      await breathe();\n    }")
  assert js[0]=='{' and js[-1]=='}'
  js=js[:-1].rstrip()+"""
  // what the switch needs: where things stand, carry on from there, stop, and give memory back
  host.state = () => ({ g: S.goals, n: S.shots, h: S.hand, e: S.dry || 0, y: [...tally], t: S.t, x: gl.x, q: Q.dpr, r: Q.refl, k: [Q.held, Q.cut, Q.was, Q.full, Q.back], w: !!S.wait });
  host.calm = (n) => (Q.n = Math.min(Q.n, -n)); // the next n frames are no reason to drop sharpness: an entrance or a wipe is on
  host.resume = (s) => {
    const r0 = performance.now();
    let r1 = r0;
    P = null;
    ledNew = true; // coming to this rink is a fresh start for the light band: nothing to show until the first result here
    ledTo.copy(ledWarm);
    S.hold = false;
    S.goals = s.g;
    S.shots = s.n;
    S.dry = s.e || 0; // rushes that ended with no shot
    tally.splice(0, 9, ...(s.y || []));
    dots();
    $('score').classList.remove('hit');
    if (s.h && s.h != S.hand) setHand(s.h);
    Q.dpr = s.q; // one phone, one judgement: the rink that was on screen knows best, also that the phone itself holds the pace (k)
    if (s.k) [Q.held, Q.cut, Q.was, Q.full, Q.back] = s.k;
    Q.twice = false;
    if (s.r === false) Q.refl = false;
    if (!(ENG.kp && host.dim === dimNow(Q.dpr))) {
      R.setPixelRatio(Q.dpr);
      size();
    }
    host.dim = '';
    r1 = performance.now();
    $('call').classList.remove('on');
    S.t = s.t;
    S.user = !!s.w; // flipped between shots: straight into a rush from centre ice with this rink's goalie
    if (s.w) screen('wait');
    reset();
    gl.x = s.w ? 0 : s.x;
    if (s.w) {
      S.pre = 0.72; // in the new rink too the puck lies at centre and you skate on to it
      keep(S, PRE.S);
      keep(gl, PRE.gl);
      if (gl.vis) keep(gl.vis, PRE.vis);
    }
    score();
    Q.n = -80; // a rink just switched to needs a second to get going
    host.on = true;
    host.next?.();
    host.next = null;
    frame(1 / 60);
    DANGLE.prof?.event?.(`shown: buffers ${(r1 - r0).toFixed(0)} ms, first picture ${(performance.now() - r1).toFixed(0)} ms`);
  };
  // a thumb is coming down on the switch: grow the picture buffers back and draw one picture out of sight now, so the switch itself has nothing left to wait for
  const dimNow = (v) => innerWidth + 'x' + innerHeight + '@' + v; // (what the buffers were made for: kept ones are only reused as they are)
  host.wake = (q, part) => {
    if (host.on) return;
    const t = performance.now();
    if (part != 2 && !(ENG.kp && host.dim === dimNow(q || Q.dpr))) {
      R.setPixelRatio(q || Q.dpr);
      size();
      host.dim = ENG.kp ? dimNow(q || Q.dpr) : '';
    }
    if (part != 1) frame(1 / 60);
    DANGLE.prof?.event?.(`woken early: ${(performance.now() - t).toFixed(0)} ms`);
  };
  host.rest = () => {
    if (ENG.kp && !window.DANGLEGENTLE && !window.DANGLESAFE) return void (host.dim = dimNow(R.getPixelRatio())); // (kept as they are: showing it again costs the chip nothing)
    host.dim = '';
    // out of sight: keep everything built, but let go of the big picture buffers
    R.setPixelRatio(1);
    R.setSize(8, 8, false);
    MIR.setSize(2, 2);
    // (and of the shadow's picture with its depth, 16 MB: made again by the first picture drawn when this rink is woken)
    if (sun.shadow.map) {
      sun.shadow.map.dispose();
      sun.shadow.map = null;
    }
  };
  // for the tips: what the last rush was made of and how it ended (why: which pot the line under the call came from)
  host.last = () => ({ k: S.phase, shot: Object.keys(SAY).find((k) => SAY[k].includes(said)) != 'poke', moves: S.moves, why: Object.keys(SAY).find((k) => SAY[k].includes(said)), toe: !!S.dragged, fake: S.moves.includes('F'), wide: !!S.swung, y: S.shot ? S.shot.b.y : 0, nx: S.shot ? Math.abs(S.shot.nx) : 1, same: gl.mem.length > 1 && gl.mem[gl.mem.length - 1] == gl.mem[gl.mem.length - 2] && gl.mem[gl.mem.length - 1] != '-' });
  host.eye = () => [cam.position.x, cam.position.y, cam.position.z, cam.rotation.x, cam.rotation.y, cam.fov, S.bz, S.px, S.pz, S.pre]; // for the checks: where the camera is
  DANGLE.prof?.rink(host, { Q, R, S });
  host.kill = () => {
    host.on = false;
    R.dispose();
    R.forceContextLoss();
  };
}"""
  # sound (test links #sound-1..3, see sound.js): each rink gets its own caller; without the word in the address there is no sound.js and SND stays null
  # the rink joins the sound engine the first time it has something to say after the engine is there (it comes with the Sound switch: at load if left on, or when first turned on)
  r("  const SND = null;","  let SNDr = null; const SND = (a, b, c) => { host.heard?.(a, b, c); if (!SNDr) { const E = window.DANGLESND; if (!E || !(SNDr = E.rink(host, S, gl, () => (trying ? NaN : stride)))) return; } SNDr(a, b, c); };")
  r("const $ = (i) => document.getElementById(i),","const $ = (i) => root.querySelector('#' + i),")
  r("      document.body.className = n;","      root.className = 'look ' + n;")
  # compile without blocking, then hand pictures to the graphics chip one at a time
  r("    R.compile(scene, cam);\n","""    {
      const seen = new Set();
      scene.traverse((o) => {
        for (const k in o.material || {}) if (o.material[k]?.isTexture && o.material[k].image) seen.add(o.material[k]);
      });
      for (const t of seen) {
        await breathe();
        if (window.DANGLEGENTLE) await new Promise((r) => (requestAnimationFrame(r), setTimeout(r, 60))); // (one picture a frame there)
        R.initTexture(t);
      }
    }
    await breathe();
    if (host.quick() && !window.DANGLEGENTLE) R.compile(scene, cam);
    else {
      // behind the scenes: one material at a time with a breath between (all at once is the longest single stretch of the whole build), then the wait for the graphics chip
      const first = [],
        had = new Set();
      scene.traverse((o) => {
        if (o.material && !had.has(o.material)) {
          had.add(o.material);
          first.push(o);
        }
      });
      for (const target of [null, MIR]) {
        R.setRenderTarget(target);
        for (const o of first) {
          await breathe();
          if (host.quick() && !window.DANGLEGENTLE) break;
          if (window.DANGLEGENTLE) await Promise.race([R.compileAsync(o, cam, scene), new Promise((r) => setTimeout(r, 3000))]); // one shader at a time, each waited for
          else R.compile(o, cam, scene);
        }
        await R.compileAsync(scene, cam);
      }
      R.setRenderTarget(null);
      await breathe();
    }
""")
  # the picker: two goalie cards to choose the look, and a stick that flips to choose the hand
  r("  $('hL').onclick = () => (setHand(1), S.wait && takeOver());\n  $('hR').onclick = () => (setHand(-1), S.wait && takeOver());","  // a tap anywhere on the toggle flips it; between shots it also starts the next rush, no second tap\n  $('hL').onclick = $('hR').onclick = () => (setHand(-S.hand), S.wait && takeOver());")
  # pauses between the big building steps, so the other rink can be put up behind the scenes without a hitch
  # (a breath is on offer before every statement of the build itself, not only the big ones: taking it costs nothing when the stretch so far is short,
  #  and the fewer places there are, the longer the longest stretch. Never inside a backquoted text: those are shaders.)
  out=[];L=js.split('\n');pauses=0;ticks=0
  for k,l in enumerate(L):
    prev=L[k-1].rstrip() if k else ''
    if k>30 and ticks%2==0 and (prev.endswith(';') or prev in('  }','  };','  });','  })();')) and re.match(r'  (\{$|const |let |for |if |[A-Za-z_$][\w$.]*(\(| = |\[))',l) and not l.startswith('  await'): out.append('  await breathe();');pauses+=1
    out.append(l);ticks+=len(re.findall(r'(?<!\\)`',l))
  js='\n'.join(out);print(era,'pauses',pauses)
  # and one before the ice is painted: the longest single job, which otherwise ran on straight after the 3D was switched on
  r("  // ---------- ice: 26 m wide","  await breathe();\n  // ---------- ice: 26 m wide")
  open(O+era+'/game.js','w').write(HINT+HEAD(era)+js+"\n};\n")
  css=css.replace('.play #shoots{pointer','.play #picks{pointer');css=re.sub(r'[^{}\n]*#shoots[^{}]*\{[^{}]*\}','',css);assert '#shoots' not in css
  i=body.index('<div id="shoots"');j=body.index('</div></div>',i)+12
  # the hand toggle shows this look's own stick, blade and puck on your side, and says L or R
  STICK='<svg viewBox="0 0 112 58" aria-hidden="true">'+{'modern':'<path d="M104 5L37 41" fill="none" stroke="currentColor" stroke-width="11.0" stroke-linecap="round" stroke-linejoin="round"/><path d="M104 5L37 41" fill="none" stroke="#f4f8fb" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"/><path d="M37 41C28 46.5 17 48 7 44" fill="none" stroke="currentColor" stroke-width="14.5" stroke-linecap="round" stroke-linejoin="round"/><path d="M37 41C28 46.5 17 48 7 44" fill="none" stroke="#1b252f" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/><path d="M104 5L37 41" stroke="#d92f35" stroke-width="6.5" stroke-dasharray="0 26 16 200" fill="none"/><path d="M104 5L93 11" stroke="#1b252f" stroke-width="6.5" stroke-linecap="round"/><path d="M30 41.5v6M24 43v6.5M18 43.5v6M12.5 43v5" stroke="#f4f8fb" stroke-width="1.8"/><ellipse cx="20" cy="51.5" rx="6.5" ry="3.6" fill="#1b252f" stroke="currentColor" stroke-width="2"/>','vintage':'<path d="M104 5L37 41" fill="none" stroke="currentColor" stroke-width="11.0" stroke-linecap="round" stroke-linejoin="round"/><path d="M104 5L37 41" fill="none" stroke="#cf9652" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"/><path d="M37 41L9 45.5" fill="none" stroke="currentColor" stroke-width="14.5" stroke-linecap="round" stroke-linejoin="round"/><path d="M37 41L9 45.5" fill="none" stroke="#c68c4a" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/><path d="M98.2 10.4L37.9 42.8" stroke="#ecc388" stroke-width="1.3" stroke-linecap="round" fill="none"/><path d="M96.3 6.8L36.0 39.2" stroke="#8f5c2c" stroke-width="1.4" stroke-linecap="round" fill="none"/><path d="M95.9 9.1L38.9 39.7" stroke="#a66f38" stroke-width="0.9" stroke-linecap="round" fill="none" stroke-dasharray="9 6 15 5 6 7"/><path d="M37.5 44.2L10.9 48.4" stroke="#e6ba7e" stroke-width="1.3" stroke-linecap="round" fill="none"/><path d="M36.5 37.6L9.9 41.9" stroke="#8f5c2c" stroke-width="1.5" stroke-linecap="round" fill="none"/><path d="M35.7 41.8L25.9 43.4" stroke="#a66f38" stroke-width="0.9" stroke-linecap="round" fill="none" stroke-dasharray="5 4"/><path d="M34.0 40.3L26.2 41.5" stroke="#a66f38" stroke-width="0.9" stroke-linecap="round" fill="none" stroke-dasharray="4 5"/><path d="M104 5L95 9.8" stroke="#efe2c4" stroke-width="6.5" stroke-linecap="round"/><path d="M99.5 4.6l3 5.2M96.4 6.3l3 5.2" stroke="#b9a57c" stroke-width="1"/><path d="M24 39v9.6M19.5 39.8v9.5M15 40.4v9.3" stroke="#241a14" stroke-width="3.3"/><ellipse cx="20" cy="51.5" rx="6.5" ry="3.6" fill="#1b252f" stroke="currentColor" stroke-width="2"/>'}[era]+'</svg>'
  # the sound switch (music.js works it): a speaker, with waves when on and a stroke through it when off
  SND='<div id="snd" class="tog" role="group" aria-label="Sound"><button id="sO" aria-pressed="false"><svg viewBox="0 0 60 48" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 19h8l11-9v28l-11-9h-8z" fill="currentColor"/><path class="w" d="M38 17c3.4 3.6 3.4 10.400 0 14M44 11c6.800 7.200 6.800 18.800 0 26"/><path class="x" d="M39 18l11 12M50 18L39 30"/></svg><b>Sound</b></button></div>'
  card=lambda k,n,on:f'<button id="{k}" aria-pressed="{on}"><img src="{n.lower()}/goalie.jpg" alt="" width="364" height="420"><b>{n}</b></button>'
  side=lambda k,n,on:f'<button id="{k}" aria-pressed="{on}"><img src="{era}/hand{n[0].upper()}.jpg" alt="" width="360" height="216"><b>{n.capitalize()}</b></button>' # your own gloves and stick, from the game (handpics.py)
  body=body[:i]+'<div id="picks"><div id="era" class="tog" role="group" aria-label="Goalie and rink">'+card('eM','Modern','true')+card('eV','Vintage','false')+'</div><div id="hand" class="tog" role="group" aria-label="Which way you shoot">'+side('hL','left','true')+side('hR','right','false')+'</div></div>'+SND+body[j:]
  q=subprocess.run(['node','--check',O+era+'/game.js'],capture_output=True,text=True);assert q.returncode==0,q.stderr[:600]
  assert 'id="era"' in body
  body,n=re.subn(r'<(\w+) id="tip"[^>]*>[^<]*</\1>',lambda k:tips.html(),body);assert n==1
  shutil.copy(f'/home/claude/duo/goalie_{era}.jpg',O+era+'/goalie.jpg');shutil.copy(f'/home/claude/duo/still_{era}.jpg',O+era+'/still.jpg')
  for n in 'LR': shutil.copy(f'/home/claude/duo/hand_{era}_{n}.jpg',O+era+f'/hand{n}.jpg')
  parts[era]=(css,body)
m,v=parts['modern'],parts['vintage']
# the vintage sheet differs only in colours: keep the lines that changed, scoped to that look
ml=m[0].split('\n');vl=v[0].split('\n');assert len(ml)==len(vl),(len(ml),len(vl))
def scope(l):
  if l.startswith('@'): return None
  return re.sub(r'(^|\})([^{}]+)\{',lambda k:k[1]+','.join(':where([data-era=vintage])' if q.strip()=='html' else ':where([data-era=vintage]) '+q.strip() for q in split(k[2]))+'{',l)
def split(sel):
  o=[];d=0;c=''
  for ch in sel:
    if ch=='(':d+=1
    if ch==')':d-=1
    if ch==',' and d==0:o.append(c);c=''
    else:c+=ch
  return o+[c]
ext=[];
for a,b in zip(ml,vl):
  if a!=b:
    k=scope(b);print('css',b[:70]);ext.append(k) if k else None
css=m[0]
ex='\n'.join(ext)
extra=('''
/* a held thumb is a dangle, never a long press on text */
html,body,body *{-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent}html,body{touch-action:none}
/* installed on an iPhone: the strip behind the camera (the Dynamic Island) is not part of the game but a plain bar in the loading screen's colour for the rink showing; the game is a box below it, and everything in it measures from its own top (--sat) */:root{--sat:env(safe-area-inset-top,0px);--bar:env(safe-area-inset-top,0px)}/* The page is as tall as the screen from its first picture, body too (100% of a page that first reports itself short is short), and what fills it lies IN it, not in the phone's window: that window starts out short by the camera's strip, at every reload again, and cut off whatever a fixed layer drew in the lowest strip. (After Tee Party, which had the same trouble) */html.isa,html.isa body{height:var(--sh)!important;min-height:0!important;overflow:hidden}html.isa body{position:relative}html.isa{--sat:0px;background:#14202b;transition:background-color .3s}html.isa body{background:none}html.isa:has(.look[data-on][data-era=vintage]),html.isa[data-era=vintage]:not(:has(.look[data-on])){background:#2b1c13}html.isa .look,html.isa #ld{position:absolute;top:var(--bar);left:0;right:0;bottom:0;height:auto}html.isa .look{contain:layout;overflow:hidden}html.isa #ld .lb{margin-top:calc(var(--sh) * -.06)}html.isa #ver{bottom:26px}/* (fixed: what the phone says of its lower edge comes late too) */button{touch-action:manipulation}img,svg{-webkit-user-drag:none;pointer-events:none}
#page{display:contents}
html.bare #vig,html.bare #edge{display:none}
/* each look is a full-screen layer; the one that isn't in use is put away */
.look{position:fixed;inset:0;background:#14202b;display:none}.look[data-on]{display:block}.look[data-era=vintage]{background:#241a14}
#ring{position:fixed;z-index:5;border-radius:50%;border:16px solid #ffb02e;box-shadow:0 0 0 4px #14202b,inset 0 0 0 4px #14202b;pointer-events:none;will-change:transform}#ring.vintage{border-color:#dca545;box-shadow:0 0 0 4px #241a14,inset 0 0 0 4px #241a14}
#picks{--cw:min(134px,17.500vh);--ph:calc(var(--cw)*.86);--trk:#14202b;--on:#ffb02e;display:flex;flex-direction:column;align-items:center;gap:14px;margin-top:8px;pointer-events:none;transition:opacity .3s}
/* a toggle: one track, both choices on it, and a slider that moves under the one that's on */
.tog{position:relative;display:grid;grid-template-columns:1fr 1fr;padding:4px;border:3px solid #f3f6f8;border-radius:20px;background:var(--trk);box-shadow:0 0 0 3px var(--trk),0 8px 16px #0a162455;pointer-events:auto}
.tog:before{content:"";position:absolute;left:4px;top:4px;bottom:4px;width:calc(50% - 4px);border-radius:14px;background:var(--on);box-shadow:inset 0 2px 0 #ffffff73,inset 0 -3px 0 #00000026,0 2px 5px #0007;transition:transform .32s cubic-bezier(.3,1.3,.5,1)}.tog:has(button:last-child[aria-pressed=true]):before{transform:translateX(100%)}
.tog button,.tog button[aria-pressed=true]{position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center;width:var(--cw);padding:0;border:0;border-radius:14px;background:none;color:#c3d0da;cursor:pointer;-webkit-tap-highlight-color:transparent;transition:color .25s}
.tog button[aria-pressed=true]{color:#14202b}.tog:active:before{filter:brightness(.94)}
.tog b{font:700 17px/1.1 system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;white-space:nowrap}.tog i{font-style:normal}
#era button{padding:5px 5px 7px;gap:6px}#era img{display:block;width:100%;height:var(--ph);object-fit:cover;object-position:50% 12%;border-radius:10px;transition:filter .25s}
#era button[aria-pressed=false] img{filter:saturate(.45) brightness(.55)}
#hand button{min-height:62px;gap:4px}#hand svg{width:88px;overflow:visible;transition:opacity .25s}#hR svg{transform:scaleX(-1)}#hand button[aria-pressed=false] svg{opacity:.62}#hand button[aria-pressed=false] .o{stroke:#93a5b5}[data-era=vintage] #hand button[aria-pressed=false] .o{stroke:#b59a76}#hand b{font-size:16px}
[data-era=vintage] #picks{--trk:#2b1c13;--on:#dca545}[data-era=vintage] .tog{border-color:#efe2c4}[data-era=vintage] .tog button[aria-pressed=false]{color:#dccbb0}[data-era=vintage] .tog button[aria-pressed=true]{color:#2b1c13}
#hand svg{width:84px;color:#14202b;margin-top:2px}#hand button[aria-pressed=false] svg{color:#a9b8c6;opacity:.9}[data-era=vintage] #hand svg{color:#241a14}[data-era=vintage] #hand button[aria-pressed=false] svg{color:#b59a76}
#hand u{display:inline-block;width:23px;height:23px;line-height:23px;margin-right:5px;border-radius:50%;text-decoration:none;font-size:14px;vertical-align:1px;background:#14202b;color:#ffb02e}#hand button[aria-pressed=false] u{background:#c3d0da;color:#14202b}[data-era=vintage] #hand u{background:#2b1c13;color:#dca545}[data-era=vintage] #hand button[aria-pressed=false] u{background:#dccbb0;color:#2b1c13}
.wait #hand svg{width:44px;margin-top:0}.wait #hand u{display:none}.wait #hand button{gap:3px}
/* the hand switch shows pictures, like the goalie one */
#hand button{width:var(--cw);min-height:0;padding:5px 5px 7px;gap:6px}#hand img{display:block;width:100%;height:calc(var(--cw)*.56);object-fit:cover;border-radius:10px;transition:filter .25s}#hand button[aria-pressed=false] img{filter:saturate(.45) brightness(.55)}
.wait #hand button{width:var(--cw);padding:4px 4px 5px;gap:4px}.wait #hand img{height:var(--ph);border-radius:8px}.wait #hand b{font-size:13px}
@media(max-height:480px){.title #hand button{width:var(--cw);gap:4px;padding:4px 4px 5px}.title #hand img{height:var(--ph)}}
@media(max-width:384px){.wait #hand button{width:var(--cw)}}
#hand .w{stroke:none}#hand .o{stroke:#14202b}#hand .s,#hand .n{stroke:#e9eef2}#hand .b{stroke:#d8323a}#hand .t,#hand .k{stroke:#14202b}
[data-era=vintage] #hand .o{stroke:#241a14}[data-era=vintage] #hand .s,[data-era=vintage] #hand .k{stroke:#d9a45c}[data-era=vintage] #hand .b{stroke:#a8432e}[data-era=vintage] #hand .t,[data-era=vintage] #hand .n{stroke:#5a3820}
@@BOARD@@
/* between shots the logo and score stay put, and small toggles come up in a row beneath them */
.wait #home{width:124px;margin-top:0}#score{margin-left:auto}
.wait #picks{--cw:62px;--ph:36px;position:absolute;left:0;right:0;top:calc(98px + env(safe-area-inset-top));justify-content:center;flex-direction:row;align-items:stretch;gap:13px;margin:0}
.wait .tog{border-radius:16px;padding:3px}.wait .tog:before{left:3px;top:3px;bottom:3px;width:calc(50% - 3px);border-radius:11px}
.wait #era button{padding:4px 4px 5px;gap:4px}.wait #era img{border-radius:8px;object-position:50% 16%}.wait .tog b{font-size:13px}.wait .tog i{display:none}.wait #hand b{text-transform:capitalize;font-size:14px}.wait #hand button{width:54px;min-height:0;gap:9px}.wait #hand svg{width:47px}
#call{top:calc(170px + env(safe-area-inset-top))}
/* a look that is still being built: a still of its rink over the canvas, its screen laid out but taking no taps, and the button saying what is going on */
.still{position:fixed;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 70%;pointer-events:none;will-change:opacity}
[data-hold],[data-hold] *{pointer-events:none!important}[data-hold] #msg{display:none}[data-hold=away] #ui,[data-hold=away] .bar{visibility:hidden}
[data-hold] #ui #go{position:relative;overflow:hidden;color:#0000!important;animation:none}[data-hold] #ui #go:after{content:"Flooding the ice…";position:absolute;inset:0;display:grid;place-items:center;color:#14202b}[data-era=vintage][data-hold] #ui #go:after{color:#2b1c13}
[data-hold] #ui #go:before{content:"";position:absolute;inset:0 -60%;background:linear-gradient(100deg,#fff0 38%,#fff9 50%,#fff0 62%);animation:sweep 1.1s linear infinite}@keyframes sweep{from{transform:translateX(-45%)}to{transform:translateX(45%)}}
#cover{position:fixed;inset:0;z-index:9;background:#0c1118;opacity:0;pointer-events:none;transition:opacity .24s}#cover.on{opacity:1;pointer-events:auto}
@media(max-width:384px){.wait #picks{--cw:54px;gap:11px}.wait #hand button{width:45px}.wait #hand b{font-size:13px}.wait .tog b{font-size:12px}.wait #hand svg{width:40px}}
@media(max-height:480px){.title #picks{--cw:92px;--ph:58px;flex-direction:row;align-items:stretch;gap:20px;margin-top:2px}.title #era button{padding:4px 4px 5px;gap:4px}.title .tog b{font-size:14px}.title #hand button{width:108px;gap:8px}#call{top:calc(92px + env(safe-area-inset-top))}.wait #picks{left:164px;right:auto;top:calc(12px + env(safe-area-inset-top))}}
/* between shots (upright phone) the two picture switches sit just above the 'Tap for next shot' button, and the GOAL and SAVE letters have the top to themselves */
@media(min-height:481px){.wait #picks{top:auto;bottom:calc(var(--gb,3vh) + 92px + env(safe-area-inset-bottom))}#call{top:calc(150px + env(safe-area-inset-top))}}
.play .tog{pointer-events:none}
/* leaving the opening screen: the toggles and the coach's board sink away under the button's press (see lift, sink and press in the game's own sheet); home again they rise back */
@media(prefers-reduced-motion:no-preference){.play #ui:not(.again) #picks{visibility:inherit;animation:sink .38s cubic-bezier(.45,0,.9,.55) both}.play #ui:not(.again) #moves{animation:sink .38s .03s cubic-bezier(.45,0,.9,.55) both}.title #ui.back #picks{animation:sink_ .32s .02s cubic-bezier(.15,.6,.4,1) both}.title #ui.back #moves{animation:sink_ .32s .04s cubic-bezier(.15,.6,.4,1) both}}
@media(prefers-reduced-motion:reduce){#cover,.tog:before,.tog *{transition:none}[data-hold] #ui #go:before{display:none}}''').replace('@@BOARD@@','')+tips.css()
# What a posted link and Google show. The full public address everywhere: previews do not follow short ones. Raise SHAREV whenever icons/share-1200x630.png changes (share/make.py).
SITE,SHAREV='https://dangle.city/',3
_LINE='Dangle: Beat the tender with the silkiest of thumbs'
_DESC='A free hockey penalty shot game you play with one thumb. Drag to dangle, toe drag around the goalie and flick to score. It plays right in your browser.'
_IMG=f'{SITE}icons/share-1200x630.png?v={SHAREV}'
import json as _js
SHARE=f'''<meta name="description" content="{_DESC}">
<link rel="canonical" href="{SITE}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Dangle">
<meta property="og:url" content="{SITE}">
<meta property="og:title" content="{_LINE}">
<meta property="og:description" content="{_DESC}">
<meta property="og:image" content="{_IMG}">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="The Dangle logo beside two phones showing the game: a toe drag in front of the goalie in a modern rink, and a goal in a vintage rink">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{_LINE}">
<meta name="twitter:description" content="{_DESC}">
<meta name="twitter:image" content="{_IMG}">
<script type="application/ld+json">'''+_js.dumps({'@context':'https://schema.org','@graph':[{'@type':'WebSite','name':'Dangle','url':SITE},{'@type':'VideoGame','name':'Dangle','url':SITE,'description':_DESC,'image':_IMG,'genre':'Sports','gamePlatform':'Web browser','applicationCategory':'Game','operatingSystem':'Any','offers':{'@type':'Offer','price':'0','priceCurrency':'USD'}}]},separators=(',',':'))+'</script>'
html=f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Dangle</title>
{SHARE}
<meta name="claude:search" content="First-person 3D hockey penalty shot with two looks, picked with a switch: a modern arena, or an old-time barn with brown leather goalie pads, a plain face mask, a wood stick and strings of bulbs. Drag to stickhandle, toe drag or fake the goalie, then let go to shoot.">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<script>/* on an iPhone's home screen the page first reports itself short by the status bar and grows a moment later, which moved the loading screen's title: there the full height is taken from the screen itself, from the first picture */try{{if(navigator.standalone){{const f=()=>{{const p=matchMedia('(orientation:portrait)').matches,h=document.documentElement;h.classList.toggle('isa',p);h.style.setProperty('--sh',Math.max(screen.width,screen.height)+'px')}};f();/* and the strip behind the camera is told late too (nothing at first, then its size): the size last seen on this phone is used from the start, or for the first time ever the one phones of this screen have; what the phone says is kept for next time, and used now only once the loading screen has gone */const H=Math.max(screen.width,screen.height),D=document.documentElement,K='dangle-bar'+H,B=+localStorage.getItem(K)||{{667:20,736:20,812:47,844:47,852:59,874:62,896:47,912:68,926:47,932:59,956:62}}[H]||54;D.style.setProperty('--bar',B+'px');const see=()=>{{const e=document.createElement('i');e.style.cssText='position:fixed;visibility:hidden;height:env(safe-area-inset-top,0px)';D.append(e);const v=Math.round(e.getBoundingClientRect().height);e.remove();if(!(v>0)||!D.classList.contains('isa'))return;localStorage.setItem(K,v);if(!document.getElementById('ld'))D.style.setProperty('--bar',v+'px');else setTimeout(see,900)}};addEventListener('load',()=>setTimeout(see,1500));addEventListener('orientationchange',()=>setTimeout(see,400));addEventListener('orientationchange',()=>setTimeout(f,60))}}}}catch(e){{}}</script>
<script>try{{document.documentElement.dataset.era=localStorage.getItem('dangle-era')=='vintage'?'vintage':'modern'}}catch{{document.documentElement.dataset.era='modern'}}
// start fetching everything this look needs right away, all at once
{{const era=document.documentElement.dataset.era,other=era=='modern'?'vintage':'modern',five=['gloves','legs','goalie','body','game'],get=(as,href,low)=>{{const l=document.createElement('link');l.rel='preload';l.as=as;l.href=href;if(low)l.fetchPriority='low';document.head.append(l)}};
get('image',era+'/still.jpg');for(const f of ['three.min.js','counter.js','shell.js',...five.map(f=>era+'/'+f+'.js')])get('script',f);get('image',era+'/goalie.jpg');get('image',era+'/handL.jpg');get('image',era+'/handR.jpg');get('image',other+'/goalie.jpg');
// and behind those, the other look's files, so it can be put up the moment this one is on screen
for(const f of five)get('script',other+'/'+f+'.js',true);get('image',other+'/still.jpg',true)}}</script>
<style>
{css}{extra}
/* vintage colours */
{ex}
</style>
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" type="image/png" sizes="192x192" href="icons/icon-192.png">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<meta name="theme-color" content="#14202b">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Dangle">
</head>
<body>
<template id="t-modern">{m[1]}</template>
<template id="t-vintage">{v[1]}</template>
<div id="page" data-nosnippet></div>
<div id="cover"></div>
<script>{FRESH}</script>
<script src="three.min.js"></script>
<script>
// test words in the address, for trying things on a phone (with #prof for the numbers):
//  #bare: without the two full-screen page layers over the rink (the dark corners and the gold flash on a goal) -- looks a little different, tells what laying them over the picture costs
//  #lighttouch: touches are only listened to, never held up for the page's answer (text selection and scrolling are kept off by the style sheet alone)
if(/\\bbare\\b/.test(location.hash))document.documentElement.classList.add('bare');
if(/\\blighttouch\\b/.test(location.hash)){{const a=EventTarget.prototype.addEventListener;EventTarget.prototype.addEventListener=function(t,f,o){{return a.call(this,t,f,/^(touch|pointer)/.test(t)?{{capture:o===true||!!(o&&o.capture),once:!!(o&&o.once),passive:true}}:o)}}}}
</script>
<script src="counter.js"></script>
<script>if(/\\bprof\\b/.test(location.hash+location.search))document.write('<script src="prof.js"><\\/script><script src="prof2.js"><\\/script>') // the device report, only when asked for</script>
<script>// rink sounds and the pieces that carry his recorded clips: fetched now unless the Sound switch was turned off (sound is on until then; a #sound-N test link asks for them too), else when it is first turned on (music.js). It used to wait for a stored 'on', so with sound on by default and nothing stored the stings played and the rink was silent
window.DANGLEREAL=["ambA","ambB","back","blockerA","blockerC","boardsA","boardsW","edge","gloveA","gloveC","groanA","groanB","ice","meshA","oohA","oohB","padA","padC","poke","postA","postB","postC","roarA","roarB","shotA","shotB","shotC","stopA","strideA","strideB","tapA","tapW","yell1","yell2","yell3","yell4"];try{{if(!/\\bquiet\\b/.test(location.hash)&&(/\\bsound-\\d\\b/.test(location.hash)||localStorage.getItem('dangle-sound')!='0'))document.write('<script src="sound.js"><\\/script><script src="rink.js"><\\/script>')}}catch(e){{}}</script>
<script src="shell.js"></script>
<script src="music.js" async></script>
</body>
</html>
'''
html,_n=re.subn(r'(<g transform="translate\(95 372\) rotate\(-7\)">.*?</g>)',r'<g class="pk">\1</g>',html,flags=re.S);assert _n>=2,_n
# the opening title's lettering in a group of its own (the pen's mask goes on it while the title writes itself, see shell.js), and the pen itself, once for both looks
html,_n=re.subn(r'(<h1[^>]*><svg class="logo"[^>]*><g [^>]*>)(.*?)(<g class="pk">)',r'\1<g class="wr">\2</g>\3',html,flags=re.S);assert _n==2,_n
# the title's puck also gets a small picture of its own laid exactly over the title, so it can slide on a layer of its own (smooth while the rink is busy); the one inside the title is hidden
html,_n=re.subn(r'(<h1[^>]*>)(<svg class="logo"[^>]*?)( role="img" aria-label="Dangle")?(>)(<g [^>]*>)(.*?)(<g class="pk">.*?</g></g>)(</g></svg>)(</h1>)',lambda m:m.group(1)+m.group(2)+(m.group(3) or '')+m.group(4)+m.group(5)+m.group(6)+m.group(7)+m.group(8)+'<span class="pko">'+m.group(2)+' aria-hidden="true">'+m.group(5)+m.group(7)+'</g></svg></span>'+m.group(9),html,flags=re.S);assert _n==2,_n
html=html.replace('<div id="cover"></div>','<div id="cover"></div>\n'+tips.PEN['svg']);assert 'id="pen"' in html
# A phone held sideways: the game is built tall, so a screen asks for the phone to be turned upright. The logo, a phone that turns upright (an animation: the
# outline of the phone lying down stays, a bright one swings up from it, an arrow shows the way), one line of words, the light band along the bottom.
# Only on a phone on its side (wide, short, a finger for a pointer): a tablet or a computer window that is wide is left alone.
_lg=re.search(r'<button id="home"[^>]*>(<svg class="logo".*?</svg>)',html,re.S).group(1).replace(' role="img" aria-label="Dangle"',' aria-hidden="true"')
_ph=lambda c,cls='':'<svg viewBox="-70 -70 140 140"'+(' class="'+cls+'"' if cls else '')+'><rect x="-26" y="-48" width="52" height="96" rx="10" fill="none" stroke="'+c+'" stroke-width="6"/><rect x="-8" y="-41" width="16" height="4" rx="2" fill="'+c+'"/></svg>'
TURN='<div id="turn" role="alert" data-nosnippet><div class="tp"><div class="tg">'+_ph('#51708a')+'</div>'+_ph('#fff','tu')+'<svg class="ta" viewBox="0 0 100 100"><path d="M18 62A36 36 0 0 1 78 34" fill="none" stroke="#ffb02e" stroke-width="7" stroke-linecap="round"/><path d="M80 12L82 38L57 32Z" fill="#ffb02e"/></svg></div><div class="tw">'+_lg+'<p>Turn your phone upright</p></div><i></i></div>'
TURNCSS="""<style>#turn{display:none;position:fixed;inset:0;z-index:60;align-items:center;justify-content:center;gap:12vh;background:radial-gradient(120% 140% at 50% 0%,#1d3550 0%,#0f1c2b 60%,#0a131e 100%);touch-action:none}
@media (orientation:landscape) and (max-height:500px) and (pointer:coarse){#turn{display:flex}}
#turn .tp{position:relative;width:40vh;height:40vh;flex:none}#turn .tp svg{position:absolute;inset:0;width:100%;height:100%}#turn .tg{position:absolute;inset:0;transform:rotate(90deg)}
#turn .tu{transform:rotate(90deg);animation:tnu 2.6s cubic-bezier(.5,0,.2,1) infinite}#turn .ta{inset:-9% -22% auto auto!important;width:42%!important;height:42%!important;animation:tna 2.6s ease-in-out infinite}
#turn .tw{text-align:left}#turn .tw svg{display:block;width:62vh;margin:0 0 2vh -2vh;filter:drop-shadow(0 6px 18px #0a162466)}#turn p{margin:0;font:700 8.2vh/1.15 system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;color:#fff;white-space:nowrap}
#turn i{position:absolute;left:0;right:0;bottom:0;height:1.8vh;background:linear-gradient(90deg,#9adcff33,#9adcff,#9adcff33);box-shadow:0 0 7vh 1.5vh #9adcff66}
@keyframes tnu{0%,14%{transform:rotate(90deg);opacity:1}46%,84%{transform:rotate(0);opacity:1}94%{transform:rotate(0);opacity:0}95%{transform:rotate(90deg);opacity:0}100%{transform:rotate(90deg);opacity:1}}
@keyframes tna{0%,10%{opacity:0;transform:rotate(-30deg)}22%,44%{opacity:1;transform:rotate(0)}58%,100%{opacity:0;transform:rotate(12deg)}}
@media(prefers-reduced-motion:reduce){#turn .tu{animation:none;transform:none}#turn .ta{animation:none}}</style>"""
assert html.count('</body>')==1
html=html.replace('</body>',TURNCSS+TURN+'</body>')
open(O+'index.html','w').write(html);open(O+'shell.js','w').write(open('/home/claude/duo/shell.js').read().replace('@@LDRINK@@',open('/home/claude/duo/tips/ldrink.html').read().replace('\n',''))) # (the loading screen's rink is drawn in the page, not a background picture: a browser puts those up only when it has a moment, and it was seen coming late)
shutil.copy('/home/claude/duo/prof.js',O+'prof.js');shutil.copy('/home/claude/duo/prof2.js',O+'prof2.js')
shutil.copy('/home/claude/duo/sound.js',O+'sound.js') # fetched only by an address with #sound-N
# his recorded rink sounds, which take the made-up ones' places (rinkreal.js; clips cut by /home/claude/sfx/build.py): one script, fetched with sound.js
import json as _j,base64
_m=_j.load(open('/home/claude/duo/rink/rink.json'))
for _k in _m:_m[_k]['d']=base64.b64encode(open('/home/claude/duo/rink/'+_k+'.mp3','rb').read()).decode()
open(O+'rink.js','w').write('window.DANGLERINK='+_j.dumps(_m,separators=(',',':'))+';\n'+open('/home/claude/duo/rinkreal.js').read())
# the organ: music.js, and each piece as text in a small script of its own (fetched one at a time once the game is up, never during a rush)
import base64
shutil.copy('/home/claude/duo/music.js',O+'music.js');os.makedirs(O+'music',exist_ok=True)
import glob
for f in sorted(glob.glob('/home/claude/duo/music/*/*.mp3')):
    k='/'.join(f[:-4].split('/')[-2:]);os.makedirs(O+'music/'+k.split('/')[0],exist_ok=True)
    open(O+'music/'+k+'.js','w').write('(window.DANGLEMUSIC||(window.DANGLEMUSIC={}))["'+k+'"]="'+base64.b64encode(open(f,'rb').read()).decode()+'";')
subprocess.run([sys.executable,'/home/claude/duo/lamps/gen.py'],check=True)
# on a phone's home screen: the icons (icons/make.py) and what the phone needs to know to open the game as an app, upright and full screen
os.makedirs(O+'icons',exist_ok=True)
shutil.copyfile('/home/claude/hockey/lite.js',O+'lite.js') # (the slow-device trial, #lite1; not kept for offline)
open(O+'robots.txt','w').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n')
open(O+'sitemap.xml','w').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{SITE}</loc></url></urlset>\n')
for _f in ('share-1200x630.png','icon-192.png','icon-512.png','icon-maskable-512.png','apple-touch-icon.png'): shutil.copyfile('/home/claude/duo/icons/'+_f,O+'icons/'+_f)
import json as _json
open(O+'manifest.webmanifest','w').write(_json.dumps({'name':'Dangle','short_name':'Dangle','description':'A first-person hockey penalty shot: dangle, fake and shoot with one thumb.','start_url':'./','scope':'./','display':'standalone','orientation':'portrait','background_color':'#14202b','theme_color':'#14202b','icons':[{'src':'icons/icon-192.png','sizes':'192x192','type':'image/png','purpose':'any'},{'src':'icons/icon-512.png','sizes':'512x512','type':'image/png','purpose':'any'},{'src':'icons/icon-maskable-512.png','sizes':'512x512','type':'image/png','purpose':'maskable'}]},indent=1))
_p=open(O+'index.html').read();_k='env(safe-area-inset-top)';assert _p.count(_k)>10
open(O+'index.html','w').write(_p.replace(_k,'var(--sat)')) # (the two definitions of it are written with a fallback, so they stay)
# the replays (replay/put.py): last of all, on the finished rinks and page
subprocess.run([sys.executable,'/home/claude/duo/replay/put.py',O],check=True)
# the build's name (a fingerprint of every file), the list the offline copy is made from, and the two files the update check reads
subprocess.run([sys.executable,'/home/claude/duo/fonts.py',O],check=True)
import hashlib,json
_F=sorted(os.path.relpath(os.path.join(d,f),O) for d,_,fs in os.walk(O) for f in fs if f not in('sw.js','version.json','robots.txt','sitemap.xml','share-1200x630.png','lite.js') and not f.startswith('.'))
_h=hashlib.sha1()
for f in _F:_h.update(f.encode());_h.update(open(O+f,'rb').read())
BUILD=_h.hexdigest()[:12]
# the version shown small on the loading screen: it goes up by 0.01 with every push to the repo
import subprocess
VER='%.2f'%((int(subprocess.run(['git','-C','/home/claude/dangle','rev-list','--count','HEAD'],capture_output=True,text=True).stdout.strip() or 21)-20)/100) # 0.01 for the first push that carries it (the repo's 22nd), 0.02 the next ... 0.99, then 1.00
_page=open(O+'index.html').read().replace('__DANGLE_BUILD__',BUILD).replace('__DANGLE_VER__',VER)
open(O+'index.html','w').write(_page)
open(O+'version.json','w').write(json.dumps({'build':BUILD,'version':VER}))
open(O+'sw.js','w').write("""// Dangle: the copy kept on the device (see build.py). One cache per build, filled whole or not at all; the page decides when a new one takes over.
const B='%s',C='dangle-'+B,F=%s; // F: each file, a print of what is in it, and its size
// what an earlier build's copy on this phone already holds is taken from there; only files that changed are fetched
self.addEventListener('install',e=>e.waitUntil((async()=>{const c=await caches.open(C),L=Object.keys(F),have={};let got=0,said=0,all=0;
for(const n of await caches.keys())if(n.startsWith('dangle-')&&n!=C){const o=await caches.open(n),r=await o.match('files.json');if(r){const m=await r.json();for(const f in m)have[m[f][0]]=[o,f]}}
all=L.reduce((a,f)=>a+(have[F[f][0]]?0:F[f][1]),0); // (only what has to be fetched: what is on the phone already said 'nearly here' of an update that had yet to come)
const say=async()=>{const t=Date.now();if(t-said<100&&got<all)return;said=t;for(const w of await self.clients.matchAll({includeUncontrolled:true,type:'window'}))w.postMessage({dangle:B,k:all?got/all:1})};
await Promise.all(L.map(async f=>{const h=have[F[f][0]];let r=h&&await h[0].match(h[1]);const was=!!h;if(!r){r=await fetch(f,{cache:'no-cache'});if(!r.ok)throw new Error(f+' '+r.status)}await c.put(f,r);if(!was)got+=F[f][1];say()}));
await c.put('files.json',new Response(JSON.stringify(F)))})()));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith('dangle-')&&n!=C).map(n=>caches.delete(n)))).then(()=>self.clients.claim())));
self.addEventListener('message',e=>{if(e.data=='go')self.skipWaiting()});
self.addEventListener('fetch',e=>{const q=e.request,u=new URL(q.url);if(q.method!='GET'||u.origin!=location.origin||/[?&]prof\b/.test(u.search)||/(version[.]json|sw[.]js|robots[.]txt|sitemap[.]xml|share-1200x630[.]png)$/.test(u.pathname))return;
e.respondWith(caches.open(C).then(c=>c.match(q.mode=='navigate'?'./':q,{ignoreSearch:true})).then(r=>r||fetch(q)))});
"""%(BUILD,json.dumps({n:[hashlib.sha1(open(O+f,"rb").read()).hexdigest()[:12],os.path.getsize(O+f)] for n,f in [("./","index.html")]+[(f,f) for f in _F if f!="index.html"]})))
print('built',len(html),BUILD)

if not os.environ.get('DANGLE_THREE_FULL'):
  import json as _pj,glob as _pg
  _P=_pj.load(open(os.path.join(os.path.dirname('/home/claude/duo/three/three.cut.js'),'parts.json')));_miss=set()
  for _f in _pg.glob(O+'*.js')+_pg.glob(O+'*/*.js')+[O+'index.html']:
    if not _f.endswith('three.min.js'): _miss|=(set(re.findall(r'\b(?:THREE|T)\.([A-Za-z_][A-Za-z0-9_]*)',open(_f,encoding='utf-8',errors='ignore').read()))&set(_P['all']))-set(_P['parts'])
  assert not _miss,('three.js parts named by the game but not in the cut-down file: run engine/three/make_three.py again',sorted(_miss))
