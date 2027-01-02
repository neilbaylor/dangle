// The organ (his own tracks, cut to loops and stings; see /home/claude/music): a theme on the opening screen that fades out as the first rush starts,
// a sting on a goal, another on a save or a miss, and a quiet riff while the game waits for the next tap. Nothing else in the game makes sound.
// It stands apart from the game: it only watches which screen is up (DANGLE.at()) and the call (#call), and never touches a frame.
// A page may not make a sound before it has been touched, and the first touch is usually the tap that starts the game: then the theme plays over the skate to the puck and fades.
(() => {
  const AC = window.AudioContext || window.webkitAudioContext,
    off = /\bquiet\b/.test(location.hash + location.search);
  if (!AC || off) return void document.documentElement.classList.add('nosnd'); // no switch either
  // The Sound switch on the opening screen (one in each rink's page, #snd): on unless it has been turned off, and remembered. Off, nothing is fetched and no sound output is opened.
  // A test link for rink sounds (#sound-1..3, sound.js) starts with it on. DANGLE.soundOff tells sound.js to keep quiet too.
  const store = (v) => {
      try {
        return v === undefined ? localStorage.getItem('dangle-sound') : localStorage.setItem('dangle-sound', v);
      } catch {
        return null;
      }
    },
    trial = /\bsound-\d\b/.test(location.hash);
  let rinkAsked = false,
    want = store() != '0', // on unless it has been turned off (it used to be off until turned on)
    begun = false;
  const P = {
      // file, loudness, and for a loop where it turns round (s in the file; a quarter second of the tune is kept on either side, so a decoder's small offset cannot be heard)
      // each rink has its own: an old organ in the old barn, an arena track in the new one 
      'vintage/home': { v: 0.5, a: 0.25, b: 15.13431 },
      'vintage/goal': { v: 0.6, n: 3 }, // three cuts of each sting, played in no fixed order and never the same one twice running
      'vintage/miss': { v: 0.4, n: 3 },
      'vintage/vamp': { v: 0.2, a: 0.25, b: 7.5037 },
      'modern/home': { v: 0.42, a: 0.25, b: 15.21651 },
      'modern/goal': { v: 0.5, n: 3 },
      'modern/miss': { v: 0.6, n: 4 }, // made for a phone speaker by /home/claude/music/phone.py, like the rest of this rink's
      'modern/vamp': { v: 0.32, a: 0.25, b: 8.25202 },
    },
    order = [],
    buf = {}, // by file: vintage/goal2
    last = {},
    on = {}; // what is sounding: { src, g, end }
  let ctx = null,
    was = 'loading',
    left = 0, // when the opening screen was last left
    heard = false,
    seen = null,
    tries = 0,
    vt = 0,
    shown = 0, // when the opening screen came up
    veil = null, // what all the music passes through: open, but for a replay
    air = null,
    slow = 1,
    opened = false,
    mine0 = 99; // where in the order the other rink's pieces begin
  // the horn and the goal sting overlap: the sting starts under the horn HORN seconds in and swells over SWELL seconds, full just as the horn dies away
  const HORN = 0.7,
    SWELL = 1.5;
  const at = () => window.DANGLE?.at?.() ?? 'loading',
    era = () => window.DANGLE?.now?.() || document.querySelector('.look[data-on]')?.dataset.era || 'modern', // (while loading: the rink that is about to open)
    all = (k, s) => (stop('vintage/' + k, s), stop('modern/' + k, s)),
    mine = (k) => on[era() + '/' + k],
    now = () => ctx.currentTime,
    stop = (k, s) => {
      const o = on[k];
      if (!o) return;
      delete on[k];
      const t = now();
      o.g.gain.cancelScheduledValues(t);
      o.g.gain.setValueAtTime(o.g.gain.value, t);
      o.g.gain.linearRampToValueAtTime(0, t + s);
      try {
        o.src.stop(t + s + 0.05);
      } catch {}
    },
    play = (k, when = 0, fade = 0.02) => {
      k = era() + '/' + k;
      const p = P[k];
      if (!p || !ctx || ctx.state != 'running') return null;
      let have = [];
      for (let i = 1; i <= (p.n || 1); i++) buf[k + i] && have.push(i);
      if (have.length > 1) have = have.filter((i) => i != last[k]);
      if (!have.length) return null;
      const f = k + (last[k] = have[Math.floor(Math.random() * have.length)]);
      stop(k, 0.05);
      const src = ctx.createBufferSource(),
        g = ctx.createGain(),
        t = Math.max(now(), when);
      src.buffer = buf[f];
      if (p.b) (src.loop = true), (src.loopStart = p.a), (src.loopEnd = p.b);
      g.gain.setValueAtTime(0, t);
      g.gain.linearRampToValueAtTime(p.v, t + fade);
      src.connect(g).connect(veil || ctx.destination);
      src.start(t, p.a || 0);
      window.DANGLE.prof?.event('sound starts: ' + f);
      const o = (on[k] = { src, g, end: p.b ? Infinity : t + buf[f].duration });
      src.onended = () => on[k] == o && delete on[k];
      return o;
    },
    sync = () => {
      const n = at();
      if (!want || !ctx || ctx.state != 'running') return void (n != was && (was == 'title' && (left = performance.now()), (was = n)));
      if (n != was) {
        if (was == 'title') left = performance.now();
        if (n == 'title') {
          all('vamp', 0.4), all('goal', 1.4), all('miss', 1.4);
        } else if (n == 'play') {
          lift(0.1);
          all('home', 1.4), all('vamp', 0.6), all('goal', 1.4), all('miss', 1.4); // a sting still sounding fades under the next rush, it is not cut off
          clearTimeout(vt);
        } else if (n == 'wait') {
          // the riff waits for the sting to finish
          const e = Math.max(mine('goal')?.end || 0, mine('miss')?.end || 0);
          clearTimeout(vt);
          if (!mine('vamp')) vt = setTimeout(() => at() == 'wait' && play('vamp', 0, 0.6), Math.max(0, (e - now() - 0.5) * 1000)); // (the replay may have brought it in already: then it just goes on)
        }
        was = n;
      }
      if (n == 'title' && !mine('home')) {
        all('home', 0.35); // the other rink's, when the rink is changed on the opening screen
        if (play('home', 0, heard ? 0.35 : 0.05)) heard = true;
      }
    },
    result = () => {
      // a new call on screen during a rush: Goal!, Save or No goal
      const e = document.querySelector('.look[data-on][data-era="' + era() + '"] #call.on'),
        b = e?.firstElementChild || null;
      if (b == seen) return;
      if (b && want && at() == 'play' && ctx && ctx.state != 'running' && tries++ < 10) {
        // the phone's sound is not running this instant (it was interrupted, or is just waking): ask it to, and try again in a moment instead of dropping the sting
        window.DANGLE.prof?.event('sting waits: sound ' + ctx.state);
        wake();
        return void setTimeout(result, 90);
      }
      tries = 0;
      seen = b;
      if (!want || !b || at() != 'play' || !ctx || ctx.state != 'running') return;
      all('home', 0.2);
      const goal = b.getAttribute('aria-label') == 'Goal!';
      // in the present-day rink the goal horn sounds first, as in a real building, and the sting comes in as it dies away (the owner: together, the horn drowned the sting)
      const horn = goal && era() == 'modern' && !window.DANGLE?.soundOff;
      if (!play(goal ? 'goal' : 'miss', horn ? now() + HORN : 0, horn ? SWELL : 0.14)) window.DANGLE.prof?.event('NO STING: ' + era() + (goal ? '/goal' : '/miss') + ' not ready'); // comes in quickly, not all at once
    },
    // ---- the replay's sound. The rush is heard again as it was, at the replay's pace (slow: longer and deeper), and the riff that waits for the next tap already starts under it, as if from
    // behind a door and as slow as the picture; the moment the puck is in (or stopped) the door opens, it is up to speed, and it simply goes on when the replay is over.
    how = (/\brps-([a-c])\b/.exec(location.hash) || [0, 'c'])[1], // test links: a the rink alone, b the riff behind the door, c the riff slowed with the picture too
    lift = (tau) => {
      if (!veil) return;
      const t = now();
      veil.frequency.cancelScheduledValues(t);
      veil.frequency.setTargetAtTime(19000, t, tau);
    },
    speed = (r, tau) => {
      const o = mine('vamp');
      if (o) o.src.playbackRate.setTargetAtTime(r, now(), tau);
    },
    swish = (back) => {
      // the stripe going across: a breath of air that closes with a soft thud, and the same the other way round
      const s = ctx.createBufferSource(),
        g = ctx.createGain();
      s.buffer = air[back ? 1 : 0];
      g.gain.value = 0.34;
      s.connect(g).connect(window.DANGLE.audioOut || ctx.destination);
      s.start();
    },
    rps = (what, v, x) => {
      if (!want || !ctx || ctx.state != 'running') return;
      const E = window.DANGLESND,
        Mx = E?.mixer,
        k = E?.kit?.();
      if (what == 'wipe') {
        swish(!v);
        if (v) {
          all('goal', 0.45), all('miss', 0.45);
          clearTimeout(vt);
        }
      } else if (what == 'on') {
        slow = 1;
        opened = false;
        E?.crowd?.(0.3, 0.2);
        if (how != 'a') {
          veil.frequency.cancelScheduledValues(now());
          veil.frequency.setValueAtTime(520, now());
          const o = play('vamp', 0, 0.3);
          if (o) {
            o.g.gain.linearRampToValueAtTime(P[era() + '/vamp'].v * 1.5, now() + 0.31);
            if (how == 'c') o.src.playbackRate.value = 0.8;
          }
        }
      } else if (what == 'pace') {
        slow = Math.min(1, v);
        if (how == 'c' && !opened) speed(0.66 + 0.3 * slow, 0.06);
      } else if (what == 'ev') {
        if (!Mx || !k || /^(goal|around|bottle|top|dangle|snipe|wrong|clean|glove|blocker|pad|chest|poke|wide|high|side|yell)$/.test(x.n)) return;
        const r = Math.max(0.5, Math.pow(slow, 0.55));
        window.DANGLESYN.fire({ play: (n, g, p, q = 1, d = 0) => /^(roar|groan|horn|ooh)/.test(n) || Mx.play(n, g * 1.1, p, q * r, d) }, k, x.n, x.a, 0);
      } else if (what == 'hit') {
        opened = true;
        if (Mx && k) {
          if (x == 'goal') Mx.play(k.mesh, 1, 0, 0.72), Mx.play('roar' + k.crowd, k.cv * 0.75, 0, 0.9, 0.02);
          else Mx.play('pad' + k.save, 1, 0, 0.62), Mx.play('ooh' + k.crowd, k.cv * 0.8, 0, 0.85, 0.02);
        }
        lift(0.09);
        speed(1, 0.1);
      } else if (what == 'off') {
        lift(0.1);
        speed(1, 0.08);
        const o = mine('vamp');
        if (o) o.g.gain.setTargetAtTime(P[era() + '/vamp'].v, now(), 0.5);
      }
    },
    wake = () => {
      if (!want || !ctx || document.hidden) return;
      if (ctx.state != 'running')
        ctx.resume().then(() => {
          // the very first touch started the game: the theme still gets its moment, over the skate to the puck
          if (!heard && at() == 'play' && performance.now() - left < 1500) {
            const o = play('home', 0, 0.03),
              k = era() + '/home';
            if (o) {
              heard = true;
              delete on[k];
              const t = now();
              o.g.gain.setValueAtTime(P[k].v, t + 0.6);
              o.g.gain.linearRampToValueAtTime(0, t + 2.6);
              try {
                o.src.stop(t + 2.7);
              } catch {}
            }
          }
          sync();
        }, () => {});
    },
    bytes = (s) => {
      const b = atob(s),
        u = new Uint8Array(b.length);
      for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i);
      return u.buffer;
    },
    // one piece: its text arrives in a small script, is turned into bytes and handed to the decoder (which works off the page's own thread). Never handed over in the middle of a rush.
    piece = (k, done) => {
      const s = document.createElement('script'),
        hand = () => {
          if (at() == 'play') return void setTimeout(hand, 700);
          const d = window.DANGLEMUSIC?.[k];
          if (d) {
            delete window.DANGLEMUSIC[k];
            window.DANGLE.prof?.event('music in: ' + k);
            window.DANGLEBUSY = performance.now() + 600; // (the pace judge: unpacking sound is not the picture's fault)
            ctx.decodeAudioData(bytes(d), (b) => ((buf[k] = b), window.DANGLE.prof?.event('music decoded: ' + k), sync()), () => {});
          }
          done();
        };
      s.src = 'music/' + k + '.js';
      s.onload = hand;
      s.onerror = done;
      document.head.append(s);
    },
    // the other rink's pieces, one at a time: never started in a rush, and not until the opening screen has made its entrance (2 s), so nothing of theirs lands on it
    fetchNext = (i) => {
      const k = order[i];
      if (!k) return;
      // a piece of the rink that is not on screen is not heard before a switch: those come one at a time with room between, never in the first moments of a wait (the save call, the replay starting, its
      // shader programs), nor under a replay
      const a = at(),
        other = !k.startsWith((window.DANGLE.now?.() || '-') + '/');
      if (a != 'wait') fetchNext.w = 0;
      else fetchNext.w ||= performance.now();
      if (a == 'play') return void setTimeout(fetchNext, 700, i);
      if (!shown || performance.now() - shown < 2200) return void setTimeout(fetchNext, 300, i);
      if (other && a == 'wait' && (performance.now() - fetchNext.w < 2500 || document.querySelector('.look.rp'))) return void setTimeout(fetchNext, 400, i);
      piece(k, () => setTimeout(fetchNext, other ? 700 : 90, i + 1));
    },
    show = () => {
      for (const b of document.querySelectorAll('#snd button')) b.setAttribute('aria-pressed', want);
      window.DANGLE.soundOff = !want;
    },
    flip = () => {
      // always from a tap, so sound may start at once
      want = !want;
      store(want ? '1' : '0');
      show();
      if (want) {
        if (!window.DANGLESND && !rinkAsked) {
          // the rink's own sounds come with the switch: fetched the first time it is turned on (they are there from the start when it was left on)
          rinkAsked = true;
          const add = (src, then) => {
            const e = document.createElement('script');
            e.src = src;
            e.onload = then;
            document.head.append(e);
          };
          add('sound.js', () => add('rink.js'));
        }
        if (!begun) (shown ||= 1), begin();
        if (ctx) {
          const go = () => ((was = ''), sync()); // as if the screen had just come up: the theme starts
          ctx.state == 'running' ? go() : ctx.resume().then(go, () => {});
        }
      } else if (ctx) {
        for (const k of ['home', 'vamp', 'goal', 'miss']) all(k, 0.25);
        clearTimeout(vt);
        setTimeout(() => !want && ctx.state == 'running' && ctx.suspend(), 320);
      }
    },
    wait = () => {
      if (document.documentElement.classList.contains('ld') || at() == 'loading') return void setTimeout(wait, 200);
      show();
      addEventListener('click', (e) => e.target.closest?.('#snd') && flip(), true);
    },
    begin = () => {
      // Started while the loader is still up when the Sound switch was left on: making the sound context is one long stretch of work (40 ms here, likely more on a phone)
      // and each piece a short one, and they used to fall on the first second of the opening screen. Now they are over, for this rink's pieces at least, before it shows.
      // Nothing sounds before a touch either way. With the switch off none of this happens until it is turned on.
      if (!window.DANGLE) return void setTimeout(begin, 50);
      if (begun) return;
      begun = true;
      const t0 = performance.now();
      try {
        ctx = window.DANGLE.audio || new AC({ latencyHint: 'playback' }); // one for the whole page: the rink sounds' (sound.js, test links) if they are on, and they take this one otherwise
        window.DANGLE.audio = ctx;
        veil = ctx.createBiquadFilter();
        veil.type = 'lowpass';
        veil.frequency.value = 19000;
        veil.Q.value = 0.6;
        veil.connect(ctx.destination);
        const n = 13200,
          b = ctx.createBuffer(1, n, 24000),
          d = b.getChannelData(0);
        for (let i = 0, a = 0, c = 0, q = 7; i < n; i++) {
          const t = i / 24000,
            u = t < 0.235 ? t / 0.235 : Math.max(0, 1 - (t - 0.235) / 0.3);
          q = (q * 16807) % 2147483647;
          a += (0.05 + 0.5 * u * u) * ((q / 1073741823 - 1) - a);
          c += 0.02 * (a - c);
          d[i] = (a - c) * u * u * 0.8 + (t > 0.235 ? Math.sin(6.283 * (52 * (t - 0.235) + 2.2 * (1 - Math.exp(-(t - 0.235) * 30)))) * Math.exp(-(t - 0.235) * 16) * 0.8 : 0);
        }
        air = [b, b];
        window.DANGLE.rps = rps;
      } catch {
        return;
      }
      const pr = window.DANGLE.prof; // the device report, when asked for (#prof): what the music did and when
      pr?.note(`music: sound context made in ${(performance.now() - t0).toFixed(0)} ms (${ctx.sampleRate} Hz, ${ctx.state})`);
      for (const t of ['touchend', 'pointerup', 'mouseup', 'click', 'keydown']) addEventListener(t, wake, true);
      new MutationObserver((L) => {
        let s = false,
          c = false;
        for (const m of L) {
          const e = m.target;
          if (e.id == 'call') c = true;
          else if (e.classList.contains('look')) s = true; // its screen changed, or it is the rink now showing
        }
        if (s) sync();
        if (c) result();
      }).observe(document.body, { subtree: true, attributes: true, attributeFilter: ['class', 'data-on'] });
      document.addEventListener('visibilitychange', () => (document.hidden ? ctx.state == 'running' && ctx.suspend() : heard && wake()));
      const e = era(),
        o = e == 'modern' ? 'vintage' : 'modern'; // this rink's theme first, the other rink's pieces last
      // (of the other rink's, the stings come first: switched to and played at once, it had its theme but no sting yet for the first shots)
      for (const k of [e + '/home', e + '/goal', e + '/miss', e + '/vamp', o + '/goal', o + '/miss', o + '/home', o + '/vamp']) {
        if (k == o + '/goal') mine0 = order.length;
        for (let i = 1; P[k] && i <= (P[k].n || 1); i++) order.push(k + i);
      }
      // This rink's pieces are all asked for at once, while the rink is being built: they are here by the time it is, and are handed to the decoder in one go
      // before the opening screen is shown (shell.js waits for that, a quarter of a second at most: see DANGLE.settle).
      let left = mine0;
      const got = new Promise((ok) => {
        for (let i = 0; i < mine0; i++) piece(order[i], () => --left || ok());
      });
      window.DANGLE.settle = () => got;
      got.then(() => (pr?.note("music: this rink's pieces handed to the decoder"), fetchNext(mine0)));
      // the opening screen coming up changes nothing this watches: look for it (ten times a second, until it is there)
      const tm = setInterval(() => {
        if (at() == 'loading') return;
        clearInterval(tm);
        shown ||= performance.now();
        sync();
      }, 100);
    };
  if (want) begin();
  wait();
})();
