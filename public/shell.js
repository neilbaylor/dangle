// Dangle: one page, two looks. Each look has its own folder (modern/, vintage/) with the same five files.
// The one you're playing loads first; the other is then built quietly behind it, so flipping the switch only has to show it.
// Until a look has drawn its own first picture, a still of its opening view (ERA/still.jpg) lies over its canvas with the screen already laid out on top,
// so a look can be shown the moment it is asked for: at load, on a flip made before the other one is ready, and on a phone that keeps one at a time.
{
  const D = (window.DANGLE = { modern: {}, vintage: {}, prof: window.DANGLEPROF }), // (prof: the device report, there only when the address has #prof, see prof.js)
    FILES = ['gloves', 'legs', 'goalie', 'body', 'game'],
    cover = document.getElementById('cover'),
    page = document.getElementById('page'),
    kept = {},
    WIPE = 460, // ms the circle takes
    SLICE = 12, // ms of building per frame behind the opening screen
    other = (era) => (era == 'modern' ? 'vintage' : 'modern'),
    wait = (ms) => new Promise((r) => setTimeout(r, ms)),
    calmDown = matchMedia('(prefers-reduced-motion:reduce)').matches;
  const store = (k, v) => {
    try {
      return v === undefined ? localStorage.getItem(k) : v === null ? localStorage.removeItem(k) : localStorage.setItem(k, v);
    } catch {}
  };
  // ---------- analytics ----------
  // PostHog, without its library: an event is only a push onto a list; the list goes out in one request every 15 s (never during a rush: it waits for
  // the rush to end) and when the page is hidden. Offline, or after a failed send, it is kept (the last 300) and goes at the next chance.
  // Off on localhost, from a file, in test browsers and with ?noan. The same project as the other games: every event says game: 'dangle'.
  const AN = { key: 'phc_wiqa6rdhEL9ovo2i9kPTEG4FKSikjn9GNApwkJaGN6GV', host: 'https://us.i.posthog.com', every: 15000 };
  const TPA = (() => {
    const A = { q: [], ev() {}, flush() {}, hold: null };
    try {
      const ls = localStorage;
      if (navigator.webdriver || location.protocol === 'file:' || /^(localhost|127\.)/.test(location.hostname) || /[?&]noan\b/.test(location.search)) return A;
      const hex = (n) => Array.from({ length: n }, () => ((Math.random() * 16) | 0).toString(16)).join('');
      let id = ls.getItem('dg_aid');
      const first = !id;
      if (!id) {
        id = 'dg-' + Date.now().toString(36) + '-' + hex(8);
        ls.setItem('dg_aid', id);
      }
      let S = JSON.parse(ls.getItem('dg_sess') || 'null');
      try {
        A.q = JSON.parse(ls.getItem('dg_anq') || '[]');
        ls.removeItem('dg_anq');
      } catch (e) {}
      const standalone = matchMedia('(display-mode: standalone)').matches || !!navigator.standalone;
      const base = { game: 'dangle', $lib: 'dangle', $host: location.host, $current_url: location.origin + location.pathname, $screen_width: screen.width, $screen_height: screen.height, app: standalone ? 'home-screen app' : 'browser' };
      let tm = 0;
      const tick = () => {
        tm = 0;
        if (A.hold && A.hold()) return void (tm = setTimeout(tick, 1000)); // a rush is on: nothing is sent until it is over
        A.flush();
      };
      A.ev = (name, props) => {
        try {
          const t = Date.now();
          if (!S || t - S.t > 18e5) S = { id: hex(8) + '-' + hex(4) + '-4' + hex(3) + '-a' + hex(3) + '-' + hex(12), t };
          S.t = t;
          A.q.push({ event: name, timestamp: new Date(t).toISOString(), properties: Object.assign({}, base, props, { distinct_id: id, $session_id: S.id }) });
          if (!tm) tm = setTimeout(tick, AN.every);
        } catch (e) {}
      };
      A.flush = (hide) => {
        try {
          if (!A.q.length) return;
          ls.setItem('dg_sess', JSON.stringify(S));
          if (navigator.onLine === false) return void ls.setItem('dg_anq', JSON.stringify(A.q.slice(-300)));
          const b = A.q;
          A.q = [];
          const body = JSON.stringify({ api_key: AN.key, batch: b }),
            url = AN.host + '/batch/';
          if (hide && navigator.sendBeacon && navigator.sendBeacon(url, new Blob([body], { type: 'text/plain' }))) return;
          fetch(url, { method: 'POST', body, headers: { 'Content-Type': 'application/json' }, keepalive: true, credentials: 'omit' })
            .then((r) => {
              if (r.status >= 500) throw 0;
            })
            .catch(() => {
              A.q = b.concat(A.q).slice(-300);
            });
        } catch (e) {}
      };
      document.addEventListener('visibilitychange', () => document.visibilityState === 'hidden' && A.flush(true));
      addEventListener('pagehide', () => A.flush(true));
      A.ev('app_open', { first_visit: first });
    } catch (e) {}
    return A;
  })();
  const AE = { n: 0, open: false, hand: '' }; // the shot being counted, whether its result is still to come, and the hand last reported
  let live = null,
    busy = false,
    hush = 0; // building behind the scenes holds off until then (the clock's reading): something on screen is in motion
  const shh = (ms) => (hush = Math.max(hush, performance.now() + ms));
  // whoever is waiting for a quiet moment is told when things change (a screen comes or goes, a switch ends, someone now wants the look in a hurry), and otherwise looks
  // again when the hush runs out; once a second at the slowest. (It used to look five times a second, through every rush.)
  // the times the device took the 3D away from the game on screen (t when, at where in the game, rp in a replay, s seconds into the visit): for the report (#prof) and for starting lighter
  const lost = () => {
    try {
      return JSON.parse(store('dangle-lost') || '[]').filter((e) => Date.now() - e.t < 864e5);
    } catch {
      return [];
    }
  };
  window.DANGLESAFE = lost().length > 0 || /safe/.test(location.hash); // (the rinks leave out what a graphics driver may choke on)
  // some chips on Android (Mali, PowerVR, Xclipse) give up when a whole rink's shaders are asked for in one go: there they are made one after the other from the very first load
  window.DANGLEGENTLE =
    window.DANGLESAFE ||
    (/Android/.test(navigator.userAgent) &&
      (() => {
        try {
          const g = document.createElement('canvas').getContext('webgl2');
          const is = !g || /Mali|PowerVR|Xclipse/i.test(g.getParameter(g.RENDERER) + ' ' + (g.getExtension('WEBGL_debug_renderer_info') ? g.getParameter(37446) : ''));
          g?.getExtension('WEBGL_lose_context')?.loseContext();
          return is;
        } catch {
          return true;
        }
      })()) ||
    /\bgentle\b/.test(location.hash);
  // Nicer paints in play (#shadow: a shadow sharp at the skate and softer higher up; #lines: painted lines and letters without steps; #fast: both). The shadow on every device that has never had to save, the lines where there is room to spare (120 pictures a second); neither where DANGLEGENTLE. Settled here, once, before a rink is
  // made: their shaders are part of the rink's own and are made with it, so nothing is ever made or changed during play
  window.DANGLEFAST = ((set) => {
    // a device that has had to save (dangle-slow) gets neither
    const slow = () => {
        try {
          const l = JSON.parse(store('dangle-slow') || '{}');
          return l > 0 || l.l > 0 || l.bad > 0;
        } catch {
          return true;
        }
      },
      less = () => {
        // drawn at less than full sharpness within the last day
        try {
          const q = JSON.parse(store('dangle-q3') || '{}');
          return Date.now() - (q.t || 0) < 864e5 && q.d < 1.8;
        } catch {
          return true;
        }
      },
      room = () => {
        // (for 'auto') a screen that runs at 120, nothing ever saved on this device (dangle-slow), and not less than full sharpness within the last day (dangle-q3 is only there when it was less)
        try {
          return store('dangle-beat') == '120' && !slow() && !less();
        } catch {
          return false;
        }
      },
      on = (k) => !window.DANGLEGENTLE && (new RegExp('\\b(' + k + '|fast)\\b').test(location.hash) || (set[k] == 'on' && !slow()) || (set[k] == 'auto' && room()));
    return { shadow: on('shadow'), lines: on('lines') };
  })({ shadow: 'on', lines: 'auto' });
  const no3d = (why = '') => {
    page.innerHTML = `<div class="look" data-on><div id="msg" style="inset:auto 24px 42%;color:#fff4e0;font:600 17px/1.45 inherit">The 3D graphics stopped on this device.<br><button type="button" id="again3" style="margin:18px 0 16px;padding:14px 30px;border:0;border-radius:999px;background:#ffb02e;color:#16202b;font:800 17px/1 inherit">Try again</button><br><span style="font-size:14px;opacity:.8">It starts again by itself in a minute or two. Reloading in your browser’s menu is quicker.</span><br><span id="why3" style="display:block;margin-top:16px;font-size:11px;line-height:1.35;opacity:.5;overflow-wrap:anywhere"></span></div></div>`;
    page.querySelector('#why3').textContent = [why, lost().map((e) => e.at + (e.rp ? ' replay' : '') + ' ' + e.s + ' s').join(', ')].filter(Boolean).join(' | ').slice(0, 400);
    page.querySelector('#again3').onclick = () => location.reload();
    // as soon as the browser gives 3D again, it starts by itself
    setInterval(() => {
      const g = !document.hidden && document.createElement('canvas').getContext('webgl2');
      if (g) g.getExtension('WEBGL_lose_context')?.loseContext(), location.reload();
    }, 8000);
  };
  const waiting = new Set(),
    nudge = () => {
      for (const f of [...waiting]) f();
    };
  // a phone that ran out of memory holding both rinks twice today keeps just one from then on, and builds the other when asked
  let strikes = (store('dangle-two') || '').split(','),
    solo = strikes[0] >= 2 && Date.now() - strikes[1] < 864e5;
  if (!(Date.now() - strikes[1] < 864e5)) strikes = [0, 0];
  if (window.DANGLEGENTLE) solo = true; // (100 MB less on the graphics side)
  if (/\bone\b/.test(location.hash)) solo = true; // test link #one: keep only the rink on screen (is it the second one that slows a phone down?)

  // fetched once each. For a look built behind the scenes (`h` given, nobody waiting for it) the files are run one at a time, each at a quiet moment:
  // running one is a long stretch of work that cannot be stopped once begun
  const file = (era, f) =>
    new Promise((ok, no) => {
      const s = document.createElement('script');
      s.src = era + '/' + f + '.js';
      s.async = false;
      s.onload = ok;
      s.onerror = no;
      document.head.append(s);
    });
  const load = (era, h) =>
    (D[era].ready ??= (
      h && !h.rush
        ? (async () => {
            for (const f of FILES) {
              await h.pause();
              await file(era, f);
            }
          })()
        : Promise.all(FILES.map((f) => file(era, f)))
    ).catch((e) => {
      D[era].ready = null;
      throw e;
    }));
  const pill = (h, era) => {
    h.root.querySelector('#eM').setAttribute('aria-pressed', era == 'modern');
    h.root.querySelector('#eV').setAttribute('aria-pressed', era == 'vintage');
  };
  // a good moment to build behind the scenes: the opening or between-shots screen is up and has settled (no switch under way, no entrance, letters or goal lamp playing, no tap just made)
  const resting = () => !busy && performance.now() >= hush && (!live || /title|wait/.test(live.root.className));
  const hands = (h, hand) => {
    h.root.querySelector('#hL').setAttribute('aria-pressed', hand != -1);
    h.root.querySelector('#hR').setAttribute('aria-pressed', hand == -1);
  };
  // the pictures on a look's screen, decoded before it is shown so nothing pops in (but never waited on for long)
  const pictures = (h, ms) => Promise.race([Promise.all([...h.root.querySelectorAll('img')].map((i) => i.decode?.().catch(() => {}))), wait(ms)]);

  // ---------------------------------------------------------------- tips
  // A puck with a few words beside it, one at a time, at centre ice as a rush is about to set off: he skates up to the puck a bit slower while it is read (the game asks: lead),
  // and it has dropped away before the blue line. None on the first two rushes, of your life or of a visit, and never on two running; it is about
  // the shot you just took (nothing that fits: no tip), and they never stop altogether but come further and further apart the more you have played; a move you use is not taught. The phone keeps the count.
  // Words in <b> stand out. (#tips in the address starts the count over, for trying them.)
  const TIP = (() => {
    const ic = {
        up: ['r', '<path d="M30 52V12M17 25L30 11L43 25"/>'],
        zig: ['b', '<path d="M8 38C14 16 24 16 30 32S46 48 52 24"/>'],
        toe: ['y', '<path d="M14 14C40 8 52 22 44 36C39 45 28 46 18 44M27 34L17 44L28 53"/>'],
        hold: ['p', '<path d="M30 54V26M19 36L30 25L41 36M14 11H46"/>'],
        wide: ['g', '<path d="M30 53C2 44 4 20 34 12M22 6L36 11.5L27 24"/>'],
        top: ['r', '<path d="M12 50V14H48V50M12 28H48"/><path d="M24 14V50M36 14V50" stroke-width="2.5"/>'],
        aim: ['r', '<path d="M30 52C30 36 24 26 14 16M12 30V14H28M34 40C36 32 40 26 47 20" />'],
        again: ['g', '<path d="M46 20A20 20 0 1 0 50 34M47 7V21H33"/>'],
        better: ['y', '<path d="M10 46L24 32L33 40L50 17M37 16H51V30"/>'],
      },
      T = {
        shoot: ['up', '<b>Flick up and let go</b> to shoot'],
        drag: ['zig', '<b>Drag side to side</b> to dangle'],
        toe: ['toe', '<b>Pull back</b> to toe drag'],
        fake: ['hold', '<b>Flick up and hold</b><br>to fake a shot'],
        wide: ['wide', '<b>Move thumb to one side</b><br>to go wide'],
        top: ['top', '<b>Flick harder</b> to go top shelf'],
        aim: ['aim', '<b>Flick to a side</b> to pick a corner'],
        goalie: ['better', '<b>He\u2019s learning,</b><br>switch up your moves'],
        reset: ['again', '<b>To reset the goalie,</b><br>tap the Dangle logo'],
      },
      FIRST = [3, 5, 8], // which of your rushes ever have one, to begin with: none before the third, never two running
      // rushes from one tip to the next, once those are over: more and more of them, for good ("tips shouldn't go away forever just become less and less as you play more")
      apart = (n) => (n <= 25 ? 5 : n <= 60 ? 9 : n <= 150 ? 16 : n <= 400 ? 28 : 45);
    let m = { n: 0, last: 0, c: {}, d: {} },
      last = null, // what the last rush was
      hist = [], // the last few since the opening screen
      next = '',
      v = 0, // rushes since the opening screen, the ones he stopped before a shot too
      el = null,
      tm = [];
    try {
      if (/\btips\b/.test(location.hash)) localStorage.removeItem('dangle-tips2');
      m = { ...m, ...JSON.parse(localStorage.getItem('dangle-tips2') || '{}') };
    } catch {}
    const keep = () => {
      try {
        localStorage.setItem('dangle-tips2', JSON.stringify(m));
      } catch {}
    };
    const gone = () => {
      tm.forEach(clearTimeout);
      tm = [];
      if (!el) return;
      const e = el;
      el = null;
      e.classList.add('out'); // it lets go and falls
      setTimeout(() => e.remove(), 400);
    };
    const show = (h, id, after, stay) => {
      gone();
      tm.push(
        setTimeout(() => {
          if (h != live) return;
          const e = document.createElement('div'),
            [i, w] = T[id];
          e.className = 'tips';
          e.setAttribute('role', 'status');
          e.innerHTML = `<div class="tip"><i class="${ic[i][0]}"><svg viewBox="0 0 60 60" aria-hidden="true">${ic[i][1]}</svg></i><span><em role="img" aria-label="Tip"><svg viewBox="0 0 26.3 10"><path fill-rule="evenodd" d="M0 0H9.4V2.6H6.2V10H3.2V2.6H0ZM11.6 0H14.6V10H11.6ZM17.2 0H22.2C24.9 0 26.3 1.4 26.3 3.5S24.9 7 22.2 7H20.2V10H17.2ZM20.2 2.4V4.7H21.8C22.8 4.7 23.3 4.3 23.3 3.55S22.8 2.4 21.8 2.4Z"/></svg></em><u>${w}</u></span></div>`;
          h.root.append(e);
          el = e;
          tm.push(setTimeout(gone, stay));
        }, after),
      );
    };
    // the tip for the rush about to start, or none
    const pick = (shots) => {
      const c = (id) => m.c[id] || 0,
        l = last,
        n = shots + 1, // this one, by the number on the scoreboard: the goalie learns by these, and going home resets him
        since = m.n - m.last,
        done = (k) => (m.d[k] || 0) >= 2 && (hist.length < 8 || hist.some((r) => r[k])); // he knows that one, and still uses it
      if (m.n < 3 || v < 3 || since < 2 || (m.n <= 8 && !FIRST.includes(m.n))) return;
      // he gets better: from the 10th shot and again from the 20th, the first time he has just made a save
      const save = l && l.k == 'save',
        g = n >= 20 && n < 30 ? 2 : n >= 10 && n < 20 ? 1 : 0;
      if (save && g && m.g != g && (c('goalie') < 4 || (since >= apart(m.n) && m.p != 'goalie'))) return (m.g = g), 'goalie';
      if (m.n > 8 && since < apart(m.n)) return;
      if (save && n >= 12 && m.p != 'reset' && c('reset') < c('goalie')) return 'reset'; // the next one after that one, and after a save too: how to start him over
      const no = (k, q) => !done(k) && !hist.slice(-q).some((r) => r[k]),
        // in order of how well they fit what just happened
        fit = [
          l && !l.shot && 'shoot', // he had it taken off him without ever letting one go
          l && !l.moves && !l.toe && 'drag',
          save && l.y < 0.45 && 'top',
          save && l.nx < 0.36 && 'aim',
          no('toe', 3) && 'toe',
          no('fake', 4) && 'fake',
          no('wide', 3) && 'wide',
        ].filter((id) => id && id != m.p && !(id == 'shoot' && m.d.shot >= 2)); // (never the same one twice running)
      return fit.sort((a, b) => c(a) - c(b))[0]; // the one seen least. Nothing that fits: nothing
    };
    return {
      m,
      ids: Object.keys(T),
      try: (id, stay) => live && show(live, id, 0, stay || 4000), // (for the checks)
      gone,
      // the game asks as a rush is about to set off: whether to start from further back, for the time to read a tip (1), or not (0). It is also when the tip is chosen
      lead(shots) {
        m.n++;
        v++;
        next = pick(shots) || '';
        if (next) (m.last = m.n), (m.p = next), (m.c[next] = (m.c[next] || 0) + 1);
        keep();
        return next ? 1 : 0;
      },
      // and it does
      go(h, fromTitle) {
        gone();
        if (next) show(h, next, fromTitle ? 760 : 380, fromTitle ? 2250 : 2050);
        next = '';
      },
      // the result is in
      end(h) {
        last = h.last?.() || null;
        if (!last) return;
        for (const k of ['toe', 'fake', 'wide', 'shot']) if (last[k]) m.d[k] = (m.d[k] || 0) + 1;
        hist.push(last);
        if (hist.length > 8) hist.shift();
        keep();
      },
      home() {
        gone();
        hist = [];
        last = null;
        v = m.g = 0;
      },
    };
  })();
  D.tips = TIP;

  // builds a look; `rush` means someone is waiting for it, otherwise it goes up in small steps while nothing much is happening
  // `later` means only its screen for now: the 3D waits for h.start()
  const make = (era, rush, later) => {
    const root = document.createElement('div'),
      still = new Image(),
      h = { era, root, rush, still, on: false, ready: false, last: performance.now() };
    root.className = 'look title';
    root.dataset.era = era;
    root.dataset.hold = ''; // being built: the still shows, nothing takes a tap, the button says so
    root.append(document.getElementById('t-' + era).content.cloneNode(true));
    still.className = 'still';
    still.alt = '';
    still.src = era + '/still.jpg';
    root.querySelector('canvas').after(still);
    pill(h, era);
    hands(h, store('dangle-hand'));
    // a screen's pieces slide in as it comes up (see the sheet): #ui gets `in` for a moment each time the between-shots screen appears,
    // and the look that opened the page drops its `data-in` once the opening screen has been left, so its entrance never plays twice
    let was = 'title',
      tm = 0;
    // analytics: which hand, a change of hand, and each result as its call comes up (all only pushes onto the list)
    const handNow = () => (root.querySelector('#hR').getAttribute('aria-pressed') == 'true' ? 'right' : 'left');
    AE.hand ||= handNow();
    root.querySelector('#hand').addEventListener('click', () =>
      setTimeout(() => {
        const v = handNow();
        if (h == live && AE.hand && v != AE.hand) TPA.ev('switch_hands', { hand: v });
        AE.hand = v;
      }, 0),
    );
    const call = root.querySelector('#call');
    if (call)
      new MutationObserver(() => {
        if (h != live || !AE.open || !call.classList.contains('on')) return;
        AE.open = false;
        TPA.ev('shot_end', { shot: AE.n, scored: call.firstElementChild?.getAttribute('aria-label') == 'Goal!', hand: handNow(), theme: h.era });
      }).observe(call, { attributes: true, attributeFilter: ['class'] });
    new MutationObserver(() => {
      const n = root.className.replace('look', '').trim(),
        ui = root.querySelector('#ui');
      if (n == was) return;
      if (h == live) {
        AE.hand = handNow();
        if (n == 'play') TIP.go(h, was == 'title');
        else if (n == 'wait') was == 'play' && TIP.end(h);
        else TIP.home();
        if (n == 'play') TPA.ev('shot_start', { shot: ++AE.n, hand: AE.hand, theme: h.era }), (AE.open = true);
        else if (n == 'title') TPA.ev('back_to_home', {}), (AE.n = 0), (AE.open = false);
      }
      // the screen that is coming up has the page to itself while it arrives. Between shots the next tap is usually a second or two away, and a stretch of building
      // would show as a hitch in the goalie and the crowd: there it only goes on once the screen has been left standing for 4 s (after a goal 6 s: the lamp's show)
      if (h == live) shh(n != 'wait' ? 700 : root.querySelector('#score.hit') ? 6000 : 4000);
      nudge();
      if (n == 'wait') {
        ui.classList.add('in');
        clearTimeout(tm);
        tm = setTimeout(() => ui.classList.remove('in'), 520);
      }
      // Tap to start: the big title does not just leave, it flies up into the corner and becomes the small one there
      if (n == 'play' && was == 'title' && !calmDown && h == live) {
        ui.classList.add('fly'); // before anything is measured: measuring starts the screen's fade, and with this on it waits until the title has landed (the usual lift is off too)
        const h1 = ui.querySelector('h1'),
          a = h1?.querySelector('svg')?.getBoundingClientRect(),
          b = root.querySelector('#home svg')?.getBoundingClientRect();
        if (a?.width && b?.width && h1.animate) {
          h1.style.transformOrigin = '0 0';
          // the picture can sit a little way inside the heading (a margin above it), and that gap shrinks with the rest: allow for it, or the title lands short
          const o = h1.getBoundingClientRect(),
            k = b.width / a.width;
          const fl = h1.animate([{ transform: 'translate(0px,0px) scale(1)', opacity: 1 }, { transform: `translate(${(b.left - o.left - (a.left - o.left) * k).toFixed(1)}px,${(b.top - o.top - (a.top - o.top) * k).toFixed(1)}px) scale(${k.toFixed(4)})`, opacity: 1 }], { duration: 440, easing: 'cubic-bezier(.5,0,.2,1)', fill: 'forwards' });
          const done = () => setTimeout(() => (fl.cancel(), (h1.style.transformOrigin = ''), ui.classList.remove('fly')), 300); // once the screen has faded out over it
          fl.finished.then(done, done);
        } else ui.classList.remove('fly');
      }
      if ('in' in root.dataset) n == 'play' && was == 'title' ? setTimeout(() => delete root.dataset.in, 600) : delete root.dataset.in;
      was = n;
    }).observe(root, { attributes: true, attributeFilter: ['class'] });
    // its own picture is up: the still dissolves into it (or just goes, if nobody is looking)
    h.show = (seen) => {
      delete root.dataset.hold;
      if (!still.isConnected) return;
      if (!seen || !still.animate) return still.remove();
      requestAnimationFrame(() => still.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 300, easing: 'ease-out' }).finished.then(() => still.remove()));
    };
    // a tap anywhere on the toggle flips it
    root.querySelector('#eM').onclick = root.querySelector('#eV').onclick = (e) => flip(other(era), e.currentTarget);
    // a thumb coming down on the switch: the other look's pictures are got ready before it lifts
    root.querySelector('#era').addEventListener('pointerdown', () => {
      const o = kept[other(era)];
      if (!o) return;
      pictures(o, 0);
      // ...and the rink itself is woken: full-size buffers and one picture drawn out of sight (the first switch stalled 120 ms on a phone doing this as the wipe began).
      // If the thumb slides off and nothing is switched, it is put away again.
      if (o.ready && o != live && !busy && o.wake) {
        const q = live.state?.().q;
        if (!(window.DANGLEENG && window.DANGLEENG.ws))
          try {
            o.wake(q);
          } catch {}
        else
          // (not inside the touch: the buffers in the next frame, the picture out of sight in the one after; a switch that gets there first does it all itself)
          requestAnimationFrame(() => {
            if (o == live || busy) return;
            try {
              o.wake(q, 1);
            } catch {}
            requestAnimationFrame(() => {
              if (o == live || busy) return;
              try {
                o.wake(q, 2);
              } catch {}
            });
          });
        clearTimeout(o.nap);
        o.nap = setTimeout(() => o != live && !busy && o.rest?.(), 3000);
      }
    });
    h.quick = () => h.rush;
    h.soon = () => performance.now() < IN + 2050; // the opening screen is still settling in: work behind it in smaller bites
    // waits for a quiet moment, and then for the frame after it to have been drawn
    h.pause = () =>
      new Promise((r) => {
        let tm = 0;
        const go = () => {
          clearTimeout(tm);
          if (h.rush || (resting() && !document.hidden && (h == live || !live?.ahead?.()))) {
            waiting.delete(go);
            requestAnimationFrame(() => setTimeout(r, 0));
          } else {
            waiting.add(go);
            tm = setTimeout(go, Math.min(1000, Math.max(30, hush - performance.now() + 5)));
          }
        };
        go();
      });
    h.idle = () =>
      new Promise((r) => {
        const go = () => {
          if (h.dead) return; // (never again)
          if (up && performance.now() > IN + (h == live && !window.DANGLEGENTLE ? 700 : 2050) && resting() && !document.hidden && !live.root.classList.contains('rp') && (h == live || (!live.ahead?.() && /\btitle\b/.test(live.root.className)))) requestAnimationFrame(() => setTimeout(r, 0));
          else setTimeout(go, Math.min(400, Math.max(60, hush - performance.now() + 5)));
        };
        go();
      });
    h.breathe = async () => {
      if (h.dead) throw new Error('dropped');
      // behind the opening screen it works in longer stretches than behind the between-shots view: nothing there is moving fast enough to show it
      if (h.rush || performance.now() - h.last < (live && /title/.test(live.root.className) ? SLICE : 5)) return;
      window.SLICES?.push([Math.round(performance.now() - h.last), new Error().stack.split('\n')[2]?.match(/:(\d+):\d+\)?$/)?.[1]]); // for firstflip.py: how long each stretch of building ran, and where it stopped
      live?.calm?.(20);
      await h.pause();
      h.last = performance.now();
    };
    root.querySelector('canvas').addEventListener('webglcontextlost', () => {
      if (h.dead) return;
      if (h == live || !live) {
        // the device took the 3D away: a fresh page brings it back. It starts lighter for a while and keeps one rink only; when it happens again within three minutes, it is not tried over and over
        const was = lost();
        store('dangle-lost', JSON.stringify([...was, { t: Date.now(), at: D.at(), era, rp: root.classList.contains('rp'), s: Math.round(performance.now() / 1000) }].slice(-6)));
        try {
          const k = JSON.parse(store('dangle-slow') || '{}');
          if (typeof k == 'object') store('dangle-slow', JSON.stringify({ ...k, l: 4, x: 0, good: 0 }));
        } catch {}
        store('dangle-two', '2,' + Date.now());
        solo = true; // (so leaving the page does not wipe that note)
        if (was.some((e) => Date.now() - e.t < 18e4)) return no3d();
        return location.reload();
      }
      h.dead = true;
      solo = true;
      if (kept[era] == h) delete kept[era];
      root.remove();
    });
    page.append(root);
    kept[era] = h;
    h.start = () =>
      (h.done ??= load(era, h)
        .then(() => window.DANGLEFONTS) // its own fonts are in before anything is painted with them
        .then(() => window.DANGLESND?.up) // sound asked for (#sound-N): its worker gets going first, so it works beside the build, not after it
        // with the loading board up, two pictures are let through before the build takes the page over: the board's slide in from the top starts in the first
        // and then runs by itself beside the build (started in the same breath as the build, it stayed out of sight until the build's first pause)
        .then(() => (document.getElementById('ld') ? Promise.race([new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))), wait(150)]) : 0))
        .then(() => ((h.last = performance.now()), D[era].game(h, D[era])))
        .then(() => {
          h.ready = true;
          if (!h.held) h.show(false); // nobody has it on screen: no need for the still any more
          pictures(h, 0);
        })
        .catch((e) => {
          if (kept[era] == h) delete kept[era];
          h.dead = true;
          root.remove();
          throw e;
        }));
    D.prof?.look(h);
    if (!later) h.start();
    return h;
  };
  const drop = (h) => {
    h.dead = true;
    if (kept[h.era] == h) delete kept[h.era];
    h.kill?.();
    h.root.remove();
  };
  // the other rink, ready behind the scenes
  const prepare = async (fast) => {
    const era = other(live.era);
    if (solo || kept[era]) return;
    store('dangle-two', [+strikes[0] + 1, Date.now()].join());
    const h = make(era, !!fast); // `fast`: the page is waiting for it behind the loader, so it goes up flat out
    try {
      await h.done;
      if (h != live && !busy) h.rest();
    } catch {}
    D.at2 ??= Math.round(performance.now());
    setTimeout(() => store('dangle-two', null), 15000);
  };
  addEventListener('pagehide', () => solo || store('dangle-two', null));
  document.addEventListener('visibilitychange', () => {
    if (document.hidden && !solo) store('dangle-two', null); // put away by hand, not a crash (a crash never gets to say anything)
    nudge();
  });

  // the new rink opens up in a circle from under your thumb, the old one holding still beneath it
  const iris = async (h, from) => {
    if (!h.root.animate) return;
    if (calmDown) return h.root.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 250 }).finished;
    const b = from?.getBoundingClientRect(),
      x = b?.width ? b.left + b.width / 2 : innerWidth / 2,
      y = b?.width ? b.top + b.height / 2 : innerHeight / 2,
      r = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y)) + 14,
      r0 = Math.min(b?.width ? Math.min(b.width, b.height) * 0.42 : 0, r * 0.2), // it starts the size of the picture you pressed, not from a point
      o = { duration: WIPE, easing: 'cubic-bezier(.3,.1,.2,1)' }, // off quickly, then it settles over the far corner
      ring = document.createElement('div');
    ring.id = 'ring';
    ring.className = h.era;
    Object.assign(ring.style, { left: x - r + 'px', top: y - r + 'px', width: r * 2 + 'px', height: r * 2 + 'px' });
    page.append(ring);
    ring.animate([{ transform: `scale(${r0 / r})` }, { transform: 'scale(1)' }], o);
    try {
      const q = h.root.getBoundingClientRect(), // the circle is cut in the rink's own box, which need not start at the corner of the screen
        at = `at ${x - q.left}px ${y - q.top}px`;
      await h.root.animate([{ clipPath: `circle(${r0}px ${at})` }, { clipPath: `circle(${r}px ${at})` }], o).finished;
    } finally {
      ring.remove();
    }
  };
  // the loading board once more, in the coming rink's colours, while a phone that keeps one rink at a time changes over
  const board = (era) => {
    const b = LD.cloneNode(true),
      bar = b.querySelector('u'),
      num = b.querySelector('em'),
      t0 = performance.now();
    b.classList.remove('out');
    b.classList.add('held');
    b.classList.toggle('v', era == 'vintage');
    b.querySelector('.logo')?.remove();
    bar.style.cssText = 'transition:none;transform:scaleX(0)';
    num.textContent = '1%';
    document.body.append(b);
    b.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 160, easing: 'ease-out' });
    bar.getBoundingClientRect();
    bar.style.cssText = 'transition:transform 5s cubic-bezier(.15,.6,.3,1);transform:scaleX(.96)';
    const iv = setInterval(() => (num.textContent = Math.round(96 * (1 - Math.exp(-(performance.now() - t0) / 1700))) + 1 + '%'), 60);
    return {
      up: wait(190),
      away() {
        clearInterval(iv);
        num.textContent = '100%';
        bar.style.cssText = 'transition:transform .12s;transform:scaleX(1)';
        setTimeout(() => b.classList.add('out'), 140);
        setTimeout(() => b.remove(), 1000);
      },
    };
  };
  const above = (h, old) => {
    h.root.style.zIndex = 2;
    old.root.style.zIndex = 1;
  };
  async function flip(era, from) {
    if (busy || !live || era == live.era) return;
    busy = true;
    const old = live,
      st = old.state();
    pill(old, era); // the switch answers at once
    try {
      let h = solo ? null : kept[era];
      if (h?.warm && !h.ready) {
        // built, and only running through a rush out of sight: that stops at its next breath, so there is nothing to wait for
        h.rush = true;
        nudge();
        await h.done;
      }
      if (h?.ready) {
        // it's there already: show it (its pictures were decoded when it was built, and again as the thumb came down)
        old.on = false;
        above(h, old);
        h.resume(st);
        h.calm(45); // the wipe
        live = h;
        h.root.dataset.on = '';
        await iris(h, from);
        delete old.root.dataset.on;
        pill(old, old.era);
        old.rest();
      } else {
        // Not built yet (asked for early, or a phone that keeps one rink at a time): the wipe opens at once all the same, onto a still of the other rink
        // with its screen already laid out, and the real thing takes the still's place as soon as it is up. Between shots only the still: a rush is coming.
        h ??= make(era, false, true);
        h.held = true;
        hands(h, st.h);
        h.root.dataset.hold = st.w ? 'away' : '';
        above(h, old);
        await pictures(h, 60);
        const cover = solo && board(era); // (it used to be the still picture of the rink, soft and frozen for seconds: 'My first click to vintage flashed a low res image')
        if (cover) await cover.up;
        old.on = false; // the old rink holds still under the wipe
        h.root.dataset.on = '';
        if (!solo) h.start(); // it goes on building in small steps under the wipe
        const got = solo && load(era).catch(() => 0);
        if (!cover) await iris(h, from);
        if (solo && !(await got)) {
          cover.away();
          drop(h); // no connection: stay as we were
          old.resume(st);
          throw 0;
        }
        delete old.root.dataset.on;
        if (solo) {
          drop(old); // one rink at a time: the old one goes before the new one is built
          live = null;
        }
        h.rush = true; // nothing is moving on screen now: everything it has
        nudge();
        try {
          await h.start();
        } catch (e) {
          if (!solo) {
            // no connection: back to the one we had
            old.root.dataset.on = '';
            old.resume(st);
            throw e;
          }
          store('dangle-era', era);
      TPA.ev('switch_theme', { theme: era });
          return location.reload();
        }
        h.resume(st);
        live = h;
        if (cover) h.still.remove(); // (under the board: nothing to dissolve)
        h.show(true);
        cover?.away();
        if (!solo) {
          pill(old, old.era);
          old.rest();
        }
      }
      store('dangle-era', era);
      TPA.ev('switch_theme', { theme: era });
    } catch {
      if (live == old) pill(old, old.era); // stay as we were
    }
    busy = false;
    nudge();
  }
  // a thumb has just come down: whatever it starts gets the next half second to itself
  for (const t of ['pointerdown', 'keydown']) addEventListener(t, () => shh(500), true);
  // iOS: no copy menu, magnifier or text selection while a thumb is held down. Buttons still get their taps.
  const quiet = (e) => {
    if (e.cancelable && !e.target.closest?.('button')) e.preventDefault();
  };
  if (!/\blighttouch\b/.test(location.hash)) {
    // (test word #lighttouch: touches are only listened to, see the head of the page; the style sheet alone keeps selection and scrolling off)
    document.addEventListener('touchstart', quiet, { passive: false });
    document.addEventListener('touchmove', quiet, { passive: false });
  }
  for (const t of ['contextmenu', 'selectstart', 'dragstart']) document.addEventListener(t, (e) => e.preventDefault());

  // test links for the title's entrance: an address ending in #title-a ... #title-d puts t-a ... t-d on the page (see the sheet); without one the title stands still.
  // `lv` goes on once the first rink is live. The written title (b) is shown through a mask (#pen, made by tips/penmake.py) only while it is being written.
  const tt = /\btitle-([a-d0])\b/i.exec(location.hash)?.[1].toLowerCase() || 'a', // the deke-in is the title's entrance; #title-b, c, d try the others, #title-0 none
   
    TITLE = () => {
      const h = document.documentElement,
        g = tt == 'b' && !calmDown && first.root.querySelector('#ui .wr');
      h.classList.add('lv');
      if (!g || !document.getElementById('pen')) return;
      g.setAttribute('mask', 'url(#pen)');
      setTimeout(() => g.removeAttribute('mask'), 2600);
    };
  if (tt) document.documentElement.classList.add('t-' + tt);
  { const pk = /\bpuck-([134])\b/.exec(location.hash)?.[1]; if (pk) document.documentElement.classList.add('pk-' + pk); } // (the puck's arrival, being tried)
  // Both rinks are built before the opening screen shows, behind a small loader over the still: after that the look switch is always instant.
  document.documentElement.classList.add('ld');
  // The loading screen: the rink's still, dimmed, and a scoreboard hung over it with the owl, WARMING UP, a percentage and a bar. The bar is moved by
  // the browser's own compositor (a long transition toward the next milestone), so it keeps moving while the page is busy building a rink; the number
  // follows it when the page gets a turn. When all is ready the board drops away, the dimming lifts and the opening screen makes its entrance.
  document.body.insertAdjacentHTML(
    'beforeend',
    '<div id="ld" role="progressbar" aria-label="Loading" data-nosnippet><svg class="rk" aria-hidden="true" fill="none" stroke-linejoin="round"><g opacity=".42"><line x1="5.0%" x2="94.99999999999999%" y1="12.12%" y2="12.12%" stroke="#ff8d84" stroke-width="2.5"/><svg x="43.45%" y="12.12%" width="13.1%" height="1" viewBox="-6.0 -6.0 12 12" preserveAspectRatio="xMidYMid slice" overflow="visible" style="display:block"><g stroke="#ff8d84"><path d="M-8.4 0A8.4 8.4 0 0 0 8.4 0Z" fill="#6fb4ff" fill-opacity=".22" stroke-width=".55"/><path d="M-5.6 -4.6H5.6M-5.6 -2.3H5.6M-2.8 -6.9V0M0 -6.9V0M2.8 -6.9V0" stroke="#ffffff" stroke-opacity=".5" stroke-width=".28"/><path d="M-5.6 0V-5.2Q-5.6 -6.9 -3.9 -6.9H3.9Q5.6 -6.9 5.6 -5.2V0" stroke-width="1"/></g></svg><svg x="7.42%" y="30.7%" width="37.12%" height="1" viewBox="-17.0 -17.0 34 34" preserveAspectRatio="xMidYMid slice" overflow="visible" style="display:block"><g stroke="#ff8d84" stroke-width=".6"><circle r="15"/><circle r="1.1" fill="#ff8d84" stroke="none"/><path stroke-width=".5" d="M-2 -4.75V-1.6H-5.5M2 -4.75V-1.6H5.5M-2 4.75V1.6H-5.5M2 4.75V1.6H5.5M-15 -2.4h-2M-15 2.4h-2M15 -2.4h2M15 2.4h2"/></g></svg><svg x="55.46%" y="30.7%" width="37.12%" height="1" viewBox="-17.0 -17.0 34 34" preserveAspectRatio="xMidYMid slice" overflow="visible" style="display:block"><g stroke="#ff8d84" stroke-width=".6"><circle r="15"/><circle r="1.1" fill="#ff8d84" stroke="none"/><path stroke-width=".5" d="M-2 -4.75V-1.6H-5.5M2 -4.75V-1.6H5.5M-2 4.75V1.6H-5.5M2 4.75V1.6H5.5M-15 -2.4h-2M-15 2.4h-2M15 -2.4h2M15 2.4h2"/></g></svg><svg x="23.8%" y="76.22%" width="4.37%" height="1" viewBox="-2.0 -2.0 4 4" preserveAspectRatio="xMidYMid slice" overflow="visible" style="display:block"><circle r="1.1" fill="#ff8d84"/></svg><svg x="71.83%" y="76.22%" width="4.37%" height="1" viewBox="-2.0 -2.0 4 4" preserveAspectRatio="xMidYMid slice" overflow="visible" style="display:block"><circle r="1.1" fill="#ff8d84"/></svg><line x1="3.6%" x2="96.39999999999999%" y1="71.58%" y2="71.58%" stroke="#6fb4ff" stroke-width="8"/><line x1="3.6%" x2="96.39999999999999%" y1="94.8%" y2="94.8%" stroke="#ff8d84" stroke-width="8"/><svg x="31.44%" y="94.8%" width="37.12%" height="1" viewBox="-17.0 -17.0 34 34" preserveAspectRatio="xMidYMid slice" overflow="visible" style="display:block"><circle r="15" stroke="#6fb4ff" stroke-width=".6"/><circle r="1.2" fill="#6fb4ff"/></svg><rect x="3.6%" y="1.9%" width="92.8%" height="130%" rx="26.2%" stroke="#ffffff" stroke-opacity=".5" stroke-width="4"/></g></svg><div class="lb"><svg viewBox="0 0 768 768" aria-hidden="true"><circle cx="384" cy="384" r="370" fill="var(--o1)"/><circle cx="384" cy="384" r="340" fill="var(--o4)"/><circle cx="384" cy="384" r="322" fill="var(--o2)"/><circle cx="384" cy="384" r="300" fill="var(--o3)"/><path d="M194 169Q264 234 384 226Q504 234 574 169Q619 414 504 549Q384 634 264 549Q149 414 194 169Z" fill="var(--o4)"/><circle cx="300" cy="354" r="82" fill="var(--o2)"/><circle cx="304" cy="354" r="42" fill="var(--o5)"/><circle cx="468" cy="354" r="82" fill="var(--o2)"/><circle cx="464" cy="354" r="42" fill="var(--o5)"/><path d="M356 296L219 246M412 296L549 246" stroke="var(--o5)" stroke-width="22" stroke-linecap="round"/><path d="M360 400L408 400L384 462Z" fill="var(--o5)"/><path d="M310 480l24 22l24-22M360 480l24 22l24-22M410 480l24 22l24-22M335 520l24 22l24-22M385 520l24 22l24-22" fill="none" stroke="var(--o1)" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/></svg><b>GATHERING FLOW</b><em>0%</em><i><u></u></i></div></div>',
  );
  if (document.documentElement.dataset.era == 'vintage') document.getElementById('ld').classList.add('v');
  if (window.DANGLEVER) document.getElementById('ld').insertAdjacentHTML('beforeend', '<small id="ver">' + window.DANGLEVER + '</small>'); // which version this is, small at the foot of the loading screen
  // Android (and desktop Chrome) say when the game can be installed: only then is there an Install button, top left on the opening screen, the twin of the
  // sound button. It asks the browser's own question, goes away once answered or once installed, and never shows on an iPhone (Safari has no such event:
  // there the game is added from the share menu) or inside a frame.
  {
    let ask = null,
      b = null;
    addEventListener('beforeinstallprompt', (e) => {
      e.preventDefault();
      ask = e;
      if (!b) {
        b = document.createElement('button');
        b.id = 'inst';
        b.type = 'button';
        b.setAttribute('aria-label', 'Install Dangle on this device');
        b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v11m0 0l-4.5-4.5M12 14l4.5-4.5M5 19h14" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/></svg><span>Install</span>';
        for (const t of ['pointerdown', 'pointerup', 'touchstart', 'touchend', 'mousedown', 'mouseup', 'click']) b.addEventListener(t, (ev) => ev.stopPropagation()); // a tap on it is not a tap to start
        b.addEventListener('click', async () => {
          const q = ask;
          if (!q) return;
          ask = null;
          b.classList.remove('can');
          try {
            q.prompt();
            await q.userChoice;
          } catch {}
        });
        document.body.appendChild(b);
      }
      b.classList.add('can');
    });
    addEventListener('appinstalled', () => {
      ask = null;
      b && b.classList.remove('can');
    });
  }
  // The game's height is the height of the box it is drawn in, not the window's: installed on an iPhone's home screen the window reports itself
  // short by the status bar, and a dark band was left along the bottom ("Add to home screen iOS has this bar at the bottom").
  window.DANGLEH = () => {
    const h = document.querySelector('.look[data-on]')?.getBoundingClientRect().height || 0;
    return Math.round(h && document.documentElement.classList.contains('isa') ? h : Math.max(innerHeight, h)); // (installed on an iPhone the box is shorter than the screen: it starts below the camera's bar)
  };
  // a desktop window: the opening screen's column is laid out 820 high and scaled to fit (see the style sheet), so it is spaced the same at every window size
  {
    const dk = () => document.documentElement.style.setProperty('--dk', Math.max(0.55, Math.min(1.35, innerHeight / 820)).toFixed(4));
    // and a wide one is letter-boxed: the game is 1000 across at most, centred (the style sheet narrows the rinks' boxes; the games ask here for the width)
    const wide = matchMedia('(hover:hover) and (pointer:fine) and (min-width:1001px) and (min-height:481px)');
    window.DANGLEW = () => (wide.matches ? 1000 : innerWidth);
    dk();
    addEventListener('resize', dk);
  }
  const fresh = async () => {
    const t0 = performance.now();
    let over = false;
    Promise.resolve(window.DANGLEFRESH).then(() => (over = true));
    for (;;) {
      await Promise.race([window.DANGLEFRESH, wait(120)]);
      if (over) return;
      const g = window.DANGLEGET, // { t: when the newer build was asked for, k: how much of it is here, 0 to 1 }
        been = performance.now() - t0,
        left = g ? (g.k > 0.03 ? ((performance.now() - g.t) * (1 - g.k)) / g.k : 1e9) : 1e9;
      if (been > 6000 || (left < 1e9 ? been > 700 && left > 2500 : been > (g ? 1800 : 700))) break; // ('When I have a slow connection the game doesn't load from offline and just takes forever')
    }
    await Promise.race([window.DANGLEKEPT?.(), wait(3000)]); // a whole newer build that came in behind the last visit: that one, then (it is on the phone already)
  };
  const LD = document.getElementById('ld'),
    ldN = LD.querySelector('em'),
    ldB = LD.querySelector('u');
  let ldShown = 0,
    ldAt = 0, // the number shown
    ldTo = 0,
    ldT0 = 0,
    ldMs = 1;
  // The page has just reloaded itself into a newer build: the board was already up, so it is simply there again (no second entrance) and the count
  // carries on from where it was ("I saw the loader come in and then leave and then come in again").
  try {
    const n = +sessionStorage.getItem('dangle-ld');
    sessionStorage.removeItem('dangle-ld');
    if (n > 0) {
      LD.classList.add('held');
      ldShown = ldAt = ldTo = Math.min(96, n);
      ldN.textContent = ldShown + '%';
      ldB.style.transform = `scaleX(${ldShown / 100})`;
    }
  } catch {}
  // on to the next milestone: the bar glides there over `ms`, the number counts up with it
  const prog = (to, ms) => {
    // (from where the number really is: it is eased, and this used to take the uneased place, which is behind it, so the count stepped back at each milestone)
    const k = Math.min(1, (performance.now() - ldT0) / ldMs);
    ldAt = ldAt + (ldTo - ldAt) * (1 - (1 - k) ** 2);
    ldTo = Math.max(to, ldAt);
    ldT0 = performance.now();
    ldMs = ms;
    ldB.style.transition = `transform ${ms}ms cubic-bezier(.2,.6,.3,1)`;
    ldB.style.transform = `scaleX(${ldTo / 100})`;
  };
  (function count() {
    if (!LD.isConnected) return;
    const k = Math.min(1, (performance.now() - ldT0) / ldMs);
    ldShown = Math.max(ldShown, Math.round(ldAt + (ldTo - ldAt) * (1 - (1 - k) ** 2))); // and it never counts down, whatever happens
    ldN.textContent = ldShown + '%';
    requestAnimationFrame(count);
  })();
  requestAnimationFrame(() => prog(42, 2600)); // the files coming in and the first rink going up
  let up = false;
  const beat = (v) => {
      try {
        return v ? localStorage.setItem('dangle-beat', v) : localStorage.getItem('dangle-beat');
      } catch {}
    },
    steady = () =>
      new Promise((res) => {
        const fast = beat() == '120',
          t0 = performance.now();
        let last = 0,
          ok = 0;
        const f = (t) => {
          ok = last && t - last < (fast ? 10.5 : 21) ? ok + 1 : 0;
          last = t;
          if (ok >= (fast ? 24 : 12) || performance.now() - t0 > (fast ? 3200 : 1500) || document.hidden) return (D.warm = Math.round(performance.now() - t0)), res();
          requestAnimationFrame(f);
        };
        requestAnimationFrame(f);
      });
  // what this screen can do is remembered for next time: eight seconds in, the middle one of 40 frame gaps
  setTimeout(() => {
    const g = [];
    let last = 0;
    const f = (t) => {
      if (last) g.push(t - last);
      last = t;
      if (g.length < 40) requestAnimationFrame(f);
      else beat(g.sort((a, b) => a - b)[20] < 10.5 ? '120' : '60');
    };
    document.hidden || requestAnimationFrame(f);
  }, 12000);
  const first = make(document.documentElement.dataset.era, true);
  // The loading screen is a plain wall in the rink's colour with the logo on it, where the opening screen has it, and the board. The logo is a copy,
  // laid exactly over the real one (which waits out of sight): when all is ready the wall falls away to the bottom, the board with it, the copy
  // gives its swing in place and then the real one is simply there.
  let ldLogo = null;
  const ldPlace = () => {
    const r = first.root.querySelector('#ui .logo')?.getBoundingClientRect();
    if (!ldLogo || !r?.width) return;
    Object.assign(ldLogo.style, { left: r.left + 'px', top: r.top + 'px', width: r.width + 'px', height: r.height + 'px', visibility: 'visible' });
    // while loading it sits just above the board, in the middle of the screen; when the wall falls it rides up to its place and settles with a sway
    const b = { top: LD.getBoundingClientRect().top + LD.querySelector('.lb').offsetTop }; // where the board hangs, not where it is while it slides in (measured mid-slide, the logo started high and then dropped)
    if (!LD.classList.contains('out')) ldLogo.style.setProperty('--dy', Math.max(0, b.top - 26 - r.height - r.top).toFixed(1) + 'px');
  };
  {
    const l = first.root.querySelector('#ui .logo');
    if (l) {
      ldLogo = l.cloneNode(true);
      LD.append(ldLogo);
      document.documentElement.classList.add('lgo', 'lg1');
      addEventListener('resize', ldPlace);
      const lt = setInterval(() => (LD.isConnected && !LD.classList.contains('out') ? ldPlace() : clearInterval(lt)), 120); // the screen is laid out a moment from now, and fonts and pictures can still nudge it
    }
  }
  first.held = true;
  let IN = performance.now(); // ... which takes 2 s from here (see the sheet: the puck is the last thing to settle)
  // once it is over the page forgets it was made: from then on the pieces carry no finished animations, and leaving the screen is the plain case (see the sheet)
  first.root.dataset.on = '';
  ldPlace(); // at once (the screen is laid out here and now): the logo is on the loading screen from its first picture, not a moment later
  delete document.documentElement.dataset.era; // from here on each look carries its own
  const hot = window.claude?.hot,
    start = (d) =>
      first.done.then(
        async () => {
          live = first;
          prog(solo ? 86 : 74, solo ? 700 : 2400); // the second rink
          if (!solo) for (let i = 0; i < 3 && D.two() < 2; i++) await (i && wait(400 * i), prepare(true).catch(() => 0));
          prog(90, 500); // the music and the sounds // (a phone that keeps one rink at a time skips this and builds the other when asked)
          await Promise.race([D.settle?.(), wait(250)]); // the music hands its pieces to the decoder now, behind the loader, not on the opening screen's first second (music.js; nothing to wait for with #quiet)
          const st = first.state();
          first.resume({ ...st, ...(d?.n ? { g: d.g, n: d.n, y: d.y } : {}), ...(d?.h ? { h: d.h } : {}), w: false });
          first.calm(240); // the first 4 s: Neil's iPhone ran at 43 a second for 3 s here, then a steady 60 for the rest of the visit
          await window.DANGLESND?.ready;
          // The rink is live and drawing now, out of sight under the still. It is not shown until it runs smoothly: a phone's first second or two of a
          // new page is its worst (pictures still going to the graphics chip, a 120-a-second screen not yet up to speed: Neil's iPhone made 44 frames a
          // second for the first two seconds of the opening screen, then 120). So the loader stays up until frames come evenly at the screen's own pace
          // (at 120 if this phone has been seen to do 120 before), or for a few seconds at most.
          prog(98, 1400); // and a moment for the rink to get up to speed
          if (/\bholdload\b/.test(location.hash)) await new Promise(() => 0); // a test link: the loading screen stays up, to be looked at
          await fresh(); // served from its own address: a newer build, if the network has one, is taken now (the page reloads into it) and never once the game is showing
          window.DANGLEUP = true;
          await steady();
          prog(100, 160);
          first.show(true); // sound asked for (#sound-N): its buffers are made before the opening screen shows, never during play
          D.at1 = Math.round(performance.now());
          up = true;
          document.documentElement.classList.remove('ld');
          ldPlace();
          LD.classList.add('out'); // the wall and the board drop away
          setTimeout(() => (LD.remove(), document.documentElement.classList.remove('lgo'), removeEventListener('resize', ldPlace)), 1100);
          first.root.dataset.in = ''; // the opening screen makes its entrance now, once
          IN = performance.now();
          setTimeout(() => /title/.test(first.root.className) && delete first.root.dataset.in, 2100);
          setTimeout(TITLE, 30); // the rink is live and the page can draw again: the part of a title entrance that needs it
          setTimeout(prepare, Math.max(320, IN + 2050 - performance.now())); // the other rink starts going up as soon as this one has faded in and the opening screen's entrance is over: its files are here already (see the head of the page)
        },
        () => {
          let gl3 = false; // (a browser without 3D is told that, not to check its connection)
          let why = '';
          try {
            const c = document.createElement('canvas');
            c.addEventListener('webglcontextcreationerror', (e) => (why = e.statusMessage || ''));
            gl3 = !!c.getContext('webgl2');
            if (!gl3) why = (document.createElement('canvas').getContext('webgl') ? 'webgl 1 only. ' : '') + why;
          } catch (e) {
            why += ' ' + e;
          }
          if (gl3) page.innerHTML = `<div class="look" data-on><div id="msg">Couldn’t load the game. Check your connection and reload.</div></div>`;
          else no3d(why);
          document.documentElement.classList.remove('ld');
          LD.remove(); // it used to stay in front of the message
        },
      );
  D.now = () => (up ? live?.era : undefined);
  TPA.hold = () => !!(live && up && /\bplay\b/.test(live.root.className));
  D.at = () => (live && up ? live.root.className.replace('look', '').trim() : 'loading');
  D.eye = () => live?.eye?.();
  D.two = () => Object.values(kept).filter((h) => h.ready).length;
  // test links for the counter (see counter.js): only an address ending in #lamp-a, #lamp-b or #lamp-c ever loads lamps.js
  const trial = () => {
    if (!/^#lamp/i.test(location.hash)) return;
    LAMPS();
    if (document.getElementById('more')) return;
    const s = document.createElement('script');
    s.id = 'more';
    s.src = 'lamps.js';
    document.head.append(s);
  };
  addEventListener('hashchange', trial);
  trial();
  hot?.snapshot?.(() => live?.state?.() ?? {});
  hot?.ready ? hot.ready(start) : start(hot?.data);
}

