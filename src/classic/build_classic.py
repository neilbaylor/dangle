# Old-school Dangle: takes the current game (base.html) and repaints it. Run: python3 build_classic.py
import re
s=open('base.html').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
def cut(a,b,new,inc=False):          # replace from a up to b
    global s
    assert s.count(a)==1,(s.count(a),a[:90]);i=s.index(a);j=s.index(b,i)+(len(b) if inc else 0);s=s[:i]+new+s[j:]
# ---- things drawn differently (before colours are swapped, so colours below are already vintage)
P={}
def hold(k,v): P[k]=v;return '/*@'+k+'@*/'
# light: tungsten lamps through a smoky barn
r("    p.add(cyl(R, R * 0.9, 0.012), G2, [0, 0.006, 0])\n      .add(cyl(R, R, 0.085), G1, [0, 0.054, 0])\n      .add(cyl(R * 0.86, R, 0.014), G1, [0, 0.103, 0])\n      .add(cyl(R * 0.86, R * 0.86, 0.05), G2, [0, 0.135, 0])\n      .add(cyl(R, R * 0.86, 0.014), G1, [0, 0.167, 0])\n      .add(cyl(R, R, 0.022), '#f4f8fb', [0, 0.185, 0])\n      .add(cyl(R, R, 0.03), G1, [0, 0.211, 0])\n      .add(cyl(R * 0.7, R, 0.026), G1, [0, 0.239, 0])\n      .add(cyl(R * 0.74, R * 0.74, 0.034), OR, [0, 0.268, 0])\n      .add(cyl(R * 0.3, R * 0.42, 0.016), OR, [0, 0.293, 0])\n      .add(cyl(R * 0.24, R * 0.28, 0.022), '#f4f8fb', [0, 0.311, 0]);\n    for (let i = 0; i < 4; i++) p.add(cyl(R * 0.885, R * 0.885, 0.005), G1, [0, 0.118 + i * 0.011, 0]); // ribs on the grip","    // vintage: an old squeeze bottle, milky white gone a little yellow, one stripe round it, a ribbed red screw cap and a tall straw with a red tip\n    p.add(cyl(R, R * 0.93, 0.012), '#cfc6ad', [0, 0.006, 0])\n      .add(cyl(R, R, 0.07), '#efe9d6', [0, 0.047, 0])\n      .add(cyl(R * 1.004, R * 1.004, 0.007), '#b8312b', [0, 0.0855, 0])\n      .add(cyl(R * 1.004, R * 1.004, 0.04), '#2f4f8f', [0, 0.109, 0])\n      .add(cyl(R * 1.004, R * 1.004, 0.007), '#b8312b', [0, 0.1325, 0])\n      .add(cyl(R, R, 0.086), '#efe9d6', [0, 0.179, 0])\n      .add(cyl(R * 0.9, R, 0.012), '#e6dfc8', [0, 0.228, 0])\n      .add(cyl(R * 1.03, R * 1.03, 0.012), '#b8312b', [0, 0.24, 0])\n      .add(cyl(R * 1.06, R * 1.06, 0.01), '#8e2420', [0, 0.251, 0])\n      .add(cyl(R * 1.03, R * 1.03, 0.012), '#b8312b', [0, 0.262, 0])\n      .add(cyl(R * 0.15, R * 0.15, 0.07), '#f2eddc', [0, 0.303, 0])\n      .add(cyl(R * 0.22, R * 0.22, 0.016), '#b8312b', [0, 0.346, 0]);")
r("new T.HemisphereLight('#dbe6ff', '#8fa9d6', 1.28)",hold('hemi',"new T.HemisphereLight('#fff1da', '#aa9a82', 1.24)"))
r("new T.DirectionalLight('#fff3dc', 2.25)",hold('sun',"new T.DirectionalLight('#ffe8c6', 2.3)"))
r("vec3 rc=mix(vec3(.25,.8,1.),vec3(1.,.5,.62),smoothstep(-.7,.7,normal.x));outgoingLight+=(rc*(1.+uGoal*.6)+uGoal*vec3(.7,0.,0.))","vec3 rc=mix(vec3(1.,.82,.60),vec3(1.,.68,.45),smoothstep(-.7,.7,normal.x));outgoingLight+=(rc*(.7+uGoal*.6)+uGoal*vec3(.5,.1,0.))")
r("outgoingLight*=mix(vec3(.76,.83,1.),vec3(1.),up);","outgoingLight*=mix(vec3(.80,.755,.69),vec3(1.),up);")
r("mix(vec3(.5,.6,.92),mix(vec3(.93,.94,.99),vec3(1.16,1.09,.97),b),a)","mix(vec3(.61,.56,.53),mix(vec3(.94,.92,.88),vec3(1.12,1.06,.97),b),a)")
r("outgoingLight*.35+vec3(.62,.86,1.)*(.78+uGoal*.2)","outgoingLight*.58+vec3(1.,.86,.62)*(.46+uGoal*.2)") # lamp light catching his shoulders: keeps the colour of the wool under it
r("mix(vec3(.66,.74,.96),vec3(1.13,1.08,1.),k);outgoingLight+=diffuseColor.rgb*vec3(.16,.25,.38)","mix(vec3(.74,.66,.60),vec3(1.14,1.06,.95),k);outgoingLight+=diffuseColor.rgb*vec3(.26,.24,.20)")
r("gl_FragColor=vec4(.078,.125,.169,1.);","gl_FragColor=vec4(.105,.072,.050,1.);")
# ice and snow under warm lamps
r("vec3 li=mix(vec3(1.09,1.07,1.02),vec3(.49,.635,.92),","vec3 li=mix(vec3(1.10,1.05,.95),vec3(.70,.645,.55),")
r("mix(vec3(.82,.88,1.02),vec3(1.07,1.03,.97),uNear)","mix(vec3(.88,.83,.77),vec3(1.09,1.04,.95),uNear)")
r("li=mix(li,vec3(.36,.49,.8),","li=mix(li,vec3(.47,.39,.29),")
r("mix(vec3(.6,.68,.8),vec3(1.),smoothstep(-3.35","mix(vec3(.72,.62,.50),vec3(1.),smoothstep(-3.35")
r("outgoingLight+=vec3(1.,.97,.9)*gs*.31","outgoingLight+=vec3(1.,.80,.50)*gs*.27") # tungsten gloss
r("    // the resurfacer's passes: wide lanes","""    // pools of lamp light, a lamp every six metres or so, painted into the ice itself: broad, soft and fixed to the rink (nothing worked out per frame)
    for (let i = -5; i <= 5; i++)
      for (let j = -2; j <= 7; j++) {
        const a = X(i * 3.2),
          b = Z(1.2 + j * 3.4),
          r = 3.1 * s,
          g = x.createRadialGradient(a, b, 0, a, b, r),
          c = (i + j) % 2 ? '112,80,40,' : '255,236,190,',
          k = (i + j) % 2 ? 0.105 : 0.2;
        g.addColorStop(0, `rgba(${c}${k})`);
        g.addColorStop(0.5, `rgba(${c}${k * 0.42})`);
        g.addColorStop(1, `rgba(${c}0)`);
        x.fillStyle = g;
        x.fillRect(a - r, b - r, 2 * r, 2 * r);
      }
    // the resurfacer's passes: wide lanes""")
r("exp(-dot(vI.xz+vec2(0.,3.),vI.xz+vec2(0.,3.))*.006))","exp(-dot(vI.xz+vec2(0.,3.),vI.xz+vec2(0.,3.))*.006))*(vec3(1.)+vec3(1.9,1.15,.5)*exp(-(vI.y-4.3)*(vI.y-4.3)*.75))") # the crowd under the bulbs sits in their glow
r("vec3(.03,.052,.092),.5","vec3(.075,.052,.03),.44")
r("mix(vec3(.62,.76,.94),vec3(1.)","mix(vec3(.82,.77,.67),vec3(1.,.985,.95)")
r("mix(vec3(1.),vec3(.52,.68,.87)","mix(vec3(1.,.985,.95),vec3(.70,.64,.53)")
r("mix(vec3(.72,.82,.94),vec3(1.)","mix(vec3(.86,.81,.71),vec3(1.,.985,.95)")
r("k * 0.9, k * 0.98, k * 1.18, k * 0.9, k * 0.98, k * 1.18","k * 1.04, k * 0.98, k * 0.86, k * 1.04, k * 0.98, k * 0.86")
# the old barn: plain boards and posts, clear glass (the chicken wire read as grain), no goal lamp
r("const LIT = 1,","const LIT = 0,")
r("const ICEMSG = 1;","const ICEMSG = 0;")  # no slogan painted in the old barn's ice
r("flat('#bfe6ff', { transparent: true, opacity: 0.13, depthWrite: false })","flat('#ffe6bd', { transparent: true, opacity: 0.1, depthWrite: false })")
# the clock scoreboard
cut("    // ----- the look of it: a big owl crest","    // ----- end of the look",hold('board',open('old_board.js').read()))
r("flat(r % 2 ? '#1d3040' : '#1a2a39')",hold('st1',"flat(r % 2 ? '#3a2b1e' : '#33261a')"));r("flat('#152330')",hold('st2',"flat('#241a11')"))
r("['#8d3540', '#b9434a', '#3d5f96', '#566f8c', '#c9b48c', '#7f8b97', '#40586b', '#a86d3c', '#5d4a74']",hold('cols',"['#7a5c40', '#93795a', '#5a5348', '#8a5a3c', '#a8936c', '#6d6558', '#4f5a4c', '#8b6a45', '#5f4636']"))
r("(vec3(.35,.4,.56)+vec3(.03,.24,.38)*w1+vec3(.3,.08,.22)*w2)","(vec3(.62,.52,.40)+vec3(.16,.12,.06)*w1+vec3(.11,.07,.04)*w2)")
r("vec3(.2,.34,.56),min(1.,cs*1.3)","vec3(.42,.37,.30),min(1.,cs*1.3)")
r("vec3(.5,.62,.82),exp(-dot(bp,bp","vec3(.62,.54,.43),exp(-dot(bp,bp") # the pool of shade his body throws: warm here
r("'rgba(150,180,214,'","'rgba(196,182,154,'");r("rgba(70,104,132,.22)","rgba(120,100,70,.22)")
# everyone wears a hat
r("      g.setAttribute('color', new T.Float32BufferAttribute(c, 3));\n      return g;\n    };\n  // hand-painted signs","      // a felt hat: taller crown, flat brim\n      const Q = [...p.array],\n        K = [...g.index.array];\n      for (let i = 0; i < p.count; i++) if (Q[i * 3 + 1] > 0.055) Q[i * 3 + 1] = 0.055 + (Q[i * 3 + 1] - 0.055) * 1.35;\n      const o = p.count;\n      for (let j = 0; j < a; j++) {\n        const t = (j / a) * 6.28319;\n        for (const q of [0.1, 0.205]) (Q.push(Math.cos(t) * q, 0.07 - (q > 0.15 ? 0.006 : 0) + (q > 0.15 ? Math.abs(Math.cos(t)) * 0.016 : 0), Math.sin(t) * q * 1.12), c.push(0.2, 0.17, 0.16));\n        const k = (j + 1) % a;\n        K.push(o + j * 2, o + k * 2, o + j * 2 + 1, o + k * 2, o + k * 2 + 1, o + j * 2 + 1, o + j * 2, o + j * 2 + 1, o + k * 2, o + k * 2, o + j * 2 + 1, o + k * 2 + 1);\n      }\n      const h = new T.BufferGeometry();\n      h.setAttribute('position', new T.Float32BufferAttribute(Q, 3));\n      h.setAttribute('color', new T.Float32BufferAttribute(c, 3));\n      h.setIndex(K);\n      return h;\n    };\n  // hand-painted signs")
# felt hats, some cloth caps, long hair on a few; sweaters stay, the rest dress for 1930
cut("    HAIR = `","    // what everyone has on",hold('hair',"""    HAIR = `float g_=fract(fract(sin(dot(instanceMatrix[3].xz,vec2(12.99,78.2)))*437.5)*7.31);if(g_>.7&&position.y>.05){transformed.y=.055+(position.y-.055)*.6;if(length(position.xz)>.15)transformed.xz*=position.z>0.?.86:.6;}if(g_<.2&&position.z<.03&&position.y<.05)transformed*=vec3(1.24,1.+.6*step(position.y,-.02),1.1);`,
"""))
cut(" vec3 hc=g<.24?("," vec3 fc=outgoingLight;",hold('hats',""" vec3 hc=vP.y>.05?(g<.3?vec3(.10,.075,.055):g<.55?vec3(.17,.11,.07):g<.68?vec3(.34,.27,.18):g<.76?vec3(.24,.23,.20):g<.9?vec3(.30,.20,.12):vec3(.26,.24,.20)):(g<.2?vec3(.24,.12,.05):vec3(.07,.045,.03));if(g<.7)hc*=1.-.65*step(.05,vP.y)*LN_(vP.y-.086,.012);
"""))
r("#define UP(d) clamp((d)/px+.5,0.,1.)\n","#define UP(d) clamp((d)/px+.5,0.,1.)\n#define LN_ B\n")
# overcoats with lapels for puffer jackets, shirt and tie for hoodies
cut("  else if(h<.5)c*=1.12-","  else if(h<.6)c=mix(",hold('coat',"""  else if(h<.5){c*=1.-.45*fr*B(ax-.018-max(0.,y+.02)*.42,.008)*step(-.06,y)-.4*fr*B(vP.x,.007)*step(y,-.04);c*=1.-.5*fr*UP(.011-length(vec2(ax-.035,fract(y*9.)/9.-.055)))*step(y,-.03);}
"""))
cut("  else if(h<.74){c*=1.-","  else if(h<.87)",hold('tie',"""  else if(h<.74){float v=fr*UP(max(0.,y+.02)*.4-ax);c*=1.-.4*fr*B(ax-max(0.,y+.02)*.4-.012,.012)*step(-.03,y);c=mix(c,PALE*bri,v);c=mix(c,(q<.5?HOME:AWAY)*bri,v*UP(.017-ax));}
"""))
# pennants for foam fingers, sign-painter's lettering
cut("        // foam fingers, one in each colour","      }),\n      P = [],",hold('flag',"""        // felt pennants on sticks
        for (const [X, c] of [
          [512, '#2f5d48'],
          [768, '#9c3128'],
        ]) {
          x.save();
          x.translate(X, 256);
          x.fillStyle = '#4a3320';
          x.fillRect(34, 14, 12, 236);
          x.fillStyle = c;
          x.beginPath();
          x.moveTo(44, 18);
          x.lineTo(250, 82);
          x.lineTo(44, 146);
          x.fill();
          x.fillStyle = '#e9d8b4';
          x.fillRect(44, 20, 16, 124);
          x.font = '700 54px Georgia,"Times New Roman",serif';
          x.textBaseline = 'middle';
          x.fillText('OWLS', 68, 84, 120);
          x.restore();
        }
"""))
r("'900 100px \"Marker Felt\",\"Chalkboard SE\",\"Comic Sans MS\",system-ui,sans-serif'","'700 100px Rockwell,Georgia,\"Times New Roman\",serif'")
r("vec3(.32,.36,.48)*vD","vec3(.44,.37,.27)*vD")
# a plain stamped puck, no number on the glove
r("max(w,D_)*.92)","max(w,D_)*.42)");r("c=mix(c,#d92f35,ED(.0035-abs(o.x+.0155))","c=mix(c,#6d5c45,.6*ED(.0035-abs(o.x+.0155))")
r("const NUMBER = '16',","const NUMBER = '4',")
r("vec3 GP=#db3037,GD=#64121d,GL=#cdc6b8,GK=#262f3a,GB=#fff4e0;","vec3 GP=#a9713c,GD=#4a2a14,GL=#d3ccba,GK=#33200f,GB=#ddc79a;")  # the glove paint's own colours: brown padding, buff leather inside, dark brown thumb and gussets
r("float ST=.0;","float ST=1.;")  # old gloves: a row of stitches inside each pad
r("const CURVE = 0.106;","const CURVE = 0.066;")
r("  const ROOF = 0;","  const ROOF = 1;")
# the old barn's crowd keeps its faded, lamp-lit look
r("(q<.45?vec3(.05,.075,.15):q<.7?vec3(.03,.03,.04):q<.85?vec3(.17,.14,.1):vec3(.09,.09,.1))","(q<.45?vec3(.075,.058,.042):q<.7?vec3(.032,.029,.026):q<.85?vec3(.15,.12,.085):vec3(.09,.085,.075))") # trousers: brown, charcoal, tweed (no blue jeans in the old barn)
r(",.66+uGoal*(1.-.66));",",.62+uGoal*(1.-.62));");r("*mix(2.2,.58,smoothstep(1.1,5.4,vI.y))","*mix(1.92,.54,smoothstep(1.1,5.4,vI.y))")
# the old barn's signs talk the way people did
for a,b in (("['SIEVE!',","['ATTA BOY!',"),("['BAR DOWN',","['HOT DOG!',"),("['TOP CHEDDAR',","['HE SHOOTS',"),("['SILKY MITTS',","['OH BOY!',"),("['SEND IT',","['GO OWLS!',"),("['PUCK YEAH',","['SOME PUCK',")): r(a,b)  # the old barn's lamps: enamel dishes on cords  # the old blade keeps its flatter curve
r("'120,164,196,'","'170,146,104,'");r("'#ffffffa8'","'#fffbeea0'");r("'#ffffffa0'","'#fffbee98'");r("`rgba(255,255,255,${Math.min(1, o *","`rgba(255,252,240,${Math.min(1, o *")
# flashbulbs in place of phone lights
r("a=.34+.22*sin(uT*h.y*.6+h.x*3.)+uFl*(.45+.3*sin(uT*2.+h.x*3.));","a=pow(.5+.5*sin(uT*h.y*.5+h.x*5.),20.)+uFl*1.5*pow(.5+.5*sin(uT*2.6+h.x*7.),6.);") # old flashbulbs that swell and fade over a second or so, never a hard pop
r("lights(S.t, f * 0.55,","lights(S.t, f * 0.8,")
r("board.show(S.goals, Math.max(0, S.shots - S.goals - (S.user && S.phase == 'shot' ? 1 : 0)), tally);","board.show(S.goals, S.shots, tally);") # the old board still reads GOALS and SHOTS (only the modern one was asked to count no-goals)
r("clamp(300./-p.z,8.,30.)","clamp(620./-p.z,14.,58.)");r("gl_FragColor=vec4(.85,.93,1.,1.)*a","gl_FragColor=vec4(1.,.94,.80,1.)*a")
# strings of bare bulbs round the rafters
r("  // ads all the way round",hold('bulbs','''  // strings of bare bulbs hung round the barn, sagging between posts
  {
    const P = [];
    path.forEach(([x, z, a, b], i) => {
      if (!i) return;
      const p = path[i - 1];
      for (let k = 0; k < 4; k++) {
        const t = k / 4,
          q = 6.2;
        P.push(mix(p[0] + p[2] * q, x + a * q, t), 5.35 - Math.sin(t * Math.PI) * 0.22, mix(p[1] + p[3] * q, z + b * q, t));
      }
    });
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.Float32BufferAttribute(P, 3));
    const m = new T.Points(
      g,
      new T.ShaderMaterial({
        transparent: true,
        depthWrite: false,
        blending: T.AdditiveBlending,
        vertexShader: `void main(){vec4 p=modelViewMatrix*vec4(position,1.);gl_PointSize=clamp(760./-p.z,13.,76.);gl_Position=projectionMatrix*p;}`,
        fragmentShader: `void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(1.,.72,.38,1.)*(pow(max(0.,1.-d),2.6)*.38)+vec4(1.,.9,.66,1.)*(1.-smoothstep(.10,.17,d));}`,
      }),
    );
    m.frustumCulled = false;
    stands.add(m);
  }
''')+"  // ads all the way round")
exec(open('ads.py').read())
# "LET'S GO" and "OWLS" on the boards either side of the net (the owner's choice from three): the two halves of the last place in the sheet; no other board uses that place
r("""      const a = ((n % 16) + 16) % 16,
        u0 = (a % 2) / 2,
        v1 = 1 - (a >> 1) / 8;""","""      const a0 = ((n % 16) + 16) % 16,
        cry = n == -1 || n == 1,
        a = cry ? 15 : a0 == 15 ? 7 : a0,
        u0 = (a % 2) / 2 + (n == 1 ? 0.25 : 0),
        v1 = 1 - (a >> 1) / 8;""")
r("          U.push(u0 + 0.001 + (j / 6) * 0.498, v);","          U.push(u0 + 0.001 + (j / 6) * (cry ? 0.248 : 0.498), v);")
# the dark edge where blade and puck touch the ice: warm brown here, not the modern rink's blue
r("""        c.array[q + k * 4] = 0.05;
        c.array[q + k * 4 + 1] = 0.16;
        c.array[q + k * 4 + 2] = 0.26;""","""        c.array[q + k * 4] = 0.2;
        c.array[q + k * 4 + 1] = 0.13;
        c.array[q + k * 4 + 2] = 0.07;""")
# wood stick
cut("  const paintStick = (x, W) => {","    stickTex = canvasTex(4096, 512, paintStick);",hold('stick','''  const paintStick = (x, W) => {
      const P = (t) => t * W;
      for (const row of [0, 1]) {
        x.save();
        x.beginPath();
        x.rect(0, row * 256, W, 256);
        x.clip();
        x.translate(0, row * 256);
        const band = (a, b, c) => {
          x.fillStyle = c;
          x.fillRect(P(a), 0, P(b - a) + 1, 256);
        };
        // ash shaft: long wandering grain, a few dark streaks, varnish worn pale at the edges
        band(0, 1, '#c79a5e');
        for (let i = 0; i < 46; i++) {
          const y = (i * 61) % 256,
            a = ((i * 0.618) % 1) * 0.72 - 0.05,
            l = 0.12 + ((i * 0.37) % 1) * 0.4;
          x.strokeStyle = i % 4 ? 'rgba(120,74,32,.32)' : 'rgba(88,50,20,.5)';
          x.lineWidth = 2 + (i % 3) * 1.6;
          x.beginPath();
          x.moveTo(P(a), y);
          x.bezierCurveTo(P(a + l * 0.3), y + 9 - (i % 5) * 5, P(a + l * 0.7), y - 9 + (i % 4) * 6, P(a + l), y + (i % 3) * 4 - 4);
          x.stroke();
        }
        for (const [y, q] of [
          [30, 12],
          [208, 10],
        ]) {
          x.fillStyle = 'rgba(255,232,180,.34)';
          x.fillRect(P(0.1), y, P(0.62), q);
        }
        // the blade is a second, darker piece of wood let into the shaft: the join is a V running up the hosel, and the blade's grain runs along it, heel to toe
        x.fillStyle = '#ab773f';
        x.beginPath();
        x.moveTo(P(0.668), 0);
        x.lineTo(P(0.598), 128);
        x.lineTo(P(0.668), 256);
        x.lineTo(P(1) + 2, 256);
        x.lineTo(P(1) + 2, 0);
        x.fill();
        for (let i = 0; i < 22; i++) {
          const y = 8 + ((i * 97) % 240),
            a = 0.66 + ((i * 0.618) % 1) * 0.2,
            l = 0.1 + ((i * 0.37) % 1) * 0.16;
          x.strokeStyle = i % 3 ? 'rgba(104,62,26,.34)' : 'rgba(80,44,18,.5)';
          x.lineWidth = 3 + (i % 3) * 2;
          x.beginPath();
          x.moveTo(P(a), y);
          x.bezierCurveTo(P(a + l * 0.3), y + 7 - (i % 5) * 4, P(a + l * 0.7), y - 7 + (i % 4) * 5, P(Math.min(1, a + l)), y + (i % 3) * 4 - 4);
          x.stroke();
        }
        x.strokeStyle = 'rgba(70,40,16,.7)';
        x.lineWidth = 7;
        x.lineJoin = 'round';
        x.beginPath();
        x.moveTo(P(0.668), -4);
        x.lineTo(P(0.598), 128);
        x.lineTo(P(0.668), 260);
        x.stroke();
        // hand-painted rings and the name burned in
        for (const [a, w, c] of [
          [0.292, 0.016, '#8e2e24'],
          [0.314, 0.006, '#2d5a45'],
          [0.5, 0.006, '#2d5a45'],
          [0.512, 0.016, '#8e2e24'],
        ])
          band(a, a + w, c);
        for (const [t, k] of [
          [0.412, 1],
          [0.215, 0.55],
        ]) {
          x.save();
          x.translate(P(t), 128);
          x.scale(0.62 * stickH * (row ? 1 : -1), -1);
          x.globalAlpha = k;
          x.fillStyle = '#3a1c0b';
          x.font = '700 128px Georgia,"Times New Roman",serif';
          x.textAlign = 'center';
          x.textBaseline = 'middle';
          x.fillText('DANGLE', 0, 4);
          x.restore();
        }
        // black friction tape: the butt end, and the blade from the heel to just short of the toe
        const wrap = (t0, t1, n, base) => {
          band(t0, t1, base);
          for (let i = 0; i < n; i++) {
            const a = P(t0 + ((t1 - t0) * i) / n),
              s = 20 + ((i * 7) % 5) * 3;
            for (const [o, w, c] of [
              [-12, 12, 'rgba(0,0,0,.4)'],
              [0, 7, '#5a4f45'],
            ]) {
              x.fillStyle = c;
              x.beginPath();
              x.moveTo(a + o, 0);
              x.lineTo(a + o + w, 0);
              x.lineTo(a + o + w + s, 256);
              x.lineTo(a + o + s, 256);
              x.fill();
            }
          }
        };
        wrap(0, 0.105, 10, '#2b221c');
        band(0, 0.017, '#dccca6'); // the knob at the butt end: old white cloth tape gone yellow, so it does not read as a hole in the fist
        for (const t of [0.0035, 0.0068, 0.0101, 0.0134]) band(t - 0.0003, t + 0.0003, '#a8966f');
        band(0.0152, 0.017, '#8f7c58'); // the wad's lower edge in shade, where it steps down to the taped shaft
        wrap(0.735, 0.944, 10, '#2b221c'); // (stops short of the toe, like the modern blade: bare wood shows at the end)
        // snow and scuffs worked into the tape
        for (let i = 0; i < 40; i++) {
          x.fillStyle = `rgba(214,200,172,${0.1 + (i % 4) * 0.05})`;
          x.fillRect(P(0.76 + 0.16 * ((i * 0.618) % 1)), (i * 53) % 250, 20 + ((i * 17) % 60), 3 + (i % 3));
        }
        x.restore();
      }
    },
'''))
# goalie's stick: plain wood, a darker shaft, two painted rings, black friction tape on the foot of the paddle, round the blade and at the knob
r("const GSP = { wood: [CREAM, CREAM], pad: [[0.2875, 0.3325, GOLD], [0.36, 0.48, BLUE], [1.3, 9, INK]], blade: [[0.1925, 0.2675, BLUE], [0.28, 0.31, GOLD]] };",hold('gs1',"const GSP = { wood: ['#c79a5e', '#c79a5e'], pad: [[0.06, 0.2, '#2b221c'], [0.389, 0.411, '#8e2e24'], [0.439, 0.461, '#8e2e24'], [0.66, 1.3, '#b98a50'], [1.3, 9, '#2b221c']], blade: [[0.115, 0.167, '#2b221c'], [0.167, 0.219, '#3a2e25'], [0.219, 0.271, '#2b221c'], [0.271, 0.323, '#3a2e25'], [0.323, 0.375, '#2b221c']] };"))
# goalie's wool sweater
cut("          let g = x.createLinearGradient(0, Yy(0.5), 0, Yy(-0.05));","          // collar\n",hold('swe','''          x.fillStyle = '#2f5d48';
          x.fillRect(back * 1024, 0, 1024, H);
          const bar = (a, b, c) => {
            x.fillStyle = c;
            x.fillRect(back * 1024, Yy(b), 1024, Yy(a) - Yy(b));
          };
          // three broad bands, the way the old wool ones were knit
          for (const [a, b, c] of [
            [0.415, 0.5, '#e6d3a8'],
            [0.44, 0.475, '#c08a35'],
            [0.448, 0.467, '#7d2c22'],
            [0.02, 0.105, '#e6d3a8'],
            [0.045, 0.08, '#c08a35'],
            [0.053, 0.072, '#7d2c22'],
          ])
            bar(a, b, c);
          const yoke = () => {
            x.beginPath();
            x.moveTo(X(-0.27), Yy(0.545));
            x.quadraticCurveTo(X(0), Yy(back ? 0.55 : 0.5), X(0.27), Yy(0.545));
          };
'''))
# no name bar on an old sweater (it lay on the chest band, cream on cream, and showed as broken scraps of letters)
r("            x.fillText('HOOT', X(0), Yy(0.485));\n","")
# knit in place of modern mesh
r("""          x.fillStyle = 'rgba(8,14,50,.17)';
          for (let b = 0, k = 0; b < H; b += 9, k++)
            for (let a = (k % 2) * 5; a < 1024; a += 10) {
              x.beginPath();
              x.arc(back * 1024 + a, b, 1.9, 0, 7);
              x.fill();
            }""",hold('knit1','''          x.strokeStyle = 'rgba(40,22,8,.2)';
          x.lineWidth = 2;
          x.beginPath();
          for (let b = 0; b < H; b += 9)
            for (let a = 0; a < 1024; a += 12) {
              x.moveTo(back * 1024 + a, b);
              x.lineTo(back * 1024 + a + 5, b + 7);
              x.lineTo(back * 1024 + a + 10, b);
            }
          x.stroke();'''))
r("""    x.fillStyle = 'rgba(30,14,30,.17)';
    for (let b = 0, k = 0; b < H; b += 9, k++)
      for (let a = (k % 2) * 5; a < W; a += 10) {
        x.beginPath();
        x.arc(a, b, 1.8, 0, 7);
        x.fill();
      }""",hold('knit2','''    x.strokeStyle = 'rgba(40,18,8,.22)';
    x.lineWidth = 2;
    x.beginPath();
    for (let b = 0; b < H; b += 11)
      for (let a = 0; a < W; a += 9) {
        x.moveTo(a, b);
        x.lineTo(a + 7, b + 5);
        x.lineTo(a, b + 10);
      }
    x.stroke();'''))
r("sleeve(G, [BLUE, DKBLUE, CREAM, GOLD, CREAM], 0.128, 0.07)","sleeve(G, [BLUE, DKBLUE, CREAM, GOLD, BLUE], 0.128, 0.07)")
exec(open('mask.py').read())
# last of the blues
for a,b in (('rgba(24,62,104,.075)','rgba(110,84,50,.075)'),("'rgba(58,92,120,'","'rgba(120,98,66,'"),('rgba(10,22,84,.27)','rgba(8,26,14,.34)'),('rgba(10,20,50,.42)','rgba(8,20,12,.5)'),('rgba(158,184,216,.55)','rgba(196,180,146,.6)')): r(a,b)
r("          x.fillStyle = n() < 0.8 ?","          x.fillStyle = n() < 2 ?")
# (the goalie's skates are part of the pad sculpt now: old_gear.py)
# canvas pants
# the goalie's pants: heavy dark brown canvas, darker hem, a leather thigh guard, a tan tape stripe
r("const GNECK = '#1d2731';",hold('gneck',"const GNECK = '#b88a68';"))   # a bare neck between sweater and mask
r("const GPANT = '#22335e', // the goalie's pants: cloth, hem, thigh guard, stripe\n    GPHEM = '#18244a',\n    GPAD = '#2b3f74',\n    GPIPE = '#fff4e0';",hold('gpants',"const GPANT = '#50382a', // the goalie's pants: cloth, hem, thigh guard, stripe\n    GPHEM = '#33231a',\n    GPAD = '#6a4a2e',\n    GPIPE = '#dcc79a';"))
r("const PANT = '#2c3946',\n    PHEM = '#1d2731',\n    PIPE = CREAM,\n    PSTI = 'rgba(214,226,238,.42)';",hold('pants',"const PANT = '#9c7643',\n    PHEM = '#5c4227',\n    PIPE = '#e6d3a8',\n    PSTI = 'rgba(60,36,16,.62)';"))
# title
# ---- colours
hexes={'5d7da6':'8f7c5a','dccfb6':'cfbf9c','dcecf6':'e8e5d8','2b3641':'362b22','35414d':'42362b','141c24':'1c140f','465461':'574838','56646f':'6b5a46','9aa8b4':'b0a184','f3e9d6':'e2d3b0','ffb02e':'c58f3a','fff4e0':'e9d8b4','14202b':'241a14','8fd0ff':'e8dfc6','2a5bd7':'2f5d48','1c3f9e':'1f4234','2f62e0':'346650','2350c4':'2a5341','d92f35':'9c3128','a51f2b':'6f2420','cf2f3a':'a8493c','b3303f':'a8493c',
 '1b252f':'2b211b','26313c':'33281f','1d2731':'281e18','c3d0da':'a7a498','eaf5fb':'f1f2eb','f4f8fb':'f2ead6','fbfdff':'efe5cd','7cc4ee':'dcdccb','e3edf8':'e9e0c8','7d9fc8':'9a8a66','4a5a68':'5a4a38','6d7f92':'8a7a60','34424f':'3d3024','5b6c7c':'6d5c45','a9b8c6':'c9b88f','9fb0bf':'b5a888','40586b':'4f4a3a','c5e0f0':'e4ddc8','8db4cc':'b9ae97','1d4a6b':'5b4a35','9fb2c6':'c2b596','bfe6ff':'dcd2b4',
 '0f6b63':'3f5a50','7a2f8f':'6b4a3a','4a2c1c':'5a3a22','ffbe35':'d3a04a','ff8420':'b5672a','e4f6ff':'f3ead2','4a9df0':'b59a68','fff0a0':'f0dca0','ff9db8':'d8a08a','222d38':'33281f','3b2a1e':'3b2a1e','6b1a20':'5a1f18','e8612c':'a8552c','2f7d3a':'4a6a3c'}
s=re.sub('#('+'|'.join(hexes)+r')',lambda m:'#'+hexes[m[1]],s)
s=s.replace('localStorage.getItem(\'dangle','localStorage.getItem(\'dangle')
for k,v in P.items(): assert s.count('/*@'+k+'@*/')==1,k;s=s.replace('/*@'+k+'@*/',v)
# ---- page
r("<title>Penalty shot dangle</title>","<title>Old school dangle</title>")
s=re.sub(r'(<meta name="claude:search" content=")[^"]*','\\1First-person 3D hockey penalty shot in an old-time barn: brown leather goalie pads, a plain face mask, a wood stick, wool sweaters and warm lamp light. Drag to stickhandle, toe drag or fake the goalie, then let go to shoot.',s,count=1)
r("#vig{position:fixed;inset:0;pointer-events:none;","#vig{position:fixed;inset:0;pointer-events:none;")
r("const BULK = { arm: 1.22, glove: 1.09, leg: 1.15 };", "const BULK = { arm: 1.15, glove: 1.06, leg: 1.1 };")  # the vintage skater is a little slighter than the modern one (the owner's choice)
s=re.sub(r"radial-gradient\(ellipse at 50% 46%,#0000 58%,#060d1840 100%\)","radial-gradient(ellipse at 50% 46%,#ffce7a08 0%,#ffb85a06 50%,#2a15074d 100%)",s)
open('index.html','w').write(s);print(len(s))

js=re.findall(r'<script>(.*?)</script>',s,re.S)[-1];open('/tmp/c.js','w').write(js)
import subprocess,sys
q=subprocess.run(['node','--check','/tmp/c.js'],capture_output=True,text=True);print(q.stderr[:500] or 'syntax ok');sys.exit(q.returncode)
