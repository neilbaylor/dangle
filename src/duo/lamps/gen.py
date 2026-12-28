# the six lamps to try: writes out/lamps.js. Loaded only when the address ends in #lamp...
import math,json,re,sys,os
os.chdir('/home/claude/lampart');sys.path.insert(0,'/home/claude/duo/lamps')
from art import A,defs
# ---- motion worked out as real movement, then sampled into keyframes
def kf(n,N,f): return f'@keyframes {n}{{'+''.join(f'{round(100*i/N,2):g}%{{{f(i/N)}}}' for i in range(N+1))+'}'
N=90;ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a))))
v=[ss(0,.12,i/N)*(1-ss(.78,1,i/N)) for i in range(N+1)];th=[0]
for i in range(N): th.append(th[-1]+(v[i]+v[i+1])/2)
T=[x/th[-1]*2*math.pi*3 for x in th];at=lambda u:T[round(u*N)]     # the mirror: spins up, three quick turns, and stops square to you without dawdling side-on
env=lambda u:ss(0,.05,u)*(1-ss(.9,1,u))
K=[kf('turn',N,lambda u:f'transform:scaleX({max(.05,abs(math.cos(at(u)))):.3f})'),
 kf('rear',N,lambda u:f'opacity:{max(0,min(1,.5-math.cos(at(u))*9)):.2f}'),
 kf('sweep',N,lambda u:f'opacity:{max(0,math.cos(at(u)))**.8*env(u):.3f};transform:translateX(calc(var(--w)*{math.sin(at(u))*.72:.3f}))'),
 kf('wash',N,lambda u:f'opacity:{max(0,math.sin(at(u)))**2*.6*env(u):.3f}')]
D=5.2;sw=lambda A,ph,tau:lambda u:(lambda t:A*ss(0,.22,t)*math.exp(-t/tau)*math.sin(2*math.pi*t/1.55-ph)*(1-ss(4.2,D,t)))(u*D)
K+=[kf('cord',64,lambda u:f'transform:rotate({sw(3.6,0,1.5)(u):.3f}deg)'),kf('joint',64,lambda u:f'transform:rotate({sw(7,.85,1.25)(u):.3f}deg)')]
css='''#score.test{pointer-events:auto;cursor:pointer;touch-action:manipulation}.lx{position:absolute;inset:0}#score.lampx .lx svg{position:absolute;left:0;top:0;width:84px;height:71.75px;overflow:visible;will-change:transform}.lx[data-k=m3]{top:-4px}
.lx .xh,.lx .xb{position:absolute;inset:auto;left:var(--x);top:var(--y);width:var(--d);height:var(--d);margin:calc(var(--d)/-2) 0 0 calc(var(--d)/-2);border-radius:50%;opacity:0;will-change:opacity;pointer-events:none}
.lx .xh{background:radial-gradient(closest-side,rgb(var(--c)/.95) 0%,rgb(var(--c)/.46) 34%,rgb(var(--c)/.12) 70%,rgb(var(--c)/0) 100%);opacity:calc(var(--h)*.6);transition:opacity 1.6s ease-in-out}.lx .xb{background:radial-gradient(closest-side,rgb(var(--c)/.95) 0%,rgb(var(--c)/.46) 34%,rgb(var(--c)/.12) 70%,rgb(var(--c)/0) 100%)}
.lx text{font-family:system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;font-weight:800;text-anchor:middle;paint-order:stroke fill;stroke-linejoin:round;letter-spacing:-.03em;font-variant-numeric:tabular-nums}
.lx .xl,.lx .fr{opacity:var(--h);transition:opacity 1.1s ease-in-out}.lx .slow{transition-duration:2.4s}.lx .fast{transition-duration:.7s}
.lx .band,.lx .flash,.lx .comet,.lx .mote,.lx .bk,.lx .xo,.lx .xw{opacity:0}
.lx .b .on,.lx .b .gl,.lx .b .sv{opacity:0;transition:opacity .6s ease-in-out;transform-box:fill-box;transform-origin:center}.lx .b.g .on,.lx .b.g .gl,.lx .b.s .sv{opacity:1}
.lx .rise{transform:translateY(var(--r))}.lx .risein{transform:translateY(calc(var(--r)*-1))}
/* a goal */
.lx.go .xb{animation:lburst 4.2s ease-in-out}@keyframes lburst{0%{opacity:0;transform:scale(.7)}16%{opacity:.9;transform:scale(1.04)}55%{opacity:.68;transform:scale(1.1)}100%{opacity:0;transform:scale(1.22)}}
.lx.go .dish{animation:turn 2.5s linear}.lx.go .bk{animation:rear 2.5s linear}.lx.go .band{animation:sweep 2.5s linear}.lx.go .xw{animation:wash 2.5s linear}
/* once it has stopped it is simply the still picture again, never a frame of the spin */
.lx.rest .dish,.lx.rest .bk,.lx.rest .band,.lx.rest .xw{animation:none!important}
.lx.go:not([data-k=v3]) svg{transform-origin:50% 96%;animation:hop .85s ease-in-out}
@keyframes hop{0%{transform:none}14%{transform:scale(1.05,.925)}36%{transform:translateY(-3px) scale(.97,1.045)}58%{transform:scale(1.035,.955)}78%{transform:scale(.992,1.012)}100%{transform:none}}
.lx.go .comet{animation:lcomet 2.5s cubic-bezier(.35,.02,.3,1)}@keyframes lcomet{0%{opacity:0;transform:rotate(0)}9%{opacity:1}84%{opacity:1}100%{opacity:0;transform:rotate(var(--end))}}
.lx.go .flash{animation:lflash 3.6s ease-in-out}@keyframes lflash{0%{opacity:0;transform:scale(.3)}18%{opacity:.8;transform:scale(1)}50%{opacity:.5}100%{opacity:0}}
.lx.go[data-k=m3] .new .on,.lx.go[data-k=m3] .new .gl{transition-delay:1.65s}
.lx.go .rise{animation:lrise 4.6s ease-in-out}.lx.go .risein{animation:lrisein 4.6s ease-in-out}
@keyframes lrise{0%{transform:translateY(var(--r));opacity:1}20%,52%{transform:none;opacity:1}100%{transform:none;opacity:0}}@keyframes lrisein{0%{transform:translateY(calc(var(--r)*-1))}20%,100%{transform:none}}
.lx.go .mote{animation:mote 2.8s ease-out both}@keyframes mote{0%{opacity:0;transform:none}22%{opacity:.95}100%{opacity:0;transform:translate(var(--dx),-46px)}}
.lx .cord{transform-origin:26.8% -86%}.lx.go .cord{animation:cord 5.2s linear;will-change:transform}.lx.go .joint{animation:joint 5.2s linear}
/* the goals in a row light up one after another */
.lx.go:not([data-k=m3]) .run .on{animation:pop .62s ease-in-out calc(.3s + var(--i)*.11s)}@keyframes pop{35%{transform:scale(1.42)}70%{transform:scale(.94)}}
.lx.go:not([data-k=m3]) .run .gl{animation:popg .9s ease-in-out calc(.3s + var(--i)*.11s)}@keyframes popg{35%{transform:scale(1.7)}}
.lx.roll .xn{animation:nin .72s linear .12s both}.lx.roll .xo{animation:nout .3s ease-in both}
@keyframes nin{0%{opacity:0;transform:translateY(20px)}18%{opacity:1;transform:translateY(9px)}40%{transform:translateY(-4.5px)}62%{transform:translateY(1.6px)}82%{transform:translateY(-.5px)}100%{opacity:1;transform:none}}@keyframes nout{0%{opacity:1}100%{opacity:0;transform:translateY(-18px)}}
#lampname{position:absolute;right:0;top:78px;white-space:nowrap;padding:5px 11px;border-radius:12px;background:#14202bee;color:#fff;font:700 14px/1.2 system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;opacity:0;transition:opacity .3s;pointer-events:none;inset:78px 0 auto auto!important}#lampname.on{opacity:1}
@media(prefers-reduced-motion:reduce){.lx.go *,.lx.roll *{animation:none!important}}'''
fix=lambda s:re.sub(r'(\d\.\d*[1-9])0+(?=\D)|(\d)\.0+(?=\D)',lambda m:m[1] or m[2],s)
G={'m1':(48,34,122,'255 60 42'),'m2':(26,34,106,'255 60 42'),'m3':(48,41,128,'255 60 42'),'v1':(48,30,118,'255 168 62'),'v2':(26,30,106,'255 168 62'),'v3':(48,37,112,'255 168 62')}
def glow(k):
  x,y,d,c=G[k];q=84/96;s=f'style="--x:{x*q:.1f}px;--y:{y*q:.1f}px;--d:{d*q:.0f}px;--c:{c}"';return f'<div class="xh" {s}></div><div class="xb" {s}></div>'
art={k:fix(glow(k)+a) for k,a in A.items() if k in G}
if 'v3' in art: art['v3']=art['v3']
js=r'''// the goal counter: a red goal lamp in modern, a hanging filament bulb in vintage. The game only keeps the numbers; this watches them and draws.
// Test links: #lamp-a, #lamp-b, #lamp-c (or #lamp-b-c: modern B with vintage C, #lamp-a-c-128: counting from 128) bring in lamps.js
// with four more to compare. With one of those, a tap on the counter shows the next one and plays its goal.
{
  const CSS = %s,
    DEFS = %s,
    ART = %s,
    NAMES = { 1: 'A', 2: 'B', 3: 'C' };
  let pick = { m: 1, v: 3 },
    test = false,
    from = 0; // a number at the end (#lamp-c-128) starts the count there, to see how big numbers fit
  const read = () => {
    const q = /^#lamp(?:-([abc]))?(?:-([abc]))?(?:-(\d{1,4}))?$/i.exec(location.hash);
    test = !!q;
    if (!q) return;
    const n = (c, d) => (c ? ' abc'.indexOf(c.toLowerCase()) : d);
    pick = { m: n(q[1], 1), v: n(q[2] || q[1], 1) };
    from = +q[3] || 0;
  };
  const live = [];
  const fit = (g, el, t) => {
    const s = g.dataset.s.split(',')[Math.min(t.length, 4) - 1],
      s0 = g.dataset.s.split(',')[0];
    el.textContent = t;
    el.setAttribute('font-size', s);
    el.setAttribute('y', g.dataset.y - (s0 - s) * 0.34);
  };
  // reads the game's own counter and passes it on
  const show = (L, goal, demo) => {
    if (!L.x.firstChild) return;
    const { score, x } = L,
      dots = [...score.querySelectorAll('#tally i')].map((i) => i.className),
      n = String(+score.querySelector(':scope>.n').textContent + from),
      g = x.querySelector('.num'),
      now = g.querySelector('.xn'),
      was = now.textContent;
    let last = dots.findLastIndex((c) => c),
      run = 0;
    while (last - run >= 0 && dots[last - run] == 'g') run++;
    const small = x.querySelector('.xs');
    if (small) {
      const shots = +(score.dataset.shots || 0) + Math.round(from * 2.4);
      if (small.dataset.two) (small.textContent = shots), (small.nextElementSibling.textContent = shots == 1 ? 'SHOT' : 'SHOTS');
      else small.textContent = shots + (shots == 1 ? ' shot' : ' shots');
      small.setAttribute('font-size', small.dataset.s - Math.max(0, String(shots).length - 2));
    }
    clearTimeout(L.cool);
    x.style.setProperty('--h', demo && !run ? 0.65 : [0, 0.5, 0.65, 0.8, 0.9, 1][run]);
    if (demo && !run) L.cool = setTimeout(() => x.style.setProperty('--h', 0), 3600);
    if (goal) {
      x.classList.remove('go', 'roll', 'rest');
      void x.offsetWidth; // so it runs again from the start
      clearTimeout(L.end);
      L.end = setTimeout(() => x.classList.remove('go', 'roll'), 5400);
    }
    x.querySelectorAll('.b').forEach((b, i) => {
      b.style.setProperty('--i', i - (last - run + 1));
      b.setAttribute('class', `b b${i} ${dots[i]}${i == last ? ' new' : ''}${i <= last && i > last - run ? ' run' : ''}`);
    });
    x.style.setProperty('--end', 720 + (-115.2 + Math.max(last, 0) * 57.6) + 'deg');
    if (goal && was != n) fit(g, g.querySelector('.xo'), was || '0');
    for (const el of g.querySelectorAll('.xn,.xw')) fit(g, el, n);
    if (goal) x.classList.add('go');
    if (goal && (was != n || demo)) x.classList.add('roll');
  };
  const put = (L, demo) => {
    const k = L.e + pick[L.e];
    L.score.classList.toggle('test', test);
    if (!ART[k]) return; // its drawing is still on the way
    if (L.x.dataset.k != k) {
      L.x.dataset.k = k;
      L.x.innerHTML = ART[k];
      L.x.querySelector('.num .xn').textContent = +L.score.querySelector(':scope>.n').textContent + from;
    }
    show(L, demo, demo);
  };
  const attach = (root) => {
    const score = root.querySelector('#score');
    if (!score || score.classList.contains('lampx')) return;
    const x = document.createElement('div'),
      name = document.createElement('div'),
      L = { e: root.dataset.era[0], score, x };
    x.className = 'lx';
    x.setAttribute('aria-hidden', 'true');
    name.id = 'lampname';
    score.append(x, name);
    score.classList.add('lampx');
    new MutationObserver((r) => {
      show(L, r.some((m) => m.attributeName == 'class') && score.classList.contains('hit'));
    }).observe(score, { attributes: true, attributeFilter: ['aria-label', 'class'] });
    score.addEventListener('pointerdown', (e) => test && e.stopPropagation());
    score.addEventListener('pointerup', (e) => {
      e.stopPropagation();
      if (!test) return;
      pick[L.e] = (pick[L.e] %% 3) + 1;
      put(L, true);
      name.textContent = (L.e == 'm' ? 'Modern ' : 'Vintage ') + NAMES[pick[L.e]];
      name.classList.add('on');
      clearTimeout(L.t);
      L.t = setTimeout(() => name.classList.remove('on'), 1800);
      history.replaceState(null, '', '#lamp-' + ' abc'[pick.m] + '-' + ' abc'[pick.v] + (from ? '-' + from : ''));
    });
    x.addEventListener('animationend', (e) => e.animationName == 'turn' && x.classList.add('rest'));
    live.push(L);
    put(L);
  };
  const s = document.createElement('style');
  s.textContent = CSS;
  document.head.append(s);
  document.body.insertAdjacentHTML('beforeend', DEFS);
  read();
  const page = document.getElementById('page'),
    look = () => page.querySelectorAll('.look').forEach(attach);
  new MutationObserver(look).observe(page, { childList: true });
  look();
  // a test link, or its drawings, just came in
  window.LAMPS = (more) => {
    Object.assign(ART, more);
    read();
    live.forEach((L) => put(L));
  };
}
'''%(json.dumps(css+'\n'+'\n'.join(K)),json.dumps(fix(defs())),json.dumps({k:art[k] for k in('m1','v3')}))
O='/home/claude/duo/out/';open(O+'counter.js','w').write(js)
x="// four more counters to compare, for the #lamp test links only\nLAMPS("+json.dumps({k:art[k] for k in art if k not in('m1','v3')})+");\n";open(O+'lamps.js','w').write(x);print('counter.js',len(js),'lamps.js',len(x))
