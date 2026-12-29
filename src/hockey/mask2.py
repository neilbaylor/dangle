# the new mask, tried beside the old one: makes mask_try.html from index.html; window.MK = {cage, paint} picks the version
import sys
s=open('index.html').read()
def R(a,b,n=1):
  global s;assert s.count(a)==n,(a[:70],s.count(a));s=s.replace(a,b)
def cut(a,b,new):
  global s;i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
# shell: rounder and lower, a wide face, a short chin that comes to a point
cut("      SW = [[-0.083","      PE = 0.86,","""      SW = [[-0.075, 0.012], [-0.066, 0.032], [-0.04, 0.062], [0, 0.093], [0.05, 0.115], [0.11, 0.129], [0.18, 0.134], [0.235, 0.129], [0.278, 0.113], [0.304, 0.09], [0.319, 0.058], [0.325, 0.004]], // half width
      SF = [[-0.075, 0.172], [-0.066, 0.186], [-0.04, 0.197], [0, 0.194], [0.05, 0.187], [0.11, 0.184], [0.18, 0.179], [0.228, 0.165], [0.268, 0.138], [0.298, 0.099], [0.317, 0.052], [0.325, 0.004]], // front
      SB = [[-0.075, 0.15], [-0.066, 0.112], [-0.04, 0.05], [0, -0.026], [0.05, -0.084], [0.11, -0.126], [0.18, -0.144], [0.235, -0.141], [0.278, -0.125], [0.304, -0.1], [0.319, -0.062], [0.325, -0.004]], // back
""")
R("      OY = 0.132,\n      OH = 0.09,\n      OW = (y) => 0.1 - 0.03 * smooth(OY + 0.01, OY - OH, y),","      OY = 0.127,\n      OH = 0.097,\n      OW = (y) => 0.112 - 0.034 * smooth(OY + 0.01, OY - OH, y),")
s=s.replace("YS.push(0.33, 0.346, 0.356, 0.362, 0.3648, 0.366);","YS.push(0.31, 0.317, 0.3205, 0.323, 0.3245, 0.325);").replace("YS.push(-0.092 + (0.412 * j) / 30);","YS.push(-0.075 + (0.377 * j) / 30);")
assert "YS.push(0.31, 0.317" in s and "(0.377 * j)" in s
# paint
a=s.index("        x.fillStyle = '#fff4e0';\n        x.fillRect(0, 0, W, H);\n        const path = (P, s)");
s=s[:a]+s[a:].replace("        x.fillStyle = '#fff4e0';\n        x.fillRect(0, 0, W, H);\n        const path","        const MP = (window.MK || {}).paint || 'cream',\n          BASE = { cream: '#fff4e0', owl: '#2a5bd7', night: '#16283d' }[MP];\n        x.fillStyle = BASE;\n        x.fillRect(0, 0, W, H);\n        const path",1)
cut("        // wings: three long feathers sweeping","        // number on the chin and on the back plate",r"""        // feathers down each side: long, overlapping, all swept back the same way from the cage to the ear, each with a quill line
        const quill = (P, c, q, w = 7) => {
          both(P, c, w);
          for (const s of [-1, 1]) {
            x.beginPath();
            x.moveTo(A(s * q[0]), Yy(q[1]));
            x.quadraticCurveTo(A(s * q[2]), Yy(q[3]), A(s * q[4]), Yy(q[5]));
            x.lineWidth = 4;
            x.strokeStyle = '#14202b88';
            x.stroke();
          }
        };
        const C3 = { cream: ['#2a5bd7', '#ffb02e', '#1c3f9e'], owl: ['#fff4e0', '#ffb02e', '#fff4e0'], night: ['#2a5bd7', '#ffb02e', '#2a5bd7'] }[MP];
        for (const [i, y0, y1, l] of [
          [0, -0.05, 0.02, 116],
          [1, -0.012, 0.066, 128],
          [2, 0.03, 0.118, 142],
          [1, 0.082, 0.176, 152],
          [0, 0.142, 0.232, 160],
        ])
          quill([[44, y0 + 0.012], [72, y0 - 0.012, l, y1 + 0.006], [l - 30, y1 + 0.03, 52, y0 + 0.062]], C3[i], [56, y0 + 0.034, 84, y0 + 0.028, l - 16, y1 + 0.006]);
        // over the top: a stripe of the darker colour from the brow to the back, gold on both sides
        if (MP != 'owl')
          both([[0, 0.3], [9, 0.3, 11, 0.4], [6, 0.4, 0, 0.4]], MP == 'night' ? '#2a5bd7' : '#1c3f9e', 0);
        if (MP == 'owl') {
          // the owl's face round the opening, its ear tufts standing up on the crown
          for (const [w, c] of [[34, '#14202b'], [20, '#ffb02e'], [0, '#fff4e0']])
            for (const s of [-1, 1]) {
              path([[-1, 0.283], [12, 0.289, 22, 0.302], [34, 0.318, 52, 0.33], [54, 0.29, 60, 0.24], [68, 0.17, 60, 0.08], [54, 0.012, 34, -0.03], [16, -0.06, -1, -0.09]], s);
              if (w) {
                x.lineWidth = w;
                x.strokeStyle = c;
                x.stroke();
              } else {
                x.fillStyle = c;
                x.fill();
              }
            }
        }
        // the owl's eyes just above the cage, under heavy brows that run up and back into tufts
        for (const s of [-1, 1]) {
          x.save();
          x.translate(A(s * 17.5), Yy(0.267));
          x.scale(s, 1);
          x.fillStyle = '#14202b';
          x.beginPath();
          x.ellipse(0, 0, 70, 50, 0.16, 0, 7);
          x.fill();
          x.fillStyle = '#ffb02e';
          x.beginPath();
          x.ellipse(0, 0, 59, 40, 0.16, 0, 7);
          x.fill();
          x.fillStyle = '#ff8420';
          x.beginPath();
          x.ellipse(-3, 3, 38, 32, 0.16, 0, 7);
          x.fill();
          x.fillStyle = '#14202b';
          x.beginPath();
          x.arc(-5, 3, 23, 0, 7);
          x.fill();
          x.fillStyle = '#fff';
          x.beginPath();
          x.arc(s * 8 - 5, -7, 8, 0, 7);
          x.fill();
          const brow = (c, k) => {
            x.fillStyle = c;
            x.beginPath();
            x.moveTo(-84, 34 * k);
            x.quadraticCurveTo(-30, -30, 74, -34);
            x.quadraticCurveTo(150, -52, 232, -128 * k);
            x.quadraticCurveTo(120, -124 * k, 20, -88 * k);
            x.quadraticCurveTo(-60, -60 * k, -84, 34 * k);
            x.fill();
            x.lineWidth = 8;
            x.strokeStyle = '#14202b';
            x.stroke();
          };
          brow(MP == 'cream' ? '#2a5bd7' : MP == 'owl' ? '#1c3f9e' : '#fff4e0', 1);
          x.restore();
        }
        path([[-5, 0.27], [0, 0.278, 5, 0.27], [3.4, 0.254, 0, 0.24], [-3.4, 0.254, -5, 0.27]], 1);
        x.fillStyle = MP == 'night' ? '#ffb02e' : '#fff4e0';
        x.fill();
        x.lineWidth = 7;
        x.strokeStyle = '#14202b';
        x.stroke();
        // the plate behind the head, in blue with a gold edge
        for (const s of [-1, 1]) {
          x.fillStyle = '#ffb02e';
          x.fillRect(A(s * 122), Yy(0.29), s * (A(180) - A(122)) + s * 2, Yy(0.04) - Yy(0.29));
          x.fillStyle = '#1c3f9e';
          x.fillRect(A(s * 134), Yy(0.262), s * (A(180) - A(134)) + s * 2, Yy(0.082) - Yy(0.262));
        }
        x.strokeStyle = '#14202b';
""")
R("[0, -0.038, 70],","[0, -0.026, 62],")
# vents where real ones are: two rows of round holes over the temple and one low by the jaw
cut("            [27, 0.022, 21, 8, 0.45],","          ]) {\n            x.save();\n            x.translate(A(s * a), Yy(b));","""            [62, 0.268, 17, 15, 0],
            [84, 0.262, 17, 15, 0],
            [74, 0.226, 17, 15, 0],
            [66, 0.012, 15, 14, 0],
            [40, 0.303, 24, 7, -0.25],
""")
# the cage: its own piece, standing off the shell on a frame that laps over the edge of the opening
cut("    // cat-eye cage that follows the curve of the mask","    // a rubber trim along the cut edge of the shell",r"""    // The cage is its own piece: a frame bent round the front that laps over the edge of the opening and stands a finger's width off the shell, with the wires inside it.
    // (t: angle round the head from the middle of the face, y: height)
    const MC = (window.MK || {}).cage || 'grid',
      DARK = MC == 'cat',
      CAGE = DARK ? '#2b3744' : '#dfe8ee',
      CY = (t, y) => {
        const v = shellAt(t, y),
          e = 0.013 + 0.007 * Math.cos(t);
        return [v[0] * 1.03 + Math.sin(t) * e, y, v[2] + Math.cos(t) * e + 0.006];
      },
      wire = (L, q = 0.0042, n = 20) => {
        p.add(tube(L.map(([t, y]) => CY(t, y)), q, n), CAGE);
        // thin wire gets a thin line (see farInk), so from up the ice the cage is still bars with a face behind them, not a black grille
        const N = p.l[p.l.length - 1][0].attributes.normal.array;
        for (let i = 0; i < N.length; i++) N[i] *= DARK ? 0.12 : q > 0.005 ? 0.65 : 0.36;
      },
      both2 = (L, q, n) => {
        wire(L, q, n);
        wire(L.map(([t, y]) => [-t, y]), q, n);
      },
      TOP = { grid: 0.221, cat: 0.223, chrome: 0.223, wide: 0.227 }[MC],
      top = (t) => TOP - (MC == 'wide' ? 0.03 : 0.012) * t * t,
      low = (t) => 0.018 + (MC == 'grid' ? 0.012 : 0.03) * t * t,
      side = (y) => mix(0.62, MC == 'wide' ? 1.2 : 1.12, smooth(0.0, 0.16, y)), // how far round the frame reaches at each height: in at the chin, out past the eyes
      F = [];
    // the frame: across the top, down the side, under the mouth
    for (let i = 0; i <= 10; i++) F.push([mix(-1, 1, i / 10) * side(0.2), top(mix(-1, 1, i / 10) * side(0.2))]);
    for (let i = 1; i <= 7; i++) {
      const y = mix(top(1.1), low(0.62), i / 8);
      F.push([side(y), y]);
    }
    for (let i = 0; i <= 8; i++) F.push([mix(0.62, -0.62, i / 8), low(mix(0.62, -0.62, i / 8))]);
    for (let i = 7; i >= 1; i--) {
      const y = mix(top(1.1), low(0.62), i / 8);
      F.push([-side(y), y]);
    }
    F.push(F[0]);
    wire(F, 0.0062, 96);
    const across = (y, d = 0) => {
      const L = [];
      for (let i = 0; i <= 8; i++) {
        const u = mix(-1, 1, i / 8);
        L.push([u * side(y), y + d * (1 - u * u)]);
      }
      wire(L, 0.0042, 30);
    };
    if (MC == 'grid') {
      // the square one: straight wires both ways, the eyes looking through the wide row
      for (const [y, d] of [[0.18, 0.004], [0.118, 0], [0.084, 0], [0.05, 0]]) across(y, d);
      wire([[0, top(0)], [0, 0.12], [0, low(0)]]);
      both2([[0.36, top(0.36)], [0.34, 0.12], [0.24, low(0.24)]]);
      both2([[0.76, top(0.76)], [0.7, 0.12], [0.46, low(0.46)]]);
    } else if (MC == 'cat' || MC == 'chrome') {
      // the cat's eye: a big almond hole for each eye, wires fanning out from the bridge of the nose
      both2([[0, 0.196], [0.24, 0.2], [0.55, 0.194], [0.86, 0.17], [side(0.14), 0.14]], 0.0044, 26);
      both2([[0, 0.148], [0.16, 0.12], [0.36, 0.108], [0.66, 0.112], [side(0.128), 0.13]], 0.0044, 26);
      wire([[0, top(0)], [0, 0.196], [0, 0.148]]);
      both2([[0.42, top(0.42)], [0.4, 0.198]]);
      both2([[0.84, top(0.84)], [0.8, 0.176]]);
      across(0.078, 0.004);
      across(0.047, 0.002);
      wire([[0, 0.148], [0, 0.08], [0, low(0)]]);
      both2([[0.34, 0.109], [0.3, 0.07], [0.24, low(0.24)]]);
      both2([[0.68, 0.112], [0.58, 0.07], [0.46, low(0.46)]]);
    } else {
      // the tall one: long upright wires close together, two across
      for (const [y, d] of [[0.172, 0.012], [0.112, -0.004], [0.062, 0]]) across(y, d);
      for (const t of [0.15, 0.45, 0.76, 1.04]) both2([[t, top(t)], [t * 0.97, 0.13], [t * 0.62, low(t * 0.6)]].filter(([a, y]) => Math.abs(a) <= side(y) + 0.03), 0.0038, 18);
    }
    // the fittings that hold it: a screw at each corner of the top, a strap and clip on each side, a screw at the chin
    for (const q of [-1, 1]) {
      for (const [t, y] of [[0.66, TOP + 0.002], [0.42, 0.012]]) {
        const v = CY(q * t, y);
        p.add(cyl(0.009, 0.009, 0.014, 12), '#26313c', [v[0], v[1], v[2] - 0.006], [Math.PI / 2, 0, 0]).add(ball(0.0062, 10, 8), '#dfe8ee', [v[0], v[1], v[2] + 0.002]);
      }
      const S_ = [];
      for (let i = 0; i <= 5; i++) {
        const v = shellAt(q * mix(1.02, 1.62, i / 5), 0.15 + 0.01 * (i / 5));
        S_.push([v[0] * 1.035, v[1], v[2] * 1.02 + 0.004]);
      }
      p.add(tube(S_, 0.0115, 12), '#26313c').add(ball(0.0085, 10, 8), '#dfe8ee', S_[5]);
    }
""")
cut("    // clips that hold the cage on\n","    head.add(p.build(true, shiny));","")
s=s.replace("for (const y of [0.235, 0.1]) {\n        const S_","for (const y of [0.225, 0.1]) {\n        const S_").replace("const y = mix(0.08, 0.318, i / 14);","const y = mix(0.08, 0.3, i / 14);")
s=s.replace("[q * 0.036, 0.144, 0.114]","[q * 0.037, 0.146, 0.116]")
open('mask_try.html','w').write(s)
