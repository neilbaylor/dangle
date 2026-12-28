import sys
B,DL,HD,out=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
s=open('index.html').read()
def r(a,b,n=1):
  global s
  assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
# ---- release: which way the flick goes
r("    P = { id: e.pointerId, x: e.clientX, y: e.clientY, vy: 0,","    P = { id: e.pointerId, x: e.clientX, y: e.clientY, vy: 0, vx: 0,")
r("    P.vy = mix(P.vy, -dy / d, 0.5);","    P.vy = mix(P.vy, -dy / d, 0.5);\n    P.vx = mix(P.vx, dx / d, 0.5);")
r("    const f = e.timeStamp - P.t < 90 ? clamp(P.vy * 0.75, 0, 1) : 0,","""    const live = e.timeStamp - P.t < 90,
      f = live ? clamp(P.vy * 0.75, 0, 1) : 0,
      // up and to one side picks that corner. A sweep across with hardly any lift is still a deke, and straight up goes where the puck is
      k = Math.abs(P.vx) / Math.max(0.01, P.vy),
      aim = live && P.vy > 0.25 && k > 0.3 && k < 2.6 ? Math.sign(P.vx) * mix(0.6, 0.84, smooth(0.3, 0.75, k)) : 0,""")
r("far > 24) shoot(f);","far > 24) shoot(f, aim);")
r("  function shoot(flick = 0.4) {","  function shoot(flick = 0.4, aim = 0) {")
r("      nx = clamp((S.px * 0.72 + S.vx * 0.017 + dg) / Math.max(0.55, arc.c), -0.82, 0.82),","      at0 = S.px * 0.72 + S.vx * 0.017 + dg,\n      nx = clamp((aim || mix(at0, Math.sign(at0) * 0.76, smooth(3.6, 5, S.pz - gl.z) * smooth(0.2, 0.4, Math.abs(p0)))) / Math.max(0.55, arc.c), aim ? -0.84 : -0.82, aim ? 0.84 : 0.82),")
r("    gl.sx = x - gl.x;\n","""    gl.sx = x - gl.x;
    // A clean shot is a real chance from about the faceoff circles: in tight he fills the net, from way out he sees it all the way.
    // It has to be put near a post, and it is best while he is still sliding the other way. The same corner again and he is waiting for it.
    {
      const gap = S.pz - gl.z,
        zone = smooth(3.4, 4.6, gap) * smooth(12, 9, gap),
        corner = smooth(0.36, 0.62, Math.abs(nx)) * (aim ? 1 : 0.9),
        away = clamp(-gl.v * Math.sign(gl.sx) * 0.6 + (gl.bite > 0 && gl.dir * gl.sx < 0 ? 0.6 : 0), 0, 1),
        at = (nx > 0 ? 'r' : 'l') + (y > 0.5 ? 'h' : 'l'),
        same = gl.spots.reduce((n, k) => n + (k == at ? 1 : k[0] == at[0] ? 0.4 : 0), 0);
      gl.late = zone * corner * Math.max(0, 1 - same * 0.3) * (@B@ + 0.55 * away) * mix(0.35, 1, Math.random());
      // how long he is frozen: up to nearly the whole flight
      gl.blind = gl.late * ((S.pz - gl.z) / sp) * @L@;
      if (S.user && zone > 0.3 && corner > 0.2) {
        gl.spots.push(at);
        if (gl.spots.length > 4) gl.spots.shift();
      } else if (S.user) gl.spots.shift(); // he forgets
    }
""")
s=s.replace('@B@',str(B)).replace('@L@',str(DL))
r("want = S.t - gl.st < (gl.set > 0 ? 0.06 : 0.14) ?","want = S.t - gl.st < Math.max(gl.set > 0 ? 0.06 : 0.14, gl.blind) ?")
r("(S.phase == 'shot' && S.t >= gl.st) ||\n        (S.phase == 'save'","(S.phase == 'shot' && S.t >= gl.st + gl.blind) ||\n        (S.phase == 'save'")
r("const sh = (S.phase == 'shot' && S.t >= gl.st) ||","const sh = (S.phase == 'shot' && S.t >= gl.st + gl.blind) ||")
r("    if (S.phase == 'shot' && S.shot) {\n      const s = S.shot,\n        k = clamp(","    if (S.phase == 'shot' && S.shot && gl.blind && S.t < gl.st + gl.blind) gl.tL = gl.tR = null;\n    else if (S.phase == 'shot' && S.shot) {\n      const s = S.shot,\n        k = clamp(")
r("clamp(0.42 + S.bz * 0.12, 0.75, 2.2)","clamp(0.42 + S.bz * 0.12, 0.75, CAP)".replace('CAP',sys.argv[5]))
r("    slip: 1.5, //","    blind: -0, // and how long before he moves\n    late: -0, // how badly a clean shot has caught him\n    spots: [], // the corners you have been shooting at\n    slip: 1.5, //")
r("gl.yl = 0;","gl.yl = gl.late = gl.blind = 0;")
r("finish('goal', S.py > 0.75 ? 'Top shelf'","finish('goal', S.py > 0.75 ? 'Top shelf' : gl.late > 0.3 ? 'Picked the corner'")
r('- same * 0.19 -','- same * '+sys.argv[6]+' -')
open(out,'w').write(s)
