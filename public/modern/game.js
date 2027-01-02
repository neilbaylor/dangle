//# allFunctionsCalledOnLoad
DANGLE.modern.game = async (host, { GLOVES, LEGS, GOALIE, BODY }, state) => {
// both looks can be alive at once: each has its own part of the page (host.root), and only listens and draws while host.on
const root = host.root,
  breathe = host.breathe,
  addEventListener = (t, f) => window.addEventListener(t, (e) => host.on && f(e)),
  rec = DANGLE.prof?.rec,
  requestAnimationFrame = (f) => {
    const g = (t) => (host.on ? (rec ? rec(host, f, t) : f(t)) : (host.next = () => window.requestAnimationFrame(g)));
    window.requestAnimationFrame(g);
  };
{
  const $ = (i) => root.querySelector('#' + i),
    T = THREE,
    V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
  // Vectors that live for one posing of the gear only: handed out from a row made once (poseGear starts it over), so posing leaves nothing behind to be swept up
  const TV = Array.from({ length: 256 }, () => new T.Vector3());
  let tvi = 0;
  const tv = (x = 0, y = 0, z = 0) => TV[tvi++ & 255].set(x, y, z),
    tc = (v) => TV[tvi++ & 255].copy(v);
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v)),
    mix = (a, b, t) => a + (b - a) * t,
    smooth = (a, b, v) => {
      v = clamp((v - a) / (b - a), 0, 1);
      return v * v * (3 - 2 * v);
    };
  const still = matchMedia('(prefers-reduced-motion:reduce)').matches;
  // ---------- palette ----------
  const GNECK = '#1d2731'; // his neck: a dark neck guard today, bare skin in the old days
  const GPANT = '#22335e', // the goalie's pants: cloth, hem, thigh guard, stripe
    GPHEM = '#18244a',
    GPAD = '#2b3f74',
    GPIPE = '#fff4e0';
  const INK = '#14202b',
    RED = '#d92f35',
    DKRED = '#a51f2b',
    CREAM = '#fff4e0',
    TAN = '#d9a56b',
    BLUE = '#2a5bd7',
    DKBLUE = '#1c3f9e',
    GOLD = '#ffb02e',
    STEEL = '#c3d0da',
    BLACK = '#26313c',
    SKIN = '#e8b48c';

  // ---------- renderer ----------
  // A slow device saves by itself, one step at a time, and takes a step back when it goes well: 1 a late frame is caught up over the next few, 2 only the goalie, the net and the puck in the ice,
  // 3 no edge smoothing, 4 lighter shapes (lite.js). 1 and 2 change with the next rush, 3 and 4 the next time the game is opened (they are settled when the 3D starts), and until then nothing more
  // is changed at all. How it is judged: slowly(). l the step, edge and light what this visit opened with, w how many smooth rounds a step back takes. Both rinks share it, and it is remembered.
  // #lite0 in the address: never; any other #lite: only what is asked for.
  const SLOW = (window.DANGLESLOW ||= (() => {
    const o = { l: 0, w: 4, up: 0, good: 0, bad: 0, x: 0, b: 0, a: 0, an: 0, d: 0 };
    try {
      const k = JSON.parse(localStorage.getItem('dangle-slow') || '{}');
      if (typeof k == 'number') o.l = 4; // (as it was noted before there were steps)
      else for (const q in o) if (k[q] >= 0) o[q] = +k[q];
    } catch {}
    if (/\blite/.test(location.hash)) o.l = o.x = o.b = 0;
    o.l = Math.min(4, o.l);
    // is step k in use? (up to l, less those that turned out to change nothing: x, one bit each)
    o.has = (k) => o.l >= k && !((o.x >> k) & 1);
    return Object.assign(o, { edge: o.has(3), light: o.has(4), ice: o.has(2), n: 0, late: 0 });
  })());
  // The library looks 16 times into the shadow picture for every point that can be in shadow. Nearly all of them are wholly in the light or wholly out of it: the middle and the four outermost
  // looks say so, and only where those five differ (the soft edge) are the 16 taken.
  {
    const K = 'shadowmap_pars_fragment',
      was = T.ShaderChunk[K],
      at = was.indexOf('PCF_SOFT'),
      i = was.indexOf('shadow = (', at),
      j = was.indexOf('( 1.0 / 9.0 );', i);
    if (at > 0 && i > 0 && j > 0)
      T.ShaderChunk[K] =
        was.slice(0, i) +
        'float five=texture2DCompare(shadowMap,uv,shadowCoord.z)+texture2DCompare(shadowMap,uv-texelSize,shadowCoord.z)+texture2DCompare(shadowMap,uv+vec2(2.*dx,-dy),shadowCoord.z)+texture2DCompare(shadowMap,uv+vec2(-dx,2.*dy),shadowCoord.z)+texture2DCompare(shadowMap,uv+2.*texelSize,shadowCoord.z);if(five<.5)shadow=0.;else if(five>4.5)shadow=1.;else ' +
        was.slice(i);
  }
  // The engine round's savings, each with a switch in the address for comparing on a device (#engst0 #engdp0 #englm0 #engob1 #engop1, #eng0: none). One judgement for both rinks.
  const ENG = (window.DANGLEENG ||= (() => {
    // (a word in the address wins: #engdp1 on, #engdp0 off, #eng0 all off; else what this build was given in window.DANGLEENGSET, e.g. { dp: true }, for where the address cannot be reached; else the default)
    const h = location.hash,
      set = window.DANGLEENGSET || {},
      on = (k, d) => !/\beng0\b/.test(h) && (new RegExp('\\beng' + k + '1\\b').test(h) || ((k in set ? !!set[k] : d) && !new RegExp('\\beng' + k + '0\\b').test(h)));
    return { st: on('st', true), dp: on('dp', false), lm: on('lm', false), ob: on('ob', false), op: on('op', false), qc: on('qc', true), kp: on('kp', false), ws: on('ws', true), ax: on('ax', false) || /\bengaxs\b/.test(h), sg: on('sg', false) };
  })());
  await breathe();
  const R = new T.WebGLRenderer({ canvas: $('c'), antialias: !SLOW.edge && !/\blite(?!\d)|\blite\d*3/.test(location.hash), powerPreference: 'high-performance', ...(ENG.st ? { stencil: false } : {}), ...(ENG.op ? { alpha: false } : {}) });
  // The shadow picture as depth alone. The library (r160) draws every shadow caster's depth into a colour picture, four bytes a dot packed by a shader, beside a depth buffer of the same size,
  // and unpacks it at every look: 16 MB for 1024x2048, and a colour picture to copy out every frame. Newer versions of the library (r182) keep the depth itself; this does the same here:
  // the depth is the picture, nothing else is kept, and a look reads it directly. Asked once whether this chip can do it (a depth-only picture, read as numbers); if not, all stays as it was.
  if (ENG.dp && ENG.dpOk === undefined) {
    const g = R.getContext(),
      t = g.createTexture(),
      f = g.createFramebuffer(),
      K = 'packing',
      was = T.ShaderChunk[K],
      a = 'float unpackRGBAToDepth( const in vec4 v ) {\n\treturn dot( v, UnpackFactors );\n}';
    g.bindTexture(g.TEXTURE_2D, t);
    g.texImage2D(g.TEXTURE_2D, 0, g.DEPTH_COMPONENT24, 4, 4, 0, g.DEPTH_COMPONENT, g.UNSIGNED_INT, null);
    g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, g.NEAREST);
    g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MAG_FILTER, g.NEAREST);
    g.bindFramebuffer(g.FRAMEBUFFER, f);
    g.framebufferTexture2D(g.FRAMEBUFFER, g.DEPTH_ATTACHMENT, g.TEXTURE_2D, t, 0);
    g.drawBuffers([g.NONE]);
    g.readBuffer(g.NONE);
    ENG.dpOk = g.checkFramebufferStatus(g.FRAMEBUFFER) == g.FRAMEBUFFER_COMPLETE && was.split(a).length == 2 && !window.DANGLEGENTLE;
    g.bindFramebuffer(g.FRAMEBUFFER, null);
    g.bindTexture(g.TEXTURE_2D, null);
    g.deleteFramebuffer(f);
    g.deleteTexture(t);
    R.resetState();
    // every look at the shadow picture, the library's and the game's own, goes through this one function: it now takes the number as it is. (Depth has to be read at full precision:
    // the library of this age leaves pictures at the lowest, which is enough for colours only.)
    if (ENG.dpOk) T.ShaderChunk[K] = was.replace(a, 'precision highp sampler2D;\nfloat unpackRGBAToDepth( const in vec4 v ) {\n\treturn v.r;\n}');
  }
  await breathe();
  if (ENG.ob) {
    // A shape that changes every frame was written into the buffer the chip may still be drawing the last frame from. Handing over a fresh one each time never has to wait for that.
    const g = R.getContext(),
      size = new WeakMap(),
      bind = g.bindBuffer,
      data = g.bufferData,
      sub = g.bufferSubData;
    let at = null;
    g.bindBuffer = function (k, b) {
      if (k == 34962) at = b;
      return bind.call(g, k, b);
    };
    g.bufferData = function (k, d, u) {
      if (k == 34962 && at) size.set(at, typeof d == 'number' ? d : d.byteLength);
      return data.call(g, k, d, u);
    };
    g.bufferSubData = function (k, o, d, a, n) {
      if (k == 34962 && at && o === 0 && a === undefined && d.byteLength === size.get(at)) return data.call(g, k, d, 35048);
      return a === undefined ? sub.call(g, k, o, d) : sub.call(g, k, o, d, a, n);
    };
  }
  await breathe();
  R.setPixelRatio(Math.min(devicePixelRatio || 1, window.DANGLESAFE ? 1.25 : 2));
  await breathe();
  R.autoClear = false;
  await breathe();
  R.shadowMap.enabled = true;
  await breathe();
  R.shadowMap.type = T.PCFSoftShadowMap;
  await breathe();
  R.shadowMap.autoUpdate = false;
  // A phone's graphics chip paints a picture tile by tile in a small fast memory of its own, and pays for every change of picture: what it leaves is copied out to main
  // memory, what it comes back to is copied in again. The screen used to be wiped first and then left for the shadow picture, so all of it, four samples a point and depth,
  // went out and came back once a frame with nothing on it yet. Now it is wiped when the shadows are done and it is drawn on without a break.
  let wipe = null; // the colour to wipe the screen with, once the shadows of this frame are drawn
  {
    const shadows = R.shadowMap.render;
    R.shadowMap.render = function (lights, scene, camera) {
      if (ENG.dp && ENG.dpOk && this.enabled && (this.autoUpdate || this.needsUpdate)) for (const l of lights) if (l.shadow && !l.shadow.map) engDepth(l.shadow);
      const sgGo = ENG.sg && this.enabled && (this.autoUpdate || this.needsUpdate);
      shadows.call(this, lights, scene, camera);
      if (sgGo) sgFill(lights[0]);
      if (wipe && !R.getRenderTarget()) {
        R.setClearColor(wipe);
        R.clear();
        wipe = null;
      }
    };
    // Depth is only needed while a picture is being painted. The shadow's and the reflection's are never looked at again, so the chip is told to forget them as each is
    // left, before it copies them out too (8 MB a frame for the shadow's alone).
    const to = R.setRenderTarget,
      g = R.getContext(),
      gone = [g.DEPTH_ATTACHMENT];
    R.setRenderTarget = function (t, a, b) {
      const was = R.getRenderTarget();
      if (was && was !== t && !window.DANGLEGENTLE && !was.engDepth) g.invalidateFramebuffer(g.FRAMEBUFFER, gone); // (a depth-only shadow picture IS its depth: that one is kept)
      return to.call(R, t, a, b);
    };
    // the library builds the picture with a colour side as always; that side is taken off again and given back, and the depth is what lights read from then on
    const engDepth = (sh) => {
      const d = new T.DepthTexture(sh.mapSize.x, sh.mapSize.y, T.UnsignedIntType),
        rt = new T.WebGLRenderTarget(sh.mapSize.x, sh.mapSize.y, { minFilter: T.NearestFilter, magFilter: T.NearestFilter, depthTexture: d }),
        was = R.getRenderTarget();
      to.call(R, rt);
      const col = R.properties.get(rt.texture).__webglTexture;
      g.framebufferTexture2D(g.FRAMEBUFFER, g.COLOR_ATTACHMENT0, g.TEXTURE_2D, null, 0);
      g.drawBuffers([g.NONE]);
      g.readBuffer(g.NONE);
      if (col) g.deleteTexture(col);
      rt.texture = d;
      rt.engDepth = true;
      to.call(R, was);
      sh.map = rt;
      sh.camera.updateProjectionMatrix();
    };
  }
  await breathe();
  const scene = new T.Scene(),
    cam = new T.PerspectiveCamera(78, 1, 0.04, 90);
  await breathe();
  scene.background = null;
  await breathe();
  const world = new T.Group();
  await breathe();
  scene.add(world); // everything that reflects in the ice
  // You, the puck and the goalie live on a turntable around the net. Swinging out wide turns the table: to each other you are always head on,
  // while the rink, the net and the ice stay where they are. `low` is the same for what lies on the ice and has no reflection.
  const sim = new T.Group(),
    low = new T.Group(),
    arc = { a: 0, c: 1, s: 0 };
  await breathe();
  world.add(sim);
  await breathe();
  scene.add(low);
  function turn(a) {
    arc.a = a;
    arc.c = Math.cos(a);
    arc.s = Math.sin(a);
    sim.rotation.y = low.rotation.y = a;
  }
  await breathe();
  const outX = (x, z) => x * arc.c + z * arc.s, // from the table to the rink
    outZ = (x, z) => z * arc.c - x * arc.s,
    onTable = (x, y, z) => V(x * arc.c - z * arc.s, y, x * arc.s + z * arc.c); // and back
  scene.add(new T.HemisphereLight('#dbe6ff', '#8fa9d6', 1.28));
  await breathe();
  const sun = new T.DirectionalLight('#fff3dc', 2.25);
  await breathe();
  sun.castShadow = true;
  await breathe();
  sun.shadow.mapSize.set(1024, 2048);
  await breathe();
  Object.assign(sun.shadow.camera, { left: -3, right: 3, top: 5, bottom: -5, near: 1, far: 16 });
  await breathe();
  sun.shadow.radius = 3;
  await breathe();
  scene.add(sun, sun.target);
  await breathe();
  const sunMs = {};

  // ---------- show lighting, shared by every shader: time and goal pulse
  // plus where the lights are as the camera sees them, worked out once a frame, and how far up the ice you are: the goal end is the bright end
  const LU = { uLeg: { value: 0.5 }, uT: { value: 0 }, uGoal: { value: 0 }, uWarm: { value: 0 }, uFl: { value: 0 }, uNear: { value: 0 }, uUp: { value: V(0, 1, 0) }, uL0: { value: V() }, uL1: { value: V() }, uL2: { value: V() } },
    aimLights = () => {
      cam.updateMatrixWorld();
      const m = cam.matrixWorldInverse;
      LU.uUp.value.set(0, 1, 0).transformDirection(m);
      // Your own light comes from your stick side: over the left shoulder for a left shot (as it always was) and, mirrored, over the right for a right shot,
      // which used to be lit from across the body ("left looks nicer to me than right shot": the camera was already a mirror image, the light was not).
      const hs = S.hand < 0 ? -1 : 1;
      LU.uL0.value.set(-0.25 * hs, 1, 0.2).transformDirection(m);
      LU.uL1.value.set(-0.55 * hs, 0.75, 0.35).transformDirection(m);
      LU.uL2.value.set(-0.55, 0.62, 0.56).transformDirection(m);
    };
  // ---------- toon + ink kit ----------
  const ramp = new T.DataTexture(
    new Uint8Array(
      Array.from({ length: 64 }, (_, i) => {
        const x = i / 63,
          f = (a, b) => smooth(a, b, x);
        return 98 + f(0.44, 0.53) * 66 + f(0.6, 0.7) * 52 + f(0.8, 1) * 39;
      }),
    ),
    64,
    1,
    T.RedFormat,
  );
  await breathe();
  ramp.minFilter = ramp.magFilter = T.LinearFilter;
  await breathe();
  ramp.needsUpdate = true;
  await breathe();
  const lit = (gloss, him = 0) => {
      const m = new T.MeshToonMaterial({ vertexColors: true, gradientMap: ramp });
      m.onBeforeCompile = (q) => {
        q.uniforms.uG = { value: gloss };
        q.uniforms.uK = { value: him };
        for (const k of ['uGoal', 'uNear', 'uL0', him ? 'uL2' : 'uL1']) q.uniforms[k] = LU[k];
        q.fragmentShader =
          'uniform float uG,uGoal,uK,uNear;uniform vec3 uL0,uL1,uL2;\n' +
          q.fragmentShader.replace(
            '#include <opaque_fragment>',
            `{vec3 V=normalize(vViewPosition),U=uL0;float e=1.-clamp(dot(normal,V),0.,1.),up=clamp(dot(normal,U)*.5+.5,0.,1.);
 vec3 rc=mix(vec3(.25,.8,1.),vec3(1.,.5,.62),smoothstep(-.7,.7,normal.x));outgoingLight+=(rc*(1.+uGoal*.6)+uGoal*vec3(.7,0.,0.))*pow(e,2.6)*(.35+up*.65)*.42*(1.-uK*.6);                                   // cool arena light on the edges
 float h=max(dot(normal,normalize(U+V)),0.);outgoingLight+=uG*(smoothstep(.9,.99,h)*.12+pow(h,90.)*.26); // sheen
 outgoingLight*=mix(vec3(.76,.83,1.),vec3(1.),up);
 if(uK<=0.){float k=smoothstep(-.25,.85,dot(normal,uL1));outgoingLight*=mix(vec3(.66,.74,.96),vec3(1.13,1.08,1.),k);outgoingLight+=diffuseColor.rgb*vec3(.16,.25,.38)*(1.-up)*(1.-k);outgoingLight*=mix(vec3(.82,.88,1.02),vec3(1.07,1.03,.97),uNear);outgoingLight+=diffuseColor.rgb*vec3(.12,.12,.11)*uNear*e*(1.-up*.5);} // your gear: warm key from high on the left, cool light back off the ice
 if(uK>0.){                                                                          // the goalie: a warm key from high in front, cool shade away from it, and a clean edge against the crowd
  float k=dot(normal,uL2),a=smoothstep(.02,.2,k),b=smoothstep(.5,.72,k);
  outgoingLight*=mix(vec3(.5,.6,.92),mix(vec3(.93,.94,.99),vec3(1.16,1.09,.97),b),a);
  float r=smoothstep(.52,.7,e)*smoothstep(.42,.8,up);outgoingLight=mix(outgoingLight,outgoingLight*.35+vec3(.62,.86,1.)*(.78+uGoal*.2),r*.85);}}                                 // ice-blue bounce underneath
#include <opaque_fragment>`,
          );
      };
      m.customProgramCacheKey = () => 'lit';
      return m;
    },
    toon = lit(0.25),
    shiny = lit(0.6);
  await breathe();
  const ink = new T.ShaderMaterial({
    side: T.BackSide,
    uniforms: { k: { value: 0.0034 } },
    vertexShader: `uniform float k;void main(){vec3 transformed=position,objectNormal=normal;vec4 m=modelViewMatrix*vec4(transformed,1.);m.xyz+=normalize(normalMatrix*objectNormal)*clamp(-m.z*k,.0016,.022);gl_Position=projectionMatrix*m;}`,
    fragmentShader: `void main(){gl_FragColor=vec4(.078,.125,.169,1.);}`,
  });
  // Your own legs always sit behind your own arms, even where a high knee would poke through a sleeve
  const under = (m, key) => {
      const was = m.onBeforeCompile;
      m.onBeforeCompile = (q) => {
        was.call(m, q);
        q.uniforms.uLeg = LU.uLeg;
        q.vertexShader = 'uniform float uLeg;\n' + q.vertexShader;
        const i = q.vertexShader.lastIndexOf('}');
        q.vertexShader =
          q.vertexShader.slice(0, i) +
          `{float d=gl_Position.w,e=d+uLeg*max(0.,(modelMatrix*vec4(transformed,1.)).y-.2);gl_Position.z=(projectionMatrix[3][2]-projectionMatrix[2][2]*e)*d/e;}` +
          q.vertexShader.slice(i);
      };
      m.customProgramCacheKey = () => key;
      return m;
    },
    legToon = under(lit(0.25), 'leg'),
    legShiny = under(lit(0.6), 'leg'),
    legInk = under(ink.clone(), 'legink');
  // fine work drawn straight on a mesh, in the mesh's own metres: c is the paint, o the place, n the way it faces. LN, ED and DS are a line, an edge and a dashed
  // seam averaged over the pixel, so they go soft with distance instead of sparkling
  const lin = (c) => 'vec3(' + new T.Color(c).toArray().map((v) => v.toFixed(3)) + ')',
    detail = (m, key, code) => {
      const was = m.onBeforeCompile;
      m.onBeforeCompile = (q) => {
        was.call(m, q);
        q.vertexShader = 'attribute float aW;varying float vW;varying vec3 vO,vQ;\n' + q.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvO=position;vQ=normal;vW=aW;');
        q.fragmentShader =
          `varying float vW;varying vec3 vO,vQ;
#define LN(d,w) (clamp(((w)-abs(d))/px+.5,0.,1.)*min(1.,2.*(w)/px))
#define ED(d) clamp((d)/px+.5,0.,1.)
#define DS(d,w,l) (LN(d,w)*mix(ED(abs(fract((l)*150.)-.5)/150.-.0009),.6,smoothstep(.002,.005,px)))
` +
          q.fragmentShader.replace(
            '#include <color_fragment>',
            `#include <color_fragment>
{vec3 o=vO,n=vQ,c=diffuseColor.rgb;float px=max(length(dFdx(o)),length(dFdy(o)))+1e-5;${code.replace(/#[0-9a-f]{6}/g, lin)}
diffuseColor.rgb=c;}`,
          );
      };
      m.customProgramCacheKey = () => key;
      return m;
    };
  function soften(g) {
    // average normals at shared positions, so outlines never crack
    g.computeVertexNormals();
    const p = g.attributes.position,
      n = g.attributes.normal,
      m = new Map(),
      K = [];
    for (let i = 0; i < p.count; i++) {
      const k = (K[i] = [p.getX(i), p.getY(i), p.getZ(i)].map((v) => Math.round(v * 2e4)).join());
      const a = m.get(k) || [0, 0, 0];
      a[0] += n.getX(i);
      a[1] += n.getY(i);
      a[2] += n.getZ(i);
      m.set(k, a);
    }
    for (let i = 0; i < p.count; i++) {
      const a = m.get(K[i]),
        l = Math.hypot(...a) || 1;
      n.setXYZ(i, a[0] / l, a[1] / l, a[2] / l);
    }
    return g;
  }
  function warp(g, f) {
    const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const v = f(p.getX(i), p.getY(i), p.getZ(i));
      p.setXYZ(i, ...v);
    }
    return soften(g);
  }
  function box(w, h, d, r = 0.02, f) {
    r = Math.min(r, w / 2, h / 2, d / 2) * 0.999;
    const g = new T.BoxGeometry(1, 1, 1, 6, 6, 6),
      S = [w, h, d],
      s = [1, 0.62, 0, 0, 0, 0.62, 1];
    const fn = (x, y, z) => {
      const q = [],
        e = [];
      [x, y, z].forEach((u, i) => {
        const n = Math.round((u + 0.5) * 6),
          inn = S[i] / 2 - r,
          sg = n < 3 ? -1 : n > 3 ? 1 : 0;
        q[i] = sg * inn;
        e[i] = sg * r * s[n];
      });
      const l = Math.hypot(...e) || 1;
      const o = q.map((v, i) => v + (e[i] / l) * r);
      return f ? f(...o) : o;
    };
    return warp(g, fn);
  }
  await breathe();
  const ball = (r, a = 16, b = 12) => new T.SphereGeometry(r, a, b),
    cyl = (a, b, h, n = 14) => soften(new T.CylinderGeometry(a, b, h, n, 1));
  await breathe();
  const tube = (pts, r, n = 20) => new T.TubeGeometry(new T.CatmullRomCurve3(pts.map((p) => V(...p))), n, r, 5);
  await breathe();
  const tints = {},
    tint = (c) => tints[c] || (tints[c] = new T.Color(c));
  // rings: [y, half width, half depth, centre z]; smooth body shapes (chest, mask) from a few measurements
  function rings(R0, y0, y1, n, grow = 0, M = 40, fold = 0) {
    const at = (y) => {
      let i = 0;
      while (i < R0.length - 2 && y > R0[i + 1][0]) i++;
      const a = R0[i],
        b = R0[i + 1],
        p = R0[i - 1] || a,
        q = R0[i + 2] || b,
        t = clamp((y - a[0]) / (b[0] - a[0]), 0, 1);
      return [1, 2, 3].map((k) => {
        const m0 = (b[k] - p[k]) / 2,
          m1 = (q[k] - a[k]) / 2,
          t2 = t * t,
          t3 = t2 * t;
        return (2 * t3 - 3 * t2 + 1) * a[k] + (t3 - 2 * t2 + t) * m0 + (3 * t2 - 2 * t3) * b[k] + (t3 - t2) * m1;
      });
    };
    const P = [],
      I = [];
    for (let i = 0; i <= n; i++) {
      const y = mix(y0, y1, i / n),
        [w, d, c] = at(y);
      for (let j = 0; j < M; j++) {
        const q = (j / M) * 6.28319,
          C = Math.cos(q),
          D = Math.sin(q),
          f = 1 + fold * Math.sin(q * 7 + y * 9) * clamp((0.42 - y) * 3, 0, 1);
        P.push(Math.sign(C) * Math.pow(Math.abs(C), 0.86) * (w + grow) * f, y, Math.sign(D) * Math.pow(Math.abs(D), 0.86) * (d + grow) * f + c);
      }
      if (i)
        for (let j = 0; j < M; j++) {
          const k = (j + 1) % M,
            o = i * M;
          I.push(o - M + j, o + j, o - M + k, o - M + k, o + j, o + k);
        }
    }
    for (const [o, f] of [
      [0, 1],
      [n * M, 0],
    ])
      for (let j = 1; j < M - 1; j++) f ? I.push(o, o + j, o + j + 1) : I.push(o, o + j + 1, o + j);
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.Float32BufferAttribute(P, 3));
    g.setIndex(I);
    return soften(g);
  }
  // cut a shape along the line f=0, so a colour change is a clean edge
  function slice(g, f) {
    const p = g.attributes.position.array,
      n = g.attributes.normal.array,
      I = g.index.array,
      O = [
        [[], [], [], new Map()],
        [[], [], [], new Map()],
      ],
      F = [];
    for (let i = 0; i < p.length; i += 3) F.push(f(p[i], p[i + 1], p[i + 2]));
    const put = (o, a, b) => {
      const k = a == b ? a : Math.min(a, b) + '_' + Math.max(a, b);
      let i = o[3].get(k);
      if (i === undefined) {
        i = o[0].length / 3;
        o[3].set(k, i);
        const t = a == b ? 0 : F[a] / (F[a] - F[b]);
        for (let j = 0; j < 3; j++) {
          o[0].push(mix(p[a * 3 + j], p[b * 3 + j], t));
          o[1].push(mix(n[a * 3 + j], n[b * 3 + j], t));
        }
      }
      return i;
    };
    for (let i = 0; i < I.length; i += 3)
      for (const s of [0, 1]) {
        const o = O[s],
          q = [];
        for (let j = 0; j < 3; j++) {
          const a = I[i + j],
            b = I[i + ((j + 1) % 3)],
            A = F[a] >= 0 ? 1 : 0,
            B = F[b] >= 0 ? 1 : 0;
          if (A == s) q.push(put(o, a, a));
          if (A != B) q.push(put(o, a, b));
        }
        for (let j = 2; j < q.length; j++) o[2].push(q[0], q[j - 1], q[j]);
      }
    return O.map((o) => {
      const h = new T.BufferGeometry();
      h.setAttribute('position', new T.Float32BufferAttribute(o[0], 3));
      h.setAttribute('normal', new T.Float32BufferAttribute(o[1], 3));
      h.setIndex(o[2]);
      return h;
    });
  }
  class Part {
    constructor() {
      this.l = [];
    }
    paint(g, L, c) {
      for (const [f, k] of L) {
        const [a, b] = slice(g, f);
        this.add(b, k);
        g = a;
      }
      return this.add(g, c);
    }
    add(g, c, p = [0, 0, 0], r = [0, 0, 0], s = [1, 1, 1]) {
      const m = new T.Matrix4().compose(V(...p), new T.Quaternion().setFromEuler(new T.Euler(...r)), V(...s));
      g = g.clone().applyMatrix4(m);
      this.l.push([g, typeof c == 'function' ? c : new T.Color(c)]);
      return this;
    }
    bend(f) {
      for (const e of this.l) warp(e[0], f);
      return this;
    }
    build(line = true, mat = toon) {
      let P = [],
        N = [],
        C = [],
        I = [],
        o = 0;
      for (const [g, c] of this.l) {
        const p = g.attributes.position,
          n = g.attributes.normal;
        for (let i = 0; i < p.count; i++) {
          P.push(p.getX(i), p.getY(i), p.getZ(i));
          N.push(n.getX(i), n.getY(i), n.getZ(i));
          const k = c.isColor ? c : tint(c(p.getX(i), p.getY(i), p.getZ(i)));
          C.push(k.r, k.g, k.b);
        }
        for (const i of g.index.array) I.push(i + o);
        o += p.count;
      }
      const g = new T.BufferGeometry();
      g.setAttribute('position', new T.Float32BufferAttribute(P, 3));
      g.setAttribute('normal', new T.Float32BufferAttribute(N, 3));
      g.setAttribute('color', new T.Float32BufferAttribute(C, 3));
      g.setIndex(I);
      const G = new T.Group(),
        m = new T.Mesh(g, mat);
      m.castShadow = true;
      m.frustumCulled = false;
      G.add(m);
      if (line) {
        const k = new T.Mesh(g, ink);
        k.layers.set(1);
        k.frustumCulled = false;
        G.add(k);
      }
      return G;
    }
  }
  await breathe();
  const Y = V(0, 1, 0);
  function stretch(o, a, b) {
    const d = tc(b).sub(a),
      l = d.length();
    o.position.copy(a);
    o.quaternion.setFromUnitVectors(Y, d.divideScalar(l || 1));
    o.scale.y = l;
  }
  await breathe();
  const limb = (a, b, c, bands = []) => {
    const p = new Part().add(cyl(b, a, 1, 28), c, [0, 0.5, 0]);
    for (const [y, h, k, w = 1.03] of bands) p.add(cyl(mix(a, b, y) * w, mix(a, b, y) * w, h, 28), k, [0, y, 0]);
    return p.build();
  };
  // test links: words after the # of the address (the pictures are painted in ordinary memory, which saved seconds of loading on slow Android tablets in Neil's other game; #gpu2d paints them the old way, to compare; #sharp2: up to 2 points of picture per point of screen, not 1.8)
  const link = (w) => new RegExp('\\b' + w + '\\b').test(location.hash);
  // savings for slow devices, on trial: #lite1 fewer shapes, #lite2 only the goalie and the net in the ice, #lite3 no edge smoothing, #lite5 late frames
  // caught up gently. Several at once: #lite15. All: #lite (1, 2, 3 and 5 come on by themselves, one at a time, where they are needed: SLOW)
  const lite = (n) => {
    const m = location.hash.match(/\blite(\d*)/);
    return !!m && (!m[1] || m[1].includes(n));
  },
    LITE = [0, 1, 2, 3, 4, 5].map(lite);
  await breathe();
  const AX = { list: [], put: 0, left: 0, mb: 0, why: '' };
  await breathe();
  if (ENG.ax && typeof host != 'undefined' && host.idle)
    (async () => {
      const g = R.getContext(),
        stand = /\bengaxs\b/.test(location.hash),
        ext = stand || g.getExtension('WEBGL_compressed_texture_astc');
      if (!ext) return void (AX.why = 'no ASTC on this chip');
      let man;
      try {
        man = await (await fetch('tex/modern.json')).json();
      } catch {
        return void (AX.why = 'no list');
      }
      ENG.axState = AX; // (for a device report)
      for (const e of man.list) {
        await host.idle();
        const t = AX.list[e.i];
        // only a picture that is painted once and let go, of the size the file was made from, in plain colour
        if (!t || t.axDone || !t.image || t.image.width !== 0 || t.axw !== e.w || t.axh !== e.h || t.format !== T.RGBAFormat || t.colorSpace !== T.SRGBColorSpace || t.version < 1) {
          AX.left++;
          continue;
        }
        try {
          if (stand) {
            const im = new Image();
            im.src = 'tex/' + e.f.replace(/astc$/, 'png');
            await im.decode();
            await host.idle();
            t.image = im;
          } else {
            const d = new Uint8Array(await (await fetch('tex/' + e.f)).arrayBuffer()),
              mips = [];
            let at = 0;
            for (let w = e.w, h = e.h; ; w = Math.max(1, w >> 1), h = Math.max(1, h >> 1)) {
              const n = Math.ceil(w / e.b) * Math.ceil(h / e.b) * 16;
              mips.push({ data: d.subarray(at, at + n), width: w, height: h });
              at += n;
              if (w == 1 && h == 1) break;
            }
            if (at !== d.length) throw 0;
            await host.idle();
            while (g.getError()); // (only errors of this hand-over count)
            t.isCompressedTexture = true;
            t.mipmaps = mips;
            t.image = { width: e.w, height: e.h };
            t.format = e.b == 4 ? T.RGBA_ASTC_4x4_Format : T.RGBA_ASTC_6x6_Format;
            t.flipY = false; // (the file is made upside down already)
            t.generateMipmaps = false;
          }
          t.axDone = true;
          t.needsUpdate = true;
          R.initTexture(t);
          if (!stand && g.getError()) {
            AX.why = 'the chip refused a file';
            break; // (whatever was put in before stays; the rest stays painted)
          }
          AX.put++;
          AX.mb += (e.w * e.h * 4 * 4) / 3 / 1048576 - (stand ? 0 : (t.mipmaps.reduce((a, m) => a + m.data.length, 0)) / 1048576);
        } catch {
          AX.left++;
        }
      }
    })();
  await breathe();
  const canvasTex = (w, h, f) => {
    const c = document.createElement('canvas');
    c.width = w;
    c.height = h;
    f(c.getContext('2d', link('gpu2d') ? undefined : { willReadFrequently: true }), w, h);
    const t = new T.CanvasTexture(c);
    c.axi = t.axi = AX.list.push(t) - 1; // (its place in the order the pictures are painted: the name of its ready-made file)
    t.axw = w;
    t.axh = h;
    // once the graphics side has its copy the painting itself is let go: together these were as much memory again as the picture on screen. Each is handed over once, when everything is painted
    t.onUpdate = () => ((t.onUpdate = null), (t.axw = c.width), (t.axh = c.height), (c.width = c.height = 0)); // (its size as handed over: a painter may have changed it)
    t.colorSpace = T.SRGBColorSpace;
    t.anisotropy = Math.min(8, R.capabilities.getMaxAnisotropy());
    return t;
  };

  await breathe();
  // ---------- ice: 26 m wide, z -4..22 ----------
  let sd = 7;
  await breathe();
  const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
  await breathe();
  const ICEMSG = 1; // the message painted in the ice (the old barn has none)
  const iceTex = canvasTex(2048, 2048, (x, W) => {
    const s = W / 26,
      X = (m) => (m + 13) * s,
      Z = (m) => (m + 4) * s;
    x.fillStyle = '#dcecf6'; // a touch down from white, so snow and skate cuts have something to show against
    x.fillRect(0, 0, W, W);
    for (let i = 0; i < 60; i++) {
      const a = rnd() * W,
        b = rnd() * W,
        r = 80 + rnd() * 260,
        g = x.createRadialGradient(a, b, 0, a, b, r);
      g.addColorStop(0, i % 2 ? '#ffffff66' : '#c5e0f055');
      g.addColorStop(1, '#ffffff00');
      x.fillStyle = g;
      x.fillRect(a - r, b - r, 2 * r, 2 * r);
    }
    // the resurfacer's passes: wide lanes, each a hair lighter or darker than the next, with a soft wet lip
    for (let i = 0; i < 13; i++) {
      const a = X(-13 + i * 2.05),
        w = 2.05 * s,
        g = x.createLinearGradient(a, 0, a + w, 0),
        c = i % 2 ? '255,255,255,' : '120,164,196,';
      g.addColorStop(0, `rgba(${c}.02)`);
      g.addColorStop(0.88, `rgba(${c}${i % 2 ? 0.3 : 0.1})`);
      g.addColorStop(1, `rgba(${c}0)`);
      x.fillStyle = g;
      x.fillRect(a, 0, w, W);
    }
    x.fillStyle = '#7cc4ee';
    x.beginPath();
    x.moveTo(X(-1.22), Z(0));
    x.lineTo(X(-1.22), Z(1.37));
    x.quadraticCurveTo(X(0), Z(2.35), X(1.22), Z(1.37));
    x.lineTo(X(1.22), Z(0));
    x.fill();
    x.strokeStyle = '#cf2f3a';
    x.lineWidth = 0.06 * s;
    x.stroke();
    x.fillRect(X(-0.92), Z(-1.05), 1.84 * s, 1.05 * s);
    x.fillStyle = '#cf2f3a';
    for (const k of [-1, 1]) {
      x.fillRect(X(k * 1.22) - (k > 0 ? 0.16 * s : 0), Z(1.2), 0.16 * s, 0.05 * s); // the little ticks inside the crease
      x.beginPath();
      x.moveTo(X(k * 3.35), Z(0));
      x.lineTo(X(k * 4.25), Z(-3.35));
      x.stroke(); // where the goalie may play the puck
    }
    // soft shadow the net throws on the ice behind the line
    x.fillStyle = 'rgba(24,62,104,.075)';
    for (let i = 0; i < 9; i++) {
      const k = 0.16 - i * 0.05;
      x.beginPath();
      x.moveTo(X(-0.98 - k), Z(0.02 + k * 0.4));
      x.lineTo(X(0.98 + k), Z(0.02 + k * 0.4));
      x.quadraticCurveTo(X(1.12 + k), Z(-1.12 - k), X(0), Z(-1.14 - k));
      x.quadraticCurveTo(X(-1.12 - k), Z(-1.12 - k), X(-0.98 - k), Z(0.02 + k * 0.4));
      x.fill();
    }
    x.fillStyle = '#cf2f3a';
    x.fillRect(0, Z(-0.03), W, 0.07 * s);
    for (const c of [-6.7, 6.7]) {
      x.beginPath();
      x.arc(X(c), Z(6.1), 4.5 * s, 0, 7);
      x.stroke();
      x.beginPath();
      x.arc(X(c), Z(6.1), 0.32 * s, 0, 7);
      x.fill();
      x.fillStyle = '#eaf5fb';
      for (const k of [0, Math.PI]) {
        x.beginPath();
        x.arc(X(c), Z(6.1), 0.25 * s, k + 0.7, k + 2.44);
        x.fill();
      }
      x.fillStyle = '#cf2f3a';
      for (const a of [-1, 1]) for (const b of [-1, 1]) x.fillRect(X(c + a * 4.42) - (a < 0 ? 0.62 * s : 0), Z(6.1 + b * 0.85) - 0.03 * s, 0.62 * s, 0.06 * s); // hash marks reach out toward the slot
      for (const a of [-1, 1])
        for (const b of [-1, 1]) {
          x.fillRect(X(c + a * 0.55) - (a < 0 ? 1.1 * s : 0), Z(6.1 + b * 0.35), 1.1 * s, 0.06 * s);
          x.fillRect(X(c + a * 0.55), Z(6.1 + b * 0.35) - (b < 0 ? 0.8 * s : 0), 0.06 * s, 0.8 * s);
        }
    }
    x.fillStyle = '#5f88e6';
    x.fillRect(0, Z(17.6), W, 0.3 * s);
    if (ICEMSG) {
      // "LET'S GO OWLS" painted in the ice just inside the blue line, read as you come in: gold with a navy edge, slanted like the board ads, the letters set well apart
      // (Neil chose this from four; wider than the phone shows close up, which he is fine with). Stretched in depth, because it is seen from low and far.
      const t = 'LET\u2019S GO OWLS',
        gap = 54, // between letters, on a 200 px letter
        ky = (1.4 * s) / 150;
      x.save();
      x.font = 'italic 900 200px DG,system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif';
      x.textAlign = 'left';
      x.textBaseline = 'middle';
      x.lineJoin = 'round';
      const w = [...t].map((c) => x.measureText(c).width + gap),
        all = w.reduce((a, b) => a + b, 0) - gap,
        kx = (10.2 * s) / all; // (halfway between 46 / 9.4 m and 62 / 11 m, which was "too much letter spacing"; letters and gaps both a touch wider than they were: "a touch more letter spacing ... the font itself a touch wider")
      x.translate(X(0), Z(16.3));
      x.scale(kx, ky);
      x.globalAlpha = 0.95;
      for (const pass of [0, 1]) {
        let at = -all / 2;
        [...t].forEach((c, i) => {
          if (pass) ((x.fillStyle = '#fcc35a'), x.fillText(c, at, 0));
          else ((x.lineWidth = 30), (x.strokeStyle = '#5b7fc4'), x.strokeText(c, at, 0));
          at += w[i];
        });
      }
      x.restore();
    }
    x.fillStyle = '#cf2f3a';
    for (const c of [-6.7, 6.7]) {
      x.beginPath();
      x.arc(X(c), Z(19.4), 0.3 * s, 0, 7);
      x.fill();
    }
    // wear, in metres, laid down the way skaters make it. It stays soft here: the crisp cuts near you come from the scuff picture
    x.lineCap = 'round';
    const arc = (a, b, dir, len, turn, w, c) => {
      x.strokeStyle = c;
      x.lineWidth = w * s;
      x.beginPath();
      for (let i = 0; i <= 12; i++) {
        x.lineTo(X(a), Z(b));
        dir += turn / 12;
        a += (Math.sin(dir) * len) / 12;
        b += (Math.cos(dir) * len) / 12;
      }
      x.stroke();
    };
    // long glides, most of them up and down the rink
    for (let i = 0; i < 210; i++)
      arc(-13 + rnd() * 26, -3 + rnd() * 25, (rnd() < 0.7 ? 0 : 1.57) + (rnd() - 0.5) * 1.1 + (rnd() < 0.5 ? 3.14 : 0), 1.2 + rnd() * 4, (rnd() - 0.5) * 1.9, 0.01 + rnd() * 0.013, i % 9 ? '#ffffffa0' : '#8db4cc30');
    // strides: push marks left and right of a track that weaves to the net
    for (const [a, b, w, p] of [
      [0.5, 21, 0.55, 0.4],
      [-1.5, 20, 0.8, 2.2],
      [2.7, 19, 0.9, 4],
      [-4.5, 21, 0.7, 1],
      [5.6, 20, 0.8, 5],
    ])
      for (let z = b, k = 1; z > 3.4; z -= 0.95, k = -k)
        arc(a + Math.sin(z * 0.42 + p) * w + k * 0.13, z, 3.14 - k * 0.12, 1.05, k * 0.62, 0.026, '#ffffffa8');
    // hard stops: a fan of fine shavings across the way in, thick round the crease and the dots
    const stop = (a, b, dir, w, l, o) => {
      const c = Math.cos(dir),
        q = Math.sin(dir);
      for (let i = 0; i < 46; i++) {
        const u = (rnd() + rnd() - 1) * w,
          v = rnd() * l * 0.45;
        arc(a + c * u + q * v, b - q * u + c * v, dir + u * 0.35, l * (0.35 + rnd() * 0.5) * (1 - Math.abs(u / w) * 0.6), 0.1, 0.014 + rnd() * 0.024, `rgba(255,255,255,${Math.min(1, o * (0.6 + rnd() * 1.1)).toFixed(2)})`);
      }
    };
    for (const [a, b, d, w, l, o] of [
      [-0.75, 2.75, 3, 0.4, 0.8, 0.4],
      [0.85, 3.05, 3.4, 0.42, 0.9, 0.4],
      [0.1, 3.9, 3.14, 0.5, 0.75, 0.2],
      [-1.9, 1.6, 2.4, 0.4, 0.8, 0.45],
      [2, 1.3, 3.9, 0.4, 0.8, 0.45],
      [-1.6, 5.3, 2.8, 0.45, 0.9, 0.34],
      [1.5, 7.2, 3.6, 0.45, 0.9, 0.3],
      [-2.2, 9.7, 3.3, 0.5, 1, 0.28],
      [2.4, 12.2, 2.9, 0.5, 1, 0.26],
      [-0.7, 14.1, 3.3, 0.45, 0.9, 0.22],
      [-6.3, 6.6, 2.6, 0.5, 0.9, 0.5],
      [6.4, 5.6, 3.7, 0.5, 0.9, 0.5],
      [-3.5, -2, 1.5, 0.5, 1, 0.45],
      [3.6, -1.9, 4.7, 0.5, 1, 0.45],
    ])
      stop(a, b, d, w, l, o);
    // snow swept up against the net, round the crease and along the boards
    const drift = (a, b, r, o) => {
      const g = x.createRadialGradient(X(a), Z(b), 0, X(a), Z(b), r * s);
      g.addColorStop(0, `rgba(255,255,255,${o})`);
      g.addColorStop(1, 'rgba(255,255,255,0)');
      x.fillStyle = g;
      x.fillRect(X(a - r), Z(b - r), 2 * r * s, 2 * r * s);
    };
    for (let i = 0; i < 90; i++) {
      const t = rnd() * 6.28;
      drift(Math.cos(t) * (1.35 + rnd() * 0.3), Math.max(0.1, 0.9 + Math.sin(t) * 1.2), 0.08 + rnd() * 0.2, 0.34);
    }
    for (let i = 0; i < 260; i++) {
      const u = -5.6 + rnd() * 11.2;
      drift(u, -3.32 + rnd() * rnd() * 0.5, 0.08 + rnd() * 0.24, 0.5);
      drift(-12.95 + rnd() * rnd() * 0.5, 4 + rnd() * 18, 0.1 + rnd() * 0.24, 0.5);
      drift(12.95 - rnd() * rnd() * 0.5, 4 + rnd() * 18, 0.1 + rnd() * 0.24, 0.5);
      const t = rnd() * 1.571,
        q = 7.45 - rnd() * rnd() * 0.5,
        k = rnd() < 0.5 ? -1 : 1;
      drift(k * (5.5 + Math.cos(t) * q), 4.15 - Math.sin(t) * q, 0.1 + rnd() * 0.24, 0.5);
    }
  });
  await breathe();
  const scuff = canvasTex(1024, 1024, (x, W) => {
    x.fillStyle = '#808080';
    x.fillRect(0, 0, W, W);
    x.lineCap = 'round';
    let q = 11;
    const n = () => (q = (q * 16807) % 2147483647) / 2147483647;
    // skate cuts, 317 dots to the metre: long bows pressed hardest in the middle. Each groove has a bright lip and a thin cool shadow beside it
    const cut = (a, b, dir, len, turn, w, al) => {
      const N = 18,
        P = [];
      for (let i = 0; i <= N; i++) {
        P.push([a, b]);
        dir += turn / N;
        a += (Math.cos(dir) * len) / N;
        b += (Math.sin(dir) * len) / N;
      }
      for (const ox of [-W, 0, W])
        for (const oy of [-W, 0, W])
          for (const [d, c, k] of [
            [w * 0.85, 'rgba(58,92,120,', 0.55],
            [0, 'rgba(255,255,255,', 1],
          ])
            for (let i = 0; i < N; i++) {
              const p = P[i],
                q = P[i + 1],
                e = Math.sin(((i + 0.5) / N) * Math.PI);
              x.strokeStyle = c + (al * k * (0.25 + 0.75 * e)).toFixed(3) + ')';
              x.lineWidth = w * (0.4 + 0.6 * e);
              x.beginPath();
              x.moveTo(p[0] + ox + d, p[1] + oy + d);
              x.lineTo(q[0] + ox + d, q[1] + oy + d);
              x.stroke();
            }
    };
    x.lineCap = 'butt';
    for (let i = 0; i < 34; i++) {
      const a = n() * W,
        b = n() * W,
        d = (n() < 0.72 ? 1.571 : 0) + (n() - 0.5) * 1.3,
        l = 260 + n() * 620,
        k = (n() - 0.5) * 1.8,
        w = 1.3 + n() * 1.9,
        al = 0.16 + n() * 0.36;
      cut(a, b, d, l, k, w, al);
      if (i % 3 == 0) cut(a + 7 + n() * 5, b + 5, d, l * 0.92, k, w * 0.7, al * 0.7); // both edges of one blade
    }
    // a few scraped patches, where somebody dug in
    for (let i = 0; i < 5; i++) {
      const a = n() * W,
        b = n() * W,
        d = n() * 6.283;
      for (let j = 0; j < 26; j++) {
        const u = (n() + n() - 1) * 70;
        cut(a - Math.sin(d) * u, b + Math.cos(d) * u, d, 40 + n() * 80, 0.15, 1.1, 0.09 + n() * 0.12);
      }
    }
    x.lineCap = 'round';
    for (let i = 0; i < 520; i++) {
      const a = n() * W,
        b = n() * W,
        s = 0.6 + n() * 1.8;
      x.fillStyle = n() < 0.7 ? 'rgba(255,255,255,.34)' : 'rgba(70,104,132,.22)';
      x.fillRect(a, b, s, s);
    }
  });
  await breathe();
  scuff.wrapS = scuff.wrapT = T.RepeatWrapping;
  await breathe();
  scuff.colorSpace = T.NoColorSpace;
  await breathe();
  scuff.format = T.RedFormat; // the ice reads one channel of it only: kept as one byte a point, a quarter of the memory (5.3 MB -> 1.3), the same numbers
  const ice = new T.Mesh(new T.PlaneGeometry(26, 26).rotateX(-Math.PI / 2).translate(0, 0, 9), new T.MeshBasicMaterial({ map: iceTex })); // the mirror image is drawn small into its own picture, then softened and mixed into the ice
  const MIR = new T.WebGLRenderTarget(4, 4, { colorSpace: T.SRGBColorSpace, samples: 0 });
  await breathe();
  MIR.isXRRenderTarget = true;
  // the reflection is read from its smaller, smoothed copies: a soft sheen that doesn't crawl or shimmer when thin things (his cage, the stick, the posts) move
  MIR.texture.internalFormat = 'RGBA8'; // same output mode as the screen, so materials aren't re-checked twice a frame
  const vec3s = () => ({ value: [V(9, 9, 9), V(9, 9, 9), V(9, 9, 9)] }),
    iceU = { uA: vec3s(), uB: vec3s(), uR: { value: 1 }, tM: { value: MIR.texture }, uS: { value: new T.Vector2(1, 1) }, tD: { value: scuff } };
  await breathe();
  ice.material.onBeforeCompile = (q) => {
    Object.assign(q.uniforms, iceU);
    q.uniforms.uGoal = LU.uGoal;
    q.uniforms.uWarm = LU.uWarm;
    q.uniforms.uUp = LU.uUp;
    q.vertexShader =
      'varying vec3 vE;varying vec2 vW;\n' +
      q.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\nvE=mvPosition.xyz;vW=(modelMatrix*vec4(transformed,1.)).xz;');
    q.fragmentShader =
      'varying vec3 vE;varying vec2 vW;uniform float uR,uGoal,uWarm;uniform vec3 uUp;uniform sampler2D tM,tD;uniform vec2 uS;uniform vec3 uA[3],uB[3];\n' +
      q.fragmentShader.replace(
        '#include <opaque_fragment>',
        'float gz=1.-clamp(abs(dot(normalize(vE),uUp)),0.,1.);float keep=mix(1.,mix(.88,.52,smoothstep(.45,.97,gz)),uR);diffuseColor.a=1.;float far_=length((vW-vec2(0.,1.2))*vec2(1.,.55));vec3 li=mix(vec3(1.09,1.07,1.02),vec3(.49,.635,.92),smoothstep(.8,10.5,far_));li=mix(li,vec3(.36,.49,.8),smoothstep(3.,13.,abs(vW.x)+max(vW.y-22.,0.)*.4));li*=mix(vec3(.6,.68,.8),vec3(1.),smoothstep(-3.35,-2.75,vW.y)*(1.-smoothstep(12.2,13.,abs(vW.x))));li=mix(li,li*vec3(1.4,.62,.62)+vec3(.08,0.,0.),uGoal*.5);li*=1.+uWarm*vec3(.16,.1,.02);float fd=1.-smoothstep(3.5,10.,-vE.z);if(fd>0.)li*=1.+(texture2D(tD,vW*.31).r-.5)*.62*fd;outgoingLight*=li;if(uR>.5){vec2 sc=gl_FragCoord.xy*uS;float by=uS.y*3.2;float rf=1.-smoothstep(2.6,8.,-vE.z);if(rf>0.){vec2 bx=vec2(uS.x*2.4,0.);vec3 mr=texture2D(tM,sc).rgb*.3+(texture2D(tM,sc+vec2(0.,by)).rgb+texture2D(tM,sc-vec2(0.,by)).rgb)*.2+(texture2D(tM,sc+bx).rgb+texture2D(tM,sc-bx).rgb)*.15;mr=pow(mr,vec3(2.2));outgoingLight=mix(mr,outgoingLight,mix(1.,keep-.12*uR*(1.-smoothstep(-2.,5.,vW.y)),rf));}}vec3 dw=vec3(vW.x,0.,vW.y)-cameraPosition;float bk=step(0.,dw.z),gd=max(abs(dw.z),.6),gu=cameraPosition.x+dw.x/gd*mix(cameraPosition.z+9.,61.5-cameraPosition.z,bk),gs=.5+.5*cos(gu*1.396);gs=(gs*(.56+.18*cos(gu*.61+1.))+.28)*(1.-smoothstep(7.,13.5,abs(gu)))*smoothstep(.5,3.,abs(dw.z))*smoothstep(.22,.8,gz)*(1.-.35*smoothstep(.82,.94,gz));outgoingLight+=vec3(1.,.97,.9)*gs*.31*(1.-uGoal*.5);if(vW.y<3.6&&abs(vW.x)<3.){float cs=0.;for(int i=0;i<3;i++){vec3 a=uA[i],b=uB[i]-a;vec2 p=vW-a.xy;float t=clamp(dot(p,b.xy)/max(dot(b.xy,b.xy),1e-4),0.,1.),h=a.z+b.z*t,r=(i<2?.25:.11)+.4*h;p-=b.xy*t;cs=max(cs,exp(-dot(p,p)/(r*r))/(1.+6.*h));}vec2 bp=vW-(uB[0].xy+uB[1].xy)*.5-vec2(.1,.05);outgoingLight*=mix(vec3(1.),vec3(.5,.62,.82),exp(-dot(bp,bp*vec2(1.5,2.6)))*.7);outgoingLight*=mix(vec3(1.),vec3(.2,.34,.56),min(1.,cs*1.3)*.9);}\n#include <opaque_fragment>',
      );
    q.fragmentShader = q.fragmentShader.replace('if(uR>.5)', 'if(uR>0.)'); // so the reflection can fade
  };
  await breathe();
  const FAST = window.DANGLEFAST || {},
    smoothRead = (q) => {
      const lm = ENG.lm && /varying vec2 vW/.test(q.fragmentShader); // (the ice itself; the owl at centre ice is small and all paint)
      if (lm) (q.fragmentShader = 'uniform sampler2D tK;uniform float uK;\n' + q.fragmentShader), Object.assign(q.uniforms, lineK);
      q.fragmentShader = q.fragmentShader.replace('#include <map_fragment>', lm ? '#define LM_ &&(uK<.5||textureLod(tK,vMapUv,0.).r>.5)\n#include <map_fragment>' : '#define LM_\n#include <map_fragment>');
      // (the plain ice under the big owl needs none of it: there is nothing painted in it)
      q.fragmentShader = q.fragmentShader.replace(
        '#include <map_fragment>',
        `{vec2 z_=vec2(textureSize(map,0)),s_=vMapUv*z_-.5;float m_=max(fwidth(s_.x),fwidth(s_.y));${/varying vec2 vW/.test(q.fragmentShader) ? 'if(distance(vW,vec2(0.,26.3))<2.9)m_=1.;' : ''}
vec4 c_=texture2D(map,vMapUv);
if(m_<.9 LM_){vec2 i=floor(s_+.5),f=s_-i,a=.5*(.5-f)*(.5-f),b=.5*(.5+f)*(.5+f),c=.375-.5*f*f,g=a+c,h=b+c,u=(i+.5-a/g)/z_,v=(i+.5+b/h)/z_;
vec4 k=g.y*(g.x*textureLod(map,u,0.)+h.x*textureLod(map,vec2(v.x,u.y),0.))+h.y*(g.x*textureLod(map,vec2(u.x,v.y),0.)+h.x*textureLod(map,v,0.));c_=mix(k,c_,smoothstep(.55,.9,m_));}diffuseColor*=c_;}`,
      );
    },
    also = (m, f) => {
      const was = m.onBeforeCompile;
      m.onBeforeCompile = (q, r) => (was.call(m, q, r), r && f(q));
      m.customProgramCacheKey = () => was.toString() + f.toString();
    };
  await breathe();
  const lineK = { tK: { value: null }, uK: { value: 0 } };
  await breathe();
  if (FAST.lines && ENG.lm && typeof host != 'undefined' && host.idle) {
    const N = 1024,
      d = new Uint8Array(N * N).fill(255),
      t = (lineK.tK.value = new T.DataTexture(d, N, N, T.RedFormat)),
      was = iceTex.onUpdate;
    t.minFilter = t.magFilter = T.NearestFilter;
    t.needsUpdate = true;
    // The painted ice is read once as it is handed over (before its painting is let go); the map is then worked out in quiet moments, a few milliseconds at a time. Until it is there every dot is smoothed, as before.
    const job = async (p, W) => {
      const B = W / N,
        lo = new Uint8Array(N * N * 3).fill(255),
        hi = new Uint8Array(N * N * 3);
      for (let y = 0, i = 0; y < W; y++) {
        if (y % 96 == 0) await host.idle();
        const r = ((y / B) | 0) * N * 3;
        for (let x = 0; x < W; x++, i += 4) {
          const k = r + ((x / B) | 0) * 3,
            a = p[i],
            b = p[i + 1],
            e = p[i + 2];
          if (a < lo[k]) lo[k] = a;
          if (a > hi[k]) hi[k] = a;
          if (b < lo[k + 1]) lo[k + 1] = b;
          if (b > hi[k + 1]) hi[k + 1] = b;
          if (e < lo[k + 2]) lo[k + 2] = e;
          if (e > hi[k + 2]) hi[k + 2] = e;
        }
      }
      p = null;
      let n = 0;
      for (let y = 0; y < N; y++) {
        if (y % 48 == 0) await host.idle();
        const v0 = Math.max(0, y - 1),
          v1 = Math.min(N - 1, y + 1);
        for (let x = 0; x < N; x++) {
          const u0 = Math.max(0, x - 1),
            u1 = Math.min(N - 1, x + 1);
          let on = 0;
          for (let ch = 0; ch < 3 && !on; ch++) {
            let a = 255,
              b = 0;
            for (let v = v0; v <= v1; v++)
              for (let u = u0, k = (v * N + u0) * 3 + ch; u <= u1; u++, k += 3) {
                if (lo[k] < a) a = lo[k];
                if (hi[k] > b) b = hi[k];
              }
            if (b - a > 6) on = 1;
          }
          d[(N - 1 - y) * N + x] = on ? 255 : 0; // (the picture is handed over upside down, this map is not)
          n += on;
        }
      }
      await host.idle();
      t.needsUpdate = true;
      lineK.uK.value = 1;
      ENG.lmOn = n / (N * N); // (for a device report: the share of the ice that still gets the four looks)
    };
    iceTex.onUpdate = () => {
      try {
        const c = iceTex.image,
          W = c.width;
        if (c.height == W && W % N == 0) job(c.getContext('2d').getImageData(0, 0, W, W).data, W).catch(() => {});
      } catch {}
      was && was();
    };
  }
  await breathe();
  if (FAST.lines) also(ice.material, smoothRead);
  await breathe();
  ice.renderOrder = 4;
  await breathe();
  scene.add(ice);
  await breathe();
  {
    // The ice from here to the far end is not painted: it borrows the plain ice between the blue line and this edge, turned round. It used to borrow a whole
    // 11 m (blue line and all, hidden under the red line), which also brought the message painted inside the blue line out again behind the red line, back to front.
    // Now it only ever shows that plain strip: once out to the red line, and once more back from it.
    const g = new T.PlaneGeometry(26, 11, 1, 2).rotateX(-Math.PI / 2).translate(0, 0, 27.5),
      u = g.attributes.uv,
      q = g.attributes.position;
    for (let i = 0; i < u.count; i++) {
      if (Math.abs(q.getZ(i) - 27.5) < 0.01) q.setZ(i, 26.3); // a row of points under the red line
      const z = q.getZ(i),
        t = z <= 26.3 ? 22 - ((z - 22) * 4.05) / 4.3 : 17.95 + ((z - 26.3) * 4.05) / 6.7; // where on the painted ice (m from the goal line end of the picture's own scale)
      u.setY(i, 1 - (t + 4) / 26);
    }
    const m = new T.Mesh(g, ice.material);
    m.renderOrder = 4;
    const l = new T.Mesh(
      new T.PlaneGeometry(26, 0.52).rotateX(-Math.PI / 2).translate(0, 0.001, 26.3),
      new T.MeshBasicMaterial({ color: '#b3303f', transparent: true }),
    );
    l.renderOrder = -4.5;
    ice.add(m, l);
  }
  await breathe();
  let owlArt;
  await breathe();
  {
    const t = canvasTex(768, 768, (x, W) => {
      const c = W / 2,
        C = (X, Y, r, f) => {
          x.fillStyle = f;
          x.beginPath();
          x.arc(X, Y, r, 0, 7);
          x.fill();
        };
      C(c, c, 370, '#2a5bd7');
      C(c, c, 340, '#eaf5fb');
      C(c, c, 322, '#ffb02e');
      C(c, c, 300, '#1c3f9e');
      x.fillStyle = '#f4f8fb';
      x.beginPath();
      x.moveTo(c - 190, c - 215);
      x.quadraticCurveTo(c - 120, c - 150, c, c - 158);
      x.quadraticCurveTo(c + 120, c - 150, c + 190, c - 215);
      x.quadraticCurveTo(c + 235, c + 30, c + 120, c + 165);
      x.quadraticCurveTo(c, c + 250, c - 120, c + 165);
      x.quadraticCurveTo(c - 235, c + 30, c - 190, c - 215);
      x.fill();
      for (const s of [-1, 1]) {
        C(c + s * 84, c - 30, 82, '#ffb02e');
        C(c + s * 80, c - 30, 42, '#14202b');
        x.strokeStyle = '#14202b';
        x.lineWidth = 22;
        x.lineCap = 'round';
        x.beginPath();
        x.moveTo(c + s * 28, c - 88);
        x.lineTo(c + s * 165, c - 138);
        x.stroke();
      }
      x.fillStyle = '#14202b';
      x.beginPath();
      x.moveTo(c - 24, c + 16);
      x.lineTo(c + 24, c + 16);
      x.lineTo(c, c + 78);
      x.fill();
      x.strokeStyle = '#2a5bd7';
      x.lineWidth = 13;
      for (const [X, Y] of [
        [-62, 112],
        [0, 112],
        [62, 112],
        [-32, 154],
        [32, 154],
      ]) {
        x.beginPath();
        x.moveTo(c + X - 22, c + Y - 10);
        x.lineTo(c + X, c + Y + 10);
        x.lineTo(c + X + 22, c + Y - 10);
        x.stroke();
      }
      x.globalCompositeOperation = 'destination-out';
      for (let i = 0; i < 90; i++) {
        x.strokeStyle = 'rgba(0,0,0,.3)';
        x.lineWidth = 0.8 + rnd() * 1.6;
        const a = rnd() * W,
          b = rnd() * W,
          q = 1.571 + (rnd() - 0.5) * 1.8,
          l = 80 + rnd() * 260,
          k = (rnd() - 0.5) * 1.4;
        x.beginPath();
        x.moveTo(a, b);
        x.quadraticCurveTo(a + Math.cos(q) * l * 0.5, b + Math.sin(q) * l * 0.5, a + Math.cos(q + k) * l, b + Math.sin(q + k) * l);
        x.stroke();
      }
    });
    owlArt = t.image;
    const m = new T.Mesh(
      new T.PlaneGeometry(6.2, 6.2).rotateX(-Math.PI / 2).translate(0, 0.0012, 26.3),
      new T.MeshBasicMaterial({ map: t, transparent: true, opacity: 0.48, depthWrite: false }),
    );
    m.renderOrder = -4.6;
    if (FAST.lines) also(m.material, smoothRead); // (the big owl at centre ice)
    scene.add(m);
  }
  await breathe();
  const shade = new T.Mesh(
    new T.PlaneGeometry(6, 10).rotateX(-Math.PI / 2).translate(0, 0.002, 0),
    new T.ShadowMaterial({ color: '#1d4a6b', opacity: 0.5 }),
  );
  await breathe();
  shade.receiveShadow = true;
  await breathe();
  shade.material.onBeforeCompile = (q) => {
    // feathered border: a shadow fades in as the box reaches it instead of being cut off by the edge
    q.vertexShader = 'varying vec2 vF;\n' + q.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\nvF=vec2(position.x/3.,position.z/5.);');
    q.fragmentShader = 'varying vec2 vF;\n' + q.fragmentShader.replace('#include <tonemapping_fragment>', 'gl_FragColor.a*=(1.-smoothstep(.72,.98,abs(vF.y)))*(1.-smoothstep(.85,1.,abs(vF.x)));\n#include <tonemapping_fragment>');
  };
  await breathe();
  if (FAST.shadow)
    also(shade.material, (q) => {
      q.fragmentShader = q.fragmentShader.replace('( 1.0 - getShadowMask() )', 'soft_()').replace(
        '#include <shadowmask_pars_fragment>',
        `
float look_(vec2 p){return unpackRGBAToDepth(textureLod(directionalShadowMap[0],p,0.));}
float soft_(){vec4 q=vDirectionalShadowCoord[0];vec3 c=q.xyz/q.w;vec2 e=min(c.xy,1.-c.xy);if(min(e.x,e.y)<=0.)return 0.;const mat2 G=mat2(-.73737,.67549,-.67549,-.73737);const vec2 M=vec2(1./6.,1./10.);
float t=6.2832*fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))),b=0.,n=0.,s=0.,z=c.z-.0012;vec2 d=vec2(cos(t),sin(t)),p=d;
for(int i=0;i<8;i++){float v=look_(c.xy+p*sqrt(float(i)*.125)*.055*M);if(v<z){b+=z-v;n+=1.;}p=G*p;}
if(n<.5)return 0.;float h=b/n*15.,o=mix(1.12,1.,smoothstep(.1,1.,h));if(n>7.5)return o;
float w=clamp(h*.035,.008,.045);p=d;for(int i=0;i<16;i++){s+=step(look_(c.xy+p*sqrt((float(i)+.5)*.0625)*w*M),z);p=G*p;}return min(1.,s*.0844)*o;}`,
      );
    });
  await breathe();
  const SG = { W: 24, H: 40, d: new Uint8Array(960), list: null, age: 0, v: null, lo: null, hi: null },
    sgU = { tSG: { value: null }, uSG: { value: 0 } };
  await breathe();
  if (ENG.sg) {
    const t = (sgU.tSG.value = new T.DataTexture(SG.d, SG.W, SG.H, T.RedFormat)),
      was = shade.material.onBeforeCompile,
      key = shade.material.customProgramCacheKey;
    t.minFilter = t.magFilter = T.NearestFilter;
    t.needsUpdate = true;
    SG.v = V();
    SG.lo = V();
    SG.hi = V();
    shade.material.onBeforeCompile = (q, r) => {
      was.call(shade.material, q, r);
      if (!r) return; // (only the paint the game itself draws with: a replay's own paints are built from the plain one)
      Object.assign(q.uniforms, sgU);
      const f = q.fragmentShader;
      q.fragmentShader =
        'uniform sampler2D tSG;uniform float uSG;\n' +
        (f.includes('float soft_(){')
          ? f.replace('if(min(e.x,e.y)<=0.)return 0.;', 'if(min(e.x,e.y)<=0.)return 0.;if(uSG>.5&&textureLod(tSG,c.xy,0.).r<.5)return 0.;')
          : f
              .replace('( 1.0 - getShadowMask() )', '( sg_() ? 1.0 - getShadowMask() : 0.0 )')
              .replace('void main() {', 'bool sg_(){vec4 q=vDirectionalShadowCoord[0];return uSG<.5||textureLod(tSG,q.xy/q.w,0.).r>.5;}\nvoid main() {'));
    };
    shade.material.customProgramCacheKey = () => (key ? key.call(shade.material) : '') + 'sg';
  }
  function sgFill(light) {
    const sh = light && light.shadow,
      d = SG.d,
      W = SG.W,
      H = SG.H,
      v = SG.v;
    if (!sh || RP.on || !shade.visible || ENG.sgOff) return void (sgU.uSG.value = 0); // (ENG.sgOff: for comparing in one page)
    if (!SG.list || ++SG.age > 120) {
      // whatever can cast: asked again every two seconds (a thing may be added)
      SG.list = [];
      SG.age = 0;
      scene.traverse((o) => {
        if ((o.isMesh || o.isPoints) && (o.castShadow || casts.includes(o))) SG.list.push(o);
      });
    }
    d.fill(0);
    const M = sh.matrix,
      mark = (u0, u1, v0, v1) => {
        const a = Math.max(0, Math.floor(u0 * W) - 1),
          b = Math.min(W - 1, Math.floor(u1 * W) + 1),
          c = Math.max(0, Math.floor(v0 * H) - 1),
          e = Math.min(H - 1, Math.floor(v1 * H) + 1);
        for (let y = c; y <= e; y++) for (let x = a; x <= b; x++) d[y * W + x] = 255;
      };
    for (const o of SG.list) {
      if (!o.castShadow) continue;
      let seen = true;
      for (let p = o; p; p = p.parent) if (!p.visible) seen = false;
      if (!seen) continue;
      if (o.customDepthMaterial || o.isInstancedMesh || o.isPoints) {
        // moved on the chip: a ball round the goalie
        v.setFromMatrixPosition(G.matrixWorld).applyMatrix4(M);
        mark(v.x - 2.3 / 6, v.x + 2.3 / 6, v.y - 2.3 / 10, v.y + 2.3 / 10);
        continue;
      }
      const g = o.geometry,
        p = g.attributes.position,
        lo = SG.lo,
        hi = SG.hi;
      if (p.usage == T.DynamicDrawUsage) {
        const a = p.array;
        lo.set(1e9, 1e9, 1e9);
        hi.set(-1e9, -1e9, -1e9);
        for (let i = 0, n = p.count * 3; i < n; i += 3) {
          const x = a[i],
            y = a[i + 1],
            z = a[i + 2];
          if (x < lo.x) lo.x = x;
          if (x > hi.x) hi.x = x;
          if (y < lo.y) lo.y = y;
          if (y > hi.y) hi.y = y;
          if (z < lo.z) lo.z = z;
          if (z > hi.z) hi.z = z;
        }
      } else {
        if (!g.boundingBox) g.computeBoundingBox();
        lo.copy(g.boundingBox.min);
        hi.copy(g.boundingBox.max);
      }
      let u0 = 9,
        u1 = -9,
        v0 = 9,
        v1 = -9;
      for (let i = 0; i < 8; i++) {
        v.set(i & 1 ? hi.x : lo.x, i & 2 ? hi.y : lo.y, i & 4 ? hi.z : lo.z)
          .applyMatrix4(o.matrixWorld)
          .applyMatrix4(M);
        if (v.x < u0) u0 = v.x;
        if (v.x > u1) u1 = v.x;
        if (v.y < v0) v0 = v.y;
        if (v.y > v1) v1 = v.y;
      }
      if (!(u1 >= u0)) return void (sgU.uSG.value = 0); // (a shape without numbers: then every dot looks, as before)
      mark(u0, u1, v0, v1);
    }
    sgU.tSG.value.needsUpdate = true;
    sgU.uSG.value = 1;
  }
  await breathe();
  shade.renderOrder = -4;
  await breathe();
  scene.add(shade);

  // ---------- rink walls + crowd ----------
  const path = [];
  await breathe();
  {
    const hw = 13,
      zb = -3.35,
      r = 7.5;
    for (let z = 36; z > zb + r; z -= 1.5) path.push([-hw, z, -1, 0]);
    for (let i = 0; i <= 12; i++) {
      const a = ((i / 12) * Math.PI) / 2;
      path.push([-hw + r - Math.cos(a) * r, zb + r - Math.sin(a) * r, -Math.cos(a), -Math.sin(a)]);
    }
    for (let x = -4.5; x < 5; x += 1.5) path.push([x, zb, 0, -1]);
    for (let i = 12; i >= 0; i--) {
      const a = ((i / 12) * Math.PI) / 2;
      path.push([hw - r + Math.cos(a) * r, zb + r - Math.sin(a) * r, Math.cos(a), -Math.sin(a)]);
    }
    for (let z = zb + r + 1.5; z <= 36; z += 1.5) path.push([hw, z, 1, 0]);
  }
  await breathe();
  const pathUV = (m, sx, sy, out) => {
    const U = [],
      D = [0];
    path.forEach(([x, z], i) => {
      if (i) D.push(D[i - 1] + Math.hypot(x - path[i - 1][0], z - path[i - 1][1]));
    });
    D.forEach((d) => {
      if (out) d = Math.abs(d - D[D.length - 1] / 2); // measured outward from the middle of the end wall, behind the net
      U.push(d / sx, 0, d / sx, sy);
    });
    m.geometry.setAttribute('uv', new T.Float32BufferAttribute(U, 2));
    return m;
  };
  function strip(y0, y1, o0, o1, mat) {
    const P = [],
      I = [],
      K = [];
    mat.vertexColors = true;
    path.forEach(([x, z, a, b], i) => {
      P.push(x + a * o0, y0, z + b * o0, x + a * o1, y1, z + b * o1);
      const k = (0.5 + 0.46 * Math.exp(-(x * x + (z + 3) * (z + 3)) / 70)) * (o0 > 1 && y0 < 6.6 ? mix(1.7, 0.55, smooth(0.8, 5.5, y0)) : 1);
      K.push(k * 0.9, k * 0.98, k * 1.18, k * 0.9, k * 0.98, k * 1.18);
      if (i) I.push(i * 2 - 2, i * 2 - 1, i * 2, i * 2, i * 2 - 1, i * 2 + 1);
    });
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.Float32BufferAttribute(P, 3));
    g.setAttribute('color', new T.Float32BufferAttribute(K, 3));
    g.setIndex(I);
    const m = new T.Mesh(g, mat);
    m.frustumCulled = false;
    world.add(m);
    return m;
  }
  // two strips with the same paint become one mesh, drawn in one go
  const fuse = (a, b) => {
    const g = a.geometry,
      h = b.geometry,
      n = g.attributes.position.count;
    for (const k of ['position', 'color', 'uv']) g.setAttribute(k, new T.Float32BufferAttribute([...g.attributes[k].array, ...h.attributes[k].array], g.attributes[k].itemSize));
    g.setIndex([...g.index.array, ...[...h.index.array].map((i) => i + n)]);
    world.remove(b);
    return a;
  };
  await breathe();
  let ledLo;
  await breathe();
  const stands = new T.Group();
  await breathe();
  world.add(stands);
  await breathe();
  const flat = (c, o) => new T.MeshBasicMaterial({ color: c, side: T.DoubleSide, ...o });
  // Lit boards (present-day rink): a band of light round the top of the boards and along the top edge of the glass, ice blue, that turns red with the goal lamp
  // and back (a slow fade, never a blink). No posts in the glass. The old barn (LIT 0) keeps plain boards, posts and clear glass, and has no goal lamp at all.
  // Light runs round the band: soft waves that set out from behind the net and travel away down both sides, slow and steady (a goal sends them round faster).
  // One small picture of a wave, slid along: nothing is worked out per pixel.
  const LIT = 1,
    ledT = canvasTex(256, 4, (x) => {
      const g = x.createLinearGradient(0, 0, 256, 0);
      for (let i = 0; i <= 16; i++) {
        const v = Math.round(255 * (0.34 + 0.66 * (0.5 - 0.5 * Math.cos((i / 16) * 6.2832)) ** 1.6));
        g.addColorStop(i / 16, `rgb(${v},${v},${v})`);
      }
      x.fillStyle = g;
      x.fillRect(0, 0, 256, 4);
    }),
    ledM = flat('#fff0c4', { map: ledT }),
    // the light spills: a soft glow on the glass above the band and below the lit top edge, carrying the same waves (the band alone was a thin line, easy to miss)
    ledH = canvasTex(256, 32, (x) => {
      for (let i = 0; i < 64; i++) {
        const w = 0.2 + 0.8 * (0.5 - 0.5 * Math.cos((i / 64) * 6.2832)) ** 1.6;
        for (let j = 0; j < 32; j++) {
          const v = Math.round(255 * w * (j / 31) ** 2.2);
          x.fillStyle = `rgb(${v},${v},${v})`;
          x.fillRect(i * 4, j, 4, 1);
        }
      }
    }),
    ledG = flat('#fff0c4', { map: ledH, transparent: true, depthWrite: false, blending: T.AdditiveBlending });
  await breathe();
  ledT.wrapS = ledH.wrapS = T.RepeatWrapping;
  await breathe();
  const ledWarm = new T.Color('#fff0c4'),
    ledRed = new T.Color('#ff6450'),
    ledBlue = new T.Color('#6ab4ff'),
    ledTo = ledWarm.clone(),
    ledRest = ledWarm.clone();
  await breathe();
  let ledX = 0,
    ledIn = 0,
    ledSv = 0,
    ledNew = true,
    ledPh = '';
  await breathe();
  strip(0, LIT ? 0.21 : 0.2, 0, 0, flat(LIT ? '#15233b' : GOLD));
  await breathe();
  strip(LIT ? 0.21 : 0.2, LIT ? 1.02 : 1.05, 0, 0, flat('#fbfdff'));
  await breathe();
  if (LIT) {
    ledLo = pathUV(strip(1.02, 1.13, -0.03, -0.03, ledM), 6, 1, 1);
    strip(1.13, 1.13, -0.03, 0.25, flat('#101b2c'));
  } else {
    strip(1.05, 1.13, -0.02, -0.02, flat(RED));
    strip(1.13, 1.13, -0.02, 0.25, flat(DKRED));
  }
  await breathe();
  const glass = (() => {
    if (!LIT) return strip(1.13, 2.9, 0.06, 0.06, flat('#bfe6ff', { transparent: true, opacity: 0.13, depthWrite: false }));
    // the glass: a faint tint, long soft streaks of roof light across it, and the scuffs pucks and sticks leave along the bottom
    const t = canvasTex(512, 256, (x, W) => {
      x.clearRect(0, 0, 512, 256);
      x.fillStyle = 'rgba(190,228,255,.09)';
      x.fillRect(0, 0, 512, 256);
      for (const [c, w, a] of [[70, 46, 0.13], [118, 14, 0.09], [300, 70, 0.1], [372, 10, 0.08], [455, 30, 0.07]]) {
        const g = x.createLinearGradient(c - w, 0, c + w, 0);
        g.addColorStop(0, 'rgba(255,255,255,0)');
        g.addColorStop(0.5, `rgba(255,255,255,${a})`);
        g.addColorStop(1, 'rgba(255,255,255,0)');
        x.fillStyle = g;
        x.save();
        x.transform(1, 0, -0.55, 1, 70, 0);
        x.fillRect(c - w, 0, 2 * w, 256);
        x.restore();
      }
      const g = x.createLinearGradient(0, 256, 0, 150);
      g.addColorStop(0, 'rgba(235,244,250,.2)');
      g.addColorStop(1, 'rgba(235,244,250,0)');
      x.fillStyle = g;
      x.fillRect(0, 150, 512, 106);
      for (let i = 0; i < 26; i++) {
        const X = (i * 197.3) % 512, Y = 250 - ((i * 61.7) % 70), r = 5 + ((i * 13) % 9);
        const q = x.createRadialGradient(X, Y, 0, X, Y, r);
        q.addColorStop(0, i % 4 ? 'rgba(245,250,255,.16)' : 'rgba(20,30,40,.22)');
        q.addColorStop(1, 'rgba(245,250,255,0)');
        x.fillStyle = q;
        x.fillRect(X - r, Y - r, 2 * r, 2 * r);
      }
    });
    t.wrapS = T.RepeatWrapping;
    return pathUV(strip(1.13, 2.9, 0.06, 0.06, flat('#ffffff', { map: t, transparent: true, depthWrite: false })), 7.3, 1);
  })();
  await breathe();
  glass.renderOrder = 4;
  await breathe();
  if (LIT) {
    fuse(ledLo, pathUV(strip(2.9, 2.97, 0.05, 0.05, ledM), 6, 1, 1)); // the band on the boards and the one on top of the glass: one mesh
    fuse(pathUV(strip(1.13, 1.62, 0.045, 0.045, ledG), 6, 1, 1), pathUV(strip(2.9, 2.5, 0.045, 0.045, ledG), 6, 1, 1)).renderOrder = 5; // and their two glows
  }
  else strip(2.9, 2.95, 0.05, 0.05, flat(STEEL));
  await breathe();
  {
    const g = new Part();
    path.forEach(([x, z, a, b], i) => {
      if (i % 2 == 0 && !LIT) g.add(new T.BoxGeometry(0.05, 1.8, 0.05), STEEL, [x + a * 0.06, 2.02, z + b * 0.06]);
    });
    path.forEach(([x, z, a, b], i) => {
      if (i % 2) g.add(new T.BoxGeometry(0.02, 0.84, 0.02), '#9fb2c6', [x - a * 0.012, 0.62, z - b * 0.012]);
    });
    const o = g.build(false);
    o.children[0].castShadow = false;
    world.add(o);
  }
  await breathe();
  for (let r = 0; r < 10; r++)
    stands.add(
      strip(0.8 + r * 0.55, 1.35 + r * 0.55, 1.2 + r * 0.95, 1.2 + r * 0.95, flat(r % 2 ? '#1d3040' : '#1a2a39')),
      strip(1.35 + r * 0.55, 1.35 + r * 0.55, 1.2 + r * 0.95, 2.15 + r * 0.95, flat('#152330')),
    );
  await breathe();
  {
    const m = strip(6.8, 16, 10.8, 9, flat(INK)), // hazy air just over the top row, dark up in the roof
      c = m.geometry.attributes.color;
    for (let i = 0; i < c.count; i++) c.setXYZ(i, ...[c.getX(i), c.getY(i), c.getZ(i)].map((v) => v * (i % 2 ? 0.7 : 3)));
    stands.add(m);
  }
  await breathe();
  {
    const m = new T.Mesh(new T.SphereGeometry(60, 16, 6, 0, 7, 0, Math.PI / 2), flat(INK));
    m.renderOrder = -9;
    stands.add(m);
  }
  // ---------- scoreboard over the goal end: one picture, one mesh. The digits only change which part of the picture they show ----------
  const board = (() => {
    const W = 2048,
      H = 1024,
      Q = [],
      quad = (p, uv, c, k = 1) => Q.push([p, uv, new T.Color(c).multiplyScalar(k)]), // corners run bottom left, bottom right, top right, top left
      BL = [1580, 440, 1, 1], // a white patch, for plain painted parts
      face = (x0, x1, y0, y1, z, uv, c, k) => quad([[x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]], uv, c, k),
      block = (x0, x1, y0, y1, z0, z1, c, k = 1) => {
        face(x0, x1, y0, y1, z1, BL, c, k);
        quad([[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1]], BL, c, k * 0.42);
        quad([[x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0]], BL, c, k * 0.7);
        quad([[x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0]], BL, c, k * 0.62);
        quad([[x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1]], BL, c, k * 0.62);
        quad([[x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0]], BL, c, k * 0.5);
      },
      disc = (cx, cy, r, z, c, k = 1, uv) => {
        // uv: middle and radius of the round picture to show
        const n = 56;
        for (let i = 0; i < n; i++) {
          const a = (6.28319 * i) / n,
            b = (6.28319 * (i + 1)) / n,
            at = (t, m) => [cx + Math.cos(t) * r * m, cy + Math.sin(t) * r * m, z],
            ut = (t, m) => (uv ? [uv[0] + Math.cos(t) * uv[2] * m, uv[1] - Math.sin(t) * uv[2] * m] : [BL[0], BL[1]]);
          quad([at(0, 0), at(a, 1), at(b, 1), at(0, 0)], [ut(0, 0), ut(a, 1), ut(b, 1), ut(0, 0)], c, k);
        }
      };
    // ----- the look of it: a big owl crest with the score either side
    const steel = '#4a6c8e',
      spots = { goals: [-2.953, -0.36, 0.95, 1.31], shots: [2.953, -0.36, 0.95, 1.31], pips: [-1.36, 0.68, -2.34, 0.52], clock: null, at: [0, 8.3, -10.6], size: 0.92, mid: null, midP: null, midUV: [420, 0, 696, 600], goalUV: [1538, 2, 508, 396], saveUV: [1502, 792, 544, 230], missUV: [1702, 406, 344, 200],
        // the moving part: one small mesh, one small picture that slides sideways (no drawing or uploading while it runs). Its top rows are the ticker round the
        // crown; its bottom rows are a soft band of light that crosses the screen now and then
        live(m) {
          const tw = 1024,
            words = [['GO OWLS GO', '#ffb02e'], ['\u2022', '#8fd0ff'], ['MAKE SOME NOISE', '#e8f5ff'], ['\u2022', '#8fd0ff'], ['DANGLE', '#ffb02e'], ['\u2022', '#8fd0ff']],
            tx = canvasTex(tw, 128, (x) => {
              x.fillStyle = '#000';
              x.fillRect(0, 0, tw, 128); // black adds nothing: the housing shows through, and only the letters and the band of light glow
              x.textBaseline = 'middle';
              x.font = '900 40px DG,system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif';
              const gap = (tw - words.reduce((n, [w]) => n + x.measureText(w).width, 0)) / words.length; // the words fill the picture exactly, so it comes round without a seam
              let X = gap / 2;
              for (const [w, c] of words) {
                x.fillStyle = c;
                x.fillText(w, X, 30);
                X += x.measureText(w).width + gap;
              }
              const g = x.createLinearGradient(400, 0, 624, 0);
              g.addColorStop(0, 'rgba(255,255,255,0)');
              g.addColorStop(0.5, 'rgba(255,255,255,.3)');
              g.addColorStop(1, 'rgba(255,255,255,0)');
              x.fillStyle = g;
              x.fillRect(400, 76, 224, 52);
            }),
            g = new T.BufferGeometry(),
            P = [],
            U = [],
            q = (x0, x1, y0, y1, z, u0, u1, v0, v1, lean = 0) => {
              P.push(x0, y0, z, x1, y0, z, x1, y1, z, x0, y1, z);
              U.push(u0, v0, u1, v0, u1 + lean, v1, u0 + lean, v1);
            };
          tx.wrapS = T.RepeatWrapping;
          q(-3.3, 3.3, 1.97, 2.47, -0.49, 0, 0.72, 1 - 58 / 128, 1 - 2 / 128); // the ticker, on the crown
          q(-1.84, 1.84, -1.585, 1.585, -0.05, 0, 0.5, 14 / 128, 34 / 128, 0.09); // the band of light over the middle of the screen, leaning
          g.setAttribute('position', new T.Float32BufferAttribute(P, 3));
          g.setAttribute('uv', new T.Float32BufferAttribute(U, 2));
          g.setIndex([0, 1, 2, 0, 2, 3, 4, 5, 6, 4, 6, 7]);
          const o = new T.Mesh(g, new T.MeshBasicMaterial({ map: tx, transparent: true, depthWrite: false, blending: T.AdditiveBlending }));
          o.renderOrder = 3;
          m.add(o);
          // The owl's eyes are alive: fresh pupils laid over the painted ones, which look about, settle on you, and blink. Three flat discs a side; only their
          // places and sizes change.
          const u = 0.651 * (3.68 / 696), // one unit of the owl's own drawing, in metres on the screen
            eg = new T.Group(),
            disc = (r, c) => new T.Mesh(new T.CircleGeometry(r * u, 28), new T.MeshBasicMaterial({ color: c }));
          spots.eyes = { g: eg, p: [], u };
          {
            // both eyes' discs are one mesh and both pupils are one mesh (two draw calls, where each of the four was its own)
            const two = (r, c, x) => {
              const g = new T.CircleGeometry(r * u, 28),
                a = g.attributes.position.array,
                n = a.length / 3,
                P = new Float32Array(a.length * 2),
                I = [];
              for (let i = 0; i < n; i++)
                for (let k = 0; k < 2; k++) {
                  P[(k * n + i) * 3] = a[i * 3] + (k ? x : -x) * u;
                  P[(k * n + i) * 3 + 1] = a[i * 3 + 1];
                }
              for (let k = 0; k < 2; k++) for (const i of g.index.array) I.push(i + k * n);
              const h = new T.BufferGeometry();
              h.setAttribute('position', new T.BufferAttribute(P, 3));
              h.setIndex(I);
              return new T.Mesh(h, new T.MeshBasicMaterial({ color: c }));
            };
            const o = two(60, '#ffb02e', 84),
              q = two(42, '#14202b', 80);
            o.position.y = 30 * u;
            q.position.z = 0.002;
            eg.add(o, q);
            spots.eyes.p.push(q);
            q.userData.x = 0;
          }
          eg.position.z = -0.057;
          m.add(eg);
          eg.updateMatrix();
          eg.children.forEach((c) => c.updateMatrix());
          return (t) => (tx.offset.x = (t * 0.085) % 1);
        },
      },
      art = (x) => {
        // the screen: one wide picture. Score panels left and right, the crest in the middle on a lit field
        const bg = x.createLinearGradient(0, 0, 0, 600);
        bg.addColorStop(0, '#12314f');
        bg.addColorStop(1, '#0a1a2c');
        x.fillStyle = bg;
        x.fillRect(0, 0, 1536, 600);
        const halo = x.createRadialGradient(768, 300, 60, 768, 300, 420);
        halo.addColorStop(0, 'rgba(120,190,255,.55)');
        halo.addColorStop(1, 'rgba(120,190,255,0)');
        x.fillStyle = halo;
        x.fillRect(348, 0, 840, 600);
        x.textAlign = 'center';
        x.textBaseline = 'middle';
        for (const [cx, l, c] of [
          [210, 'GOALS', '#ffb02e'],
          [1326, 'SAVES', '#8fd0ff'],
        ]) {
          x.fillStyle = '#050a10';
          x.fillRect(cx - 210, 0, 420, 600);
          x.fillStyle = c;
          x.fillRect(cx - 210, 0, 420, 124);
          x.fillRect(cx - 210, 580, 420, 20);
          x.fillStyle = '#0a131c';
          x.font = '800 88px DG,system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif';
          x.fillText(l, cx, 68, 380);
        }
        x.fillStyle = '#ffb02e';
        x.beginPath();
        x.arc(768, 300, 268, 0, 7);
        x.fill();
        x.fillStyle = '#0a131c';
        x.beginPath();
        x.arc(768, 300, 252, 0, 7);
        x.fill();
        x.save();
        x.beginPath();
        x.arc(768, 300, 246, 0, 7);
        x.clip();
        for (let i = 0; i < 4; i++) x.drawImage(owlArt, 518, 50, 500, 500); // laid on a few times, which fills in the skate marks
        x.restore();
        // the picture the middle of the screen shows after a goal
        {
          x.save();
          x.beginPath();
          x.rect(1536, 0, 512, 400); // (its rays must not spill onto the score panel beside it in the picture)
          x.clip();
          const g = x.createRadialGradient(1792, 200, 20, 1792, 200, 300);
          g.addColorStop(0, '#fff1c4');
          g.addColorStop(0.55, '#ffb02e');
          g.addColorStop(1, '#e07b12');
          x.fillStyle = g;
          x.fillRect(1536, 0, 512, 400);
          x.save();
          x.translate(1792, 200);
          x.fillStyle = 'rgba(255,255,255,.22)';
          for (let i = 0; i < 12; i++) {
            x.rotate(0.5236);
            x.beginPath();
            x.moveTo(0, 0);
            x.lineTo(-46, -420);
            x.lineTo(46, -420);
            x.fill();
          }
          x.restore();
          x.font = 'italic 900 168px DG,system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif';
          x.lineJoin = 'round';
          x.lineWidth = 26;
          x.strokeStyle = '#fff';
          x.strokeText('GOAL!', 1792, 210);
          x.fillStyle = '#0a131c';
          x.fillText('GOAL!', 1792, 210);
          x.restore();
        }
        // and after a save, and after a miss (each painted squashed to the room left in the picture, and stretched back on the screen)
        for (const [X, Y, w, h, word, c0, c1, ink] of [
          [1500, 790, 548, 234, 'SAVE!', '#8fd0ff', '#2a5bd7', '#0a131c'],
          [1700, 404, 348, 204, 'NO GOAL', '#33485e', '#14202b', '#e8f5ff'],
        ]) {
          x.save();
          x.beginPath();
          x.rect(X, Y, w, h);
          x.clip();
          const g = x.createRadialGradient(X + w / 2, Y + h / 2, 10, X + w / 2, Y + h / 2, w * 0.6);
          g.addColorStop(0, c0);
          g.addColorStop(1, c1);
          x.fillStyle = g;
          x.fillRect(X, Y, w, h);
          x.translate(X + w / 2, Y + h / 2);
          x.scale((w / 3.68) / (h / 3.17) / 1, 1); // undo the stretch the screen will give it
          x.font = 'italic 900 100px DG,system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif';
          const k = Math.min((h * 0.62) / 100, (w / ((w / 3.68) / (h / 3.17)) * 0.86) / x.measureText(word).width);
          x.scale(k, k);
          x.lineJoin = 'round';
          x.lineWidth = 16;
          x.strokeStyle = ink == '#0a131c' ? '#fff' : '#0a131c';
          x.strokeText(word, 0, 6);
          x.fillStyle = ink;
          x.fillText(word, 0, 6);
          x.restore();
        }
        x.fillStyle = '#fff';
        x.fillRect(1550, 410, 60, 60);
        // lit segments, with the dark ones just showing behind
        const seg = ['abcdef', 'bc', 'abged', 'abgcd', 'fgbc', 'afgcd', 'afgedc', 'abc', 'abcdefg', 'abcdfg'],
          bar = { a: [0, 0, 1, 0], b: [1, 0, 1, 1], c: [1, 1, 1, 2], d: [0, 2, 1, 2], e: [0, 1, 0, 2], f: [0, 0, 0, 1], g: [0, 1, 1, 1] };
        [
          ['#ffb02e', '#ffe2a0'],
          ['#8fd0ff', '#e2f4ff'],
        ].forEach(([c, hi], r) => {
          const y0 = 612 + r * 204;
          x.fillStyle = '#050a10';
          x.fillRect(0, y0, 1480, 200);
          for (let n = 0; n < 10; n++)
            for (const k of 'abcdefg') {
              const on = seg[n].includes(k),
                [ax, ay, bx, by] = bar[k],
                X = n * 148 + 34,
                Y = y0 + 24,
                sx = 80,
                sy = 74,
                dx = (bx - ax) * sx,
                dy = (by - ay) * sy,
                l = Math.hypot(dx, dy),
                ux = dx / l,
                uy = dy / l,
                lean = (v) => -(v - 1) * 7;
              x.lineCap = 'round';
              for (const [w, s] of on
                ? [
                    [23, c],
                    [9, hi],
                  ]
                : [[20, 'rgba(120,150,180,.09)']]) {
                x.lineWidth = w;
                x.strokeStyle = s;
                x.beginPath();
                x.moveTo(X + ax * sx + ux * 14 + lean(ay), Y + ay * sy + uy * 14);
                x.lineTo(X + bx * sx - ux * 14 + lean(by), Y + by * sy - uy * 14);
                x.stroke();
              }
            }
        });
        // the last five: to come, saved, scored
        [
          ['#1b2c3c', 34],
          ['#5f7892', 58],
          ['#ffb02e', 66],
        ].forEach(([c, r], i) => {
          const X = 1500 + i * 180;
          x.fillStyle = '#0a131c';
          x.fillRect(X, 612, 170, 170);
          x.beginPath();
          x.arc(X + 85, 697, r, 0, 7);
          if (i == 1) {
            x.lineWidth = 20;
            x.strokeStyle = c;
            x.stroke();
          } else {
            x.fillStyle = c;
            x.fill();
          }
          if (i == 2) {
            x.fillStyle = '#ffe9b8';
            x.beginPath();
            x.arc(X + 85, 697, 32, 0, 7);
            x.fill();
          }
        });
      },
      body = () => {
        // a jumbotron: a deep housing with the screen on its face, lit trim above and below, a ribbon board under it for the last five shots, and a truss to the roof
        block(-4.3, 4.3, -1.78, 1.78, -2.4, -0.1, '#132131');
        face(-4.06, -1.84, -1.585, 1.585, -0.06, [0, 0, 420, 600], '#fff');
        face(1.84, 4.06, -1.585, 1.585, -0.06, [1116, 0, 420, 600], '#fff');
        spots.mid = Q.length;
        spots.midP = [[-1.84, -1.585, -0.06], [1.84, -1.585, -0.06], [1.84, 1.585, -0.06], [-1.84, 1.585, -0.06]];
        face(-1.84, 1.84, -1.585, 1.585, -0.06, spots.midUV, '#fff');
        // the housing's two ends are screens too, showing the crest
        for (const k of [-1, 1]) quad([[k * 4.41, -1.5, k < 0 ? -2.3 : -0.2], [k * 4.41, -1.5, k < 0 ? -0.2 : -2.3], [k * 4.41, 1.5, k < 0 ? -0.2 : -2.3], [k * 4.41, 1.5, k < 0 ? -2.3 : -0.2]], [468, 0, 600, 600], '#fff', 0.8);
        block(-4.38, 4.38, 1.78, 1.94, -2.46, -0.04, '#ffb02e');
        block(-4.38, 4.38, -1.94, -1.78, -2.46, -0.04, '#ffb02e');
        for (const s of [-1, 1]) block(s * 4.34 - 0.06, s * 4.34 + 0.06, -1.78, 1.78, -2.44, -0.05, '#8fd0ff', 0.9);
        block(-3.1, 3.1, -2.74, -1.94, -1.9, -0.3, '#0a131c');
        block(-3.16, 3.16, -2.82, -2.74, -1.94, -0.26, '#8fd0ff', 0.9);
        block(-3.3, 3.3, 1.94, 2.5, -2.0, -0.5, '#1c2e41');
        block(-3.6, 3.6, 2.5, 2.6, -2.2, -0.3, '#2b435b');
        for (const x of [-2.9, -1, 1, 2.9]) block(x - 0.05, x + 0.05, 2.6, 10, -1.3, -1.2, '#2b435b');
      };
    // ----- end of the look
    // On a phone the board is never drawn near its full size: nothing of the finest copy is ever read (84 moments looked at in each rink, not one point of the picture
    // differs without it), so there it is handed over at half the size, a quarter of the memory (10.7 MB -> 2.7). Four points make one, averaged as light, the way the
    // graphics side makes its own smaller copies. A tablet or a computer keeps it whole.
    const { width: sw, height: sh } = window.screen, // (`screen` alone is the game's own)
      sr = Math.min(devicePixelRatio || 1, 1.8),
      small = Math.min(sw, sh) * sr <= 800 && Math.max(sw, sh) * sr <= 1730,
      t = canvasTex(W, H, (x) => {
        art(x);
        if (!small) return;
        const a = x.getImageData(0, 0, W, H).data,
          w = W / 2,
          h = H / 2,
          o = new ImageData(w, h),
          b = o.data,
          up = new Float32Array(256),
          down = new Uint8Array(4097);
        for (let i = 0; i < 256; i++) up[i] = (i / 255 <= 0.04045 ? i / 255 / 12.92 : Math.pow((i / 255 + 0.055) / 1.055, 2.4)) / 4;
        for (let i = 0; i < 4097; i++) {
          const v = (i / 4096) * (i / 4096); // (by its square root: fine steps where the eye and the bytes have them)
          down[i] = Math.round(255 * (v <= 0.0031308 ? v * 12.92 : 1.055 * Math.pow(v, 1 / 2.4) - 0.055));
        }
        for (let j = 0, p = 0; j < h; j++)
          for (let i = 0, q = j * 2 * W * 4; i < w; i++, q += 8) {
            const r = q + W * 4;
            for (let k = 0; k < 3; k++, p++) b[p] = down[(Math.sqrt(up[a[q + k]] + up[a[q + 4 + k]] + up[a[r + k]] + up[a[r + 4 + k]]) * 4096 + 0.5) | 0];
            b[p++] = (a[q + 3] + a[q + 7] + a[r + 3] + a[r + 7] + 2) >> 2;
          }
        x.canvas.width = w;
        x.canvas.height = h;
        x.putImageData(o, 0, 0);
      });
    body();
    const fixed = Q.length;
    for (let i = 0; i < 11; i++) face(0, 0, 0, 0, 0.03, BL, '#fff'); // four digits, five lights, two clock hands
    const P = new Float32Array(Q.length * 12),
      U = new Float32Array(Q.length * 8),
      C = [],
      I = [],
      put = (i, p, uv) => {
        for (let k = 0; k < 4; k++) {
          P.set(p[k], i * 12 + k * 3);
          const [u, v] = Array.isArray(uv[0]) ? uv[k] : [uv[0] + (k == 1 || k == 2 ? uv[2] : 0), uv[1] + (k < 2 ? uv[3] : 0)];
          U[i * 8 + k * 2] = u / W;
          U[i * 8 + k * 2 + 1] = 1 - v / H;
        }
      };
    Q.forEach(([p, uv, c], i) => {
      put(i, p, uv);
      for (let k = 0; k < 4; k++) C.push(c.r, c.g, c.b);
      I.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3);
    });
    const g = new T.BufferGeometry(),
      pa = new T.BufferAttribute(P, 3),
      ua = new T.BufferAttribute(U, 2);
    g.setAttribute('position', pa);
    g.setAttribute('uv', ua);
    g.setAttribute('color', new T.Float32BufferAttribute(C, 3));
    g.setIndex(I);
    const m = new T.Mesh(g, new T.MeshBasicMaterial({ map: t, vertexColors: true, side: T.DoubleSide, forceSinglePass: true }));
    m.position.set(...(spots.at || [0, 7.95, -10.2]));
    m.scale.setScalar(spots.size || 0.79);
    g.boundingSphere = new T.Sphere(V(0, 1, 0), 9);
    stands.add(m);
    const live = spots.live ? spots.live(m) : null; // a look may bring a moving part of its own (the present-day screen's ticker and sweep of light)
    let was = -1,
      seen = 0,
      mins = 0,
      sl = 0;
    const box = (cx, cy, w, h, z = 0.03) => [[cx - w / 2, cy - h / 2, z], [cx + w / 2, cy - h / 2, z], [cx + w / 2, cy + h / 2, z], [cx - w / 2, cy + h / 2, z]];
    return {
      t,
      m,
      // High up the picture a wide view pulls circles into ovals. Leaning with the camera's own tilt keeps the board square to the screen, so round stays round.
      lean() {
        m.rotation.x = -Math.asin(clamp(cam.matrixWorld.elements[9], -1, 1));
        m.updateMatrix();
        m.matrixWorldNeedsUpdate = true;
        if (live) live(S.t);
        if (spots.eyes) {
          const e = spots.eyes,
            ts = S.t,
            bl = (ts * 0.29) % 1, // a blink every three and a half seconds, and now and then two together
            b2 = (ts * 0.29 + 0.045) % 1,
            sh = 1 - 0.92 * Math.max(bl < 0.04 ? Math.sin((bl / 0.04) * 3.1416) : 0, b2 < 0.04 && (ts * 0.29) % 3 > 2 ? Math.sin((b2 / 0.04) * 3.1416) : 0),
            lx = 20 * clamp(1.7 * Math.sin(ts * 0.8), -1, 1) * e.u, // looks to one side, holds, looks to the other
            ly = (30 + 9 * Math.sin(ts * 0.47 + 1)) * e.u;
          e.g.visible = sl == 0;
          // and the whole bird moves: he rocks from side to side and bobs, the way an owl shifts on a branch. The picture's four corners turn over the same
          // painting (eight numbers a frame, nothing drawn) and the eyes ride with it.
          if (sl == 0) {
            const th = 0.075 * Math.sin(ts * 0.75) + 0.02 * Math.sin(ts * 1.9),
              dy = 0.035 * Math.sin(ts * 1.5),
              dx = 0.03 * Math.sin(ts * 0.75 + 0.6),
              z = 0.92,
              c_ = Math.cos(th),
              s_ = Math.sin(th),
              k = 696 / 3.68,
              i = spots.mid * 8;
            for (let n = 0; n < 4; n++) {
              const px = (n == 1 || n == 2 ? 1.84 : -1.84) * z,
                py = (n > 1 ? 1.585 : -1.585) * z;
              U[i + n * 2] = (768 + (c_ * px - s_ * py + dx) * k) / W;
              U[i + n * 2 + 1] = 1 - (300 - (s_ * px + c_ * py + dy) * k) / H;
            }
            ua.needsUpdate = true;
            e.g.rotation.z = -th;
            e.g.scale.setScalar(1 / z);
            e.g.position.set((-c_ * dx - s_ * dy) / z, (s_ * dx - c_ * dy) / z, -0.057);
            e.g.updateMatrix();
          }
          for (const q of e.p) {
            q.position.x = q.userData.x + lx;
            q.position.y = ly;
            q.scale.y = sh;
            q.updateMatrix();
          }
        }
      },
      // the middle of a screen can change its picture: 1 after a goal, 2 a save, 3 a miss, 0 otherwise (only the look decides whether it has them)
      slide(k) {
        if (spots.mid == null || k == sl) return;
        sl = k;
        put(spots.mid, spots.midP, k == 1 ? spots.goalUV : k == 2 && spots.saveUV ? spots.saveUV : k == 3 && spots.missUV ? spots.missUV : spots.midUV);
        ua.needsUpdate = true;
      },
      show(goals, shots, last) {
        if (spots.clock && !(seen++ % 200)) mins = new Date().getMinutes();
        let key = (goals * 1000 + shots) * 60 + mins;
        for (const q of last) key = key * 3 + (q ? 2 : 1);
        if (key == was) return;
        was = key;
        let i = fixed;
        for (const [n, r, [cx, cy, w, h]] of [
          [goals % 100, 0, spots.goals],
          [shots % 100, 1, spots.shots],
        ]) {
          const d = n > 9 ? [(n / 10) | 0, n % 10] : [n];
          for (let k = 0; k < 2; k++) put(i++, k < d.length ? box(cx + (k - (d.length - 1) / 2) * w, cy, w, h) : box(cx, cy, 0, 0), k < d.length ? [d[k] * 148 + 1, 613 + r * 204, 146, 196] : BL);
        }
        const [x0, dx, y, s] = spots.pips;
        for (let k = 0; k < 5; k++) put(i++, box(x0 + k * dx, y, s, s, 0.03), [1500 + (k < last.length ? (last[k] ? 2 : 1) : 0) * 180 + 2, 614, 166, 166]);
        if (spots.clock) {
          // the clock keeps real time
          const [cx, cy, R] = spots.clock,
            now = new Date(),
            M = now.getMinutes() / 60;
          for (const [a, l, w] of [
            [((now.getHours() % 12) + M) / 12, 0.52, 0.075],
            [M, 0.8, 0.05],
          ]) {
            const s = Math.sin(a * 6.28319),
              c = Math.cos(a * 6.28319),
              at = (u, v) => [cx + s * u + c * v, cy + c * u - s * v, 0.05];
            put(i++, [at(-0.12 * R, -w * R), at(-0.12 * R, w * R), at(l * R, w * R * 0.5), at(l * R, -w * R * 0.5)], [BL[0] + 80, BL[1], 1, 1]);
          }
        }
        pa.needsUpdate = ua.needsUpdate = true;
      },
    };
  })();
  // aisles up through the stands: these stretches of the wall's path have steps, not seats (two beside the net's end, one in each corner, two along each side)
  const AISLES = [11, 17, 28, 36, 41, 49, 59, 65];
  await breathe();
  const fans = [];
  await breathe();
  {
    const cols = ['#8d3540', '#b9434a', '#3d5f96', '#566f8c', '#c9b48c', '#7f8b97', '#40586b', '#a86d3c', '#5d4a74'],
      skins = ['#b98a68', '#8a5f45', '#cda07c', '#6a4735'];
    for (let r = 0; r < 9; r++)
      for (let i = 1; i < path.length; i++) {
        const a = path[i - 1],
          b = path[i],
          o = 1.65 + r * 0.95,
          ax = a[0] + a[2] * o,
          az = a[1] + a[3] * o,
          bx = b[0] + b[2] * o,
          bz = b[1] + b[3] * o,
          n = Math.max(1, Math.round(Math.hypot(bx - ax, bz - az) / 0.72));
        if (a[1] > 24 || AISLES.includes(i)) continue;
        for (let j = 0; j < n; j++)
          if (rnd() < 0.9 + 0.09 * Math.sin(i * 1.9 + r * 2.7 + j)) {
            const t = (j + 0.08 + rnd() * 0.62) / n;
            fans.push([
              mix(ax, bx, t),
              1.3 + r * 0.55 + (rnd() - 0.5) * 0.09,
              mix(az, bz, t),
              cols[(rnd() * cols.length) | 0],
              skins[(rnd() * 4) | 0],
              rnd() * 6.3,
              1 - r * 0.045,
              0.86 + rnd() * 0.24, // tall, short, broad, slight
              0.92 + rnd() * 0.2,
              r,
              0,
              Math.atan2(-(a[2] + b[2]), -(a[3] + b[3])), // which way the seat faces: in toward the ice, square to its own row (every fan used to face up the rink, so the side stands sat sideways on)
            ]);
          }
      }
  }
  // The stands are built for people: a seat behind every place (present-day: rows of plastic seat backs, the empty ones with the seat tipped up; old barn: long
  // wooden bench backs), steps up the aisles, a wall behind the top row with a dim doorway at the head of each aisle. Plain painted shapes, all of them joined
  // into the building's one mesh (see merge): no draw call of their own, no picture.
  {
    const P = [],
      C = [],
      I = [],
      TINT = LIT ? [0.9, 0.98, 1.18] : [1.04, 0.98, 0.86],
      seatK = (x, z, y) => (0.5 + 0.46 * Math.exp(-(x * x + (z + 3) * (z + 3)) / 70)) * mix(1.7, 0.55, smooth(0.8, 5.5, y)), // the light where it stands, as on the steps themselves
      k = new T.Color(),
      // a four-cornered patch: two points low (or near), two high (or far), each [x, y, z], and a colour for each pair
      quad = (p0, p1, p2, p3, c0, c1) => {
        const o = P.length / 3;
        [p0, p1, p2, p3].forEach((p, n) => {
          P.push(p[0], p[1], p[2]);
          const q = seatK(p[0], p[2], p[1]);
          k.set(n < 2 ? c0 : c1);
          C.push(k.r * q * TINT[0], k.g * q * TINT[1], k.b * q * TINT[2]);
        });
        I.push(o, o + 1, o + 2, o + 2, o + 1, o + 3);
      },
      at = (a, b, t, o, y) => [mix(a[0] + a[2] * o, b[0] + b[2] * o, t), y, mix(a[1] + a[3] * o, b[1] + b[3] * o, t)];
    for (let i = 1; i < path.length; i++) {
      const a = path[i - 1],
        b = path[i];
      if (a[1] > 27) continue;
      const way = AISLES.includes(i);
      for (let r = 0; r < 10; r++) {
        const y = 1.35 + r * 0.55,
          o = r * 0.95;
        if (way) {
          // two steps to a row, in paler concrete than the rows
          const c1 = LIT ? '#2a3b4c' : '#5d4a34',
            c2 = LIT ? '#364c60' : '#73593b';
          quad(at(a, b, 0, 1.196 + o, y - 0.55), at(a, b, 1, 1.196 + o, y - 0.55), at(a, b, 0, 1.196 + o, y), at(a, b, 1, 1.196 + o, y), c1, c1);
          quad(at(a, b, 0, 1.196 + o, y + 0.004), at(a, b, 1, 1.196 + o, y + 0.004), at(a, b, 0, 1.675 + o, y + 0.004), at(a, b, 1, 1.675 + o, y + 0.004), c2, c2);
          quad(at(a, b, 0, 1.675 + o, y), at(a, b, 1, 1.675 + o, y), at(a, b, 0, 1.675 + o, y + 0.275), at(a, b, 1, 1.675 + o, y + 0.275), c1, c1);
          quad(at(a, b, 0, 1.675 + o, y + 0.275), at(a, b, 1, 1.675 + o, y + 0.275), at(a, b, 0, 2.146 + o, y + 0.275), at(a, b, 1, 2.146 + o, y + 0.275), c2, c2);
          continue;
        }
        if (r > 8) continue;
        const len = Math.hypot(b[0] + b[2] * (1.65 + o) - a[0] - a[2] * (1.65 + o), b[1] + b[3] * (1.65 + o) - a[1] - a[3] * (1.65 + o));
        if (!LIT) {
          // a bench back the length of the stretch: a board, lighter along its top
          quad(at(a, b, 0.02, 1.97 + o, y + 0.2), at(a, b, 0.98, 1.97 + o, y + 0.2), at(a, b, 0.02, 2.02 + o, y + 0.5), at(a, b, 0.98, 2.02 + o, y + 0.5), '#3d2a18', '#6e5030');
          continue;
        }
        const n = Math.max(1, Math.round(len / 0.72)); // one seat to each place, as the fans were seated
        for (let j = 0; j < n; j++) {
          const t0 = (j + 0.01) / n,
            t1 = (j + 0.77) / n,
            m = at(a, b, (j + 0.39) / n, 1.65 + o, 0),
            taken = fans.some((q) => q[9] == r && Math.abs(q[0] - m[0]) + Math.abs(q[2] - m[2]) < 0.34);
          quad(at(a, b, t0, 1.96 + o, y + 0.05), at(a, b, t1, 1.96 + o, y + 0.05), at(a, b, t0, 2.03 + o, y + 0.5), at(a, b, t1, 2.03 + o, y + 0.5), '#0e1829', '#182a45');
          if (!taken) quad(at(a, b, t0, 1.9 + o, y + 0.07), at(a, b, t1, 1.9 + o, y + 0.07), at(a, b, t0, 1.93 + o, y + 0.4), at(a, b, t1, 1.93 + o, y + 0.4), '#14233b', '#213758'); // nobody in it: the seat stands tipped up against the back
        }
      }
      // the wall behind the top row, and a doorway where an aisle reaches it (the concourse beyond is dimly lit)
      const w0 = LIT ? '#3a4e66' : '#5e4630',
        w1 = LIT ? '#2c3d50' : '#4a3724';
      quad(at(a, b, 0, 10.3, 6.3), at(a, b, 1, 10.3, 6.3), at(a, b, 0, 10.3, 8.6), at(a, b, 1, 10.3, 8.6), w0, w1);
      if (way) {
        // an opening, not a painted panel: a dark frame round it, the lit floor of the passage low down and its unlit ceiling above, and the back wall of the passage a shade off
        const d = (u0, u1, y0, y1, o, c0, c1) => quad(at(a, b, u0, o, y0), at(a, b, u1, o, y0), at(a, b, u0, o, y1), at(a, b, u1, o, y1), c0, c1);
        d(0.08, 0.92, 6.3, 8.4, 10.28, LIT ? '#141d28' : '#231a10', LIT ? '#141d28' : '#231a10');
        d(0.15, 0.85, 6.3, 8.2, 10.26, LIT ? '#8f8674' : '#8a6a3c', LIT ? '#232a33' : '#2e2315');
        d(0.3, 0.7, 6.3, 7.75, 10.24, LIT ? '#b8ac92' : '#a9834a', LIT ? '#5d594f' : '#5a4426');
      }
    }
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.Float32BufferAttribute(P, 3));
    g.setAttribute('color', new T.Float32BufferAttribute(C, 3));
    g.setIndex(I);
    const m = new T.Mesh(g, flat('#ffffff', { vertexColors: true }));
    m.frustumCulled = false;
    stands.add(m);
  }
  await breathe();
  const dim = (g, a, b) => {
      const p = g.attributes.position,
        c = [];
      g.computeBoundingBox();
      const y0 = g.boundingBox.min.y,
        h = g.boundingBox.max.y - y0;
      for (let i = 0; i < p.count; i++) {
        const v = mix(a, b, smooth(0, 1, (p.getY(i) - y0) / h));
        c.push(v, v, v);
      }
      g.setAttribute('color', new T.Float32BufferAttribute(c, 3));
      return g;
    },
    // toques stand up to a bobble, caps get a peak, and some hair is long
    HAIR = `float g_=fract(fract(sin(dot(instanceMatrix[3].xz,vec2(12.99,78.2)))*437.5)*7.31);if(g_>.62&&g_<.8&&position.y>.1)transformed.y+=(position.y-.1)*1.2;if(g_>.8&&position.z>.04&&position.y>.03&&position.y<.09)transformed.z+=.075;if(g_<.24&&position.z<.03&&position.y<.06)transformed*=vec3(1.24,1.+.75*step(position.y,-.02),1.1);`,
    // what everyone has on: home and away sweaters, puffer jackets, plaid, hoodies, open coats; scarves and popcorn for some. vH picks, vP is where on the body
    // every stripe is averaged over the pixel it lands in (B: a band, W: repeating bars), so nothing crawls as you skate in
    WEAR = `float bri=vB.x,side_=mix(1.,.74,smoothstep(-.05,.15,vP.x-vP.z*.35))*(1.-.3*smoothstep(.3,1.,abs(vP.x)/(uBody>.5?.23:.12))),px=max(fwidth(vP.x),fwidth(vP.y))+1e-4;
#define B(d,w) (clamp(((w)-abs(d))/px+.5,0.,1.)*min(1.,2.*(w)/px))
#define W(v,f) mix(clamp((.25-abs(fract((v)*f)-.5))/(px*f)+.5,0.,1.),.5,smoothstep(.35,.8,px*f))
#define UP(d) clamp((d)/px+.5,0.,1.)
if(uBody<.5){float g=fract(vH*7.31),hl=.045+.02*cos(vP.x*26.),tp=max(UP(vP.y-hl),step(vP.z,-.02)*step(-.12,vP.y));
 vec3 hc=g<.24?(g<.09?vec3(.05,.035,.03):g<.17?vec3(.22,.11,.045):vec3(.42,.27,.1)):g<.5?vec3(.055,.038,.03):g<.62?vec3(.26,.25,.25):fract(g*19.)<.55?HOME:AWAY;
 if(g>.62&&g<.8){hc=mix(hc,TRIM,max(B(vP.y-hl-.012,.018),B(vP.y-.105,.01)));hc=mix(hc,PALE,UP(vP.y-.135));}
 if(g>.8&&vP.z>0.)hc*=1.-.5*B(vP.y-hl-.012,.016);
 vec3 fc=outgoingLight;if(vP.z>.05){fc*=(1.-.24*B(vP.y-.016,.02)*(1.-smoothstep(.04,.09,abs(vP.x))))*mix(.74,1.,smoothstep(-.12,-.035,vP.y));
  if(fract(g*37.)<.2)fc*=mix(vec3(1.),vec3(.42,.34,.3),UP(-.066-vP.y));}
 outgoingLight=mix(fc,hc*bri*(.8+2.2*max(vP.y,0.)),tp)*side_;}
else{float h=vH<.5?vH*.72:.36+(vH-.5)*1.28,y=vP.y,ax=abs(vP.x),arm=step(.205,ax)*step(-.2,y),fr=step(0.,vP.z)*(1.-arm),q=fract(h*53.);vec3 c=diffuseColor.rgb/max(vS,.01);
 if(vS<1.3){
  if(h<.36){bool aw=h>.31,wh=h>.23&&!aw;vec3 b=aw?AWAY:wh?PALE:HOME,t1=wh?HOME:PALE,t2=aw?DARK:TRIM;
   float d=arm>.5?y-.03:y+.165,k=length(vec2(vP.x*.72,y-.085));c=mix(mix(b,t1,B(d,.055)),t2,B(d,.02));if(arm<.5&&q>.5)c=mix(c,t1,UP(y-.24)*(1.-UP(y-.32)));
   if(fr>.5&&q>.25)c=mix(c,mix(t1,t2,.3),.8*UP(.052-k));c*=bri;}
  else if(h<.5)c*=1.12-.5*B(fract(y*11.+.3)/11.-.045,.009)-.55*(1.-arm)*B(vP.x,.009);
  else if(h<.6)c=mix(q<.5?AWAY:HOME,DARK,(W(vP.x,9.)+W(y,9.))*.42)*bri*1.1;
  else if(h<.74){c*=1.-.3*(1.-arm)*UP(y-.245)-.4*(1.-arm)*B(y+.115,.013)*step(ax,.13);c=mix(c,PALE*bri,fr*B(ax-.032,.006)*step(abs(y-.17),.09));}
  else if(h<.87){float o=.045+max(0.,y+.05)*.12;c*=1.-.4*fr*B(ax-o,.02);c=mix(c,(q<.4?PALE:q<.7?TRIM:HOME)*bri,fr*UP(o-ax));}
  else c*=1.-.55*B(vP.x,.009)*step(y,.3);
  if(q>.76){vec3 a=q<.9?HOME:AWAY;if(arm<.5)c=mix(c,mix(a,PALE,W(vP.x,13.))*bri,UP(y-.2));c=mix(c,mix(a,PALE,W(y,13.))*bri,fr*B(vP.x+.055,.034)*step(abs(y-.04),.16));}
  if(arm<.5)c=mix((q<.45?vec3(.05,.075,.15):q<.7?vec3(.03,.03,.04):q<.85?vec3(.17,.14,.1):vec3(.09,.09,.1))*bri*2.,c,UP(y+.215-max(0.,vP.z-.26)*4.));
  outgoingLight=c*vS*side_;}
 else outgoingLight=(fract(h*29.)<.3?c*1.2:vec3(.36,.2,.12))*side_;
 if(q>.3&&q<.4&&vP.z>.1&&ax<.062&&y<.03&&y>-.13)outgoingLight=mix(mix(PALE,AWAY,W(vP.x,24.)),vec3(.9,.72,.3),UP(y+.01))*bri*1.1;}
`
      .replace(/HOME/g, lin('#2a5bd7'))
      .replace(/AWAY/g, lin('#d92f35'))
      .replace(/PALE/g, lin('#dccfb6'))
      .replace(/TRIM/g, lin('#ffb02e'))
      .replace(/DARK/g, lin('#14202b')), // (further down: the fans keep .8 of their colour in the house lights, it was .62; the rows by the glass are lit 2.2, it was 1.92; half wear team sweaters, it was a third)
    crowdU = { uT: { value: 0 }, uA: { value: 0.03 }, uF: { value: 1.6 } },
    // body and head are one mesh, drawn in one go: a head's points are marked (aU.y is 100 on them) and take the head's own placement (aHM) and skin colour (aHC);
    // vK tells the painter which of the two it is on (uBody: 1 on a body, 0 on a head)
    fm = () => {
      const m = new T.MeshBasicMaterial({ vertexColors: true, side: T.DoubleSide });
      m.customProgramCacheKey = () => 'fan';
      m.onBeforeCompile = (s) => {
        Object.assign(s.uniforms, crowdU, { uL: LU.uT, uGoal: LU.uGoal, uWarm: LU.uWarm });
        s.fragmentShader =
          'varying float vH,vS,vK;varying vec3 vP,vT;varying vec2 vB;uniform float uGoal,uA,uWarm;\n#define uBody vK\n' +
          s.fragmentShader.replace(
            '#include <opaque_fragment>',
            WEAR + 'outgoingLight=mix(vec3(dot(outgoingLight,vec3(.3,.55,.15))),outgoingLight,.66+uGoal*(1.-.66));outgoingLight*=vT*(uBody>.5?.72-.3*vB.y+(.95+.6*vB.y)*smoothstep(.06,.3,vP.y):.9+.3*vB.y+3.*max(vP.y,0.))+uGoal*vec3(2.1,.2,.2);outgoingLight*=1.+uWarm*vec3(.95,.7,.34);outgoingLight=mix(outgoingLight,vec3(.03,.052,.092),.5*vB.y);\n#include <opaque_fragment>',
          );
        s.vertexShader =
          'varying float vH,vS,vK;varying vec3 vP,vT;varying vec2 vB;uniform float uT,uA,uF,uL;\nattribute vec3 aU,aHC;attribute mat4 aHM;\n' +
          s.vertexShader
            .replace('#include <color_vertex>', '#include <color_vertex>\nif(aU.y>50.)vColor.xyz=color.xyz*aHC;')
            .replace('#include <project_vertex>', 'vec4 mvPosition=(hd_>.5?aHM:instanceMatrix)*vec4(transformed,1.);mvPosition=modelViewMatrix*mvPosition;gl_Position=projectionMatrix*mvPosition;')
            .replace(
            '#include <begin_vertex>',
            '#include <begin_vertex>\nfloat hd_=step(50.,aU.y);vK=1.-hd_;' +
              ('if(hd_<.5){' +
                'float r_=fract(sin(dot(instanceMatrix[3].xz,vec2(39.3,11.7)))*917.3),ch_=smoothstep(r_*.9,r_*.9+.12,uA*3.2),up=max(max(ch_*mix(.5,1.,step(.35,fract(r_*61.))),step(.965,r_)*step(fract(r_*271.)*2.-1.,position.x*9.)),step(1.06,length(instanceMatrix[2].xyz)));transformed=mix(position,aU,up);transformed.x+=up*max(0.,aU.y-.3)*sin(uT*5.+r_*40.)*.16;' +
                  // up on their feet: everything but the knees and the seat rises, and the knees go back under them
                  'float kn_=step(.3,position.z)*step(position.y,-.18),st_=ch_*step(.4,fract(r_*17.));transformed.y+=st_*.3*(1.-max(kn_,step(position.y,-.4)))/instanceMatrix[1][1];transformed=mix(transformed,vec3(position.x*.92,-.45,(position.z-.36)*3.5),st_*kn_);' +
                '}else{' +
                HAIR + 'float r_=fract(sin(dot(instanceMatrix[3].xz,vec2(39.3,11.7)))*917.3);transformed.y+=smoothstep(r_*.9,r_*.9+.12,uA*3.2)*step(.4,fract(r_*17.))*.3/length(aHM[1].xyz);}') +
              'transformed.y+=abs(sin(uT*uF+instanceMatrix[3].x*3.1+instanceMatrix[3].z*5.7))*uA;vec3 vI=hd_>.5?aHM[3].xyz:instanceMatrix[3].xyz;vP=position;vH=fract(sin(dot(vI.xz,vec2(12.99,78.2)))*437.5);vS=color.r;' +
              // the light where this fan sits is the same all over him: worked out here at the corners, not again for every pixel
              'float w1=smoothstep(.35,1.,sin(vI.x*.34+uL*.3)),w2=smoothstep(.35,1.,sin(vI.x*.27-uL*.24+2.+vI.z*.12));vT=(vec3(.35,.4,.56)+vec3(.03,.24,.38)*w1+vec3(.3,.08,.22)*w2)*mix(2.2,.58,smoothstep(1.1,5.4,vI.y))*mix(.6,1.1,exp(-dot(vI.xz+vec2(0.,3.),vI.xz+vec2(0.,3.))*.006));vB=vec2(.52*(1.-max(0.,vI.y-1.65)*.075),smoothstep(1.5,6.5,vI.y));',
          );
      };
      return m;
    };
  await breathe();
  const crowd = new T.Group();
  await breathe();
  world.add(crowd);
  await breathe();
  const fmx = new T.Matrix4(),
    fme = new T.Euler(),
    fmv = new T.Vector3();
  // people of real proportions, seated: a lap in trousers, a waist, a chest, shoulders that end square with a rounded cap where the arm starts, a collar
  // (the neck belongs to the head, so it has the face's colour). Rings from the knees up: half width, height, half depth. Same triangles as the pegs they were.
  // front rows are rounder because you end up beside them; the rest stay light
  const person = (n) => {
      const lo = n < 8,
        r = lo
          ? [
              [0.19, -0.42, 0.118],
              [0.2, 0.23, 0.124],
              [0.086, 0.325, 0.074],
              [0.07, 0.385, 0.062],
            ]
          : [
              [0.185, -0.25, 0.03],
              [0.19, -0.28, 0.126],
              [0.196, 0.02, 0.13],
              [0.2, 0.2, 0.124],
              [0.18, 0.285, 0.104],
              [0.086, 0.325, 0.076],
              [0.074, 0.365, 0.068],
            ],
        P = [],
        U = [],
        C = [],
        I = [];
      r.forEach(([w, y, d], k) => {
        const lap = !lo && !k, // the lowest ring is his knees: out in front, lying flat on the step
          hip = !lo && k == 1; // the next is his hips: low at the back, where he sits, and up at the front where the lap begins
        for (let j = 0; j < n; j++) {
          const t = (j / n) * 6.2832,
            x = w * Math.cos(t),
            z = lap ? 0.36 + d * Math.sin(t) : d * Math.sin(t),
            Y = lap ? y + 0.05 * Math.sin(t) : hip ? y + 0.08 * Math.sin(t) : y,
            v = lap ? 0.66 : mix(0.42, 1, smooth(-0.25, 0.2, y)) * (1 - 0.3 * smooth(0.11, 0.2, Math.abs(x)) * (y < 0.25 ? 1 : 0)) * (y > 0.3 ? 0.84 : 1);
          P.push(x, Y, z);
          U.push(x, Y, z);
          C.push(v, v, v);
          if (k) {
            const a = (k - 1) * n + j,
              b = (k - 1) * n + ((j + 1) % n);
            I.push(a, b, a + n, b, b + n, a + n);
          }
        }
      });
      const M = lo ? 3 : 7,
        rad = lo ? [0.066, 0.06, 0.04] : [0.044, 0.072, 0.061, 0.046, 0.02],
        n_ = rad.length,
        thin = (K) => (lo ? [K[0], K[2], K[4]] : K), // far away, three points per arm is plenty
        a = new T.Vector3(),
        b = new T.Vector3(),
        c = new T.Vector3();
      for (const s of [-1, 1]) {
        // the top of the shoulder, the upper arm, the elbow, the wrist, the hand: resting in the lap, and thrown up
        const D = thin([
            [0.2, 0.283, 0],
            [0.236, 0.222, 0],
            [0.256, -0.05, 0.05],
            [0.14, -0.12, 0.22],
            [0.06, -0.12, 0.27],
          ]),
          E = thin([
            [0.2, 0.283, 0],
            [0.245, 0.335, 0.01],
            [0.335, 0.53, 0.05],
            [0.275, 0.8, 0.07],
            [0.262, 0.93, 0.07],
          ]),
          o = P.length / 3,
          put = (K, Q) =>
            K.forEach((k, i) => {
              const e = K[Math.min(i + 1, n_ - 1)],
                f = K[Math.max(i - 1, 0)];
              a.set((e[0] - f[0]) * s, e[1] - f[1], e[2] - f[2]).normalize();
              b.set(0, 0, 1).cross(a).normalize();
              c.copy(a).cross(b);
              for (let j = 0; j < M; j++) {
                const t = (j / M) * 6.2832,
                  u = Math.cos(t) * rad[i],
                  w = Math.sin(t) * rad[i];
                Q.push(k[0] * s + b.x * u + c.x * w, k[1] + b.y * u + c.y * w, k[2] + b.z * u + c.z * w);
              }
            });
        put(D, P);
        put(E, U);
        for (let i = 0; i < n_; i++)
          for (let j = 0; j < M; j++) {
            const v = (lo ? [1, 0.84, 1.04] : [1.06, 1, 0.82, 1.2, 1.5])[i] * (i > 2 ? 1 : 0.85 + 0.15 * Math.sin((j / M) * 6.28 + 1));
            C.push(v, v, v);
            if (i < n_ - 1) {
              const x = o + i * M + j,
                y = o + i * M + ((j + 1) % M);
              I.push(x, y, x + M, y, y + M, x + M);
            }
          }
      }
      const g = new T.BufferGeometry();
      g.setAttribute('position', new T.Float32BufferAttribute(P, 3));
      g.setAttribute('aU', new T.Float32BufferAttribute(U, 3));
      g.setAttribute('color', new T.Float32BufferAttribute(C, 3));
      g.setIndex(I);
      return g;
    },
    noggin = (a, b) => {
      const g = new T.SphereGeometry(0.135, a, b).scale(0.9, 1.08, 0.98),
        p = g.attributes.position,
        c = [];
      for (let i = 0; i < p.count; i++) {
        // a head the width of a head, a jaw narrower than the skull, and the last ring and the bottom point drawn down into a neck that goes into the collar
        const y = p.getY(i),
          q = Math.hypot(p.getX(i), p.getZ(i)) || 1;
        if (y < -0.145) p.setY(i, -0.3);
        else if (y < -0.12) p.setXYZ(i, (p.getX(i) / q) * 0.05, -0.152, (p.getZ(i) / q) * 0.052);
        else if (y < -0.09) p.setXYZ(i, p.getX(i) * (b > 4 ? 0.86 : 0.76), y, p.getZ(i) * (b > 4 ? 0.9 : 0.82) + 0.006);
        const hair = (y > 0.045 || p.getZ(i) < -0.03) && y > -0.12,
          v = hair ? 0.2 : mix(0.72, 1.1, smooth(-0.13, 0.04, y));
        c.push(v, hair ? v * 0.85 : v, hair ? v * 0.8 : v);
      }
      g.setAttribute('color', new T.Float32BufferAttribute(c, 3));
      return g;
    };
  // hand-painted signs and foam fingers: one mesh, one picture, bobbing with whoever holds them
  {
    const CARDS = [
        ['SIEVE!', '#fff4e0', '#1c3f9e', '#ffb02e'],
        ['BAR DOWN', '#ffb02e', '#14202b', '#fff4e0'],
        ['TOP CHEDDAR', '#fff4e0', '#d92f35', '#2a5bd7'],
        ['SILKY MITTS', '#2a5bd7', '#fff4e0', '#ffb02e'],
        ['SEND IT', '#d92f35', '#fff4e0', '#ffb02e'],
        ['PUCK YEAH', '#fff4e0', '#14202b', '#d92f35'],
      ],
      t = canvasTex(1024, 512, (x) => {
        x.clearRect(0, 0, 1024, 512);
        CARDS.forEach(([w, b, f, a], i) => {
          x.save();
          x.translate((i % 4) * 256 + 128, (i >> 2) * 256 + 128);
          x.fillStyle = b;
          x.fillRect(-128, -128, 256, 256);
          x.strokeStyle = a;
          x.lineWidth = 12;
          x.strokeRect(-114, -112, 228, 224);
          x.fillStyle = f;
          x.textAlign = 'center';
          x.textBaseline = 'middle';
          const L = w.split(' ');
          L.forEach((q, k) => {
            x.save();
            x.translate(0, L.length > 1 ? (k ? 50 : -46) : 6);
            x.rotate((i % 2 ? 1 : -1) * 0.05);
            x.font = '900 100px DGMark,"Marker Felt","Chalkboard SE","Comic Sans MS",system-ui,sans-serif';
            x.scale(Math.min(1.5, 200 / x.measureText(q).width), L.length > 1 ? 1 : 1.5);
            x.fillText(q, 0, 0);
            x.restore();
          });
          x.restore();
        });
        // foam fingers, one in each colour
        for (const [X, c, d] of [
          [512, '#2a5bd7', '#fff4e0'],
          [768, '#d92f35', '#fff4e0'],
        ]) {
          x.save();
          x.translate(X, 256);
          x.lineJoin = x.lineCap = 'round';
          const hand = (w, k) => {
            x.strokeStyle = x.fillStyle = k;
            x.lineWidth = 62 + w;
            x.beginPath();
            x.moveTo(104, 150);
            x.lineTo(104, 48);
            x.stroke();
            x.lineWidth = 50 + w;
            x.beginPath();
            x.moveTo(190, 170);
            x.lineTo(206, 124);
            x.stroke();
            x.lineWidth = w;
            x.beginPath();
            x.roundRect(68, 120, 126, 126, 26);
            x.fill();
            if (w) x.stroke();
          };
          hand(20, '#14202b');
          hand(0, c);
          x.strokeStyle = '#14202b55';
          x.lineWidth = 7;
          for (const y of [152, 180, 208]) {
            x.beginPath();
            x.moveTo(142, y);
            x.lineTo(188, y);
            x.stroke();
          }
          x.fillStyle = d;
          x.font = '900 84px DG,system-ui,sans-serif';
          x.textAlign = 'center';
          x.fillText('1', 104, 214);
          x.restore();
        }
      }),
      P = [],
      U = [],
      O = [],
      I = [];
    let k = 0;
    // near the middle of the end stand, where you look
    fans.forEach((f, i) => {
      if (f[2] > -3 || Math.abs(f[0]) > 11 || f[9] > 5 || (i * 7) % 12) return;
      const c = [0, 6, 2, 7, 3, 6, 1, 5, 6, 4][k++ % 10],
        low = f[9] == 0 && c < 6, // the front row presses the sign up to the glass
        big = c < 6,
        w = big ? 0.46 : 0.34,
        h = big ? 0.34 : 0.36,
        y = low ? f[1] + 0.3 : f[1] - 0.07 + 1.36 * f[7] + h,
        z = f[2] + (low ? 0.42 : 0.16),
        X = f[0] + (big ? 0 : 0.27),
        e = Math.sin(i * 3.7) * 0.13,
        o = P.length / 3,
        u = (c % 4) / 4,
        v = 1 - (c >> 2) / 2;
      if (!low) f[10] = 1;
      for (const [a, b] of [
        [-1, -1],
        [1, -1],
        [1, 1],
        [-1, 1],
      ]) {
        P.push(X + a * w * Math.cos(e) - b * h * Math.sin(e), y + b * h * Math.cos(e) + a * w * Math.sin(e), z);
        U.push(u + 0.125 + a * 0.123, v - 0.25 + b * 0.246);
        O.push(f[0] * 3.1 + f[2] * 5.7, 1 - f[9] * 0.05);
      }
      I.push(o, o + 1, o + 2, o, o + 2, o + 3);
    });
    const g = new T.BufferGeometry(),
      m = new T.MeshBasicMaterial({ map: t, alphaTest: 0.5, side: T.DoubleSide });
    g.setAttribute('position', new T.Float32BufferAttribute(P, 3));
    g.setAttribute('uv', new T.Float32BufferAttribute(U, 2));
    g.setAttribute('aO', new T.Float32BufferAttribute(O, 2));
    g.setIndex(I);
    m.onBeforeCompile = (q) => {
      Object.assign(q.uniforms, crowdU, { uGoal: LU.uGoal, uWarm: LU.uWarm });
      q.vertexShader =
        'attribute vec2 aO;varying float vD;uniform float uT,uA,uF;\n' +
        q.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed.y+=abs(sin(uT*uF+aO.x))*uA;vD=aO.y;');
      q.fragmentShader =
        'varying float vD;uniform float uGoal,uWarm;\n' + q.fragmentShader.replace('#include <opaque_fragment>', 'outgoingLight*=vec3(.32,.36,.48)*vD*(1.+uGoal*.7)*(1.+uWarm*vec3(.95,.7,.34));\n#include <opaque_fragment>');
    };
    const o = new T.Mesh(g, m);
    o.frustumCulled = false;
    crowd.add(o);
  }
  await breathe();
  for (const [keep, a, b, c, d] of [
    [(f) => f[6] > 0.9, 10, 0, 10, 8],
    [(f) => f[6] <= 0.9, 6, 0, 7, 4],
  ]) {
    // seated in blocks, and only the blocks in view get drawn
    const blocks = new Map(),
      BG = person(a),
      HG = noggin(c, d),
      FM = fm(),
      k = new T.Color();
    {
      // the head's points go on the end of the body's
      const n = BG.attributes.position.count,
        hn = HG.attributes.position.count,
        mark = [];
      for (let i = 0; i < hn; i++) mark.push(0, 100, 0);
      for (const [q, w] of [['position', HG.attributes.position.array], ['color', HG.attributes.color.array], ['aU', mark]])
        BG.setAttribute(q, new T.Float32BufferAttribute([...BG.attributes[q].array, ...w], 3));
      BG.setIndex([...BG.index.array, ...[...HG.index.array].map((i) => i + n)]);
    }
    for (const f of fans)
      if (keep(f)) {
        const e = f[2] < -2.2 ? 'e' : (f[0] < 0 ? 'l' : 'r') + Math.floor((f[2] + 2.2) / 10); // (the end stand is one block, not three: a rush has all of it in view)
        blocks.has(e) ? blocks.get(e).push(f) : blocks.set(e, [f]);
      }
    for (const [e, L] of blocks) {
      L.sort(e == 'e' ? (a, b) => Math.abs(a[0]) - Math.abs(b[0]) : (a, b) => a[2] - b[2]); // (the end stand: from the middle outwards; the long sides: from the far end towards you)
      // each block has a shape object of its own over the same points: sharing one, the phone was told afresh where every block's points are, each frame
      const own = (g) => {
          const h = new T.BufferGeometry();
          Object.assign(h.attributes, g.attributes);
          h.index = g.index;
          return h;
        },
        B = new T.InstancedMesh(own(BG), FM, L.length),
        hm = new T.InstancedBufferAttribute(new Float32Array(L.length * 16), 16),
        hc = new T.InstancedBufferAttribute(new Float32Array(L.length * 3), 3),
        box = new T.Box3(),
        ball = new T.Sphere();
      L.forEach((f, i) => {
        fmx.makeRotationY(f[11]).scale(fmv.set(f[8] * 1.08, f[7], f[10] ? 1.1 : 1)).setPosition(f[0], f[1] - 0.07 + 0.42 * f[7], f[2]);
        B.setMatrixAt(i, fmx);
        // no two heads sit alike: each is turned and tipped a little, and a touch bigger or smaller
        const hq = (f[5] * 7.13) % 1,
          hs = 0.78 + 0.07 * ((f[5] * 3.37) % 1);
        fmx
          .makeRotationFromEuler(fme.set(0.1 * ((f[5] * 5.71) % 1) - 0.02, f[11] + (hq - 0.5) * 0.8, (((f[5] * 9.3) % 1) - 0.5) * 0.2, 'YXZ'))
          .scale(fmv.set(hs, hs * 1.05, hs * 1.05))
          .setPosition(f[0], f[1] - 0.07 + 0.885 * f[7], f[2]);
        fmx.toArray(hm.array, i * 16);
        B.setColorAt(i, k.set(f[3]).multiplyScalar(f[6] * 0.5));
        k.set(f[4]).multiplyScalar(f[6] * 0.55).toArray(hc.array, i * 3);
        box.expandByPoint(V(f[0], f[1] + 0.5, f[2]));
      });
      box.expandByScalar(1.15).getBoundingSphere(ball); // room for arms up and jumping
      B.geometry.setAttribute('aHM', hm);
      B.geometry.setAttribute('aHC', hc);
      B.boundingSphere = ball;
      B.seats = Float32Array.from(L.flatMap((f) => [f[0], f[1] + 0.5, f[2]])); // the middle of each, for seated()
      crowd.add(B);
    }
  }
  // just before a picture is drawn, whoever asks for it (the game, a replay): how many of each block it can show
  const seatF = new T.Frustum(),
    seatM = new T.Matrix4(),
    seatS = new T.Sphere(new T.Vector3(), 1.25); // (room for arms up and jumping)
  const crowds = [crowd]; // (a replay adds the far end of the building)
  function seated(r, sc, cam) {
    seatF.setFromProjectionMatrix(seatM.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    for (const C of crowds) if (C.visible) for (const B of C.children) {
      const q = B.seats;
      if (!q) continue;
      let n = q.length / 3;
      if (seatF.intersectsSphere(B.boundingSphere)) for (; n > 0; n--) if (seatF.intersectsSphere((seatS.center.set(q[n * 3 - 3], q[n * 3 - 2], q[n * 3 - 1]), seatS))) break;
      B.visible = n > 0;
      B.count = n;
    }
  }
  await breathe();
  scene.onBeforeRender = seated;
  await breathe();
  let bob = 0;
  function cheer(t, amp) {
    const d = clamp(t - crowdU.uT.value, 0, 0.1),
      u = crowdU.uA;
    crowdU.uT.value = t;
    u.value += (amp - u.value) * (1 - Math.exp(-d * 7)); // they get up, they don't pop up
    bob += d * mix(1.6, 7, smooth(0.1, 0.26, u.value));
    crowdU.uF.value = bob / Math.max(t, 1e-3); // the shader multiplies by the time again
  }

  // phone lights
  {
    const P = [],
      H = [];
    fans.forEach((f, i) => {
      if (i % 4 == 1) {
        P.push(f[0] + 0.12, f[1] + 1.3, f[2] + 0.1); // held up over the heads, so nobody bobbing in front blinks them out
        H.push(f[5], 1 + (i % 7) * 0.22);
      }
    });
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.Float32BufferAttribute(P, 3));
    g.setAttribute('h', new T.Float32BufferAttribute(H, 2));
    const m = new T.Points(
      g,
      new T.ShaderMaterial({
        uniforms: LU,
        transparent: true,
        depthWrite: false,
        blending: T.AdditiveBlending,
        vertexShader: `attribute vec2 h;uniform float uT,uFl;varying float a;void main(){vec4 p=modelViewMatrix*vec4(position+vec3(sin(uT*1.3+h.x)*.06,0.,0.),1.);a=.34+.22*sin(uT*h.y*.6+h.x*3.)+uFl*(.45+.3*sin(uT*2.+h.x*3.));gl_PointSize=clamp(300./-p.z,8.,30.);gl_Position=projectionMatrix*p;}`,
        fragmentShader: `varying float a;void main(){float d=length(gl_PointCoord-.5);gl_FragColor=vec4(.85,.93,1.,1.)*a*((1.-smoothstep(0.,.5,d))*.6+(1.-smoothstep(.06,.2,d))*1.3);}`,
      }),
    );
    m.frustumCulled = false;
    stands.add(m);
  }
  // ads all the way round (every sponsor invented): one mesh, one picture
  {
    const A = [
      ['Five Hole Tire', '#14202b', '#ffb02e', 'tire'],
      ['Backhand Bakery', '#2a5bd7', '#fff', 'loaf'],
      ['Saucer Pass Pizza', '#fff4e0', '#a51f2b', 'slice'],
      ['Odd Man Movers', '#0f6b63', '#fff', 'box'],
      ['Slapshot Coffee', '#4a2c1c', '#ffe2b0', 'cup'],
      ['Fresh Sheet Laundry', '#bfe6ff', '#1c3f9e', 'drop'],
      ['Bar Down Plumbing', '#ffb02e', '#14202b', 'drop'],
      ['Breakaway Travel', '#7a2f8f', '#fff', 'sun'],
      ['Hat Trick Hats', '#a51f2b', '#fff4e0', 'hat'],
      ['Stick Tap Electric', '#14202b', '#8fd0ff', 'bolt'],
      ['Glove Side Grocery', '#2f7d3a', '#fff', 'sun'],
      ['Celly Ice Cream', '#ff9db8', '#6b1a3a', 'cone'],
      ['Biscuit & Basket', '#1c3f9e', '#ffb02e', 'loaf'],
      ['Toe Drag Towing', '#e8612c', '#fff', 'tire'],
      ['Overtime Diner', '#f4f8fb', '#d92f35', 'cup'],
      ['Top Shelf Pantry', '#d92f35', '#fff', 'box'],
    ];
    const CW = 1024,
      RH = 128,
      t = canvasTex(CW * 2, RH * 8, () => {}),
      x = t.image.getContext('2d');
    const icon = (k, c, b) => {
      x.fillStyle = x.strokeStyle = c;
      x.lineWidth = 9;
      x.lineCap = x.lineJoin = 'round';
      x.beginPath();
      if (k == 'tire') {
        x.arc(0, 0, 34, 0, 7);
        x.fill();
        x.fillStyle = b;
        x.beginPath();
        x.arc(0, 0, 17, 0, 7);
        x.fill();
        x.fillStyle = c;
        x.beginPath();
        x.arc(0, 0, 7, 0, 7);
        x.fill();
      } else if (k == 'loaf') {
        x.ellipse(0, 4, 42, 25, 0, 0, 7);
        x.fill();
        x.strokeStyle = b;
        x.lineWidth = 6;
        for (const d of [-17, 0, 17]) {
          x.beginPath();
          x.moveTo(d - 5, -9);
          x.lineTo(d + 5, 12);
          x.stroke();
        }
      } else if (k == 'slice') {
        x.moveTo(-34, -28);
        x.quadraticCurveTo(0, -44, 34, -28);
        x.lineTo(0, 40);
        x.fill();
        x.fillStyle = b;
        for (const [a, d] of [
          [-9, -14],
          [12, -8],
          [0, 10],
        ]) {
          x.beginPath();
          x.arc(a, d, 6, 0, 7);
          x.fill();
        }
      } else if (k == 'box') {
        x.fillRect(-32, -24, 64, 52);
        x.fillStyle = b;
        x.fillRect(-7, -24, 14, 20);
      } else if (k == 'cup') {
        x.fillRect(-26, -18, 44, 46);
        x.beginPath();
        x.arc(20, 4, 13, -1.5, 1.5);
        x.stroke();
        x.lineWidth = 6;
        for (const d of [-14, 4]) {
          x.beginPath();
          x.moveTo(d, -26);
          x.quadraticCurveTo(d + 8, -34, d, -42);
          x.stroke();
        }
      } else if (k == 'drop') {
        x.moveTo(0, -40);
        x.quadraticCurveTo(30, -2, 26, 14);
        x.arc(0, 14, 26, 0, 3.1416);
        x.quadraticCurveTo(-30, -2, 0, -40);
        x.fill();
      } else if (k == 'sun') {
        x.arc(0, 0, 19, 0, 7);
        x.fill();
        for (let i = 0; i < 8; i++) {
          const a = i * 0.785;
          x.beginPath();
          x.moveTo(Math.cos(a) * 28, Math.sin(a) * 28);
          x.lineTo(Math.cos(a) * 38, Math.sin(a) * 38);
          x.stroke();
        }
      } else if (k == 'hat') {
        x.fillRect(-22, -34, 44, 46);
        x.fillRect(-40, 10, 80, 12);
        x.fillStyle = b;
        x.fillRect(-22, -4, 44, 9);
      } else if (k == 'bolt') {
        x.moveTo(12, -42);
        x.lineTo(-24, 8);
        x.lineTo(-3, 8);
        x.lineTo(-12, 42);
        x.lineTo(25, -10);
        x.lineTo(4, -10);
        x.fill();
      } else if (k == 'cone') {
        x.moveTo(-21, 2);
        x.lineTo(21, 2);
        x.lineTo(0, 44);
        x.fill();
        x.beginPath();
        x.arc(0, -13, 23, 0, 7);
        x.fill();
      }
    };
    const paint = () => {
      A.forEach(([n, b, f, k], i) => {
        const X = (i % 2) * CW,
          Y = (i >> 1) * RH;
        x.save();
        x.beginPath();
        x.rect(X, Y, CW, RH);
        x.clip();
        x.fillStyle = b;
        x.fillRect(X, Y, CW, RH);
        x.globalAlpha = 0.13;
        x.fillStyle = f;
        x.beginPath();
        x.moveTo(X + CW - 250, Y);
        x.lineTo(X + CW, Y);
        x.lineTo(X + CW, Y + RH);
        x.lineTo(X + CW - 320, Y + RH);
        x.fill();
        x.globalAlpha = 1;
        x.font = '700 72px DG,system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif';
        x.textBaseline = 'middle';
        const w = Math.min(x.measureText(n).width, CW - 210),
          L = X + (CW - w - 112) / 2;
        x.save();
        x.translate(L + 44, Y + RH / 2);
        icon(k, f, b);
        x.restore();
        x.fillStyle = f;
        x.fillText(n, L + 112, Y + RH / 2 + 5, CW - 210);
        // where pucks and sticks have hit
        x.lineCap = 'round';
        for (let k = 0; k < 9; k++) {
          const q = (k * 0.618 + i * 0.37) % 1,
            d = (k * 0.377 + i * 0.21) % 1;
          x.strokeStyle = `rgba(20,28,36,${0.1 + d * 0.16})`;
          x.lineWidth = 3 + d * 6;
          x.beginPath();
          x.moveTo(X + 20 + q * (CW - 60), Y + RH * (0.3 + 0.66 * d));
          x.lineTo(X + 34 + q * (CW - 60) + d * 34, Y + RH * (0.3 + 0.66 * d) - 6 + q * 12);
          x.stroke();
        }
        x.restore();
      });
      t.needsUpdate = true;
    };
    paint();
    // walk the boards from the middle of the end wall outward
    const D = [0];
    path.forEach((p, i) => {
      if (i) D.push(D[i - 1] + Math.hypot(p[0] - path[i - 1][0], p[1] - path[i - 1][1]));
    });
    let mid = 0;
    path.forEach((p, i) => {
      if (p[1] == -3.35 && p[0] < 0) mid = D[i] - p[0];
    });
    const at = (d) => {
      let i = 1;
      while (i < D.length - 1 && D[i] < d) i++;
      const k = clamp((d - D[i - 1]) / (D[i] - D[i - 1] || 1), 0, 1),
        a = path[i - 1],
        b = path[i];
      return a.map((v, j) => mix(v, b[j], k));
    };
    const P = [],
      U = [],
      K = [],
      I = [],
      step = 3.05,
      wide = 2.85;
    for (let n = Math.ceil((0.8 - mid) / step); ; n++) {
      const c = mid + n * step;
      if (c + wide / 2 > D[D.length - 1] - 0.3) break;
      const a = ((n % 16) + 16) % 16,
        u0 = (a % 2) / 2,
        v1 = 1 - (a >> 1) / 8;
      for (let j = 0; j <= 6; j++) {
        const p = at(c + (j / 6 - 0.5) * wide),
          o = -0.022,
          k = 0.5 + 0.5 * Math.exp(-(p[0] * p[0] + (p[1] + 3) ** 2) / 90),
          e = P.length / 3;
        for (const [y, v] of [
          [0.27, v1 - 0.125 + 0.002],
          [0.985, v1 - 0.002],
        ]) {
          P.push(p[0] + p[2] * o, y, p[1] + p[3] * o);
          U.push(u0 + 0.001 + (j / 6) * 0.498, v);
          K.push(k, k, k * 1.05);
        }
        if (j) I.push(e - 2, e, e - 1, e, e + 1, e - 1);
      }
    }
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.Float32BufferAttribute(P, 3));
    g.setAttribute('uv', new T.Float32BufferAttribute(U, 2));
    g.setAttribute('color', new T.Float32BufferAttribute(K, 3));
    g.setIndex(I);
    const m = new T.Mesh(g, new T.MeshBasicMaterial({ map: t, vertexColors: true, side: T.DoubleSide }));
    m.frustumCulled = false;
    world.add(m);
  }
  // roof lights: real fittings hung from the roof (they were bare white rectangles floating in the dark). One mesh for the lot.
  // Present-day: bars of round LED floods on drop rods. Old barn (ROOF 1): enamel dish shades on cords, a warm bulb under each
  const ROOF = 0;
  await breathe();
  {
    const p = new Part(),
      rod = (x, y, z, r, c) => p.add(new T.CylinderGeometry(r, r, 17 - y, 5), c, [x, (17 + y) / 2, z]);
    if (ROOF)
      for (const z of [-7.2, -2.5])
        for (let x = -10; x <= 10.1; x += 4) {
          const y = z < -5 ? 8.9 : 9.5;
          rod(x, y, z, 0.018, '#1a120b');
          p.add(new T.ConeGeometry(0.62, 0.34, 28, 1, true), '#23382c', [x, y, z]); // the dish, dark green enamel
          p.add(new T.CylinderGeometry(0.1, 0.16, 0.2, 8), '#1a120b', [x, y + 0.24, z]); // its cap
          // the lit inside of the dish, seen from below: in three steps from the dark rim to the bright middle (one hard edge of bright on dark showed as a staircase)
          p.add(new T.CircleGeometry(0.6, 28), '#6b5a34', [x, y - 0.158, z], [Math.PI / 2, 0, 0]);
          p.add(new T.CircleGeometry(0.53, 28), '#b8964f', [x, y - 0.16, z], [Math.PI / 2, 0, 0]);
          p.add(new T.CircleGeometry(0.44, 28), '#f1c873', [x, y - 0.162, z], [Math.PI / 2, 0, 0]);
          p.add(new T.SphereGeometry(0.15, 14, 8), '#fff3cf', [x, y - 0.2, z]); // the bulb
        }
    else
      for (const [z, y, xs] of [
        [-7.6, 11.1, [-11, -6.6, -2.2, 2.2, 6.6, 11]],
        [-1.5, 11.6, [-8.8, -4.4, 0, 4.4, 8.8]],
      ]) {
        // each row hangs from one beam on three rods (a pair of rods to every bar made a thicket of thin lines against the roof)
        const w = xs[xs.length - 1] + 1.4;
        p.add(new T.BoxGeometry(2 * w, 0.12, 0.12), '#22303d', [0, y + 0.52, z]);
        for (const x of [-w * 0.72, 0, w * 0.72]) rod(x, y + 0.52, z, 0.03, '#22303d');
        for (const x of xs) {
          const t = -0.62, // tipped toward the ice: the lamps look down the rink, so from the ice and from the seats you see their round faces, not the edge of a box
            ct = Math.cos(t),
            st = Math.sin(t);
          for (const k of [-0.8, 0.8]) p.add(new T.BoxGeometry(0.05, 0.5, 0.05), '#22303d', [x + k, y + 0.27, z]);
          p.add(new T.BoxGeometry(2.5, 0.2, 0.72), '#1c2a37', [x, y, z], [t, 0, 0]);
          // the lit edge of the fitting: a broad soft-coloured lip along its lower side, which shows from in front and from above. Nothing lit here is thinner than a
          // hand's width, and nothing is pure white on the dark roof: the thin bright strips and small lenses it had twinkled as the opening camera moved
          p.add(new T.BoxGeometry(2.5, 0.16, 0.1), '#2b3c4c', [x, y - 0.33 * st - 0.03 * ct, z + 0.33 * ct - 0.03 * st], [t, 0, 0]); // (a dark hood now; it was a lit strip, which read as a white rectangle)
          for (let i = -1.5; i <= 1.5; i++) {
            const lx = x + i * 0.6,
              ly = y - 0.105 * ct,
              lz = z - 0.105 * st;
            // each lamp in three steps from its dark rim to the bright middle (one hard edge of bright on dark shows as a staircase)
            p.add(new T.CircleGeometry(0.28, 16), '#566c80', [lx, ly, lz], [Math.PI / 2 + t, 0, 0]); // the lens ring
            p.add(new T.CircleGeometry(0.24, 16), '#a9bccb', [lx, ly - 0.004 * ct, lz - 0.004 * st], [Math.PI / 2 + t, 0, 0]);
            p.add(new T.CircleGeometry(0.19, 16), '#e9eff3', [lx, ly - 0.008 * ct, lz - 0.008 * st], [Math.PI / 2 + t, 0, 0]); // the lit lens
          }
        }
      }
    // The roof itself (it was one flat dark colour). Present-day: a flat deck in panels on steel trusses that span the rink, purlins along it, a ring beam where the
    // wall meets it and banners hung from that. Old barn: a pitched board ceiling on timber trusses (tie beam, rafters, king post, struts).
    // The light falls off up into it and away from the ice. Thick, low-contrast shapes only: nothing thin or bright up here. All of it goes into the same one mesh.
    {
      const k = new T.Color(),
        tone = (c, x, z, q = 1) => '#' + k.set(c).multiplyScalar(q * (0.42 + 0.78 * Math.exp(-(x * x) / 240 - ((z - 3) * (z - 3)) / 520))).getHexString(),
        top = (x) => (ROOF ? 18.2 - Math.abs(x) * 0.2 : 15.4), // how high the ceiling is there
        ZS = [-11.5, -4.5, 2.5, 9.5, 16.5, 23.5, 30.5];
      // the deck, in panels between the trusses (each a shade of its own, lighter over the ice)
      for (let i = 0; i < ZS.length; i++)
        for (let j = -4; j < 4; j++) {
          const x = (j + 0.5) * 5.9,
            z = ZS[i] + 3.5,
            g = new T.PlaneGeometry(5.9, 7).rotateX(Math.PI / 2);
          if (ROOF) g.rotateZ(j < 0 ? 0.197 : -0.197);
          p.add(g, tone(ROOF ? '#3a2819' : '#152231', x, z, 1 + 0.07 * Math.sin(i * 2.3 + j * 1.7)), [x, top(x), z]);
        }
      for (const z of ZS) {
        const c = ROOF ? '#4b3520' : '#263748',
          w = ROOF ? '#3d2a18' : '#1e2e3e';
        if (ROOF) {
          p.add(new T.BoxGeometry(46, 0.42, 0.34), tone(c, 0, z), [0, 13.5, z]); // the tie beam
          for (const s of [-1, 1]) {
            p.add(new T.BoxGeometry(23.6, 0.42, 0.34), tone(c, 11 * s, z, 0.9), [11.5 * s, 15.75, z], [0, 0, -0.197 * s]); // a rafter
            p.add(new T.BoxGeometry(0.3, 2.3, 0.3), tone(w, 11 * s, z), [11 * s, 14.75, z]); // a post
            p.add(new T.BoxGeometry(6.4, 0.3, 0.3), tone(w, 6 * s, z, 0.9), [5.6 * s, 15.1, z], [0, 0, 0.5 * s]); // a strut from the foot of the king post
          }
          p.add(new T.BoxGeometry(0.36, 4.3, 0.34), tone(c, 0, z), [0, 15.75, z]); // the king post
        } else {
          p.add(new T.BoxGeometry(46, 0.32, 0.3), tone(c, 0, z), [0, 13.5, z]); // bottom chord
          p.add(new T.BoxGeometry(46, 0.3, 0.3), tone(w, 0, z, 0.85), [0, 15.15, z]); // top chord
          for (let j = -6; j < 6; j++) {
            const x = (j + 0.5) * 3.6;
            p.add(new T.BoxGeometry(3.95, 0.22, 0.16), tone(w, x, z, 0.92), [x, 14.32, z], [0, 0, (j & 1 ? 1 : -1) * 0.43]); // the web, zigzag
          }
        }
      }
      for (let j = -3; j <= 3; j++) {
        const x = j * 5.9;
        if (j) p.add(new T.BoxGeometry(0.3, 0.3, 50), tone(ROOF ? '#3f2c1a' : '#1f3042', x, 8, 1.1), [x, top(x) - 0.17, 11]); // purlins, the length of the building
      }
      // banners from the ring beam, round the end: a field, a band, a pale foot (no lettering: they are too far to read)
      path.forEach(([x, z, a, b], i) => {
        if (i < 24 || i > 52 || i % 4 != 2 || Math.abs(x) < 4) return;
        const X = x + a * 8.75,
          Z = z + b * 8.75,
          ry = Math.atan2(-a, -b),
          q = i % 8 == 2,
          put = (h, y, c) => p.add(new T.PlaneGeometry(1.5, h), tone(c, X * 0.5, Z, 0.55), [X, y, Z], [0, ry, 0]);
        put(1.5, 13.25, ROOF ? (q ? '#2f5d48' : '#7c2a22') : q ? '#2a5bd7' : '#14306e');
        put(0.34, 12.33, ROOF ? '#d9c79c' : '#ffb02e');
        put(0.7, 11.81, ROOF ? (q ? '#2f5d48' : '#7c2a22') : q ? '#2a5bd7' : '#14306e');
        // an emblem on the field (a pale roundel with a dark heart) and two bars where the year and the title would be: shapes only, they are too far to read
        const e = (g, y, c, k) => p.add(g, tone(c, X * 0.5, Z, 0.55), [X - a * 0.03 * k, y, Z - b * 0.03 * k], [0, ry, 0]),
          pale = ROOF ? '#e6d6ab' : '#f2f5fa';
        e(new T.CircleGeometry(0.34, 14), 13.28, pale, 1);
        e(new T.CircleGeometry(0.22, 14), 13.28, ROOF ? (q ? '#7c2a22' : '#2f5d48') : q ? '#14306e' : '#ffb02e', 2);
        e(new T.PlaneGeometry(0.9, 0.1), 12.8, pale, 1);
        e(new T.PlaneGeometry(0.56, 0.07), 12.65, pale, 1);
        e(new T.PlaneGeometry(0.8, 0.1), 11.86, pale, 1);
      });
    }
    // the ring beam where the wall meets the roof
    stands.add(strip(13.9, 14.7, 9.5, 9.35, flat(ROOF ? '#4a3521' : '#2a3d52')), strip(14.7, 14.7, 9.35, 9.0, flat(ROOF ? '#2a1d12' : '#16222f')));
    const o = p.build(false, new T.MeshBasicMaterial({ vertexColors: true, side: T.DoubleSide }));
    o.children[0].castShadow = false;
    stands.add(o.children[0]); // straight into the stands, so it is joined with the building's other painted surfaces (see merge)
  }
  function lights(t, goal, since) {
    LU.uT.value = t;
    LU.uWarm.value = LIT ? 0 : goal / 0.8; // the old barn, which has no goal light: after a goal the house lights come up warm over the crowd and the ice, and ease back ("we can do Vintage goal swell")
    LU.uFl.value = LIT ? goal : 0; // the crowd's little lights come up after a goal (the old barn's flashbulbs were tried for this and not chosen)
    LU.uGoal.value = LIT ? goal : 0; // the red of the goal light on the ice and on everyone: only where there is a goal light (the old barn has none)
  }
  // ---------- net ----------
  const net = new T.Group();
  await breathe();
  world.add(net);
  await breathe();
  {
    const p = new Part(),
      r = 0.034;
    p.add(cyl(r, r, 1.22), RED, [-0.945, 0.61, 0])
      .add(cyl(r, r, 1.22), RED, [0.945, 0.61, 0])
      .add(cyl(r, r, 1.96), RED, [0, 1.22, 0], [0, 0, Math.PI / 2]);
    p.add(
      tube(
        [
          [-0.945, 0.03, 0],
          [-1.05, 0.03, -0.5],
          [-0.7, 0.03, -1.02],
          [0, 0.03, -1.1],
          [0.7, 0.03, -1.02],
          [1.05, 0.03, -0.5],
          [0.945, 0.03, 0],
        ],
        0.026,
        40,
      ),
      CREAM,
    );
    p.add(
      tube(
        [
          [-0.945, 1.22, 0],
          [-0.85, 1.21, -0.3],
          [-0.5, 1.2, -0.52],
          [0, 1.2, -0.56],
          [0.5, 1.2, -0.52],
          [0.85, 1.21, -0.3],
          [0.945, 1.22, 0],
        ],
        0.02,
        32,
      ),
      RED,
    );
    p.add(
      tube(
        [
          [0, 1.2, -0.56],
          [0, 0.7, -0.62],
          [0, 0.05, -1.1],
        ],
        0.022,
      ),
      RED,
    );
    const o = p.build();
    o.children[0].castShadow = true;
    net.add(o);
  }
  // The goalie's water bottle, lying on top of the net in the corner by the crossbar. Put a goal in high on that side and it pops off; it is back for the next shot.
  const bottle = (() => {
    const p = new Part(),
      G1 = '#43b02a',
      G2 = '#1e7a22',
      OR = '#ff7a1a',
      R = 0.047;
    // built standing up: foot, body, a grip waist, a pale band, shoulder, big cap and pull spout
    p.add(cyl(R, R * 0.9, 0.012), G2, [0, 0.006, 0])
      .add(cyl(R, R, 0.085), G1, [0, 0.054, 0])
      .add(cyl(R * 0.86, R, 0.014), G1, [0, 0.103, 0])
      .add(cyl(R * 0.86, R * 0.86, 0.05), G2, [0, 0.135, 0])
      .add(cyl(R, R * 0.86, 0.014), G1, [0, 0.167, 0])
      .add(cyl(R, R, 0.022), '#f4f8fb', [0, 0.185, 0])
      .add(cyl(R, R, 0.03), G1, [0, 0.211, 0])
      .add(cyl(R * 0.7, R, 0.026), G1, [0, 0.239, 0])
      .add(cyl(R * 0.74, R * 0.74, 0.034), OR, [0, 0.268, 0])
      .add(cyl(R * 0.3, R * 0.42, 0.016), OR, [0, 0.293, 0])
      .add(cyl(R * 0.24, R * 0.28, 0.022), '#f4f8fb', [0, 0.311, 0]);
    for (let i = 0; i < 4; i++) p.add(cyl(R * 0.885, R * 0.885, 0.005), G1, [0, 0.118 + i * 0.011, 0]); // ribs on the grip
    const o = p.build();
    o.children[0].castShadow = true;
    o.home = V(-0.38, 1.222 + R * 1.02, -0.15);
    o.v = V(0, 0, 0);
    o.w = V(0, 0, 0);
    o.q = new T.Quaternion();
    o.scale.setScalar(1.02);
    o.live = 0; // 0 lying on the net, 1 in the air, 3 settling on the ice, 2 at rest there
    o.lie = (y, h) => o.rotation.set(0, y * h, (h * Math.PI) / 2); // on its side, cap toward the post
    o.position.copy(o.home);
    o.lie(0.12, 1);
    net.add(o);
    return o;
  })();
  // it sits on your shooting side: left for a left shot, right for a right shot
  function seatBottle() {
    bottle.live = 0;
    bottle.home.x = -0.38 * S.hand;
    bottle.position.copy(bottle.home);
    bottle.lie(0.12, S.hand);
  }
  function popBottle(nx) {
    if (bottle.live) return;
    const k = (S.t * 7.3) % 1,
      q = onTable(bottle.home.x, bottle.home.y, bottle.home.z);
    bottle.live = 1;
    SND && SND('pop');
    bottle.v.set(-0.4 * S.hand + (bottle.home.x - nx) * 1.2, 3.5 + k, -1.3 - k * 0.5);
    bottle.w.set(5 + k * 3, 2 * k, (-8 - 4 * k) * S.hand);
    spray(q.x, q.y, q.z, 0, 2.4, -0.6, 9, 0.8); // a squirt of water as it goes
  }
  function flyBottle(dt) {
    const b = bottle,
      p = b.position,
      R = 0.05;
    b.v.y -= 9.8 * dt;
    p.addScaledVector(b.v, dt);
    p.z = Math.max(p.z, -2.6);
    if (p.y < R) {
      p.y = R;
      if (b.v.y < -0.7) b.v.set(b.v.x * 0.6, b.v.y * -0.35, b.v.z * 0.6);
      else b.v.y = 0;
      if (b.live == 1) {
        // first touch: from here it falls flat the nearest way, no snap at the end
        const a = V(0, 1, 0).applyQuaternion(b.quaternion);
        a.y = 0;
        if (a.lengthSq() < 1e-4) a.set(1, 0, 0);
        b.q.setFromUnitVectors(V(0, 1, 0), a.normalize());
        b.live = 3;
        SND && SND('clat');
      }
    }
    if (b.live == 1) {
      b.rotation.x += b.w.x * dt;
      b.rotation.y += b.w.y * dt;
      b.rotation.z += b.w.z * dt;
    } else {
      const k = Math.exp(-dt * 2.6);
      b.quaternion.slerp(b.q, 1 - Math.exp(-dt * 8));
      b.v.x *= k;
      b.v.z *= k;
      if (b.v.y == 0 && Math.abs(b.v.x) + Math.abs(b.v.z) < 0.04 && b.quaternion.angleTo(b.q) < 0.01) b.live = 2; // at rest
    }
  }
  await breathe();
  const netTop = (t) => {
      const a = t * Math.PI;
      return [-0.93 * Math.cos(a), 1.2, -0.56 * Math.pow(Math.sin(a), 0.6)];
    },
    netBot = (t) => {
      const a = t * Math.PI;
      return [-1.0 * Math.cos(a), 0.04, -1.1 * Math.pow(Math.sin(a), 0.6)];
    };
  await breathe();
  const NU = 40,
    NV = 15,
    netBase = [],
    netUV = [],
    netIdx = [],
    cell = (a, w) => netIdx.push(a, a + 1, a + w, a + 1, a + w + 1, a + w); // one square of the mesh
  for (let v = 0; v <= NV; v++)
    for (let u = 0; u <= NU; u++) {
      const a = netTop(u / NU),
        b = netBot(u / NU),
        t = v / NV,
        s = Math.sin(t * 3.14) * 0.07;
      netBase.push(mix(a[0], b[0], t), mix(a[1], b[1], t), mix(a[2], b[2], t) + s * (u > 4 && u < NU - 4 ? 1 : 0));
      netUV.push(u, v);
      if (u < NU && v < NV) cell(v * (NU + 1) + u, NU + 1);
    }
  {
    const o = netBase.length / 3;
    for (let i = 1; i < 8; i++)
      for (let u = 0; u <= NU; u++) {
        const a = netTop(u / NU);
        netBase.push(a[0], 1.21, (a[2] * i) / 8);
        netUV.push(u, i);
      }
    for (let i = 0; i < 7; i++)
      for (let u = 0; u <= NU; u++) {
        const k = o + i * (NU + 1) + u;
        if (u < NU && i < 6) cell(k, NU + 1);
      }
  }
  await breathe();
  const netG = new T.BufferGeometry();
  await breathe();
  netG.setAttribute('position', new T.Float32BufferAttribute(netBase.slice(), 3));
  await breathe();
  netG.setAttribute('uv', new T.Float32BufferAttribute(netUV, 2));
  await breathe();
  netG.setIndex(netIdx);
  await breathe();
  {
    // knotted cord as a picture that softens with distance: one-pixel lines sparkled as you skated in
    const t = canvasTex(256, 256, (x, W) => {
      const q = W / 4;
      x.fillStyle = '#000';
      x.fillRect(0, 0, W, W);
      x.strokeStyle = x.fillStyle = '#fff';
      x.lineWidth = q * 0.1;
      for (let i = 0; i <= 4; i++) {
        x.beginPath();
        x.moveTo(i * q, 0);
        x.lineTo(i * q, W);
        x.moveTo(0, i * q);
        x.lineTo(W, i * q);
        x.stroke();
        for (let j = 0; j <= 4; j++) {
          x.beginPath();
          x.arc(i * q, j * q, q * 0.095, 0, 7);
          x.fill();
        }
      }
    });
    t.colorSpace = T.NoColorSpace;
    t.wrapS = t.wrapT = T.RepeatWrapping;
    t.repeat.set(0.25, 0.25);
    net.add(new T.Mesh(netG, new T.MeshBasicMaterial({ color: '#ffffff', alphaMap: t, transparent: true, opacity: 0.95, depthWrite: false, side: T.DoubleSide })));
  }
  function bulge(x, y, a) {
    const p = netG.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const d = Math.hypot(netBase[i * 3] - x, netBase[i * 3 + 1] - y);
      p.setZ(i, netBase[i * 3 + 2] - a * Math.exp(-d * d * 9) * (netBase[i * 3 + 2] < -0.25 ? 1 : 0));
    }
    p.needsUpdate = true;
  }
  // goal lamp
  const lampM = new T.MeshBasicMaterial({ color: '#6b161b' }),
    lampOn = new T.Color('#ff6450'),
    lampOff = new T.Color('#6b161b'); // (ready made: a colour given by name is read letter by letter each time)
  // The goal lamp (present-day rink only): a proper beacon up on a post just behind the glass, straight behind the net, its top near the top of the glass.
  // A stepped black foot, a bright collar, a ribbed red lens with a glint on it, a cap. The lens is one painted ball: lit or not is only its colour.
  const LAMPY = 2.5,
    LAMPK = 0.6; // its size: 1 was a lens the size of a fan's head and shoulders, which was too big
  if (LIT) {
    const q = new Part(),
      H = '#0f1822',
      Z = -3.62,
      Y = LAMPY;
    q.add(cyl(0.028, 0.028, Y - 1.1), '#1a2633', [0, (Y + 1.1) / 2, Z]); // the post, up from the top of the boards
    q.add(new T.BoxGeometry(0.3, 0.05, 0.2), '#1a2633', [0, 1.16, Z]);
    const K = LAMPK;
    // a slim domed beacon: a small black foot, a bright collar, a gasket, and a tall glass dome with the reflector showing inside it
    q.add(cyl(0.1 * K, 0.17 * K, 0.07 * K), H, [0, Y + 0.035 * K, Z]);
    q.add(cyl(0.215 * K, 0.215 * K, 0.05 * K), '#c9d6e2', [0, Y + 0.095 * K, Z]);
    q.add(cyl(0.19 * K, 0.2 * K, 0.025 * K), H, [0, Y + 0.132 * K, Z]);
    const o = q.build(false);
    o.children[0].castShadow = false;
    world.add(o);
    lampM.map = canvasTex(64, 64, (x) => {
      // the glass, unrolled: left to right is round the dome, bottom to top is foot to crown. Darker at the rim and toward the crown (depth),
      // the reflector inside as a bright upright with its shaded side beside it, a soft glint
      const g = x.createLinearGradient(0, 0, 0, 64);
      g.addColorStop(0, '#8a8a8a');
      g.addColorStop(0.3, '#e2e2e2');
      g.addColorStop(0.8, '#bdbdbd');
      g.addColorStop(1, '#6a6a6a');
      x.fillStyle = g;
      x.fillRect(0, 0, 64, 64);
      for (const [cx, w, c] of [
        [32, 26, 'rgba(0,0,0,.4)'],
        [31, 11, 'rgba(255,255,255,1)'],
      ]) {
        const r = x.createLinearGradient(cx - w / 2, 0, cx + w / 2, 0);
        r.addColorStop(0, 'rgba(0,0,0,0)');
        r.addColorStop(0.5, c);
        r.addColorStop(1, 'rgba(0,0,0,0)');
        x.fillStyle = r;
        x.fillRect(cx - w / 2, 14, w, 40);
      }
      x.save();
      x.translate(22, 30);
      x.scale(0.3, 1.7);
      const k = x.createRadialGradient(0, 0, 0, 0, 0, 10);
      k.addColorStop(0, 'rgba(255,255,255,.9)');
      k.addColorStop(1, 'rgba(255,255,255,0)');
      x.fillStyle = k;
      x.fillRect(-10, -10, 20, 20);
      x.restore();
    });
    const l = new T.Mesh(
      new T.LatheGeometry(
        [
          [0.172, 0],
          [0.178, 0.06],
          [0.176, 0.24],
          [0.16, 0.33],
          [0.125, 0.4],
          [0.07, 0.445],
          [0.001, 0.46],
        ].map(([r, y]) => new T.Vector2(r, y)),
        20,
      ),
      lampM,
    );
    l.position.set(0, Y + 0.14 * K, Z);
    l.scale.setScalar(K);
    l.rotation.y = 3.1416; // the reflector toward the ice
    world.add(l);
  }
  await breathe();
  const glow = new T.Mesh(
    new T.PlaneGeometry(7, 7),
    new T.MeshBasicMaterial({
      map: canvasTex(128, 128, (x) => {
        // a small hot core over the lens, then a wide soft red halo on the glass
        const g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
        g.addColorStop(0, '#ffd2b0cc');
        g.addColorStop(0.025, '#ff7a5c88');
        g.addColorStop(0.08, '#ff4a3c70');
        g.addColorStop(0.3, '#ff403840');
        g.addColorStop(1, '#ff403800');
        x.fillStyle = g;
        x.fillRect(0, 0, 128, 128);
      }),
      transparent: true,
      opacity: 0,
      depthWrite: false,
      blending: T.AdditiveBlending,
    }),
  );
  await breathe();
  glow.position.set(0, LAMPY + 0.3 * LAMPK, -3.3);
  await breathe();
  glow.renderOrder = 6;
  await breathe();
  if (LIT) world.add(glow);

  // Meshes sculpted outside the page (gloves.js, legs.js, goalie.js)
  function sculpted(d) {
    const b = (t, A) => {
        const q = atob(t),
          u = new Uint8Array(q.length);
        for (let i = 0; i < q.length; i++) u[i] = q.charCodeAt(i);
        return new A(u.buffer);
      },
      g = new T.BufferGeometry(),
      c = b(d.c, Uint8Array),
      k = new T.Color(),
      C = new Float32Array(c.length);
    for (let i = 0; i < c.length; i += 3) {
      k.setRGB(c[i] / 255, c[i + 1] / 255, c[i + 2] / 255, T.SRGBColorSpace);
      C.set([k.r, k.g, k.b], i);
    }
    g.setAttribute(
      'position',
      new T.BufferAttribute(
        Float32Array.from(b(d.p, Int16Array), (v) => v / d.s),
        3,
      ),
    );
    g.setAttribute(
      'normal',
      new T.BufferAttribute(
        Float32Array.from(b(d.n, Int8Array), (v) => v / 127),
        3,
      ),
    );
    g.setAttribute('color', new T.BufferAttribute(C, 3));
    g.setIndex(new T.BufferAttribute(b(d.i, Uint16Array), 1));
    return g;
  }
  function inked(g, mat = toon, line = ink) {
    const G = new T.Group(),
      m = new T.Mesh(g, mat),
      k = new T.Mesh(g, line);
    k.layers.set(1);
    m.castShadow = true;
    m.frustumCulled = k.frustumCulled = false;
    G.add(m, k);
    return G;
  }
  // Stiff parts in the same paint are drawn as one mesh, which saves the phone a draw for each of them in every pass: each point knows which part it is on,
  // and where the parts are goes over as one list. The parts themselves stay in place on a layer nobody looks at, for finding places and for what the puck hits.
  const UNSEEN = 5,
    MOST = 9, // parts in one mesh. The list is always this long, so jointed meshes can share their shaders
    BONE = `mat4 bm=uB[int(aB+.5)];`,
    TURN = `{mat3 b=mat3(bm);objectNormal=b*(objectNormal/vec3(dot(b[0],b[0]),dot(b[1],b[1]),dot(b[2],b[2])));}`,
    MOVE = `transformed=(bm*vec4(transformed,1.)).xyz;`,
    bony = (m, at) => {
      const head = `attribute float aB;uniform mat4 uB[${MOST}];\n`,
        c = m.clone();
      if (m.isShaderMaterial) {
        Object.assign(c.uniforms, m.uniforms, { uB: at });
        c.vertexShader = head + m.vertexShader.replace('objectNormal=normal;', 'objectNormal=normal;' + BONE + TURN + MOVE);
      }
      const was = m.onBeforeCompile,
        key = m.customProgramCacheKey();
      c.onBeforeCompile = (q) => {
        was.call(m, q);
        if (m.isShaderMaterial) return;
        q.uniforms.uB = at;
        q.vertexShader =
          head +
          (m.isMeshDepthMaterial
            ? q.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n' + BONE + MOVE)
            : q.vertexShader.replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\n' + BONE + TURN).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + MOVE));
      };
      c.customProgramCacheKey = () => key + '/joint';
      return c;
    },
    jm = new T.Matrix4();
  // L: [mesh, the thing that carries it, whether that turns it into its mirror image]. to: the group they all live under
  function joint(L, to) {
    const on = [...new Set(L.map((l) => l[1]))],
      at = { value: new Float32Array(MOST * 16) },
      A = { position: [], normal: [], color: [], aW: [], aB: [] },
      I = [],
      g = new T.BufferGeometry(),
      { material } = L[0][0],
      line = L[0][0].parent.children[1].material;
    g.keep = []; // points of parts that are plain enough already, see thin()
    g.hold = []; // points slim() may not take: 1 in the picture, 2 in the ink line too
    for (const [m, node, back] of L) {
      const q = m.geometry.clone(),
        o = A.aB.length,
        i = q.index.array;
      jm.identity();
      for (let p = m; p !== node; p = p.parent) {
        p.updateMatrix();
        jm.premultiply(p.matrix);
      }
      if (!m.thin) q.applyMatrix4(jm); // (this makes all normals the same length, and with it every ink line as thick: his cage's wires keep their own)
      const flip = jm.determinant() < 0 != !!back; // a left pad is a right pad seen in a mirror
      for (let k = 0; k < i.length; k += 3) I.push(o + i[k], o + i[k + (flip ? 2 : 1)], o + i[k + (flip ? 1 : 2)]);
      for (const k of ['position', 'normal', 'color', 'aW']) for (const v of q.attributes[k]?.array || []) A[k].push(v);
      for (let k = q.attributes.position.count; k--; g.keep.push(i.length < 7500)) A.aB.push(on.indexOf(node));
      g.hold.push(...(m.hold || Array(q.attributes.position.count).fill(0)));
      m.layers.set(UNSEEN);
      m.material = toon;
      m.castShadow = false;
      m.parent.remove(m.parent.children[1]);
    }
    for (const k in A) if (A[k].length) g.setAttribute(k, new T.Float32BufferAttribute(A[k], k[0] == 'a' ? 1 : 3));
    g.setIndex(I);
    const o = inked(g, bony(material, at), bony(line, at));
    o.children[1].at = at;
    o.children[0].customDepthMaterial = bony(new T.MeshDepthMaterial({ depthPacking: T.RGBADepthPacking }), at);
    o.pose = () => {
      for (let i = 0; i < on.length; i++) {
        const n = on[i];
        if (n.matrixAutoUpdate) n.updateMatrix();
        jm.copy(n.matrix);
        for (let p = n.parent; p !== to; p = p.parent) jm.premultiply(p.matrix);
        jm.toArray(at.value, i * 16);
      }
    };
    to.add(o);
    return o;
  }
  // Two sleeves in one mesh. Each half is still worked out on its own, straight into its share of the numbers.
  function pair(a, b, to) {
    const g = new T.BufferGeometry(),
      n = a.g.attributes.position.count,
      I = a.g.index.array;
    for (const k in a.g.attributes) {
      const p = a.g.attributes[k],
        q = b.g.attributes[k],
        all = new Float32Array(p.array.length * 2);
      all.set(p.array);
      all.set(q.array, p.array.length);
      g.setAttribute(k, new T.BufferAttribute(all, p.itemSize).setUsage(p.usage));
      if (p.usage == T.DynamicDrawUsage)
        [a, b].forEach((o, i) => o.g.setAttribute(k, new T.BufferAttribute(all.subarray(i * p.array.length, (i + 1) * p.array.length), p.itemSize).setUsage(p.usage)));
    }
    g.setIndex([...I, ...[...I].map((i) => i + n)]);
    const o = inked(g, a.children[0].material, a.children[1].material);
    for (const s of [a, b]) {
      s.all = g.attributes;
      s.children[0].layers.set(UNSEEN);
      s.children[0].castShadow = false;
      s.remove(s.children[1]);
    }
    to.add(o);
    return o;
  }
  // A tube re-skinned every frame. cuts: [end, colour] along 0..1; rings double at colour edges so they stay crisp.
  function tube2(cuts, M, per, mat, line) {
    const ST = [],
      K = [];
    let q = 0;
    for (const [c, k] of cuts) {
      const n = Math.max(1, Math.round((c - q) * per));
      for (let i = 0; i <= n; i++) {
        ST.push(mix(q, c, i / n));
        K.push(k);
      }
      q = c;
    }
    const g = new T.BufferGeometry(),
      I = [],
      C = [],
      k = new T.Color(),
      R = ST.length;
    for (let i = 0; i < R; i++) {
      k.set(K[i]);
      for (let j = 0; j < M; j++) {
        C.push(k.r, k.g, k.b);
        if (i < R - 1 && ST[i] !== ST[i + 1]) {
          const a = i * M + j,
            b = i * M + ((j + 1) % M);
          I.push(a, b, a + M, b, b + M, a + M);
        }
      }
    }
    for (let j = 1; j < M - 1; j++) {
      I.push(0, j + 1, j);
      const o = (R - 1) * M;
      I.push(o, o + j, o + j + 1);
    }
    for (const k of ['position', 'normal']) g.setAttribute(k, new T.BufferAttribute(new Float32Array(R * M * 3), 3).setUsage(T.DynamicDrawUsage));
    g.setAttribute('color', new T.Float32BufferAttribute(C, 3));
    {
      const U = [];
      for (let i = 0; i < R; i++) for (let j = 0; j < M; j++) U.push(ST[i], 1 - Math.abs(2 * ((j / M + 0.25) % 1) - 1));
      g.setAttribute('uv', new T.Float32BufferAttribute(U, 2));
    }
    g.setIndex(I);
    const o = inked(g, mat, line);
    const p = g.attributes.position.array;
    let at = 0;
    const put = (j, x, y, z) => {
      const a = (at + j) * 3;
      p[a] = x;
      p[a + 1] = y;
      p[a + 2] = z;
    };
    o.shape = (ring) => {
      for (let i = 0; i < R; i++) {
        at = i * M;
        ring(ST[i], i, put, M);
      }
      gridN(p, g.attributes.normal.array, R, M, ST, true);
      g.attributes.position.needsUpdate = g.attributes.normal.needsUpdate = true;
    };
    return o;
  }
  // normals straight from the ring grid: a fraction of the work of the general routine
  function gridN(p, n, R, M, ST, cap) {
    for (let i = 0; i < R; i++) {
      let a = i - 1,
        b = i + 1;
      if (b < R && ST[i] === ST[b]) b++;
      if (a >= 0 && ST[i] === ST[a]) a--;
      a = Math.max(0, a);
      b = Math.min(R - 1, b);
      const e = cap ? (i == 0 ? -1 : i == R - 1 ? 1 : 0) : 0,
        I = i * M * 3,
        W = (M - 1) * 3;
      a *= M * 3;
      b *= M * 3;
      for (let j = 0; j <= W; j += 3) {
        const l = I + (j ? j - 3 : W),
          q = I + (j < W ? j + 3 : 0),
          A = a + j,
          B = b + j,
          ux = p[q] - p[l],
          uy = p[q + 1] - p[l + 1],
          uz = p[q + 2] - p[l + 2],
          vx = p[B] - p[A],
          vy = p[B + 1] - p[A + 1],
          vz = p[B + 2] - p[A + 2];
        let x = uy * vz - uz * vy,
          y = uz * vx - ux * vz,
          z = ux * vy - uy * vx,
          k = Math.sqrt(x * x + y * y + z * z);
        const v = e || k < 1e-12 ? Math.sqrt(vx * vx + vy * vy + vz * vz) || 1 : 1;
        if (k < 1e-12) {
          x = vx * (e || 1);
          y = vy * (e || 1);
          z = vz * (e || 1);
          k = v;
        }
        x /= k;
        y /= k;
        z /= k;
        if (e) {
          x += (e * vx) / v;
          y += (e * vy) / v;
          z += (e * vz) / v;
          k = Math.sqrt(x * x + y * y + z * z) || 1;
          x /= k;
          y /= k;
          z /= k;
        }
        n[I + j] = x;
        n[I + j + 1] = y;
        n[I + j + 2] = z;
      }
    }
  }
  await breathe();
  const sq = (a, e) => Math.sign(a) * Math.pow(Math.abs(a), e);

  // ---------- gear: puck, stick, gloves, skates ----------
  const rig = new T.Group(),
    inner = new T.Group();
  await breathe();
  sim.add(rig);
  await breathe();
  rig.add(inner);
  await breathe();
  const gear = new T.Group();
  await breathe();
  inner.add(gear); // mirrored for right-handed shots
  // puck, glove and cuff are drawn with the ordinary shiny paint; aW on the mesh says which fine work goes on it (none: 0)
  const fine = [],
    kind = (g, k, w) => g.setAttribute('aW', new T.BufferAttribute(w ? Float32Array.from(atob(w), (ch) => k + (ch.charCodeAt(0) / 255 - 0.5) * 0.2) : new Float32Array(g.attributes.position.count).fill(k), 1)); // (w: the gloves' thumb field, a byte a point, carried on top of the kind)
  // Puck: black rubber, a scuffed rim, a knurled side and a printed face. The letter, the gap in the ring and the ticks let you see it turn.
  const puck = (() => {
    const g = new T.LatheGeometry(
      [
        [0, 0.001],
        [0.041, 0.001],
        [0.0455, 0.005],
        [0.0465, 0.016],
        [0.0455, 0.0265],
        [0.0425, 0.0312],
        [0.039, 0.0318],
        [0, 0.0318],
      ].map(([a, b]) => new T.Vector2(a, b)),
      28,
    );
    g.setAttribute('color', new T.Float32BufferAttribute(new Float32Array(g.attributes.position.count * 3).fill(1), 3));
    const code = `float k=length(o.xz),a=atan(o.z,o.x),rub=smoothstep(.1,.8,sin(a*2.+.8)*.6+sin(a*5.)*.4);c=#26313c;
if(n.y>.5||k<.04){c=mix(#2b3641,#35414d,.5+.5*sin(k*900.)*smoothstep(.004,.001,px));PRINT}
else{float u=a*.0465,v=o.y,t=(abs(fract((u+v)*133.)-.5)+abs(fract((u-v)*133.)-.5));c=mix(c,mix(#141c24,#465461,smoothstep(.25,.75,t)),LN(v-.0145,.0085)*smoothstep(.0055,.002,px));}
c=mix(c,mix(#56646f,#9aa8b4,rub),smoothstep(.0405,.0425,k)*smoothstep(.0262,.029,o.y));`.replace(
        'PRINT',
        // a cream ring, open at one side, round a cream letter D with a red bar either side
        `float w=ED(k-.0265)*ED(.0305-k)*ED(.62-abs(sin(a*.5+.3))*.64);w=max(w,0.);vec2 d=o.xz+vec2(.0075,0.);float l=length(d);float D_=ED(.0178-l)*ED(d.x)*(1.-ED(.0098-l)*ED(d.x-.0062));c=mix(c,#f3e9d6,max(w,D_)*.92);c=mix(c,#d92f35,ED(.0035-abs(o.x+.0155))*ED(.0125-abs(o.z)));`,
      );
    kind(g, 3);
    fine[3] = code;
    return inked(g, shiny);
  })();
  await breathe();
  sim.add(puck);
  // where puck and blade touch the ice: a soft dark edge right under them, one draw call for both
  const contact = (() => {
    const t = canvasTex(64, 64, (x) => {
        const g = x.createRadialGradient(32, 32, 0, 32, 32, 32);
        g.addColorStop(0, 'rgba(255,255,255,1)');
        g.addColorStop(0.5, 'rgba(255,255,255,.8)');
        g.addColorStop(1, 'rgba(255,255,255,0)');
        x.fillStyle = g;
        x.fillRect(0, 0, 64, 64);
      }),
      g = new T.BufferGeometry(),
      p = new T.BufferAttribute(new Float32Array(36), 3).setUsage(T.DynamicDrawUsage),
      c = new T.BufferAttribute(new Float32Array(48), 4).setUsage(T.DynamicDrawUsage),
      m = new T.Mesh(g, new T.MeshBasicMaterial({ map: t, vertexColors: true, transparent: true, depthWrite: false, side: T.DoubleSide }));
    g.setAttribute('position', p);
    g.setAttribute('color', c);
    g.setAttribute('uv', new T.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 1, 1, 0, 0, 1, 0, 0, 0.5, 1, 0.5, 0, 0.5, 1, 0.5, 0, 1, 1, 1], 2));
    g.setIndex([0, 1, 2, 1, 3, 2, 4, 5, 6, 5, 7, 6, 6, 7, 8, 7, 9, 8, 8, 9, 10, 9, 11, 10]);
    m.frustumCulled = false;
    m.renderOrder = -3.9;
    m.layers.set(1); // not in the mirror
    low.add(m);
    // rows of a strip: centre, half width (dx, dz), strength
    const row = (i, x, z, dx, dz, a) => {
      const o = i * 6,
        q = i * 8;
      p.array[o] = x - dx;
      p.array[o + 2] = z - dz;
      p.array[o + 3] = x + dx;
      p.array[o + 5] = z + dz;
      p.array[o + 1] = p.array[o + 4] = 0.0032;
      for (let k = 0; k < 2; k++) {
        c.array[q + k * 4] = 0.05;
        c.array[q + k * 4 + 1] = 0.16;
        c.array[q + k * 4 + 2] = 0.26;
        c.array[q + k * 4 + 3] = a;
      }
    };
    return {
      m,
      // f, h: which way the blade points and how high the heel and toe are
      pose(o, fx, fz, h, ty) {
        const y = puck.position.y,
          k = clamp(1 - y / 0.25, 0, 1) * 0.62,
          w = 0.062 + y * 0.05;
        row(0, S.px, S.pz + w, w, 0, k);
        row(1, S.px, S.pz - w, w, 0, k);
        // turned with the body in the stop
        const L = Math.hypot(fx, fz) || 1,
          cs = Math.cos(S.by),
          sn = Math.sin(S.by),
          H = S.hand,
          ax = (fx / L) * H,
          az = fz / L,
          ux = ax * cs + az * sn,
          uz = az * cs - ax * sn,
          dx = o.x * H - S.bx,
          dz = o.z - S.bz,
          X = S.bx + dx * cs + dz * sn,
          Z = S.bz + dz * cs - dx * sn;
        for (let i = 0; i < 4; i++) {
          const u = [-0.05, 0.05, 0.297, 0.407][i],
            v = clamp(u / 0.396, 0, 1),
            b = CURVE * Math.pow(clamp((v - 0.22) / 0.78, 0, 1), 1.75),
            y = Math.max(0, h + ty * v),
            w = 0.026 + y * 0.12;
          row(2 + i, X + ux * u - uz * b * H, Z + uz * u + ux * b * H, -uz * w, ux * w, clamp(1 - y / 0.1, 0, 1) * 0.6);
        }
        p.needsUpdate = c.needsUpdate = true;
      },
    };
  })();
  await breathe();
  const CURVE = 0.070; // how far the blade's toe curls round from the line of its heel (m; it was 0.066 until the owner asked for more curve on the modern blade)
  const TEND = 0.944; // where the tape on the blade stops, of the stick's painted length (the toe is at 1; it was 0.966)
  const BLEN = 0.396; // the blade from heel to toe (m; 0.36 until the owner asked for it 10% longer: the puck sits the same share of the way along it, and the play is unchanged)
  const L = 1.57,
    blade = new T.Object3D();
  await breathe();
  gear.add(blade);
  // 0-.62 shaft (knob to hosel), .62-.68 heel, .68-1 blade
  let stickH = 1;
  await breathe();
  const paintStick = (x, W) => {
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
        band(0, 0.62, '#eadbb9');
        let g = x.createLinearGradient(P(0.33), 0, P(0.6), 0);
        g.addColorStop(0, '#eadbb9');
        g.addColorStop(0.62, '#eadbb9');
        g.addColorStop(1, '#eadbb9');
        x.fillStyle = g;
        x.fillRect(P(0.325), 0, P(0.262), 256);
        // slashes where the colours meet
        for (const [a, w, c] of [
          [0.3, 0.012, '#c8102e'],
          [0.317, 0.007, '#1b252f'],
        ]) {
          x.fillStyle = c;
          x.beginPath();
          x.moveTo(P(a), 0);
          x.lineTo(P(a + w), 0);
          x.lineTo(P(a + w) + 46, 128);
          x.lineTo(P(a + w), 256);
          x.lineTo(P(a), 256);
          x.lineTo(P(a) + 46, 128);
          x.fill();
        }
        // light catching the bevelled edges
        for (const [y, a, q] of [
          [36, 0.34, 7],
          [214, 0.16, 5],
        ]) {
          const g = x.createLinearGradient(P(0.1), 0, P(0.62), 0);
          g.addColorStop(0, 'rgba(190,225,255,0)');
          g.addColorStop(0.35, `rgba(190,225,255,${a})`);
          g.addColorStop(0.8, `rgba(190,225,255,${a})`);
          g.addColorStop(1, 'rgba(190,225,255,0)');
          x.fillStyle = g;
          x.fillRect(P(0.1), y, P(0.52), q);
        }
        // name down both sides (second row is flipped for right-hand sticks)
        for (const [t, c] of [
          [0.412, '#1b252f'],
          [0.215, '#cfbd93'],
        ]) {
          x.save();
          x.translate(P(t), 128);
          x.scale(0.62 * stickH * (row ? 1 : -1), -1);
          x.fillStyle = c;
          x.font = 'italic 900 92px DG,system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif';
          x.textAlign = 'center';
          x.textBaseline = 'middle';
          x.fillText('FLOWMASTERZ', 0, 4);
          x.restore();
        }
        // grip tape, wrapped on a slant
        band(0, 0.105, '#1d2228');
        band(0, 0.017, '#dfe1dc'); // the knob at the butt end: white cloth tape, so it does not read as a hole in the fist
        for (const t of [0.0035, 0.0068, 0.0101, 0.0134]) band(t - 0.0003, t + 0.0003, '#a3a8aa'); // its turns
        band(0.0152, 0.017, '#7d8488'); // and its lower edge in shade
        for (let i = 1.4; i < 10; i++) {
          x.strokeStyle = '#0c0f13';
          x.lineWidth = 5;
          x.beginPath();
          x.moveTo(P(i * 0.0112), 0);
          x.lineTo(P(i * 0.0112) + 22, 256);
          x.stroke();
          x.fillStyle = '#ffffff1c';
          x.fillRect(P(i * 0.0112) + 16, 0, 9, 256);
        }
        // hosel and blade: dark carbon, then white tape with overlaps, fuzz and puck marks
        band(0.62, 1, '#eadbb9');
        for (let i = 0; i < 120; i++) {
          x.fillStyle = '#eadbb9';
          x.fillRect(P(0.625) + ((i * 37) % 440), (i * 53) % 256, 16, 16);
        }
        band(0.722, TEND, '#1d2228');
        x.fillStyle = 'rgba(190,225,255,.3)';
        x.fillRect(P(TEND + 0.006), 26, P(0.02), 10);
        // each wrap overlaps the last: a shaded lip, a bright edge, and the odd bit of dark blade showing at the end of the roll
        for (let i = 0; i < 8; i++) {
          const a = P(0.722 + (i * (TEND - 0.722)) / 8),
            slant = 20 + ((i * 7) % 5) * 3;
          for (const [o, w, c] of [
            [-34, 34, 'rgba(0,0,0,.16)'],
            [-9, 9, 'rgba(0,0,0,.34)'],
            [0, 7, '#0c0f13'],
            [7, 12, '#39424c'],
          ]) {
            x.fillStyle = c;
            x.beginPath();
            x.moveTo(a + o, 0);
            x.lineTo(a + o + w, 0);
            x.lineTo(a + o + w + slant, 256);
            x.lineTo(a + o + slant, 256);
            x.fill();
          }
        }
        // rubber off the puck: heaviest in the middle of the blade, smeared along it, and scuffed grey on the edges
        for (let i = 0; i < 26; i++) {
          const a = P(0.79 + (TEND - 0.816) * ((i * 0.618) % 1)),
            b = 20 + 190 * ((i * 0.377) % 1),
            q = 22 + 34 * ((i * 0.29) % 1),
            g = x.createRadialGradient(0, 0, 0, 0, 0, q);
          g.addColorStop(0, 'rgba(120,134,148,.2)');
          g.addColorStop(1, 'rgba(48,58,70,0)');
          x.save();
          x.translate(a, b);
          x.scale(1.8, 0.7);
          x.fillStyle = g;
          x.fillRect(-q, -q, 2 * q, 2 * q);
          x.restore();
        }
        x.strokeStyle = 'rgba(150,164,178,.3)';
        for (let i = 0; i < 16; i++) {
          const a = P(0.76 + (TEND - 0.776) * ((i * 0.618) % 1)),
            b = i % 3 ? 4 + ((i * 13) % 34) : 60 + ((i * 41) % 150);
          x.lineWidth = 2 + (i % 3);
          x.beginPath();
          x.moveTo(a, b);
          x.lineTo(a + 18 + ((i * 17) % 40), b + ((i * 5) % 11) - 5);
          x.stroke();
        }
        x.restore();
      }
    },
    stickTex = canvasTex(4096, 512, paintStick);
  await breathe();
  stickTex.wrapT = T.RepeatWrapping;
  await breathe();
  stickTex.repeat.set(1, 0.5);
  // the knob of tape at the butt end, wound round: how far from the end (of 2.5 m to 1), how fat. One short wad of tape, wider than the shaft, flat at the end and a little barrelled,
  // reaching to the top hand's little finger (it was three even ridges no wider than the shaft and twice as long: a bolt, not a knob)
  const KNOB = [
    [0, 0.022],
    [0.0007, 0.0305],
    [0.003, 0.0328],
    [0.008, 0.0334],
    [0.013, 0.0326],
    [0.0152, 0.0298],
    [0.0166, 0.0262],
    [0.0188, 0.0245],
    [0.0212, 0.018],
  ];
  // Where the shaft becomes the blade (the hosel): from 10 cm up the shaft to HOS of the way along the blade the stick is one smooth curve, widening as it turns.
  // The heel is the outside of that curve and comes up off the ice as on a real stick; the blade is tallest beside it and tapers to a round toe.
  const HOS = 0.15,
    HOSU = 0.62 + 0.38 * (0.14 + 0.86 * HOS), // (the same place in the stick's painted length: just short of where the tape starts)
    bladeTop = (u) => (0.1 - 0.018 * u) * (0.5 + 0.5 * Math.sqrt(Math.max(0.0004, 1 - Math.pow(clamp((u - 0.86) / 0.14, 0, 1), 2.4)))), // (the upper corner of the toe is rounder than the lower: the lower edge is as it was)
    bladeBot = (u, toe) => 0.003 + 0.011 * Math.pow(clamp((u - 0.7) / 0.3, 0, 1), 2) + 0.0235 * (1 - toe),
    HOSM = (bladeTop(HOS) + bladeBot(HOS, 1)) / 2,
    HOSH = (bladeTop(HOS) - bladeBot(HOS, 1)) / 2;
  await breathe();
  const STN = 20; // sides round the stick (it was 12, and the knob of tape at the butt end showed its twelve flats up close in a toe drag)
  const stickMat = lit(0.95);
  await breathe();
  stickMat.map = stickTex;
  await breathe();
  const stickM = (() => {
    const c = KNOB.slice(1).map((q) => [q[0], CREAM]); // the knob of tape at the butt end
    c.push([0.05, CREAM], [0.105, CREAM]);
    c.push([0.3, BLACK], [0.31, CREAM], [0.325, GOLD], [0.335, CREAM], [0.5, RED], [0.51, CREAM], [0.56, BLACK], [0.566, RED], [0.62, BLACK]);
    for (let i = 1; i <= 8; i++) c.push([0.62 + (i * (HOSU - 0.62)) / 8, BLACK]); // the hosel is a curve: rings enough to draw one
    c.push([0.725, BLACK]);
    for (let i = 0; i < 9; i++) {
      if (i == 8) c.push([0.967, CREAM], [0.977, CREAM]); // and the toe is round
      c.push([0.725 + i * 0.0292 + 0.0262, CREAM], [0.725 + i * 0.0292 + 0.0292, '#c9cdca']);
    }
    c.push([0.992, CREAM], [0.996, CREAM], [0.9985, CREAM], [1, CREAM]);
    for (const q of c) q[1] = '#ffffff';
    const o = tube2(c, STN, 46, stickMat);
    gear.add(o);
    return o;
  })();
  // bow: how far the shaft bends (metres, a vector across it), l1: where the lower hand holds it. Above that hand it stays straight.
  const SQC = [...Array(STN)].map((_, j) => sq(Math.cos((j / STN) * 6.28319), 0.42)),
    SQS = [...Array(STN)].map((_, j) => sq(Math.sin((j / STN) * 6.28319), 0.42)),
    RDC = [...Array(STN)].map((_, j) => Math.cos((j / STN) * 6.28319)), // the knob of tape is wound round, not square like the shaft
    RDS = [...Array(STN)].map((_, j) => Math.sin((j / STN) * 6.28319));
  await breathe();
  const stQ = V(),
    stZ = V(),
    stT = V();
  function poseStick(hos, dir, sx, bow, l1) {
    const sz = tc(sx).cross(dir),
      bx = tv(),
      by = tv(),
      bz = tv(),
      O = blade.position,
      P = tv(),
      A = tv(),
      B = tv();
    {
      const ex = S.bx * S.hand + S.cx - hos.x,
        ey = 1.72 - hos.y,
        ez = S.bz - hos.z,
        along = dir.dot(sx) * (ex * dir.x + ey * dir.y + ez * dir.z),
        g = S.mode == 'play' ? ex * sx.x + ey * sx.y + ez * sx.z - along : 1;
      stickTex.offset.y = g > 0 == stickH > 0 ? 0 : 0.5;
    } // the name always reads the right way on the side you can see (the picture is painted once, for a left-hand stick: its rows change places for a right-hand one)
    blade.updateMatrix();
    blade.matrix.extractBasis(bx, by, bz);
    stickM.shape((t, i, put, M) => {
      let w,
        h,
        rd = 0;
      if (t < 0.62) {
        const k = t / 0.62,
          l = mix(L + 0.014, 0.1, k),
          tape = t < 0.105 ? 0.0014 : 0,
          tp = smooth(0.78, 1, k),
          fit = 1 - 0.17 * smooth(-0.135, -0.1, l - L + 0.075); // a touch slimmer inside the top fist, so it never pokes through the fingers
        w = (mix(0.016, 0.0145, tp) + tape) * fit;
        h = (mix(0.0222, 0.0262, tp) + tape) * fit;
        if (t < 0.0207) {
          let i = 1;
          while (KNOB[i][0] < t - 1e-5) i++;
          rd = 1;
          w = h = mix(KNOB[i - 1][1], KNOB[i][1], (t - KNOB[i - 1][0]) / (KNOB[i][0] - KNOB[i - 1][0]));
        }
        const x = l / l1;
        P.copy(hos)
          .addScaledVector(dir, l)
          .addScaledVector(bow, (1 - x) * (x < 1 ? 1 - (1 - x) * (1 + x * 0.5) : 1)); // bends most just under the lower hand
        A.copy(sx);
        B.copy(sz);
      } else if (t < HOSU - 1e-6) {
        // the hosel: one curve from the shaft (10 cm up it, heading down it) into the blade (HOS along it, heading for the toe), cut square across all the way
        const q = (t - 0.62) / (HOSU - 0.62),
          q2 = q * q,
          q3 = q2 * q,
          e = q2 * (3 - 2 * q),
          Q = stQ.copy(O).addScaledVector(by, HOSM).addScaledVector(bz, -BLEN * HOS),
          g = sz.dot(by) < 0 ? -1 : 1;
        P.copy(hos)
          .addScaledVector(dir, 0.1)
          .addScaledVector(bow, (1 - 0.1 / l1) * (1 - (1 - 0.1 / l1) * (1 + 0.05 / l1))); // (where the bowed shaft ends)
        const len = P.distanceTo(Q),
          a0 = (q3 - 2 * q2 + q) * len,
          a1 = (q3 - q2) * len,
          d0 = (3 * q2 - 4 * q + 1) * len,
          d1 = (3 * q2 - 2 * q) * len;
        stT.copy(Q).sub(P).multiplyScalar(6 * q - 6 * q2).addScaledVector(dir, -d0).addScaledVector(bz, -d1).normalize(); // which way the curve runs here
        P.lerp(Q, 3 * q2 - 2 * q3).addScaledVector(dir, -a0).addScaledVector(bz, -a1);
        A.copy(sx).lerp(bx, e);
        A.addScaledVector(stT, -A.dot(stT)).normalize();
        B.copy(sz).lerp(stZ.copy(by).multiplyScalar(g), e);
        B.addScaledVector(stT, -B.dot(stT)).addScaledVector(A, -B.dot(A)).normalize();
        w = mix(0.0145, 0.0085 - 0.003 * HOS, e);
        h = mix(0.0262, HOSH, e);
      } else {
        const k = (t - 0.62) / 0.38,
          u = clamp((k - 0.14) / 0.86, 0, 1),
          z = -BLEN * u,
          cx = CURVE * Math.pow(clamp((u - 0.22) / 0.78, 0, 1), 1.75),
          toe = Math.sqrt(Math.max(0.0004, 1 - Math.pow(clamp((u - 0.8) / 0.2, 0, 1), 2.1))),
          top = bladeTop(u),
          bot = bladeBot(u, toe),
          m = (top + bot) / 2,
          tape = t > 0.725 && t < TEND ? 0.0014 * Math.min(1, (TEND + 0.01 - t) * 60) : 0,
          thin = (0.0037 - 0.0012 * u) * smooth(HOS, 0.35, u); // a blade is a centimetre and a half through (it was two and a half): the face on the puck's side stays where it was, the other comes in
        w = 0.0085 - 0.003 * u + tape;
        h = (top - bot) / 2 + tape * 0.7;
        P.copy(O)
          .addScaledVector(bx, cx - thin * clamp(S.sd * S.hand, -1, 1))
          .addScaledVector(by, m)
          .addScaledVector(bz, z);
        A.copy(bx);
        B.copy(by);
        if (sz.dot(by) < 0) B.negate();
      }
      for (let j = 0; j < M; j++) {
        const c = (rd ? RDC[j] : SQC[j]) * w,
          d = (rd ? RDS[j] : SQS[j]) * h;
        put(j, P.x + A.x * c + B.x * d, P.y + A.y * c + B.y * d, P.z + A.z * c + B.z * d);
      }
    });
  }
  // Glove space: y runs up the shaft, x runs back to the wrist, z is the back of the hand. Thumb sits on the blade side (-y).
  // Gloves are sculpted meshes from gloves.js.
  const handG = sculpted(GLOVES.hand),
    topG = sculpted(GLOVES.top),
    cuffG = sculpted(GLOVES.cuff),
    tcufG = sculpted(GLOVES.topcuff || GLOVES.cuff),
    held = (g) => {
      const o = inked(g, shiny);
      o.matrixAutoUpdate = false;
      gear.add(o);
      return o;
    };
  await breathe();
  kind(handG, 0.9, GLOVES.hand.w);
  await breathe();
  kind(topG, 1.3, GLOVES.top.w); // (still 'a glove' to the paint below, which tells the top one by it: its fist is turned further on the heel of the hand)
  kind(cuffG, 2, GLOVES.cuff.w); // (w: how near the edge of the pale panel inside the cuff is)
  kind(tcufG, 2, (GLOVES.topcuff || GLOVES.cuff).w);
  // The leather lip round the shaft at both ends of each fist is a part of its own, which goes with the shaft and not with the hand: the hand leans and rolls on the stick, the lip always fits it.
  const lipG = [GLOVES.lipt, GLOVES.lipl].map(sculpted);
  await breathe();
  kind(lipG[0], 0.9, GLOVES.lipt.w);
  await breathe();
  kind(lipG[1], 0.9, GLOVES.lipl.w);
  // leather grain: pebbles two to three millimetres across, gone before they could sparkle
  const GRAIN = 'vec3 gq=o*1350.;float gr=(sin(gq.x+1.9*sin(gq.y*.61+gq.z*.33))*sin(gq.y+1.9*sin(gq.z*.57+gq.x*.41))+sin(gq.z+1.7*sin(gq.x*.53+gq.y*.37))*.5)*smoothstep(.0012,.0005,px);';
  await breathe();
  fine[1] = GRAIN + `vec3 f=o,m=n;if(vW>1.1){vec2 q=o.xy-vec2(-.006,-.004);f.xy=vec2(q.x*.9004-q.y*.435,q.x*.435+q.y*.9004);m.xy=vec2(n.x*.9004-n.y*.435,n.x*.435+n.y*.9004);} // f, m: place and facing as the fingers have them. The top hand's fist is sculpted turned 0.45 further than the low hand's, and its knuckle seams were painted where the low hand's are: straight across its fingers at a slant
 // the fist's colour bytes are not a colour (see glovepaint.py): shade, a leather field and a pad-seam field; the thumb field rides in aW. Each is read as an edge that stays crisp at any distance
 vec3 GP=#db3037,GD=#64121d,GL=#cdc6b8,GK=#262f3a,GB=#fff4e0;float ST=.0;float sh=c.r,lf=c.g-.5,cf=c.b-.5,lw=fwidth(c.g)+1e-4,cw=fwidth(c.b)+1e-4,tf=(vW-(vW>1.1?1.3:.9))*5.,tw=fwidth(vW)*5.+1e-4;
 float LE=clamp(lf/lw+.5,0.,1.),GU=clamp((lf+.17)/lw+.5,0.,1.),TM=clamp(tf/tw+.5,0.,1.),BK=clamp((cf-.03)/cw+.5,0.,1.),PL=clamp((-cf-.03)/cw+.5,0.,1.);
 // outside: padding; the back's panels in a pale and a dark second colour; the thumb's block dark
 c=mix(GD,GP,sh)*1.08;c=mix(c,GB*(.5+.5*sh),PL);c=mix(c,mix(GK*.45,GK,sh),max(TM,BK));
 // (old gloves) a row of stitches inside each pad's edge
 float sd=clamp((.022-abs(abs(cf)-.2))/cw+.5,0.,1.)*step(.45,fract((o.x+o.y+o.z)*170.))*smoothstep(.0045,.0015,px);c=mix(c,c*1.6+.07,ST*sd*(1.-TM));
 float e_=(-.24-lf)*11.54,ew=fwidth(e_)+1e-4,sm=clamp((.17-abs(e_-1.55))/ew+.5,0.,1.)*smoothstep(.9,.3,ew)*(1.-BK)*(1.-LE);c*=1.-.16*ST*sm;c=mix(c,c*1.7+.06,ST*sm*step(.42,fract((o.x+o.y*1.3+o.z)*190.)));c*=1.+gr*(.05+.035*ST);
 // a dark gusset strip where padding meets leather; inside: everything that touches the stick is one pale leather, matte, faintly pricked up close
 c=mix(c,GK*.5,GU);c=mix(c,mix(GL*.42,GL,sh*sh*(3.-2.*sh))*(1.+.07*gr),LE);`;
  await breathe();
  fine[2] = GRAIN + `float sf=(vW-2.)*5.,sw=fwidth(sf)+1e-4;c=mix(c,vec3(.0125,.016,.022),clamp((sf-.05)/sw+.5,0.,1.));c*=1.+gr*.05;c=mix(c,c*.42,clamp((.035-abs(sf-.27))/sw+.5,0.,1.)*smoothstep(.25,.1,sw)*step(.4,fract((o.x+o.y)*150.)));float dk=1.-smoothstep(.02,.09,max(c.r,c.g)),ft=smoothstep(.3,.6,abs(n.z));vec2 p=vec2(o.x-.036,o.y);
 // his number on the middle panel
 float a=length(p-vec2(0.,.0072)),b=length(p+vec2(0.,.0066)),k=max(ED(.0068-a)*ED(a-.0028),ED(.0078-b)*ED(b-.0034));c=mix(c,#fff4e0,k*ft*NUM);
 c=mix(c,c*2.2+.03,dk*max(DS(o.x-.0025,.0006,o.y+o.z),DS(o.x-.069,.0006,o.y+o.z)));`.replace('NUM', '0.'); // (the little 8 on the glove went when the number changed)
  detail(shiny, 'fine', `if(vW>2.5){${fine[3]}}else if(vW>1.5){${fine[2]}}else if(vW>.5){${fine[1]}}`);
  await breathe();
  const gTop = { h: held(topG), c: held(tcufG), l: held(lipG[0]) },
    gLow = { h: held(handG), c: held(cuffG), l: held(lipG[1]) };
  await breathe();
  const inHand = [];
  await breathe();
  {
    const fill = (o, x, y, z, rx, ry, rz) => {
      const g = new T.SphereGeometry(1, 12, 8).scale(rx, ry, rz),
        c = new T.Color('#56606b'),
        C = new Float32Array(g.attributes.position.count * 3);
      for (let i = 0; i < C.length; i += 3) c.toArray(C, i);
      g.setAttribute('color', new T.BufferAttribute(C, 3));
      kind(g, 0);
      const m = inked(g, shiny);
      m.position.set(x, y, z);
      o.h.add(m);
      return [m.children[0], o.h, o == gLow];
    };
    for (const o of [gTop, gLow]) inHand.push(fill(o, 0.077, 0.02, 0.038, 0.042, 0.032, 0.031));
    inHand.push(fill(gLow, 0, 0, 0, 0.0138, 0.046, 0.0138)); // and where the shaft goes through the lower fist: inside the shaft while he holds it, seen only once he has let go
  }
  await breathe();
  const mitts = joint(
    [...inHand, ...[gTop, gLow].flatMap((g) => [g.h, g.c].map((o) => [o.children[0], o, g == gLow])), ...[gTop, gLow].map((g) => [g.l.children[0], g.l, false])], // the low hand is the top hand's mirror image
    gear,
  );
  // Jersey sleeve: a cloth tube re-skinned every frame along shoulder, elbow, wrist, with folds that bunch at the bend
  const SM = 20,
    ST = [];
  await breathe();
  {
    const cuts = [0.24, 0.7, 0.745, 0.8, 0.845, 0.945];
    let q = 0;
    for (const c of [...cuts, 1]) {
      const n = Math.max(2, Math.round((c - q) * 25));
      for (let i = 0; i <= n; i++) ST.push(mix(q, c, i / n));
      q = c;
    }
  }
  await breathe();
  const SR = ST.length - 1; // rings double up at stripe edges, so stripes stay crisp
  const cloth = lit(0.18);
  await breathe();
  cloth.map = canvasTex(1536, 512, (x, W, H) => {
    x.fillStyle = '#fff';
    x.fillRect(0, 0, W, H);
    x.fillStyle = 'rgba(30,14,30,.2)';
    for (let b = 0, k = 0; b < H; b += 9, k++)
      for (let a = (k % 2) * 5; a < W; a += 10) {
        x.beginPath();
        x.arc(a, b, 1.9, 0, 7);
        x.fill();
      }
    x.strokeStyle = 'rgba(20,10,20,.34)';
    x.lineWidth = 2.4;
    x.setLineDash([9, 6]);
    for (const t of [0.692, 0.7075, 0.7375, 0.8075, 0.8375, 0.853, 0.938]) {
      x.beginPath();
      x.moveTo(t * W, 0);
      x.lineTo(t * W, H);
      x.stroke();
    }
  });
  await breathe();
  cloth.map.anisotropy = 4;
  function sleeve(to = gear, [body, cuffC, s1, s2, capC = body] = [RED, DKRED, CREAM, INK], r0 = 0.105, r1 = 0.067) {
    const g = new T.BufferGeometry(),
      I = [],
      C = [],
      k = new T.Color();
    for (let i = 0; i <= SR; i++) {
      const lo = ST[i - 1] === ST[i],
        hi = ST[i + 1] === ST[i],
        t = ST[i] + (lo ? 1e-4 : hi ? -1e-4 : 0),
        c = t < 0.24 ? capC : t > 0.945 ? cuffC : (t > 0.7 && t < 0.745) || (t > 0.8 && t < 0.845) ? s1 : t >= 0.745 && t <= 0.8 ? s2 : body;
      k.set(c);
      for (let j = 0; j < SM; j++) {
        C.push(k.r, k.g, k.b);
        if (i < SR) {
          const a = i * SM + j,
            b = i * SM + ((j + 1) % SM);
          I.push(a, b, a + SM, b, b + SM, a + SM);
        }
      }
    }
    for (const k of ['position', 'normal'])
      g.setAttribute(k, new T.BufferAttribute(new Float32Array((SR + 1) * SM * 3), 3).setUsage(T.DynamicDrawUsage));
    g.setAttribute('color', new T.Float32BufferAttribute(C, 3));
    g.setIndex(I);
    {
      const U = [];
      for (let i = 0; i <= SR; i++) for (let j = 0; j < SM; j++) U.push(ST[i], 1 - Math.abs((2 * j) / SM - 1));
      g.setAttribute('uv', new T.Float32BufferAttribute(U, 2));
    }
    const o = inked(g, cloth);
    o.g = g;
    o.r0 = r0;
    o.r1 = r1;
    to.add(o);
    return o;
  }
  await breathe();
  const CS = [],
    PADJ = [],
    SN_ = [],
    F1 = [],
    F2 = [];
  await breathe();
  for (let j = 0; j < SM; j++) {
    CS.push(Math.cos((j / STN) * 6.28319));
    PADJ.push(smooth(0.02, 0.72, CS[j])); // the elbow pad sits on the outside
    SN_.push(Math.sin((j / STN) * 6.28319));
  }
  await breathe();
  for (const t of ST) {
    const near = Math.exp(-Math.pow((t - 0.52) / 0.2, 2)),
      cuff = smooth(0.8, 0.97, t);
    for (let j = 0; j < SM; j++) {
      const a = (j / STN) * 6.28319;
      F1.push(Math.sin(t * 44 + Math.sin(a * 2 + 0.7) * 1.5) * 0.011 * near);
      F2.push(Math.sin(t * 27 - a * 2 + 1) * 0.0065 * (1 - near * 0.5) + Math.sin(t * 88 + a) * 0.0045 * cuff);
    }
  }
  // Player arms: tail (jersey running back to the body), shoulder, elbow, wrist, as rigid bones with a rounded elbow
  const AT = [0, 0.28, 0.7, 1],
    AH = 0.12,
    // rings sit close together where the cloth bends and bunches, far apart where it runs straight
    AS = [
      0, 0.02, 0.06, 0.12, 0.2, 0.27, 0.34, 0.41, 0.47, 0.52, 0.56, 0.59, 0.615, 0.64, 0.66, 0.68, 0.7, 0.72, 0.745, 0.775, 0.81, 0.85, 0.885, 0.915,
      0.94, 0.967, 1,
    ],
    AR = AS.length,
    // shoulder, upper arm, narrow above the elbow, forearm, wrist
    armK = [[0, 0], [0.02, 0.042], [0.06, 0.066], [0.13, 0.074], [0.28, 0.084], [0.42, 0.0915], [0.52, 0.0895], [0.6, 0.0835], [0.68, 0.084], [0.755, 0.087], [0.82, 0.0815], [0.885, 0.0745], [0.925, 0.071], [0.955, 0.064], [1, 0.053]], // (gathered at the wrist, so it goes into the glove's cuff inside the cream binding instead of swallowing parts of it; fuller than it was, 0.057 and 0.046, now the cuff opens wider: no pinched wrist)
    armR = AS.map((t) => {
      let i = 1;
      while (i < armK.length - 1 && t > armK[i][0]) i++;
      const [a, b] = armK[i - 1],
        [c, d] = armK[i],
        k = clamp((t - a) / (c - a), 0, 1);
      return mix(b, d, i < 3 ? k : k * k * (3 - 2 * k));
    }),
    armP = AS.map((t) => smooth(0.585, 0.655, t) * smooth(0.795, 0.735, t) * 0.009), // elbow pad under the jersey (a slight swell: as a bump it made a ball of the elbow)
    armF = []; // cloth folds: deep on the inside of the elbow, faint elsewhere
  for (const t of AS)
    for (let j = 0; j < SM; j++) {
      const a = (j / STN) * 6.28319,
        c = CS[j],
        k = Math.exp(-Math.pow((t - 0.68) / 0.1, 2));
      armF.push(
        (Math.sin(t * 74 + c * 1.3) * 0.0095 * k * (0.4 - 0.6 * c) +
          Math.sin(t * 23 - a * 2 + 1) * 0.0042 * (1 - k) +
          Math.sin(t * 84 + a) * 0.003 * smooth(0.8, 0.88, t)) *
          (1 - smooth(0.91, 0.96, t)),
      );
    }
  // The whole jersey sleeve is printed: shoulder yoke, number, stripes, seams and soft fold shadows. Across, 0 is the inside of the elbow and 1 the outside.
  const NUMROT = 1.5708, // which way up the number is on the sleeve
    NUMW = '1.5'; // how wide it is round the arm (bigger: narrower)
  const jersey = lit(0.18);
  // The sleeve number: a small picture of its own laid over the printed sleeve where the player sees it. The sleeve's print is one half mirrored round the arm, which
  // only a number that is its own mirror image (the old 8) could be painted on; this one is placed by which side of the arm a point is on (aS: + one side, - the other),
  // and turned over for the other hand, since that hand's gear is the mirror image.
  const NUMBER = '16',
    numTex = canvasTex(256, 256, (x) => {
      x.translate(128, 128);
      x.rotate(NUMROT);
      x.textAlign = 'center';
      x.textBaseline = 'middle';
      x.font = `900 ${NUMBER.length > 1 ? 150 : 190}px DG,"Arial Black",system-ui,sans-serif`;
      x.lineJoin = 'round';
      x.lineWidth = 26;
      x.strokeStyle = INK;
      x.strokeText(NUMBER, 0, 8);
      x.fillStyle = CREAM;
      x.fillText(NUMBER, 0, 8);
    }),
    numF = { value: 1 };
  await breathe();
  {
    const was = jersey.onBeforeCompile;
    jersey.onBeforeCompile = (q) => {
      was.call(jersey, q);
      q.uniforms.numMap = { value: numTex };
      q.uniforms.numF = numF;
      q.vertexShader = 'attribute float aS;varying float vS;\n' + q.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvS=aS;');
      q.fragmentShader =
        'uniform sampler2D numMap;uniform float numF;varying float vS;\n' +
        q.fragmentShader.replace(
          '#include <map_fragment>',
          `#include <map_fragment>
{vec2 nu=vec2((vMapUv.x-.8152)/.15+.5,.5+(fract(((vS<0.?-1.:1.)*(1.-vMapUv.y)-.25)*.5+.5)*2.-1.)*numF*${NUMW});if(nu.x>0.&&nu.x<1.&&nu.y>0.&&nu.y<1.){vec4 nc=texture2D(numMap,nu);diffuseColor.rgb=mix(diffuseColor.rgb,nc.rgb,nc.a);}}`,
        );
    };
    jersey.customProgramCacheKey = () => 'sleeve';
  }

  jersey.map = canvasTex(1536, 512, (x, W, H) => {
    const X = (t) => ((t - 0.08) / 0.92) * W,
      band = (t0, t1, c) => {
        x.fillStyle = c;
        x.fillRect(X(t0), 0, X(t1) - X(t0), H);
      },
      seam = (t) => {
        x.beginPath();
        x.moveTo(X(t), 0);
        x.lineTo(X(t), H);
        x.stroke();
      },
      yoke = (d, c) => {
        x.fillStyle = c;
        x.beginPath();
        x.moveTo(0, 0);
        x.lineTo(X(0.5 + d), 0);
        x.bezierCurveTo(X(0.5 + d), H * 0.5, X(0.44 + d), H * 0.6, X(0.44 + d), H);
        x.lineTo(0, H);
        x.fill();
      };
    band(0, 1, RED);
    yoke(0.034, CREAM);
    yoke(0.012, INK);
    yoke(0.004, GOLD);
    yoke(-0.004, INK);
    band(0.08, 0.325, CREAM);
    band(0.08, 0.31, RED);
    band(0.08, 0.222, CREAM);
    band(0.08, 0.21, INK);
    // (the sleeve number is its own small picture, laid over this one in the paint: see numTex)
    band(0.735, 0.752, CREAM); // one wide dark band on the forearm, edged in cream: the number sits in it, where he sees it as he skates
    band(0.752, 0.908, INK);
    band(0.908, 0.925, CREAM);
    band(0.95, 1.01, DKRED);
    // knit
    x.fillStyle = 'rgba(30,14,30,.17)';
    for (let b = 0, k = 0; b < H; b += 9, k++)
      for (let a = (k % 2) * 5; a < W; a += 10) {
        x.beginPath();
        x.arc(a, b, 1.8, 0, 7);
        x.fill();
      }
    // the elbow pad showing through on the outside, lit on the cap with a shadow round it
    for (const [rx, ry, c] of [
      [0.112, 0.6, 'rgba(60,4,26,.1)'],
      [0.1, 0.55, 'rgba(60,4,26,.16)'],
      [0.088, 0.5, 'rgba(255,235,225,.1)'],
      [0.06, 0.36, 'rgba(255,235,225,.1)'],
    ]) {
      x.fillStyle = c;
      x.beginPath();
      x.ellipse(X(0.69), H, (rx / 0.92) * W, ry * H, 0, 0, 7);
      x.fill();
    }
    // folds fan out of the crook of the elbow
    for (const [t, l, w, d] of [
      [0.25, 0.8, 0.016, 0.03],
      [0.285, 0.55, 0.018, 0.012],
      [0.6, 0.55, 0.02, -0.05],
      [0.645, 0.7, 0.024, -0.02],
      [0.69, 0.6, 0.022, 0.005],
      [0.715, 0.42, 0.016, 0.02],
      [0.9, 0.4, 0.014, 0.012],
    ]) {
      x.fillStyle = 'rgba(70,6,30,.24)';
      x.beginPath();
      x.moveTo(X(t - w / 2), -2);
      x.quadraticCurveTo(X(t - w * 0.2), H * l * 0.6, X(t + d), H * l);
      x.quadraticCurveTo(X(t + w * 0.7), H * l * 0.5, X(t + w / 2), -2);
      x.fill();
    }
    x.strokeStyle = 'rgba(20,10,20,.36)';
    x.lineWidth = 2.6;
    x.setLineDash([9, 6]);
    for (const t of [0.728, 0.847, 0.942]) seam(t);
    x.beginPath(); // the long seam under the arm
    x.moveTo(0, H * 0.62);
    x.lineTo(W, H * 0.62);
    x.stroke();
  });
  await breathe();
  const arm = () => {
    const g = new T.BufferGeometry(),
      I = [],
      C = [],
      SD = [],
      U = [];
    for (let i = 0; i < AR; i++)
      for (let j = 0; j < SM; j++) {
        const f = clamp(1.02 + armF[i * SM + j] * 26, 0.74, 1.1),
          a = i * SM + j,
          b = i * SM + ((j + 1) % SM);
        C.push(f, f, f);
        SD.push(Math.sin((6.28319 * j) / SM));
        U.push((AS[i] - 0.08) / 0.92, 1 - Math.abs((2 * j) / SM - 1));
        if (i < AR - 1) I.push(a, b, a + SM, b, b + SM, a + SM);
      }
    for (const k of ['position', 'normal']) g.setAttribute(k, new T.BufferAttribute(new Float32Array(AR * SM * 3), 3).setUsage(T.DynamicDrawUsage));
    g.setAttribute('color', new T.Float32BufferAttribute(C, 3));
    g.setAttribute('uv', new T.Float32BufferAttribute(U, 2));
    g.setAttribute('aS', new T.Float32BufferAttribute(SD, 1));
    g.setIndex(I);
    const o = inked(g, jersey);
    o.g = g;
    gear.add(o);
    return o;
  };
  await breathe();
  const sTop = arm(),
    sLow = arm(),
    sleeves = pair(sTop, sLow, gear);
  await breathe();
  const aP = V(),
    aD = V(),
    aB = V(),
    aN = V(),
    a0 = V(),
    a1 = V(),
    aK = [];
  // tw: how far the forearm has turned over, fed in gradually from elbow to wrist
  function armSkin(sl, A, S0, E, W, tw = 0) {
    const p = sl.g.attributes.position.array,
      P = aP,
      D = aD,
      B = aB,
      K = aK,
      n = aN.copy(E).multiplyScalar(2).sub(S0).sub(W).normalize(), // the outside of the elbow
      bk = 0.6 + clamp(E.distanceTo(a1.copy(S0).lerp(W, 0.5)) * 7, 0, 1.4) * 0.5;
    K[0] = A;
    K[1] = S0;
    K[2] = E;
    K[3] = W;
    for (let i = 0, o = 0; i < AR; i++) {
      const t = AS[i],
        j_ = Math.abs(t - AT[1]) < AH ? 1 : Math.abs(t - AT[2]) < AH ? 2 : 0;
      if (j_) {
        const u = (t - AT[j_] + AH) / (2 * AH);
        a0.copy(K[j_]).lerp(K[j_ - 1], AH / (AT[j_] - AT[j_ - 1]));
        a1.copy(K[j_]).lerp(K[j_ + 1], AH / (AT[j_ + 1] - AT[j_]));
        P.set(0, 0, 0)
          .addScaledVector(a0, (1 - u) * (1 - u))
          .addScaledVector(K[j_], 2 * u * (1 - u))
          .addScaledVector(a1, u * u);
        D.set(0, 0, 0)
          .addScaledVector(a0, u - 1)
          .addScaledVector(K[j_], 1 - 2 * u)
          .addScaledVector(a1, u);
      } else {
        const k = t < AT[1] ? 0 : t < AT[2] ? 1 : 2;
        P.copy(K[k]).lerp(K[k + 1], (t - AT[k]) / (AT[k + 1] - AT[k]));
        D.copy(K[k + 1]).sub(K[k]);
      }
      D.normalize();
      n.addScaledVector(D, -n.dot(D)).normalize();
      B.crossVectors(D, n);
      const pad = armP[i],
        r0 = armR[i],
        q = t > AT[2] ? (tw * (t - AT[2])) / (1 - AT[2]) : 0,
        qc = Math.cos(q),
        qs = Math.sin(q);
      for (let j = 0; j < SM; j++, o++) {
        const c = CS[j],
          d = SN_[j],
          r = (r0 + armF[o] * bk * 0.5 + pad * PADJ[j]) * BULK.arm,
          x = (c * qc - d * qs) * r,
          y = (c * qs + d * qc) * r;
        p[o * 3] = P.x + n.x * x + B.x * y;
        p[o * 3 + 1] = P.y + n.y * x + B.y * y;
        p[o * 3 + 2] = P.z + n.z * x + B.z * y;
      }
    }
    gridN(p, sl.g.attributes.normal.array, AR, SM, AS);
    sl.all.position.needsUpdate = sl.all.normal.needsUpdate = true;
  }
  await breathe();
  const EL = V(),
    EO = V(),
    GARM = { sh: 0.95, cuff: 1.26, mid: 0.006, pad: 0.024, padw: 0.11 }, // the goalie's arm under the jersey: padded all the way down (shoulder and cuff as shares of the sleeve's two radii, the swell between, the elbow guard)
    SKV = [V(), V(), V(), V()];
  function skin(sl, S0, E, W) {
    const p = sl.g.attributes.position.array,
      [P, D, N, B] = SKV,
      C = E,
      fat = clamp((S0.distanceTo(E) + E.distanceTo(W)) / 1.05, 0.95, 1.28);
    let n = tv(0, 1, 0);
    const bend = clamp(1 - tc(S0).sub(C).normalize().dot(tc(C).sub(W).normalize()), 0, 1.4);
    EO.copy(C).multiplyScalar(2).sub(S0).sub(W).normalize();
    for (let i = 0; i <= SR; i++) {
      const t = ST[i],
        u = 1 - t;
      P.set(0, 0, 0)
        .addScaledVector(S0, u * u)
        .addScaledVector(C, 2 * u * t)
        .addScaledVector(W, t * t);
      D.set(0, 0, 0)
        .addScaledVector(S0, -u)
        .addScaledVector(C, u - t)
        .addScaledVector(W, t)
        .normalize();
      {
        // pull the curve toward a bent elbow: two straight bones, rounded where they meet
        const k = 0.6 * smooth(0, 0.14, Math.abs(t - 0.5)) * smooth(0, 0.12, Math.min(t, u)),
          h = t < 0.5 ? t * 2 : t * 2 - 1;
        EL.copy(S0).add(W).multiplyScalar(0.25).addScaledVector(C, 0.5);
        const a = t < 0.5 ? S0 : EL,
          b = t < 0.5 ? EL : W;
        P.x += (a.x + (b.x - a.x) * h - P.x) * k;
        P.y += (a.y + (b.y - a.y) * h - P.y) * k;
        P.z += (a.z + (b.z - a.z) * h - P.z) * k;
      }
      n.addScaledVector(D, -n.dot(D)).normalize();
      N.copy(n);
      B.crossVectors(D, N);
      const near = Math.exp(-Math.pow((t - 0.52) / 0.2, 2)),
        cuff = smooth(0.8, 0.97, t),
        r0 =
          mix(sl.r0 * GARM.sh, sl.r1 * GARM.cuff, smooth(0.1, 1, t)) * mix(fat, 1, smooth(0.62, 1, t)) + GARM.mid * Math.sin(Math.pow(t, 1.25) * 3.14) * fat - cuff * 0.006;
      const bk = 0.5 + bend,
        pad = GARM.pad * Math.exp(-Math.pow((t - 0.5) / GARM.padw, 2)), // the elbow guard of his arm pads, standing proud on the outside of the bend
        en = EO.dot(N),
        eb = EO.dot(B);
      for (let j = 0; j < SM; j++) {
        const o = i * SM + j,
          c = CS[j],
          d = SN_[j],
          r = r0 + F1[o] * bk + F2[o] + pad * Math.max(0, c * en + d * eb),
          x = c * r,
          y = d * r;
        p[o * 3] = P.x + N.x * x + B.x * y;
        p[o * 3 + 1] = P.y + N.y * x + B.y * y - 0.006 * near * d * d;
        p[o * 3 + 2] = P.z + N.z * x + B.z * y;
      }
    }
    gridN(p, sl.g.attributes.normal.array, SR + 1, SM, ST);
    sl.all.position.needsUpdate = sl.all.normal.needsUpdate = true;
  }
  await breathe();
  const skateG = (() => {
      const g = sculpted(LEGS.skate),
        p = g.attributes.position;
      for (let i = 0; i < p.count; i++) {
        const y = p.getY(i) - 0.258;
        if (y > 0 && p.getZ(i) < 0.012 && Math.abs(p.getX(i)) < 0.04) p.setXYZ(i, p.getX(i), 0.258 + y * 0.34, p.getZ(i) + y * 0.5);
        // the steel is darker than the holder it sits in
        if (y < -0.229 || (y < -0.221 && Math.abs(p.getX(i)) < 0.0045)) {
          const c = g.attributes.color;
          c.setXYZ(i, c.getX(i) * 0.3, c.getY(i) * 0.3, c.getZ(i) * 0.34);
        }
      }
      return g;
    })(),
    shinG = (() => {
      const g = sculpted(LEGS.shin),
        y = (k) => (a, b) => b - k,
        p = g.attributes.position;
      // the shin turns on the collar of the boot, so the sock always comes up out of the boot's opening; what is left of it below that is tucked short, to stay inside the boot when the skate rolls onto its edge
      for (let i = 0; i < p.count; i++) if (p.getY(i) < -0.015) p.setXYZ(i, p.getX(i) * 0.8, -0.015 + (p.getY(i) + 0.015) * 0.2, p.getZ(i) * 0.8);
      g.deleteAttribute('color');
      return new Part()
        .paint(
          g,
          [
            [y(0.3), RED],
            [y(0.252), CREAM],
            [y(0.18), INK],
            [y(0.132), CREAM],
          ],
          RED,
        )
        .build().children[0].geometry;
    })();
  // skates and legs live in rink space: the arms may turn with the head, the feet stay where the edges put them
  const lower = new T.Group();
  await breathe();
  sim.add(lower);
  await breathe();
  kind(shinG, 1);
  await breathe();
  detail(legToon, 'legs', `if(vW>.5){float a=atan(o.z,o.x)*13.;c*=1.-.3*LN((fract(a)-.5)*.0046,.0009);}`); // ribbed socks
  const PANT = '#2c3946',
    PHEM = '#1d2731',
    PIPE = CREAM,
    PSTI = 'rgba(214,226,238,.42)';
  // Hockey pants: a wide hem that hangs over the knee, a thigh pad standing out under the cloth, piping, stitching and folds
  const PR = [0, 0, 0.012, 0.03, 0.06, 0.09, 0.12, 0.15, 0.18, 0.215, 0.255, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.66, 0.72, 0.78, 0.84, 0.9, 0.96, 1],
    PM = 28,
    padEdge = (t, a) => smooth(0.2, 0.245, t) * smooth(0.79, 0.74, t) * smooth(0.98, 0.8, Math.abs(a) + 0.35 * Math.max(0, t - 0.55)),
    pantsM = under(lit(0.32), 'leg');
  await breathe();
  pantsM.map = canvasTex(1024, 1024, (x, W, H) => {
    const X = (a) => (0.5 + a / 6.28319) * W, // 0 is the front of the thigh
      Yt = (t) => (1 - t) * H,
      line = (P, w, c, dash = []) => {
        x.lineWidth = w;
        x.strokeStyle = c;
        x.setLineDash(dash);
        x.beginPath();
        P.forEach(([a, t], i) => (i ? x.lineTo(X(a), Yt(t)) : x.moveTo(X(a), Yt(t))));
        x.stroke();
        x.setLineDash([]);
      };
    x.fillStyle = PANT;
    x.fillRect(0, 0, W, H);
    // woven cloth
    x.fillStyle = 'rgba(255,255,255,.035)';
    for (let i = 0; i < W; i += 8) x.fillRect(i, 0, 3, H);
    x.fillStyle = 'rgba(0,0,0,.09)';
    for (let i = 0; i < H; i += 8) x.fillRect(0, i, W, 3);
    // stripe down the outside
    for (const [a, w, c] of [
      [1.5708, 150, PIPE],
      [1.5708, 112, RED],
    ]) {
      x.fillStyle = c;
      x.fillRect(X(a) - w / 2, 0, w, Yt(0.17));
    }
    // hem
    for (const [t0, t1, c] of [
      [0, 0.055, PHEM],
      [0.055, 0.125, PIPE],
      [0.125, 0.14, PHEM],
    ]) {
      x.fillStyle = c;
      x.fillRect(0, Yt(t1), W, Yt(t0) - Yt(t1) + 1);
    }
    // the pad under the cloth: light on the crown, shadow round its edge
    const outline = (m) => {
      const P = [];
      for (const [a, t] of [[-0.88, 0.26], [-0.8, 0.215], [0.8, 0.215], [0.88, 0.26], [0.88, 0.52], [0.78, 0.74], [0.68, 0.775], [-0.68, 0.775], [-0.78, 0.74], [-0.88, 0.52], [-0.88, 0.26]]) P.push([a * m, 0.495 + (t - 0.495) * m]);
      return P;
    };
    x.lineJoin = 'round';
    for (const [w, c] of [
      [44, 'rgba(6,10,16,.1)'],
      [28, 'rgba(6,10,16,.14)'],
      [13, 'rgba(6,10,16,.26)'],
    ])
      line(outline(1.04), w, c);
    x.save();
    x.beginPath();
    outline(0.96).forEach(([a, t], i) => (i ? x.lineTo(X(a), Yt(t)) : x.moveTo(X(a), Yt(t))));
    x.clip();
    const g = x.createLinearGradient(X(-0.8), 0, X(0.8), 0);
    g.addColorStop(0, 'rgba(255,255,255,0)');
    g.addColorStop(0.5, 'rgba(255,255,255,.15)');
    g.addColorStop(1, 'rgba(255,255,255,0)');
    x.fillStyle = g;
    x.fillRect(0, 0, W, H);
    x.restore();
    line(outline(0.9), 3, PSTI, [11, 7]);
    line(outline(0.86), 3, PSTI, [11, 7]);
    for (const t of [0.4, 0.58]) line([[-0.76, t - 0.01], [0, t + 0.012], [0.76, t - 0.01]], 5, 'rgba(6,10,16,.42)');
    // seams and stitching
    for (const a of [1.12, 2.02]) line([[a, 0.16], [a, 1]], 3, PSTI, [11, 7]);
    line([[-1.75, 0.14], [-1.7, 1]], 6, 'rgba(6,10,16,.5)');
    for (const t of [0.02, 0.165]) line([[-3.2, t], [3.2, t]], 3, PSTI, [11, 7]);
    // folds where the cloth bends at the hip and hangs over the knee
    for (const [a, t, da, dt, w] of [
      [-2.9, 0.28, 1.1, 0.06, 16],
      [-2.6, 0.42, 0.95, -0.05, 14],
      [-2.7, 0.6, 1.1, 0.07, 16],
      [-1.5, 0.86, 1.5, 0.05, 18],
      [0.1, 0.9, 1.0, -0.05, 14],
      [2.2, 0.5, 0.85, 0.07, 14],
      [2.15, 0.32, 0.8, -0.04, 12],
      [2.2, 0.72, 0.9, -0.06, 14],
    ]) {
      x.fillStyle = 'rgba(6,10,16,.3)';
      x.beginPath();
      x.moveTo(X(a), Yt(t));
      x.quadraticCurveTo(X(a + da / 2), Yt(t + dt) - w, X(a + da), Yt(t + dt * 0.4));
      x.quadraticCurveTo(X(a + da / 2), Yt(t + dt) + w, X(a), Yt(t));
      x.fill();
    }
  });
  await breathe();
  const pantsG = (flip) => {
    const n = PR.length,
      P = [],
      U = [],
      I = [];
    for (let i = 0; i < n; i++)
      for (let j = 0; j <= PM; j++) {
        const t = PR[i],
          a = (j / PM - 0.5) * 6.28319,
          fold = 0.0034 * Math.sin(a * 2 + t * 17) + 0.0026 * Math.sin(t * 41 + Math.sin(a * 2) * 1.6),
          pd = padEdge(t, a),
          st = smooth(0.4, 0.34, Math.abs(a - 1.5708)) * smooth(0.16, 0.18, t),
          r = i == 0 ? 0.07 : mix(0.081, 0.096, t) + 0.0055 * Math.exp(-Math.pow((t - 0.05) / 0.075, 2)) + pd * 0.0115 + fold * (1 - pd * 0.8) * smooth(0.1, 0.24, t) + st * 0.002;
        P.push(Math.cos(a) * r, ((i == 0 ? 0.045 : t) - 0.045) * THIGH, -Math.sin(a) * r * 0.93 * (flip ? -1 : 1));
        U.push(j / PM, t);
        if (i < n - 1 && j < PM) {
          const p = i * (PM + 1) + j,
            q = p + PM + 1;
          flip ? I.push(p, q, p + 1, p + 1, q, q + 1) : I.push(p, p + 1, q, p + 1, q + 1, q);
        }
      }
    // closed at the top, a little rounded
    P.push(0, (1 - 0.045) * THIGH + 0.02, 0);
    U.push(0.5, 1);
    for (let j = 0, p = (n - 1) * (PM + 1), q = n * (PM + 1); j < PM; j++) flip ? I.push(p + j, q, p + j + 1) : I.push(p + j, p + j + 1, q);
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.Float32BufferAttribute(P, 3));
    g.setAttribute('uv', new T.Float32BufferAttribute(U, 2));
    g.setAttribute('color', new T.Float32BufferAttribute(new Float32Array(P.length).fill(1), 3));
    g.setIndex(I);
    g.computeVertexNormals();
    const N = g.attributes.normal,
      v = V();
    for (let i = 0; i < n; i++) {
      const p = i * (PM + 1),
        q = p + PM;
      v.set(N.getX(p) + N.getX(q), N.getY(p) + N.getY(q), N.getZ(p) + N.getZ(q)).normalize();
      N.setXYZ(p, v.x, v.y, v.z);
      N.setXYZ(q, v.x, v.y, v.z);
    }
    return g;
  };
  await breathe();
  const SHIN = 0.315, // knee down to the collar of the boot, where the sock goes in
    THIGH = 0.5,
    pantsGs = [pantsG(false), pantsG(true)];
  await breathe();
  const legs = [1, -1].map((s) => {
    const a = inked(skateG, legShiny, legInk),
      b = inked(shinG, legToon, legInk),
      c = inked(pantsGs[0], pantsM, legInk);
    c.matrixAutoUpdate = false;
    lower.add(a, b, c);
    return { s, a, b, c, hip: V(), pole: V(), ank: V(), long: 1, flip: false, push: -0, way: s, g: -0, _g: -0, sc: -0, sm: 1.01, sr: 1.01 };
  });
  await breathe();
  const boots = joint(
      legs.map((l) => [l.a.children[0], l.a]),
      lower,
    ),
    socks = joint(
      legs.map((l) => [l.b.children[0], l.b]),
      lower,
    );
  // Two bones of fixed length. The hip is out of sight, so it gives way when the foot reaches too far.
  const lv = [...Array(8)].map(() => V());
  function poseLeg(o) {
    const { hip, pole } = o,
      [u, knee, f, D, N, B, r1, r2] = lv,
      ank = o.ank.set(0, 0.285, 0.06).applyQuaternion(o.a.quaternion).add(o.a.position);
    u.copy(hip).sub(ank);
    let l = u.length();
    u.divideScalar(l);
    if (l > (SHIN + THIGH) * 0.985) hip.copy(ank).addScaledVector(u, (l = (SHIN + THIGH) * 0.985));
    const e = (SHIN * SHIN + l * l - THIGH * THIGH) / (2 * l);
    pole.addScaledVector(u, -pole.dot(u)).normalize();
    knee
      .copy(ank)
      .addScaledVector(u, e)
      .addScaledVector(pole, Math.sqrt(Math.max(0, SHIN * SHIN - e * e)));
    o.b.position.copy(ank);
    u.copy(knee).sub(ank).normalize();
    f.set(0, 0, -1).applyQuaternion(o.a.quaternion);
    f.addScaledVector(u, -f.dot(u)).normalize();
    r2.copy(f).negate();
    o.b.quaternion.setFromRotationMatrix(mx.makeBasis(r1.crossVectors(u, r2), u, r2));
    o.b.scale.set(1.05 * BULK.leg, SHIN / 0.46, 1.05 * BULK.leg);
    D.copy(hip).sub(knee).normalize();
    N.copy(f).addScaledVector(D, -f.dot(D)).normalize();
    B.crossVectors(D, N);
    const flip = B.x * o.s > 0;
    if (o.flip !== flip) {
      o.flip = flip;
      for (const m of o.c.isMesh ? [o.c, ...o.c.children] : o.c.children) m.geometry = pantsGs[flip ? 1 : 0];
    }
    o.c.matrix.makeBasis(N.multiplyScalar(BULK.leg), D.multiplyScalar(o.long), B.negate().multiplyScalar(BULK.leg)).setPosition(knee);
    o.c.matrixWorldNeedsUpdate = true;
  }

  // In tight, or down on one knee, his eyes come so near his own legs that the far end of a trouser leg was in the picture, cut off. Once the eyes are placed: the nearer an end is to
  // the edge of the picture, the more the leg runs from its knee to where his hips are, below and a little behind his eyes, which is never in it. (dn, bk, x: how far below, behind and to either side, m;
  // r: how thick the end is taken; far: how far outside the picture it begins to give, m)
  const HIP = { dn: 0.62, bk: 0.14, x: 0.12, r: 0.12, far: 0.22 },
    hipQ = new T.Quaternion(),
    hipS = new T.Quaternion(),
    hipV = [...Array(9)].map(() => V());
  function legEnds() {
    if (!FPX.ends || !S.user || S.mode != 'play') return;
    const [R_, U_, B_, E, N, D, K_, P, M] = hipV,
      h = Math.tan((cam.fov * Math.PI) / 360),
      cy = 1 / Math.hypot(1, h),
      w = h * cam.aspect,
      cx = 1 / Math.hypot(1, w),
      eye = onTable(cam.position.x, cam.position.y, cam.position.z);
    hipQ.copy(cam.quaternion).premultiply(hipS.copy(sim.quaternion).invert());
    R_.set(1, 0, 0).applyQuaternion(hipQ);
    U_.set(0, 1, 0).applyQuaternion(hipQ);
    B_.set(0, 0, 1).applyQuaternion(hipQ);
    M.set(0, 0, 0);
    for (const o of legs) M.x += o.c.matrix.elements[12] / 2, M.z += o.c.matrix.elements[14] / 2;
    const l = Math.hypot(B_.x, B_.z) || 1,
      bx = B_.x / l, // straight back, level
      bz = B_.z / l;
    for (const o of legs) {
      const e = o.c.matrix.elements;
      K_.set(e[12], e[13], e[14]);
      D.set(e[4], e[5], e[6]);
      const len = D.length() * THIGH;
      E.copy(K_).addScaledVector(D, THIGH).sub(eye);
      const f = -E.dot(B_),
        out = Math.max((Math.abs(E.dot(R_)) - f * w) * cx, (Math.abs(E.dot(U_)) - f * h) * cy), // how far outside the picture its end is (m)
        k = FPX.ends * smooth(HIP.r + HIP.far, HIP.r + 0.03, out);
      if (!(k > 0)) continue;
      const side = clamp((K_.x - M.x) * bz - (K_.z - M.z) * bx, -HIP.x, HIP.x); // (each hip on the side its knee is)
      P.set(eye.x + bx * HIP.bk + bz * side, Math.max(0.12, eye.y - HIP.dn), eye.z + bz * HIP.bk - bx * side);
      // the way it points and how long it is, from what they were to that
      D.normalize();
      P.sub(K_);
      const to = Math.max(THIGH, P.length());
      D.lerp(P.normalize(), k).normalize();
      N.set(e[0], e[1], e[2]);
      const n = N.length();
      E.set(e[8], e[9], e[10]);
      const z = E.length(),
        turn = E.dot(hipV[7].crossVectors(N, hipV[5])) < 0 ? -1 : 1;
      N.addScaledVector(D, -N.dot(D)).normalize();
      E.crossVectors(N, D).multiplyScalar(z * turn);
      N.multiplyScalar(n);
      D.multiplyScalar(mix(len, to, k) / THIGH);
      o.c.matrix.makeBasis(N, D, E).setPosition(K_);
      o.c.matrixWorldNeedsUpdate = true;
    }
  }

  // ---------- goalie ----------
  const G = new T.Group();
  await breathe();
  sim.add(G);
  function pad(s) {
    const p = new Part(),
      W = 0.3;
    p.add(box(W, 0.6, 0.12, 0.045), CREAM, [0, -0.5, 0.07]).add(
      box(W + 0.01, 0.3, 0.13, 0.05, (x, y, z) => [x * (1 - (y > 0 ? y * 0.25 : 0)), y, z + (y > 0 ? -y * 0.3 : 0)]),
      CREAM,
      [0, -0.09, 0.075],
    );
    for (let i = 0; i < 3; i++) p.add(box(W - 0.045, 0.064, 0.06, 0.028), i == 1 ? GOLD : BLUE, [0, -0.16 - i * 0.067, 0.145]); // knee rolls
    p.add(box(0.07, 0.8, 0.1, 0.034), BLUE, [s * 0.132, -0.43, 0.12]).add(box(0.026, 0.72, 0.075, 0.013), DKBLUE, [s * 0.172, -0.43, 0.1]); // outer roll + flap
    p.add(box(0.034, 0.64, 0.06, 0.016), CREAM, [-s * 0.13, -0.47, 0.13]).add(box(0.05, 0.16, 0.16, 0.022), DKBLUE, [-s * 0.14, -0.14, 0.02]); // inner edge + knee block
    for (const [y, h, c] of [
      [-0.43, 0.085, BLUE],
      [-0.53, 0.05, GOLD],
      [-0.625, 0.085, BLUE],
    ])
      p.add(
        box(0.21, h, 0.032, 0.013, (x, Y, z) => [x, Y + s * x * 0.5, z]),
        c,
        [-s * 0.012, y, 0.134],
      );
    for (const y of [-0.3, -0.72]) p.add(box(W + 0.03, 0.022, 0.15, 0.01), INK, [0, y, 0.03]); // straps
    p.add(box(W - 0.012, 0.19, 0.13, 0.05), CREAM, [0, -0.8, 0.115], [-0.6, 0, 0])
      .add(box(W - 0.09, 0.055, 0.04, 0.018), BLUE, [0, -0.775, 0.195], [-0.6, 0, 0])
      .add(box(0.012, 0.1, 0.03, 0.005), STEEL, [0, -0.83, 0.19], [-0.6, 0, 0]);
    p.bend((x, y, z) => [x, y, z - 0.03 * Math.sin(clamp((-y - 0.12) / 0.62, 0, 1) * Math.PI) + (z > 0.05 ? -0.9 * x * x : 0)]); // shin curve, wrapped face
    p.add(box(0.1, 0.1, 0.29, 0.04), BLACK, [0, -0.87, 0.06])
      .add(box(0.105, 0.05, 0.1, 0.02), CREAM, [0, -0.885, 0.15])
      .add(box(0.03, 0.035, 0.3, 0.01), CREAM, [0, -0.918, 0.07])
      .add(box(0.012, 0.03, 0.32, 0.005), STEEL, [0, -0.94, 0.07]);
    return p.build();
  }
  await breathe();
  const padG = sculpted(GOALIE.pad),
    pads = [1, -1].map((s) => {
      const o = inked(padG, shiny), // the skate under it is part of the same sculpt
        h = new T.Group();
      o.scale.x = s;
      h.add(o);
      h.rotation.order = 'YZX';
      G.add(h);
      return h;
    });
  await breathe();
  const torso = new T.Group();
  await breathe();
  G.add(torso);
  // flat art wrapped front and back: left half of the picture is the front, right half is the back
  // paint wrapped right round, by angle, so nothing smears on the sides of a head
  function wrapRound(g, y0, y1) {
    const P = [],
      N = [],
      U = [],
      C = [],
      I = [];
    let o = 0;
    slice(g, (x) => x).forEach((q, f) => {
      const p = q.attributes.position,
        n = q.attributes.normal;
      for (let i = 0; i < p.count; i++) {
        const a = Math.atan2(f ? Math.max(1e-6, p.getX(i)) : Math.min(-1e-6, p.getX(i)), p.getZ(i));
        P.push(p.getX(i), p.getY(i), p.getZ(i));
        N.push(n.getX(i), n.getY(i), n.getZ(i));
        C.push(1, 1, 1);
        U.push(0.5 + a / 6.28319, (p.getY(i) - y0) / (y1 - y0));
      }
      for (const i of q.index.array) I.push(i + o);
      o += p.count;
    });
    const G = new T.BufferGeometry();
    for (const [k, a, s] of [
      ['position', P, 3],
      ['normal', N, 3],
      ['color', C, 3],
      ['uv', U, 2],
    ])
      G.setAttribute(k, new T.Float32BufferAttribute(a, s));
    G.setIndex(I);
    return G;
  }
  function wrapArt(g, xr, y0, y1, split = 0, shade, turn) {
    const O = slice(g, (x, y, z) => z - split),
      P = [],
      N = [],
      U = [],
      C = [],
      I = [];
    let o = 0;
    O.forEach((q, f) => {
      const p = q.attributes.position,
        n = q.attributes.normal;
      for (let i = 0; i < p.count; i++) {
        const x = p.getX(i),
          y = p.getY(i);
        P.push(x, y, p.getZ(i));
        N.push(n.getX(i), n.getY(i), n.getZ(i));
        const v = shade ? shade(x, y, p.getZ(i), n.getX(i), n.getY(i), n.getZ(i)) : 1;
        C.push(v * v, v * v, v);
        // cloth that faces sideways or upward is carried on round the corner (turn: where the corner is, front and top), instead of the picture being pushed straight through him and smeared into streaks there
        const dz = turn ? Math.max(0, f ? turn[0] - p.getZ(i) : p.getZ(i) - 2 * split + turn[0]) : 0,
          xs = x + Math.sign(x) * dz * (turn ? smooth(0.35, 0.85, Math.abs(n.getX(i))) : 0),
          ys = y + dz * (turn ? turn[1] * smooth(0.35, 0.85, n.getY(i)) * smooth(turn[2], turn[2] + 0.06, Math.abs(x)) : 0);
        U.push(f ? clamp((xs + xr) / (2 * xr), 0.002, 0.998) * 0.5 : 0.5 + clamp((xr - xs) / (2 * xr), 0.002, 0.998) * 0.5, clamp((ys - y0) / (y1 - y0), 0.004, 0.996));
      }
      for (const i of q.index.array) I.push(i + o);
      o += p.count;
    });
    const G = new T.BufferGeometry();
    for (const [k, a, s] of [
      ['position', P, 3],
      ['normal', N, 3],
      ['color', C, 3],
      ['uv', U, 2],
    ])
      G.setAttribute(k, new T.Float32BufferAttribute(a, s));
    G.setIndex(I);
    return G;
  }
  await breathe();
  const artMat = (gloss, t) => {
    const m = lit(gloss, 1);
    m.map = t;
    return m;
  };
  await breathe();
  {
    const XR = 0.56, // (wider than he is: the sides of the jersey are painted here too)
      Y0 = -0.09,
      Y1 = 0.76,
      tex = canvasTex(2048, 1024, (x, W, H) => {
        for (const back of [0, 1]) {
          const X = (v) => back * 1024 + ((v + XR) / (2 * XR)) * 1024,
            Yy = (v) => ((Y1 - v) / (Y1 - Y0)) * H;
          x.save();
          x.beginPath();
          x.rect(back * 1024, 0, 1024, H);
          x.clip();
          let g = x.createLinearGradient(0, Yy(0.5), 0, Yy(-0.05));
          g.addColorStop(0, '#2f62e0');
          g.addColorStop(1, '#2350c4');
          x.fillStyle = g;
          x.fillRect(back * 1024, 0, 1024, H);
          // yoke over the shoulders, with piping
          const yoke = () => {
            x.beginPath();
            x.moveTo(X(-XR), Yy(0.33));
            x.lineTo(X(-0.47), Yy(0.33));
            x.quadraticCurveTo(X(-0.33), Yy(0.47), X(-0.27), Yy(0.545));
            x.quadraticCurveTo(X(0), Yy(back ? 0.55 : 0.475), X(0.27), Yy(0.545));
            x.quadraticCurveTo(X(0.33), Yy(0.47), X(0.47), Yy(0.33));
            x.lineTo(X(XR), Yy(0.33));
          };
          yoke();
          x.lineTo(X(XR), 0);
          x.lineTo(X(-XR), 0);
          x.fillStyle = '#fff4e0';
          x.fill();
          yoke();
          x.lineJoin = 'round';
          x.strokeStyle = '#14202b';
          x.lineWidth = 27;
          x.stroke();
          yoke();
          x.strokeStyle = '#ffb02e';
          x.lineWidth = 19;
          x.stroke();
          // hem
          for (const [a, b, c] of [
            [0.012, 0.118, '#fff4e0'],
            [0.036, 0.094, '#ffb02e'],
            [0.052, 0.078, '#fff4e0'],
          ]) {
            x.fillStyle = c;
            x.fillRect(back * 1024, Yy(b), 1024, Yy(a) - Yy(b));
          }
          x.fillStyle = '#14202b';
          for (const y of [0.012, 0.118]) x.fillRect(back * 1024, Yy(y) - 2, 1024, 5);
          // collar
          x.fillStyle = '#1c3f9e';
          x.fillRect(X(-0.16), 0, X(0.16) - X(-0.16), Yy(0.688)); // (beside the collar the picture carries the tops of the shoulders)
          if (!back) {
            x.beginPath();
            x.moveTo(X(-0.13), Yy(0.7));
            x.lineTo(X(0), Yy(0.6));
            x.lineTo(X(0.13), Yy(0.7));
            x.fillStyle = '#1c3f9e';
            x.fill();
            x.strokeStyle = '#ffb02e';
            x.lineWidth = 13;
            x.stroke();
            x.strokeStyle = '#fff4e0';
            x.lineWidth = 6;
            for (let i = 0; i < 4; i++) {
              const y = 0.632 + i * 0.016,
                w = 0.012 + i * 0.013;
              x.beginPath();
              x.moveTo(X(-w), Yy(y));
              x.lineTo(X(w), Yy(y + 0.012 * (i % 2 ? 1 : -1)));
              x.stroke();
            }
          }
          if (back) {
            x.textAlign = 'center';
            x.textBaseline = 'middle';
            x.lineJoin = 'round';
            x.font = '900 56px DG,"Arial Black",system-ui,sans-serif';
            x.fillStyle = '#fff4e0';
            x.fillText('HOOT', X(0), Yy(0.485));
            x.font = '900 300px DG,"Arial Black",system-ui,sans-serif';
            x.strokeStyle = '#ffb02e';
            x.lineWidth = 26;
            x.strokeText('31', X(0), Yy(0.295));
            x.fillStyle = '#fff4e0';
            x.fillText('31', X(0), Yy(0.295));
          } else {
            const w = (0.325 / (2 * XR)) * 1024,
              q = (0.325 / (Y1 - Y0)) * H;
            x.drawImage(owlArt, X(0) - w / 2, Yy(0.31) - q / 2, w, q);
          }
          // cloth folds: long tapered shades, down from the chest plate and in from the armpits
          x.fillStyle = 'rgba(10,22,84,.27)';
          for (const [a, b, c, e, w] of [
            [0.275, 0.4, 0.13, 0.285, 0.03],
            [0.285, 0.335, 0.17, 0.2, 0.026],
            [0.225, 0.255, 0.2, 0.135, 0.022],
            [0.13, 0.205, 0.155, 0.125, 0.014],
            [0.262, 0.2, 0.25, 0.125, 0.016],
            [0.03, 0.128, 0.055, 0.17, 0.012],
          ])
            for (const s of [-1, 1]) {
              const k = s > 0 ? 1 : 0.9,
                dx = c - a,
                dy = e - b,
                l = Math.hypot(dx, dy),
                nx = (-dy / l) * w,
                ny = (dx / l) * w;
              x.beginPath();
              x.moveTo(X(s * k * a), Yy(b));
              x.quadraticCurveTo(X(s * k * (a + dx * 0.4 + nx)), Yy(b + dy * 0.4 + ny), X(s * k * c), Yy(e));
              x.quadraticCurveTo(X(s * k * (a + dx * 0.35 - nx * 0.3)), Yy(b + dy * 0.35 - ny * 0.3), X(s * k * a), Yy(b));
              x.fill();
            }
          // stitching and mesh
          x.setLineDash([11, 8]);
          x.lineWidth = 3;
          x.strokeStyle = 'rgba(10,20,50,.42)';
          for (const d of [-0.021, 0.021]) {
            x.save();
            x.translate(0, (d / (Y1 - Y0)) * H);
            yoke();
            x.stroke();
            x.restore();
          }
          for (const s of [-1, 1]) {
            x.beginPath();
            x.moveTo(X(s * 0.255), Yy(0.5));
            x.quadraticCurveTo(X(s * 0.3), Yy(0.3), X(s * 0.285), Yy(0.12));
            x.stroke();
          }
          x.setLineDash([]);
          x.fillStyle = 'rgba(8,14,50,.17)';
          for (let b = 0, k = 0; b < H; b += 9, k++)
            for (let a = (k % 2) * 5; a < 1024; a += 10) {
              x.beginPath();
              x.arc(back * 1024 + a, b, 1.9, 0, 7);
              x.fill();
            }
          x.restore();
        }
      });
    const under = (x, y, z, nx, ny, nz) =>
        1 -
        0.34 * smooth(0.05, -0.5, ny) * smooth(0.5, 0.15, y) - // below the chest plate
        0.12 * Math.exp(-Math.pow((Math.abs(x) - 0.27) / 0.05, 2) - Math.pow((y - 0.4) / 0.12, 2)) - // where the arm meets the chest (was 0.3 at 0.235: a dark band down each side of the chest that drew the edge of a muscle)
        0.2 * smooth(0.13, 0.05, Math.abs(x)) * smooth(0.56, 0.66, y) * smooth(0, 0.1, z), // under the chin (was 0.35: it read as a cleft between two muscles)
      g = wrapArt(sculpted(BODY.jersey), XR, Y0, Y1, 0.01, under, [0.11, 0.9, 0.15]);
    torso.add(inked(g, artMat(0.16, tex)));
    torso.add(
      new Part()
        .add(box(0.5, 0.25, 0.32, 0.1), GPANT, [0, -0.065, -0.005])
        .add(cyl(0.064, 0.1, 0.2, 20), GNECK, [0, 0.775, 0.05], [0.35, 0, 0]) // his neck: it narrows, leans forward and runs up into the head (it was a short wide disc whose shiny top showed between collar and mask)
        .build(),
    );
    // what you see of his neck: padded, filling the jersey's collar and going up into the mask (the thin one above is what the puck hits)
    {
      const o = torso.children[1].children[0],
        was = o.geometry,
        N = [[0.66, 0.03, 0.09, 0.07], [0.72, 0.034, 0.096, 0.076], [0.752, 0.037, 0.1, 0.08], [0.77, 0.04, 0.1, 0.081], [0.784, 0.043, 0.093, 0.077], [0.79, 0.045, 0.086, 0.073], [0.88, 0.076, 0.082, 0.074]],
        P = [],
        I = [];
      N.forEach(([y, z, a, b], j) => {
        for (let i = 0; i <= 20; i++) {
          const t = (i / 20) * 6.28319;
          P.push(Math.sin(t) * a, y, z + Math.cos(t) * b);
          if (j && i) {
            const k = j * 21 + i;
            I.push(k - 22, k - 21, k - 1, k - 21, k, k - 1);
          }
        }
      });
      const g = new T.BufferGeometry();
      g.setAttribute('position', new T.Float32BufferAttribute(P, 3));
      g.setIndex(I);
      g.computeVertexNormals();
      o.geometry = new Part()
        .add(box(0.5, 0.25, 0.32, 0.1), GPANT, [0, -0.065, -0.005])
        .add(g, (x, y) => (y > 0.74 && y < 0.78 ? '#2c3843' : GNECK))
        .build(false).children[0].geometry;
      o.hit = { p: was.attributes.position, I: was.index.array };
      torso.children[1].children[1].geometry = o.geometry;
    }
  }
  await breathe();
  const head = new T.Group();
  await breathe();
  torso.add(head);
  await breathe();
  {
    // the edge of the opening, sitting on the mask; k > 1 bulges the cage out in the middle
    // The shell of a present-day mask, worked out here from a few measurements (y: 0 is the jaw line, front is +z): tall and close to the head, a crown that slopes back,
    // a long chin that drops below the jaw and juts forward, sides that sweep down into it and stop behind the ear, where a separate plate covers the back of the head.
    const prof = (T, y) => {
        let i = 1;
        while (i < T.length - 1 && y > T[i][0]) i++;
        const a = T[Math.max(0, i - 2)],
          b = T[i - 1],
          c = T[i],
          d = T[Math.min(T.length - 1, i + 1)],
          t = clamp((y - b[0]) / (c[0] - b[0]), 0, 1),
          m0 = ((c[1] - a[1]) / (c[0] - a[0])) * (c[0] - b[0]),
          m1 = ((d[1] - b[1]) / (d[0] - b[0])) * (c[0] - b[0]);
        return b[1] * (2 * t * t * t - 3 * t * t + 1) + m0 * (t * t * t - 2 * t * t + t) + c[1] * (3 * t * t - 2 * t * t * t) + m1 * (t * t * t - t * t);
      },
      SW = [[-0.075, 0.012], [-0.066, 0.032], [-0.04, 0.062], [0, 0.093], [0.05, 0.115], [0.11, 0.129], [0.18, 0.134], [0.235, 0.129], [0.278, 0.113], [0.304, 0.09], [0.319, 0.058], [0.325, 0.004]], // half width
      SF = [[-0.075, 0.172], [-0.066, 0.186], [-0.04, 0.197], [0, 0.194], [0.05, 0.187], [0.11, 0.184], [0.18, 0.179], [0.228, 0.165], [0.268, 0.138], [0.298, 0.099], [0.317, 0.052], [0.325, 0.004]], // front
      SB = [[-0.075, 0.15], [-0.066, 0.112], [-0.04, 0.05], [0, -0.026], [0.05, -0.084], [0.11, -0.126], [0.18, -0.144], [0.235, -0.141], [0.278, -0.125], [0.304, -0.1], [0.319, -0.062], [0.325, -0.004]], // back
      PE = 0.86, // how square it is seen from above
      shellAt = (th, y) => {
        const c = Math.cos(th),
          d = Math.sin(th),
          f = prof(SF, y),
          b = prof(SB, y),
          m = (f + b) / 2;
        return [prof(SW, y) * Math.sign(d) * Math.pow(Math.abs(d), PE), y, m + ((f - b) / 2) * Math.sign(c) * Math.pow(Math.abs(c), PE)];
      },
      shellZ = (x, y) => {
        const f = prof(SF, y),
          b = prof(SB, y);
        return (f + b) / 2 + ((f - b) / 2) * Math.pow(Math.max(0, 1 - Math.pow(Math.min(1, Math.abs(x) / prof(SW, y)), 2 / PE)), PE / 2);
      },
      // the face opening: wide at the eyes, narrowing to the chin
      OY = 0.127,
      OH = 0.097,
      OW = (y) => 0.112 - 0.034 * smooth(OY + 0.01, OY - OH, y),
      seat = (x, y, k = 1) => shellZ(x, y) - 0.002 + 0.03 * k * Math.max(0, 1 - Math.pow(x / OW(y), 2) - Math.pow((y - OY) / OH, 2)),
      rim = (a, m = 1) => {
        const c = Math.cos(a),
          d = Math.sin(a),
          y = OY + Math.sign(d) * Math.pow(Math.abs(d), 0.78) * OH * m,
          x = Math.sign(c) * Math.pow(Math.abs(c), 0.78) * OW(y) * m;
        return [x, y, seat(x, y)];
      },
      // where the shell stops: behind the ear, further back over the crown, and along a jaw line that climbs toward the ear
      edge = (x, y, z) => Math.min(z + 0.052 + 0.07 * smooth(0.2, 0.33, y), y + 0.2 - 0.3 * smooth(0.16, -0.08, z));
    const Y0 = -0.1,
      Y1 = 0.39,
      W = 2048,
      H = 1024,
      A = (deg) => W / 2 + (deg / 360) * W, // angle round the head: 0 is the front, + his left
      Yy = (v) => ((Y1 - v) / (Y1 - Y0)) * H,
      tex = canvasTex(W, H, (x) => {
        x.lineJoin = x.lineCap = 'round';
        x.fillStyle = '#2a5bd7';
        x.fillRect(0, 0, W, H);
        const path = (P, s) => {
            x.beginPath();
            P.forEach((p, i) => (i ? (p.length > 2 ? x.quadraticCurveTo(A(s * p[0]), Yy(p[1]), A(s * p[2]), Yy(p[3])) : x.lineTo(A(s * p[0]), Yy(p[1]))) : x.moveTo(A(s * p[0]), Yy(p[1]))));
            x.closePath();
          },
          both = (P, c, w = 7) => {
            for (const s of [-1, 1]) {
              path(P, s);
              x.fillStyle = c;
              x.fill();
              if (w) {
                x.lineWidth = w;
                x.strokeStyle = '#14202b';
                x.stroke();
              }
            }
          };
        // feathers down each side: long, overlapping, all swept back the same way from the cage to the ear, each with a quill line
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
        const C3 = ['#fff4e0', '#ffb02e'];
        for (const [i, y0, y1, l] of [
          [0, -0.05, 0.02, 116],
          [1, -0.012, 0.066, 128],
          [0, 0.03, 0.118, 142],
          [1, 0.082, 0.176, 152],
          [0, 0.142, 0.232, 160],
        ])
          quill([[44, y0 + 0.012], [72, y0 - 0.012, l, y1 + 0.006], [l - 30, y1 + 0.03, 52, y0 + 0.062]], C3[i], [56, y0 + 0.034, 84, y0 + 0.028, l - 16, y1 + 0.006]);
        {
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
          brow('#1c3f9e', 1);
          x.restore();
        }
        path([[-5, 0.27], [0, 0.278, 5, 0.27], [3.4, 0.254, 0, 0.24], [-3.4, 0.254, -5, 0.27]], 1);
        x.fillStyle = '#fff4e0';
        x.fill();
        x.lineWidth = 7;
        x.strokeStyle = '#14202b';
        x.stroke();
        // the plate behind the head, in blue with a gold edge
        for (const s of [-1, 1]) {
          const E = [];
          for (let i = 0; i <= 30; i++) {
            const y = i < 7 ? -0.2 + 0.3 * smooth(0.16, -0.08, -0.007 * i) : mix(0.0887, 0.2961, (i - 6) / 24),
              z = i < 7 ? -0.007 * i : -0.052 - 0.07 * smooth(0.2, 0.33, y),
              f = prof(SF, y),
              b = prof(SB, y),
              u = Math.min(1, Math.abs((z - (f + b) / 2) / ((f - b) / 2)));
            E.push([(Math.atan2(prof(SW, y) * Math.pow(1 - Math.pow(u, 2 / PE), PE / 2), z) * 180) / Math.PI, y]);
          }
          path([...E, [181, 0.2975], [181, -0.01]], s);
          x.fillStyle = '#1c3f9e';
          x.fill();
          x.beginPath();
          x.moveTo(A(s * 181), Yy(0.079));
          x.lineTo(A(s * 152), Yy(0.081));
          x.quadraticCurveTo(A(s * 126), Yy(0.085), A(s * 123.5), Yy(0.118));
          for (const [a, y] of E) if (y > 0.13) x.lineTo(A(s * Math.min(180, a + 9)), Yy(y - 0.02 * smooth(0.2, 0.28, y)));
          x.lineTo(A(s * 181), Yy(0.2761));
          for (const [w, c] of [[30, '#14202b'], [18, '#ffb02e']]) {
            x.lineWidth = w;
            x.strokeStyle = c;
            x.stroke();
          }
        }
        x.strokeStyle = '#14202b';
        // number on the chin and on the back plate
        x.textAlign = 'center';
        x.textBaseline = 'middle';
        for (const [a, y, z] of [
          [0, -0.026, 62],
          [180, 0.2, 150],
          [-180, 0.2, 150],
        ]) {
          x.font = `900 ${z}px DG,"Arial Black",system-ui,sans-serif`;
          x.lineWidth = z * 0.16;
          x.strokeText('31', A(a), Yy(y));
          x.fillStyle = '#ffb02e';
          x.fillText('31', A(a), Yy(y));
        }
        // rubber edge round the opening
        x.lineWidth = 24;
        x.strokeStyle = '#26313c';
        x.beginPath();
        for (let i = 0; i <= 80; i++) {
          const [a, b, c] = rim((i / 80) * 6.2832, 1);
          x.lineTo(A((Math.atan2(a, c) * 180) / Math.PI), Yy(b));
        }
        x.stroke();
        // breathing holes along the jaw, one over the ear, two slots on the crown
        for (const s of [-1, 1]) {
          for (const [a, b, w, h, q] of [
            [62, 0.268, 17, 15, 0],
            [84, 0.262, 17, 15, 0],
            [74, 0.226, 17, 15, 0],
            [66, 0.012, 15, 14, 0],
            [40, 0.303, 24, 7, -0.25],
          ]) {
            x.save();
            x.translate(A(s * a), Yy(b));
            x.rotate(-s * q);
            x.beginPath();
            x.ellipse(0, 0, w + 6, h + 6, 0, 0, 7);
            x.fillStyle = '#dfe8ee';
            x.fill();
            x.beginPath();
            x.ellipse(0, 0, w, h, 0, 0, 7);
            x.fillStyle = '#10181f';
            x.fill();
            x.restore();
          }
        }
      });
    const hole = (x, y, z) => (z > 0.02 ? Math.pow(Math.abs(x) / OW(y), 2.56) + Math.pow(Math.abs(y - OY) / OH, 2.56) - 1 : 1),
      grid = (() => {
        const P = [],
          I = [],
          nu = 64,
          YS = [];
        for (let j = 0; j <= 30; j++) YS.push(-0.075 + (0.377 * j) / 30);
        YS.push(0.31, 0.317, 0.3205, 0.323, 0.3245, 0.325);
        YS.sort((a, b) => a - b);
        const nv = YS.length - 1;
        for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) P.push(...shellAt(-Math.PI + (2 * Math.PI * i) / nu, YS[j]));
        for (let j = 0; j < nv; j++)
          for (let i = 0; i < nu; i++) {
            const a = j * (nu + 1) + i;
            I.push(a, a + 1, a + nu + 1, a + 1, a + nu + 2, a + nu + 1);
          }
        const g = new T.BufferGeometry();
        g.setAttribute('position', new T.Float32BufferAttribute(P, 3));
        g.setIndex(I);
        g.computeVertexNormals();
        return g;
      })(),
      plate = (x, y, z) => Math.min(-z - 0.078 - 0.07 * smooth(0.2, 0.33, y), 1 - Math.pow(Math.abs(y - 0.172) / 0.118, 3) - Math.pow(Math.abs(x) / 0.112, 3)), // the plate behind the head
      shell = wrapRound(slice(slice(grid, (x, y, z) => Math.max(edge(x, y, z), plate(x, y, z)))[1], hole)[1], Y0, Y1);
    const p = new Part(),
      D = '#c78f6b';
    p.add(ball(0.118, 28, 18), '#10181f', [0, 0.158, 0], [0, 0, 0], [0.99, 1.2, 0.9]);
    // the man inside: brow, narrowed eyes, nose
    p.add(ball(0.09, 26, 18), SKIN, [0, 0.128, 0.05], [0, 0, 0], [0.98, 1.12, 0.86])
      .add(ball(0.019, 14, 10), SKIN, [0, 0.112, 0.128], [0.3, 0, 0], [0.85, 1.25, 0.8])
      .add(box(0.05, 0.008, 0.01, 0.004), '#8a4a3a', [0, 0.077, 0.117]);
    for (const q of [-1, 1]) {
      p.add(ball(0.0215, 18, 12), '#f8fbff', [q * 0.037, 0.146, 0.116], [0, q * 0.3, q * 0.1], [1.15, 0.72, 0.5])
        .add(ball(0.0112, 14, 10), '#3b2a1e', [q * 0.0335, 0.1435, 0.1235], [0, q * 0.2, 0], [1, 1, 0.5])
        .add(ball(0.0055, 8, 6), '#0c1116', [q * 0.033, 0.1435, 0.1285], [0, 0, 0], [1, 1, 0.5]);
      p.add(ball(0.0235, 18, 10), D, [q * 0.0365, 0.1535, 0.1135], [0.25, q * 0.3, q * 0.3], [1.2, 0.45, 0.62]).add(
        box(0.05, 0.0125, 0.016, 0.006),
        '#3b2a1e',
        [q * 0.038, 0.1665, 0.1175],
        [0, q * 0.3, q * 0.3],
      );
    }
    // The cage is its own piece: a frame bent round the front that laps over the edge of the opening and stands a finger's width off the shell, with the wires inside it.
    // (t: angle round the head from the middle of the face, y: height)
    const CAGE = '#dfe8ee',
      CY = (t, y) => {
        const v = shellAt(t, y),
          e = 0.013 + 0.007 * Math.cos(t);
        return [v[0] * 1.03 + Math.sin(t) * e, y, v[2] + Math.cos(t) * e + 0.006];
      },
      wire = (L, q = 0.0042, n = 20) => {
        p.add(tube(L.map(([t, y]) => CY(t, y)), q, n), CAGE);
        // thin wire gets a thin line (see farInk), so from up the ice the cage is still bars with a face behind them, not a black grille
        const N = p.l[p.l.length - 1][0].attributes.normal.array;
        for (let i = 0; i < N.length; i++) N[i] *= q > 0.005 ? 0.65 : 0.36;
      },
      both2 = (L, q, n) => {
        wire(L, q, n);
        wire(L.map(([t, y]) => [-t, y]), q, n);
      },
      TOP = 0.223,
      top = (t) => TOP - 0.012 * t * t,
      low = (t) => 0.018 + 0.03 * t * t,
      side = (y) => mix(0.62, 1.12, smooth(0.0, 0.16, y)), // how far round the frame reaches at each height: in at the chin, out past the eyes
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
    {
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
    // a rubber trim along the cut edge of the shell, and the elastic straps that hold the back plate on
    for (const q of [-1, 1]) {
      const L = [],
        at = (y, z) => {
          const f = prof(SF, y),
            b = prof(SB, y),
            u = clamp((z - (f + b) / 2) / ((f - b) / 2), -1, 1);
          return [q * prof(SW, y) * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(u), 2 / PE)), PE / 2), y, z];
        };
      for (let i = 0; i <= 14; i++) {
        const z = mix(0.15, -0.052, i / 14);
        L.push(at(Math.max(-0.088, -0.2 + 0.3 * smooth(0.16, -0.08, z)), z));
      }
      for (let i = 1; i <= 14; i++) {
        const y = mix(0.08, 0.3, i / 14);
        L.push(at(y, -0.052 - 0.07 * smooth(0.2, 0.33, y)));
      }
      p.add(tube(L, 0.0052, 44), '#26313c');
      for (const y of [0.225, 0.1]) {
        const S_ = [];
        for (let i = 0; i <= 5; i++) {
          const v = shellAt(q * mix(1.5, 2.45, i / 5), y);
          S_.push([v[0] * 1.015, v[1], v[2] * 1.015]);
        }
        p.add(tube(S_, 0.006, 10), '#10181f').add(ball(0.0065, 8, 6), '#dfe8ee', S_[0]);
      }
    }
    // All of the above is what the puck hits: that stays as it was (patches() takes it from here). What you see is the same mask fitted to a man's head:
    let held = 1; // how dear the next parts are to the light levels (see slim): 1 his face, 2 the cage, ink line and all, 0 may lose points, 3 that too and no line (nor has 1)
    const was = p.build(false).children[0].geometry,
      hp = new Part(),
      hold = [],
      // a surface from a function of two numbers, 0 to 1 each (the first to his left, the second up)
      sheet = (nu, nv, f) => {
        const P = [],
          I = [];
        for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) P.push(...f(i / nu, j / nv));
        for (let j = 0; j < nv; j++)
          for (let i = 0; i < nu; i++) {
            const a = j * (nu + 1) + i;
            I.push(a, a + 1, a + nu + 1, a + 1, a + nu + 2, a + nu + 1);
          }
        const g = new T.BufferGeometry();
        g.setAttribute('position', new T.Float32BufferAttribute(P, 3));
        g.setIndex(I);
        g.computeVertexNormals();
        return g;
      },
      // on with it; l: how much of the ink line it gets (short normals, see farInk)
      // n: turned this much toward the front and down, d (the blue light along his edges has no business inside a mask)
      wear = (g, c, l = 1, n = 0, d = 0) => {
        hp.add(g, c);
        for (let i = g.attributes.position.count; i--; ) hold.push(held);
        const N = hp.l[hp.l.length - 1][0].attributes.normal.array;
        for (let i = 0; i < N.length; i += 3) {
          const k = l / Math.hypot((N[i] *= 1 - n), (N[i + 1] = mix(N[i + 1], -d, n)), (N[i + 2] = mix(N[i + 2], 1, n)));
          for (let j = 0; j < 3; j++) N[i + j] *= k;
        }
      },
      hill = (x, w, y, h) => Math.exp(-(x * x) / (w * w) - (y * y) / (h * h));
    // the shell you see: the chin a little shorter, the back plate coming up under the shell's edge instead of standing off behind a gap. Half the triangles, same outline
    const short = (y) => (y < 0.02 ? 0.02 + (y - 0.02) * (1 - 0.2 * smooth(0.02, -0.06, y)) : y),
      part = (g, q, f) => slice(g, f)[q];
    {
      const YS = [-0.0765, -0.075, -0.066, -0.054, -0.04, -0.022, 0, 0.02, 0.04, 0.06, 0.082, 0.105, 0.13, 0.155, 0.18, 0.2, 0.218, 0.235, 0.252, 0.268, 0.282, 0.295, 0.306, 0.315, 0.3215, 0.325],
        nv = YS.length - 1,
        front = sheet(46, nv, (u, v) => {
          const y = YS[Math.round(v * nv)],
            k = shellAt((2 * u - 1) * 3.14159, y);
          return v ? [k[0], short(y), k[2]] : [0, short(y), 0.161]; // (closed under the chin: there was a hole)
        }),
        back = sheet(14, 10, (u, v) => {
          const y = mix(0.03, 0.302, v),
            k = shellAt(mix(1.75, 4.5332, u), y),
            m = (prof(SF, y) + prof(SB, y)) / 2,
            e = 0.985;
          return [k[0] * e, y, m + (k[2] - m) * e];
        }),
        f = part(part(front, 1, edge), 1, hole),
        b = part(back, 1, (x, y, z) => 1 - Math.pow(Math.max(0, 0.15 - y) / 0.095, 4) - Math.pow(Math.max(0, Math.abs(x) - 0.06) / 0.075, 4) * smooth(0.14, 0.06, y)),
        join = new T.BufferGeometry(),
        n = f.attributes.position.count;
      for (const k of ['position', 'normal']) join.setAttribute(k, new T.Float32BufferAttribute([...f.attributes[k].array, ...b.attributes[k].array], 3));
      join.setIndex([...f.index.array, ...[...b.index.array].map((i) => i + n)]);
      head.add(inked(wrapRound(join, Y0, Y1), artMat(0.7, tex)));
      head.children[0].children[0].hit = { p: shell.attributes.position, I: shell.index.array };
    }
    // ---- his face, as wide as the padding leaves room for and a finger behind the cage: brow, sunk eyes, cheeks, nose, lips, chin
    const FW = [[-0.005, 0.03], [0.012, 0.052], [0.035, 0.07], [0.07, 0.086], [0.11, 0.096], [0.155, 0.101], [0.2, 0.099], [0.24, 0.088]],
      FF = [[-0.005, 0.12], [0.012, 0.146], [0.035, 0.157], [0.06, 0.152], [0.08, 0.157], [0.11, 0.155], [0.15, 0.151], [0.18, 0.158], [0.21, 0.155], [0.24, 0.142]],
      NO = [[0.094, 0], [0.101, 0.008], [0.109, 0.022], [0.116, 0.0235], [0.13, 0.016], [0.148, 0.0085], [0.165, 0.003], [0.18, 0]], // how far the nose stands out
      skinZ = (x, y) => {
        const w = prof(FW, y),
          s = Math.min(1, Math.abs(x) / w),
          e = Math.abs(x);
        return (
          0.03 +
          (prof(FF, y) - 0.03) * Math.pow(Math.max(0, 1 - Math.pow(s, 2.3)), 0.42) +
          (y > 0.094 && y < 0.18 ? prof(NO, y) * Math.exp(-Math.pow(x / mix(0.0145, 0.0085, smooth(0.106, 0.15, y)), 2)) : 0) +
          0.006 * hill(e - 0.034, 0.03, y - 0.1765, 0.009) -
          0.011 * hill(e - 0.043, 0.02, y - 0.152, 0.014) +
          0.005 * hill(e - 0.054, 0.02, y - 0.115, 0.018) +
          0.0045 * hill(x, 0.024, y - 0.0865, 0.005) +
          0.0055 * hill(x, 0.019, y - 0.0735, 0.005) -
          0.005 * hill(x, 0.022, y - 0.061, 0.006) +
          0.006 * hill(x, 0.02, y - 0.042, 0.013)
        );
      },
      SHADE = '#c78f6b',
      YF = [0.01, 0.024, 0.036, 0.048, 0.058, 0.066, 0.072, 0.077, 0.082, 0.087, 0.093, 0.098, 0.103, 0.108, 0.113, 0.12, 0.128, 0.136, 0.143, 0.15, 0.158, 0.166, 0.173, 0.18, 0.19, 0.205, 0.228];
    wear(
      sheet(22, YF.length - 1, (u, v) => {
        const s = u * 2 - 1,
          y = YF[Math.round(v * (YF.length - 1))],
          x = prof(FW, y) * Math.sin(1.5708 * (0.5 * s + 0.5 * s * s * s));
        return [x, y, skinZ(x, y)];
      }),
      (x, y) => {
        const e = Math.abs(x);
        return hill(e - 0.043, 0.024, y - 0.158, 0.011) > 0.45 || hill(x, 0.011, y - 0.0985, 0.0045) > 0.5 || hill(x, 0.016, y - 0.061, 0.005) > 0.5 ? SHADE : hill(x, 0.026, y - 0.08, 0.0095) > 0.45 ? '#c9805f' : SKIN;
      },
      0.3,
    );
    // flat paint laid on the face: a sheet of it given by its place across and up, d in front of the skin
    const laid = (q, nu, nv, f, c, l = 0.01) =>
      wear(
        sheet(nu, nv, (u, v) => {
          const [x, y, d] = f(q > 0 ? u : 1 - u, v);
          return [q * x, y, skinZ(x, y) + d];
        }),
        c,
        l,
        0.55,
        0.2,
      );
    for (const q of [-1, 1]) {
      // the eye: the white, the iris and its pupil under a heavy lid that drops toward the nose (x from the nose outwards)
      const lid = (x) => 0.1555 + 0.0035 * smooth(0.022, 0.05, x) - 0.0075 * smooth(0.05, 0.068, x) - 0.0035 * smooth(0.032, 0.022, x),
        bag = (x) => 0.1425 + 0.0085 * Math.pow(Math.abs(x - 0.043) / 0.022, 2.4),
        cut = (x, y) => clamp(y, Math.min(bag(x), lid(x)), lid(x)),
        disc = (x0, y0, r, d) => (u, v) => {
          const a = u * 6.28319,
            k = (1 - v) * r,
            x = x0 + Math.cos(a) * k;
          return [x, cut(x, y0 + Math.sin(a) * k), d + 0.0012 * v];
        };
      laid(q, 10, 2, (u, v) => {
        const x = mix(0.0215, 0.0655, u);
        return [x, mix(Math.min(bag(x), lid(x)), lid(x), v), 0.0025 + 0.0035 * Math.sin(3.1416 * u)];
      }, '#f4f8fc');
      laid(q, 14, 2, disc(0.0405, 0.1495, 0.0105, 0.0068), '#3b2a1e');
      laid(q, 10, 1, disc(0.0403, 0.1493, 0.0058, 0.0086), '#0c1116');
      laid(q, 6, 1, disc(0.0435, 0.1525, 0.0021, 0.0102), '#ffffff');
      // the lid's edge, dark, thickest over the middle
      laid(q, 12, 1, (u, v) => {
        const x = mix(0.0185, 0.0695, u);
        return [x, lid(x) - 0.001 + v * (0.0015 + 0.0045 * Math.sin(3.1416 * Math.min(1, u * 0.9 + 0.1))), 0.0092 - 0.0005 * v];
      }, '#2a1c14');
      // the brow: a wedge, low at the nose
      wear(
        sheet(9, 6, (u, v) => {
          const t = q > 0 ? u : 1 - u,
            x = mix(0.0125, 0.073, t),
            a = (0.5 - v) * 6.28319,
            y = 0.1675 + 0.0165 * Math.sin(t * 1.9) - 0.002 * t,
            k = Math.pow(Math.sin(3.1416 * clamp(t * 0.9 + 0.07, 0, 1)), 0.45);
          return [q * x, y - Math.sin(a) * mix(0.0088, 0.0048, t) * k, skinZ(x, y) + 0.001 + Math.cos(a) * 0.006 * k];
        }),
        '#3b2a1e',
        0.01,
      );
    }
    laid(1, 8, 1, (u, v) => [mix(-0.025, 0.025, u), 0.0797 - 0.0035 * Math.pow(2 * u - 1, 2) + (v - 0.5) * 0.0038 * Math.sin(3.1416 * mix(0.15, 0.85, u)), 0.0022], '#7c3f31');
    // ---- the padding: from a rubber lip on the edge of the opening in to his forehead, cheeks and chin, so there is no way past his face
    wear(
      sheet(44, 4, (u, v) => {
        const a = u * 6.28319,
          i = Math.round(v * 4),
          [x, y, z] = rim(a, [1.035, 1, 0.965, 0.93, 0.86][i]);
        if (i < 4) return [x, y, shellZ(x, y) + [0.0005, 0.0045, 0.001, -0.011][i]];
        const X = clamp(x, -0.93 * prof(FW, y), 0.93 * prof(FW, y));
        return [X, y, skinZ(X, y) - 0.003];
      }),
      (x, y, z) => (z > shellZ(x, y) - 0.004 ? '#222c36' : '#121920'),
      0.35,
      0.8,
      0.75,
    );
    held = 3;
    // behind it, and behind the gap before the back plate: a dark cap as deep as the shell
    wear(ball(0.112, 16, 10).scale(1, 1.2, 0.86).translate(0, 0.158, 0), '#10181f');
    wear(
      sheet(18, 8, (u, v) => {
        const y = mix(-0.01, 0.298, v),
          [x, , z] = shellAt(mix(1.45, 4.833, u), y),
          m = (prof(SF, y) + prof(SB, y)) / 2;
        return [x * 0.945, y, m + (z - m) * 0.95];
      }),
      '#1b242d',
      0.1,
    );
    // ---- the cage, sitting on the shell: its frame lies on the edge of the opening and only the wires bow out, a finger clear of his nose
    const CG = (t, y) => {
        const v = shellAt(t, y),
          e = 0.0068 + 0.0185 * Math.sqrt(Math.max(0, 1 - Math.pow(t / side(y), 2)) * Math.max(0, 1 - Math.pow((y - 0.12) / 0.108, 2)));
        return [v[0] + Math.sin(t) * e, y, v[2] + Math.cos(t) * e];
      },
      bar = (L, q = 0.0042, n = 14) => wear(tube(L.map(([t, y]) => CG(t, y)), q, n), CAGE, q > 0.005 ? 0.65 : 0.36),
      bar2 = (L, q, n) => (bar(L, q, n), bar(L.map(([t, y]) => [-t, y]), q, n));
    held = 2;
    bar(F, 0.0062, 56);
    bar2([[0, 0.196], [0.24, 0.2], [0.55, 0.194], [0.86, 0.17], [side(0.14), 0.14]], 0.0044, 16);
    bar2([[0, 0.146], [0.16, 0.12], [0.36, 0.108], [0.66, 0.11], [side(0.126), 0.126]], 0.0044, 16);
    bar([[0, top(0)], [0, 0.196], [0, 0.17], [0, 0.146], [0, 0.11], [0, 0.076], [0, 0.046], [0, low(0)]], 0.0042, 18);
    bar2([[0.42, top(0.42)], [0.4, 0.198]], 0.0042, 5);
    bar2([[0.84, top(0.84)], [0.8, 0.176]], 0.0042, 5);
    for (const [y, d] of [[0.078, 0.004], [0.047, 0.002]]) bar(Array.from({ length: 9 }, (_, i) => [(i / 4 - 1) * side(y), y + d * (1 - Math.pow(i / 4 - 1, 2))]), 0.0042, 18);
    bar2([[0.34, 0.108], [0.3, 0.07], [0.24, low(0.24)]], 0.0042, 10);
    bar2([[0.68, 0.11], [0.58, 0.07], [0.46, low(0.46)]], 0.0042, 10);
    held = 0;
    // flat bands lying on the shell: from one place (angle, height) to another, w wide, o off it; and a stud
    const band = (a, b, w, c, o0 = 0.001, o1 = o0, n = 6) =>
        wear(
          sheet(n, 3, (u, v) => {
            const i = Math.round(v * 3),
              t = mix(a[0], b[0], a[0] < b[0] ? u : 1 - u),
              s = (t - a[0]) / (b[0] - a[0]),
              y = mix(a[1], b[1], s) + w * [-1, -0.8, 0.8, 1][i],
              p_ = shellAt(t, y),
              e = mix(o0, o1, s) + (i % 3 ? 0.0045 : 0);
            return [p_[0] + Math.sin(t) * e, y, p_[2] + Math.cos(t) * e];
          }),
          c,
          0.4,
        ),
      stud = (t, y, r, o) => {
        const v = shellAt(t, y);
        wear(ball(r, 8, 6).scale(1, 1, 0.42).rotateY(t).translate(v[0] + Math.sin(t) * o, y, v[2] + Math.cos(t) * o), CAGE, 0.01);
      };
    for (const q of [-1, 1]) {
      // what holds the cage: a clip over the frame at each corner and at the ear
      for (const [t, y] of [[0.66, TOP + 0.002], [0.42, 0.014]]) {
        const v = CG(q * t, y);
        wear(cyl(0.0095, 0.0095, 0.012, 10).rotateX(1.5708).rotateY(q * t * 0.8).translate(...v), '#26313c', 0.5);
        wear(ball(0.0062, 8, 6).translate(v[0] + Math.sin(q * t) * 0.006, v[1], v[2] + Math.cos(t) * 0.006), CAGE, 0.3);
      }
      band([q * 1.02, 0.15], [q * 1.36, 0.153], 0.0125, '#26313c', 0.006, 0.001, 5);
      stud(q * 1.3, 0.1525, 0.0075, 0.005);
      // the elastic that holds the back plate on, flat round the back, a stud at each end
      for (const y of [0.228, 0.1]) {
        band([q * 1.5, y], [q * 2.42, y + 0.006], 0.0085, '#10181f', 0.001, 0.001, 8);
        stud(q * 1.55, y, 0.0062, 0.0045);
        stud(q * 2.37, y + 0.006, 0.0062, 0.0045);
      }
      // rubber along the cut edge of the shell, from under the chin up past the ear and over the crown
      const L = [];
      for (let i = 0; i <= 26; i++) {
        const z = mix(0.0295, -0.052, Math.min(1, i / 11)),
          y = i < 12 ? -0.2 + 0.3 * smooth(0.16, -0.08, z) : mix(0.0887, 0.2961, (i - 11) / 15),
          e = i < 12 ? z : -0.052 - 0.07 * smooth(0.2, 0.33, y),
          f = prof(SF, y),
          b = prof(SB, y),
          u = clamp((e - (f + b) / 2) / ((f - b) / 2), -1, 1);
        L.push([q * (i % 26 ? prof(SW, y) * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(u), 2 / PE)), PE / 2) : 0), short(y), e]);
      }
      wear(tube(L, 0.0048, 40), '#26313c', 0.6);
    }
    head.add(hp.build(true, shiny));
    head.children[1].children[0].hit = { p: was.attributes.position, I: was.index.array };
    Object.assign(head.children[1].children[0], { thin: true, hold });
    head.position.set(0, 0.735, 0.07);
    head.scale.setScalar(1.12); // a mask is about a third as wide as he is across the shoulders; his was nearer a fifth
  }
  // His pants: a wide padded leg from the hip to just above the knee (0 to 1 along it, front of the thigh toward +z), a round seat end behind the hip, a hem, a thigh guard on the front and a stripe down the outside.
  const thigh = [1, -1].map((s) => {
    // (the leg below the hem used to end in a flat cut, a stub pushed into the back of the pad: it now swells into a knee and rounds off)
    const Y = [-0.3, -0.27, -0.2, -0.1, 0, 0.25, 0.5, 0.72, 0.8, 0.81, 0.93, 1, 1.06, 1.1, 1.115],
      A = [0, 0.065, 0.113, 0.141, 0.15, 0.15, 0.147, 0.143, 0.146, 0.095, 0.088, 0.09, 0.078, 0.048, 0],
      B = [0, 0.065, 0.113, 0.141, 0.15, 0.15, 0.145, 0.138, 0.141, 0.095, 0.09, 0.096, 0.084, 0.052, 0],
      g = warp(new T.CylinderGeometry(1, 1, 1, 24, 14), (x, y, z) => {
        const i = Math.round((0.5 - y) * 14),
          l = Math.hypot(x, z) || 1,
          c = x / l,
          d = z / l;
        return [-Math.sign(c) * Math.pow(Math.abs(c), 0.72) * A[i] * (l > 0.5), Y[i], Math.sign(d) * Math.pow(Math.abs(d), 0.72) * B[i] * (l > 0.5)];
      }),
      t = new Part()
        .add(g, (x, y) => (y > 0.805 ? INK : y > 0.76 ? GPHEM : GPANT))
        .add(box(0.2, 0.5, 0.05, 0.02), GPAD, [0, 0.43, 0.125])
        .add(soften(new T.BoxGeometry(0.012, 0.86, 0.04)), GPIPE, [-s * 0.1475, 0.34, -0.01])
        .build();
    G.add(t);
    return t;
  });
  await breathe();
  const arms = [1, -1].map(() => sleeve(G, [BLUE, DKBLUE, CREAM, GOLD, CREAM], 0.128, 0.07));
  await breathe();
  const mitt = inked(sculpted(GOALIE.mitt), shiny),
    block = inked(sculpted(GOALIE.block), shiny);
  await breathe();
  mitt.scale.setScalar(0.94);
  await breathe();
  block.scale.setScalar(0.94);
  await breathe();
  G.add(mitt, block);
  await breathe();
  const mittG = mitt.children[0].geometry,
    mP = mittG.attributes.position.array.slice(),
    mN = mittG.attributes.normal.array.slice();
  // The glove is stored opened flat: x across from the break (+ is the finger side), z toward the shooter. Below RIG is the cuff, which stays put.
  // Closing rolls both sides up along the break like a book, so the leather keeps its length and the pocket stays a pocket.
  let mK = -1,
    mPK = 0; // (how far the play has it shut; what is shown may be shut sooner: see khold)
  const mF = new Float32Array(442 * 4),
    mI = Int32Array.from([...Array(mP.length / 3).keys()].filter((i) => mP[i * 3 + 1] > -0.118), (i) => i * 3), // the part that folds
    mT = Float32Array.from(mI, (i) => mP[i] * 1000 + 220 - Math.floor(mP[i] * 1000 + 220)),
    mJ = Int32Array.from(mI, (i) => Math.floor(mP[i] * 1000 + 220) * 4),
    foldAt = (u, k) => (u < 0 ? -(0.3 + 0.42 * k) * smooth(0, 0.07, -u) : (0.34 + 1.98 * k) * smooth(0, 0.078 - 0.012 * k, u));
  function foldMitt(k) {
    if (Math.abs(k - mK) < 0.004) return;
    mK = k;
    for (const s of [-1, 1]) {
      let a = 0,
        X = 0,
        Z = 0;
      for (let i = 0; i < 221; i++) {
        const b = i ? foldAt(s * i * 0.001, k) : 0,
          o = (220 + s * i) * 4;
        if (i) {
          X += s * 0.001 * Math.cos((a + b) / 2);
          Z += s * 0.001 * Math.sin((a + b) / 2);
        }
        mF[o] = X;
        mF[o + 1] = Z;
        mF[o + 2] = Math.cos(b);
        mF[o + 3] = Math.sin(b);
        a = b;
      }
    }
    const p = mittG.attributes.position.array,
      n = mittG.attributes.normal.array;
    for (let q = 0, l = mI.length; q < l; q++) {
      const i = mI[q],
        o = mJ[q],
        t = mT[q],
        w = mP[i + 2],
        X = mF[o] + (mF[o + 4] - mF[o]) * t,
        Z = mF[o + 1] + (mF[o + 5] - mF[o + 1]) * t,
        c = mF[o + 2],
        d = mF[o + 3];
      p[i] = X - d * w;
      p[i + 2] = Z + c * w;
      n[i] = mN[i] * c - mN[i + 2] * d;
      n[i + 2] = mN[i] * d + mN[i + 2] * c;
    }
    mittG.attributes.position.needsUpdate = mittG.attributes.normal.needsUpdate = true;
  }
  await breathe();
  foldMitt(0);
  await breathe();
  const PK = new T.Vector3(),
    PQ = new T.Quaternion(),
    PV = new T.Vector3(),
    TILT = new T.Quaternion(),
    GUP = { t: 1.25, h: new T.Vector3(0.55, 0.85, 0.4) }; // a covered puck: when the whistle goes (seconds after the save), and where he holds the glove once he is up with it
  function pocket() {
    const on = S.phase == 'save' && S.shot?.hold,
      t = S.t - gl.st,
      T_ = on && gl.cover == 'T';
    // a covered puck, once the whistle has gone: the glove shuts on it and it comes up with him, in the pocket, the way a caught one sits there
    const lf = S.phase == 'save' && gl.cover ? smooth(GUP.t, GUP.t + 0.22, t) : 0;
    const mK_ = on && !T_ ? smooth(0.035, 0.17, t) : T_ ? mix(0.3 * smooth(0.05, 0.2, t), 0.9, lf) : 0.9 * lf,
      mK = (mPK = Math.abs(mK_ - mPK) < 0.004 ? mPK : mK_);
    if (!GKX.on || S.mode != 'play') foldMitt(mK);
    if (S.phase == 'save' && gl.cover == 'C' && t > 0.1) {
      mitt.updateWorldMatrix(true, false);
      PK.set(mix(0.01, mix(0.004, -0.06, mK), lf), mix(0.07, mix(0.062, 0.128, mK), lf), mix(0.03, mix(-0.04, 0.05, mK), lf)).applyMatrix4(mitt.matrixWorld);
      sim.worldToLocal(PK);
      const k = smooth(0.1, 0.24, t);
      S.px = mix(S.px, PK.x, k);
      S.pz = mix(S.pz, PK.z, k);
      S.py = mix(S.py, mix(0.016, Math.max(0.016, PK.y), lf), k);
      puck.position.set(S.px, S.py, S.pz);
      S.spin *= 1 - k;
      puck.rotation.set(0, S.pr, 0);
      if (lf > 0) {
        mitt.getWorldQuaternion(PQ).premultiply(TILT.setFromAxisAngle(Y, -arc.a));
        puck.quaternion.slerp(PQ.multiply(TILT.setFromUnitVectors(Y, PV.set(0.66 * mK, 0.12, 1 - 0.25 * mK).normalize())), lf);
      }
      if (k == 1) S.shot.r = 0;
    }
    if (!on) return;
    if (T_) {
      PK.copy(gl.chest).add(G.position);
      puck.position.lerpVectors(S.shot.a, PK, smooth(0, 0.05, t));
      puck.quaternion.slerp(PQ.setFromEuler(CE.set(1.35, 0, 0.2)), smooth(0, 0.08, t));
      if (lf > 0) {
        mitt.updateWorldMatrix(true, false);
        PK.set(mix(0.004, -0.06, mK), mix(0.062, 0.128, mK), mix(-0.04, 0.05, mK)).applyMatrix4(mitt.matrixWorld);
        sim.worldToLocal(PK);
        puck.position.lerp(PK, lf);
        mitt.getWorldQuaternion(PQ).premultiply(TILT.setFromAxisAngle(Y, -arc.a));
        puck.quaternion.slerp(PQ.multiply(TILT.setFromUnitVectors(Y, PV.set(0.66 * mK, 0.12, 1 - 0.25 * mK).normalize())), lf);
      }
      S.px = puck.position.x;
      S.py = puck.position.y;
      S.pz = puck.position.z;
      return;
    }
    mitt.updateWorldMatrix(true, false);
    PK.set(mix(0.004, -0.06, mK), mix(0.062, 0.128, mK), mix(-0.04, 0.05, mK)).applyMatrix4(mitt.matrixWorld); // into the pocket under the web, flat against the leather; shut, an edge of it shows between the two sides
    sim.worldToLocal(PK);
    mitt.getWorldQuaternion(PQ).premultiply(TILT.setFromAxisAngle(Y, -arc.a));
    const k = smooth(0, 0.055, t);
    puck.position.lerpVectors(S.shot.a, PK, k);
    puck.quaternion.slerp(PQ.multiply(TILT.setFromUnitVectors(Y, PV.set(0.66 * mK, 0.12, 1 - 0.25 * mK).normalize())), smooth(0, 0.09, t));
    S.px = puck.position.x;
    S.py = puck.position.y;
    S.pz = puck.position.z;
  }
  // The goalie's stick, in three parts the way one is made: the blade (flat on the ice, a round heel, the toe's upper corner rounded off), the paddle (as wide as the blade is
  // tall, narrowing at a shoulder) and above it a plain shaft as long again, ending in a knob of tape. About 1.5 m from the ice to the knob. He holds it just above the shoulder.
  // GSP: the wood of the paddle and of the blade, then bands of paint or tape: [from, to, colour] in metres up from the heel, and along the blade from the heel.
  const GSP = { wood: ['#1d242c', '#1d242c'], pad: [[1.27, 9, '#f6eddc']], blade: [[0.0850, 0.1210, '#f6eddc'], [0.1210, 0.1245, '#cfc6b4'], [0.1245, 0.1605, '#f6eddc'], [0.1605, 0.1640, '#cfc6b4'], [0.1640, 0.2000, '#f6eddc'], [0.2000, 0.2035, '#cfc6b4'], [0.2035, 0.2395, '#f6eddc'], [0.2395, 0.2430, '#cfc6b4'], [0.2430, 0.2790, '#f6eddc'], [0.2790, 0.2825, '#cfc6b4'], [0.2825, 0.3185, '#f6eddc'], [0.3185, 0.3220, '#cfc6b4'], [0.3220, 0.3380, '#f6eddc']] }; // (black, white tape on the blade, each turn of it showing, and on the grip; it was cream with blue and gold bands)
  // a flat board cut to an outline: rows [along, from, to, half thickness] (across the board), its edges eased; up = 1: "along" is y, else x
  const plank = (R, up, bands, wood) => {
    const P = [],
      I = [],
      n = R.length;
    for (const [t, lo, hi, d] of R) {
      const c = Math.min(0.005, d * 0.5, (hi - lo) / 4);
      for (const [u, z] of [[lo + c, -d], [hi - c, -d], [hi, c - d], [hi, d - c], [hi - c, d], [lo + c, d], [lo, d - c], [lo, c - d]]) up ? P.push(u, t, z) : P.push(t, u, z);
    }
    for (let i = 1; i < n; i++)
      for (let j = 0; j < 8; j++) {
        const k = (j + 1) % 8,
          o = i * 8;
        up ? I.push(o - 8 + j, o + j, o - 8 + k, o - 8 + k, o + j, o + k) : I.push(o - 8 + j, o - 8 + k, o + j, o - 8 + k, o + k, o + j);
      }
    for (let j = 1; j < 7; j++) up ? I.push(0, j, j + 1, n * 8 - 8, n * 8 - 7 + j, n * 8 - 8 + j) : I.push(0, j + 1, j, n * 8 - 8, n * 8 - 8 + j, n * 8 - 7 + j);
    let g = new T.BufferGeometry();
    g.setAttribute('position', new T.Float32BufferAttribute(P, 3));
    g.setIndex(I);
    g.computeVertexNormals();
    const p = new Part();
    for (const [a, b, c] of bands) {
      const [lo, hi] = slice(g, (x, y) => (up ? y : x) - a),
        [band, rest] = slice(hi, (x, y) => (up ? y : x) - b);
      p.add(lo, wood).add(band, c);
      g = rest;
    }
    return p.add(g, wood).build();
  };
  await breathe();
  const GSR = [-1, -0.906, -0.643, -0.342, 0].map((c) => [c * 0.046, Math.sqrt(1 - c * c * 0.99) * 0.046]); // the round heel, shared by blade and paddle so they meet cleanly at any angle
  const gStick = plank(
    [
      ...GSR.map(([y, w]) => [y, -w, w, 0.012]),
      [0.56, -0.046, 0.046, 0.012],
      [0.585, -0.043, 0.043, 0.012],
      [0.61, -0.034, 0.034, 0.012],
      [0.635, -0.0225, 0.0225, 0.012],
      [0.655, -0.0175, 0.0175, 0.012],
      [0.68, -0.0155, 0.0155, 0.0118],
      [1.36, -0.0155, 0.0155, 0.0118],
      [1.366, -0.0185, 0.0185, 0.0155],
      [1.4, -0.0185, 0.0185, 0.0155],
      [1.412, -0.0215, 0.0215, 0.0185],
      [1.434, -0.0215, 0.0215, 0.0185],
      [1.44, -0.017, 0.017, 0.014],
    ],
    1,
    GSP.pad,
    GSP.wood[0],
  );
  await breathe();
  G.add(gStick);
  await breathe();
  const gBlade = plank(
    [
      ...GSR.map(([x, h]) => [x, 0.05 - h, 0.05 + h, 0.012]),
      [0.25, 0.004, 0.092, 0.012],
      [0.33, 0.0045, 0.09, 0.011],
      [0.365, 0.007, 0.086, 0.0105],
      [0.386, 0.012, 0.078, 0.01],
      [0.399, 0.02, 0.066, 0.0095],
      [0.405, 0.03, 0.052, 0.008],
    ],
    0,
    GSP.blade,
    GSP.wood[1],
  );
  await breathe();
  G.add(gBlade);
  await breathe();
  {
    // same materials as everyone else, lit for him
    const gear = lit(0.5, 1),
      arm = lit(0.18, 1),
      M = new Map([
        [toon, gear],
        [shiny, gear],
        [cloth, arm],
      ]);
    arm.map = cloth.map;
    G.traverse((o) => M.has(o.material) && (o.material = M.get(o.material)));
  }
  // everything on him that is stiff and has no picture on it
  const suit = joint(
    [...pads.flatMap((h) => h.children.map((o) => [o.children[0], h])), [torso.children[1].children[0], torso], [head.children[1].children[0], head], ...[...thigh, block, gStick, gBlade].map((o) => [o.children[0], o])],
    sim,
  );
  await breathe();
  pair(arms[0], arms[1], G);
  await breathe();
  const gl = {
    blind: -0, // and how long before he moves
    late: -0, // how badly a clean shot has caught him
    spots: [], // the corners you have been shooting at
    slip: 1.5, // how much he is left behind when you swing round him
    yl: -0, // how far he is behind in turning to face you
    _yl: -0,
    x: -0,
    z: 1.5,
    v: -0,
    d: -0,
    lx: -0,
    hL: V(0.46, 0.72, 0.3),
    hR: V(-0.44, 0.66, 0.3),
    bite: -0,
    dir: -0,
    cool: -0,
    stun: -0,
    reach: -0,
    sad: -0,
    hunch: -0,
    ks: 0,
    cover: '',
    yay: -0,
    kick: -0,
    push: -0,
    caught: false,
    poke: -0,
    eye: -0,
    set: -0,
    read: -0,
    bt: 0.5,
    ba: -0, // a fake he bit on was thrown at a side: he leans that way (-1 left .. 1 right)
    st: -9,
    seen: null,
    flinch: 0,
    lean: -0,
    high: -0,
    mem: [],
    side: -0,
    vis: undefined,
    pt: -0,
    vrun: -0,
    hrun: -0,
    n: -0,
    sx: -0,
    _x: -0,
    _v: -0,
    vL: undefined,
    vR: undefined,
    sL: undefined,
    sR: undefined,
    w0: undefined,
    w1: undefined,
    chest: undefined,
    tL: undefined,
    tR: undefined,
  };
  await breathe();
  const CQ = new T.Quaternion(),
    CE = new T.Euler(),
    HEEL = new T.Vector3(),
    GSU = new T.Vector3(),
    GSW = new T.Vector3(),
    GSN = new T.Vector3(),
    // Where he was when a new rush is called for: he eases from there into his stance while the camera travels back up the ice, instead of being there at once.
    EZ = { t: -9, d: 0.6, a: -0, last: -9, p: -9, h: new T.Vector3(), g: new T.Vector3(), o: [G, torso, head, pads[0], pads[1], mitt, block], P: [], Q: [] },
    ease = (i, k) => {
      const o = EZ.o[i];
      o.position.lerp(EZ.P[i], k);
      o.quaternion.slerp(EZ.Q[i], k);
    };
  await breathe();
  for (let i = 0; i < 7; i++) EZ.P.push(new T.Vector3()), EZ.Q.push(new T.Quaternion());
  // He bit on a deke: for a moment it shows (he throws himself the wrong way, eyes still where he thought you were going, then the head snaps back to the puck),
  // the building rises to it, and the little title in the corner gives a kick. Drawing only: nothing here is read by the play.
  let tellT = -9,
    tellD = 0,
    sparks = null;
  await breathe();
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
  // The glints are plain little drawings, there from the start: nothing to lay out, cut out or blur in the middle of a deke, the phone only moves and fades them.
  function glints() {
    $('home').insertAdjacentHTML('beforeend', [[4, 16, 15], [97, 6, 18], [78, 88, 13], [22, 92, 11], [108, 52, 12], [50, -6, 10]].map(([x, y, w]) => `<svg class="sk" aria-hidden="true" viewBox="0 0 10 10" style="left:${x}%;top:${y}%;width:${w}px;height:${w}px"><path d="M5 0L6 4L10 5L6 6L5 10L4 6L0 5L4 4z"/></svg>`).join(''));
    sparks = [...$('home').querySelectorAll('.sk')];
  }
  function tell(dir) {
    tellT = S.t;
    tellD = dir;
    if (!S.user || trying) return;
    SND && SND('bite');
    S.cheer = Math.max(S.cheer, 0.27);
    if (calm || !$('home').animate) return;
    if (!sparks) glints();
    // a few glints come up round it, one after another, and are gone
    sparks.forEach((e, i) => e.animate([{ opacity: 0, transform: 'scale(.2) rotate(0deg)' }, { opacity: 1, transform: 'scale(1) rotate(40deg)', offset: 0.35 }, { opacity: 0, transform: 'scale(.3) rotate(80deg)' }], { duration: 520, delay: 40 + i * 55, easing: 'ease-out' }));
    $('home').firstElementChild.animate([{ transform: 'scale(1) rotate(0deg)' }, { transform: 'scale(1.2) rotate(-5deg)', offset: 0.3 }, { transform: 'scale(1) rotate(0deg)' }], { duration: 420, easing: 'ease-out' });
  }
  // His stance: knees bent and driven forward over his toes (the pads lean forward from the skates, which stay where they were), hips over his heels, chest forward.
  // the butterfly: how far apart the knees are (m, each side of the middle), how high the top of the pad sits, and how far over the pads are laid (rad). About
  // 1.9 m toe to toe, a real full butterfly; it was 0.13, 0.2, 1.42: pads flat, about 2.0 m (the owner chose this from three)
  const BFLY = { x: 0.08, y: 0.26, r: 1.3 };
  await breathe();
  const GLR = { x: 0.07, y: 0.15, z: 0.05, roll: 0.22 };
  await breathe();
  const GST = { knee: 0.2, fwd: 0.175, drop: 0.018, hipz: 0.08, hipy: 0, bow: 0, hand: 0.09, arm: 0.86 }; // (arm: the longest an arm is drawn, shoulder to cuff, in metres)
  // A pants leg runs from the hip to the knee, which sits behind the pad about half way up it while he stands and nearer its top when it lies flat on the ice; its front stays turned forward and up.
  const THM = new T.Matrix4();
  function thighTo(i) {
    const o = pads[i],
      a = tv(i ? -0.14 : 0.14, -0.06, 0).applyMatrix4(torso.matrix),
      d = tv(0, mix(-0.42, -0.2, smooth(0.8, BFLY.y + 0.04, o.position.y)), -0.02).applyMatrix4(o.matrix).sub(a),
      l = d.length() || 1,
      u = d.divideScalar(l),
      z = tv(0, 0.6, 0.8).addScaledVector(u, -(u.y * 0.6 + u.z * 0.8)).normalize();
    thigh[i].position.copy(a);
    thigh[i].quaternion.setFromRotationMatrix(THM.makeBasis(tv().crossVectors(d, z), d, z));
    thigh[i].scale.y = l;
  }
  function poseGoalie(t) {
    if (S.mode == 'goalie') {
      const c = t % 7.5,
        on = (a, b) => smooth(a, a + 0.22, c) * (1 - smooth(b, b + 0.45, c));
      gl.d = on(1.9, 3.3) + on(5, 6.5);
      gl.reach = on(1.9, 3.1) * 0.9 - on(5, 6.3) * 0.8;
      gl.kick = gl.reach;
      gl.tL = c > 1.95 && c < 3.3 ? V(0.74, 0.8, 0.35) : null;
      gl.tR = c > 5 && c < 6.4 ? V(-0.74, 0.55, 0.35) : null;
      gl.v = 0;
      gl.push = Math.sin(c * 3) * 0.25 * (1 - gl.d);
    }
    const VG = (gl.vis ??= { d: 0, reach: 0, kick: 0, push: 0, hunch: 0, sad: 0, yay: 0, lean: 0, look: 0, near: 0, gy: 0, gp: 0, sd: 1, loose: 1, stp: 0, hx: 0, hy: 0, hz: 0, far: 0, dead: 0, ld: 1, done: 0, rest: 0 }),
      dt_ = Math.min(S.dt || 0, 0.05),
      anew = gl.vrun != S.run || S.mode == 'goalie';
    if (anew && S.mode == 'play' && (S.pre > 0 || !S.user) && S.t - EZ.last >= 0 && S.t - EZ.last < 0.1) {
      // the pose he was just drawn in, on the table as it was turned then
      for (let i = 0; i < 7; i++) {
        EZ.P[i].copy(EZ.o[i].position);
        EZ.Q[i].copy(EZ.o[i].quaternion);
      }
      const c = Math.cos(EZ.a - arc.a),
        s = Math.sin(EZ.a - arc.a),
        { x, z } = EZ.P[0];
      EZ.P[0].x = x * c + z * s;
      EZ.P[0].z = z * c - x * s;
      EZ.Q[0].premultiply(CQ.setFromAxisAngle(Y, EZ.a - arc.a));
      EZ.h.copy(gStick.position);
      EZ.t = S.t;
      EZ.d = S.pre > 0 ? Math.min(0.9, S.pre * 0.94) : 0.8; // done before the blade is on the puck
    }
    EZ.last = S.t;
    EZ.a = arc.a;
    if (S.pre > 0) EZ.p = S.t;
    // His hands are only brought back to the ready position once the rush is on (first frames from the pickup, puck still at centre). Drawn, they are
    // already there while you skate on to the puck and stay there while the real ones catch up: no twitch of the glove as the blade arrives.
    const hold = S.mode == 'play' && S.user && S.t >= EZ.p ? (S.pre > 0 ? 1 : 1 - smooth(0.1, 0.45, S.t - EZ.p)) : 0;
    const ez_ = S.mode == 'play' && (S.pre > 0 || !S.user) && S.t >= EZ.t && S.t - EZ.t < EZ.d ? (S.t - EZ.t) / EZ.d : 1,
      ez = 1 - ez_ * ez_ * ez_ * (ez_ * (ez_ * 6 - 15) + 10); // 1 where he was, 0 in his stance; no speed of its own at either end
    if (anew) {
      gl.vrun = S.run;
      for (const k in VG) if (k[0] == '_') VG[k] = 0;
      for (const k of ['d', 'reach', 'kick', 'push', 'hunch', 'sad', 'yay']) VG[k] = gl[k];
      VG.lean = 0;
      VG.look = S.px - gl.x;
      VG.near = 0;
      VG.loose = 1;
      VG.dead = VG.done = 0;
      VG.rest = 0;
    } else if (dt_ > 0) {
      const over = S.phase == 'save' || S.phase == 'goal' || S.phase == 'miss',
        dT = S.phase == 'goal' && S.t - gl.st > 2.7 ? 0 : gl.flinch > 0 && S.phase == 'skate' ? Math.max(gl.d, 0.72 * gl.flinch * (1 - gl.flinch)) : gl.d; // beaten: he has his look back at it, then hauls himself up
      sp(VG, 'd', dT, over && dT < VG.d ? (S.phase == 'goal' ? 7 : 10) : 34, dt_); // nothing to hurry for once the puck is dead: he gets up like a man in forty pounds of gear
      if (VG.dead < 0.02) VG.ld = VG.sd;
      sp(VG, 'dead', over && dT < VG.d ? 1 : 0, 14, dt_);
      sp(VG, 'done', S.phase == 'goal' && S.t - gl.st > 2.3 ? 1 : 0, 6, dt_);
      sp(VG, 'reach', gl.reach, S.phase == 'save' ? 15 : 26, dt_);
      sp(VG, 'kick', gl.kick, 30, dt_);
      sp(VG, 'push', gl.push, 26, dt_);
      sp(VG, 'near', S.mode == 'play' && S.phase == 'skate' ? smooth(12, 4, S.pz - gl.z) * 0.05 : 0, S.phase == 'skate' ? 9 : 20, dt_);
      sp(VG, 'lean', clamp(gl.v * 0.07, -0.2, 0.2), 20, dt_);
      sp(VG, 'look', clamp(S.px - gl.x, -1.8, 1.8), 22, dt_);
      sp(VG, 'hunch', gl.hunch, 17, dt_);
      sp(VG, 'sad', gl.sad, 12, dt_);
      sp(VG, 'yay', gl.yay, 14, dt_);
      sp(VG, 'loose', S.phase == 'shot' ? 0 : 1, S.phase == 'shot' ? 28 : 10, dt_); // free to move like a man until the shot comes; then he is set, exactly where the save is judged
      sp(VG, 'rest', S.mode == 'play' && S.user && over && S.t > S.end - 0.7 ? 1 : 0, 3, dt_); // it's over and he waits for you
      VG.stp = (VG.stp + clamp(Math.abs(gl.v) / 0.42, 1.7, 3.1) * dt_) % 1; // a shuffle is a step: short quick ones to adjust, 40 cm ones at three a second to get across
    }
    const VL = (gl.vL ??= gl.hL.clone()),
      soft = S.phase == 'save' ? 1 - 0.5 * (1 - smooth(0.25, 0.6, S.t - gl.st)) : 1, // decided: the last reach has some weight to it
      VR = (gl.vR ??= gl.hR.clone());
    for (const [v, t_, k] of [
      [VL, gl.hL, 'L'],
      [VR, gl.hR, 'R'],
    ]) {
      const o = (gl['s' + k] ??= {}),
        w_ = hold > 0 ? gl[k == 'L' ? 'w0' : 'w1'] : null,
        tt = w_ ? EZ.g.copy(t_).lerp(w_, hold) : t_;
      if (VG.d === undefined || gl.hrun != S.run || S.mode == 'goalie') {
        v.copy(tt);
        gl['s' + k] = {};
      } else if (dt_ > 0)
        for (const a of 'xyz') {
          o[a] = v[a];
          sp(o, a, tt[a], 58 * soft, dt_);
          v[a] = o[a];
        }
    }
    gl.hrun = S.run;
    const d = VG.d,
      q = VG.reach,
      b = (Math.sin(t * 2.6) * 0.01 - Math.abs(VG.push) * 0.05) * (1 - d),
      tk = S.t - tellT,
      tell_ = tk >= 0 && tk < 0.75 && S.mode == 'play' ? smooth(0, 0.09, tk) * (1 - smooth(0.3, 0.75, tk)) * (S.phase == 'skate' ? 1 : S.phase == 'shot' ? clamp((gl.st - S.t) / Math.max(S.w0, 0.02), 0, 1) : 0) : 0, // the lunge (gone by the time a shot leaves the blade: the save is drawn where it is judged)
      tellH = tk >= 0 && tk < 0.45 && S.mode == 'play' && (S.phase == 'skate' || S.phase == 'shot') ? smooth(0, 0.07, tk) * (1 - smooth(0.3, 0.42, tk)) : 0, // the eyes left behind
      lean = VG.lean + q * mix(0.16, 0.42, d) + tellD * tell_ * 0.2,
      sad = VG.sad * (1 - 0.8 * (S.phase == 'goal' ? smooth(4.8, 6.2, S.t - gl.st) : 0)), // and in the end he shakes it off and looks up for the next one
      near = VG.near * (1 - d), // his crouch as you close in, eased out when the shot comes
      loose = clamp(VG.loose, 0, 1) * (1 - d),
      beat = 0.5 - 0.5 * Math.cos(VG.stp * 6.2832), // 0 feet together, 1 at full stretch
      going = Math.tanh(VG.push * 3), // which way, eased through standing still
      idle = loose * (1 - Math.min(1, Math.abs(VG.push) * 3)), // standing waiting: weight from one skate to the other, breathing
      wave = Math.sin(t * 0.83) * 0.6 + Math.sin(t * 0.31 + 1.3) * 0.4,
      rest = clamp(VG.rest, 0, 1),
      sway = wave * idle * (1 + 0.5 * rest),
      // Down on his knees with the puck dead he doesn't freeze either: the weight drifts from knee to knee and he breathes. The pads stay where they lie.
      low = rest * clamp(d, 0, 1),
      rock = wave * low,
      air = Math.sin(t * 1.9) * low;
    G.position.set(gl.x - clamp(VG.push * 0.07, -0.05, 0.05) * Math.sin(VG.stp * 6.2832) * loose, 0, gl.z); // he goes across in pushes, not at one even speed
    G.rotation.set(0, clamp(VG.look * 0.16, -0.35, 0.35) * (1 - d * 0.6) + gl.yl, 0);
    if (ez > 0) ease(0, ez);
    // Getting up with the puck dead: one knee comes up and that skate is planted, he pushes up over it, then the other leg follows.
    const dead = clamp(VG.dead, 0, 1),
      up = 1 - VG.d,
      rise = Math.sin(clamp(up, 0, 1) * Math.PI) * dead;
    pads.forEach((o, i) => {
      const s = i ? -1 : 1,
        d = mix(VG.d, s == -VG.ld ? 1 - smooth(0, 0.6, up) : 1 - smooth(0.4, 1, up), dead),
        ek = gl.ks == s && S.phase == 'save' ? smooth(0, 0.115, S.t - gl.st) * (1 - smooth(0.34, 0.8, S.t - gl.st)) : 0,
        k = clamp(VG.kick * s, 0, 1) * (gl.ks ? mix(1, 0.4, smooth(0, 0.115, S.t - gl.st)) : 1) + ek * 1.35,
        pu = clamp(-VG.push * s, 0, 1) * (1 - d) * mix(1, 0.45 + 0.55 * beat, loose), // trailing leg pushes and is drawn back in under him, stroke by stroke
        ld = (clamp(VG.push * s, 0, 1) + Math.max(0, going * s) * 0.35) * loose * (1 - beat), // the lead skate opens and reaches for the next one
        tr = Math.max(0, -going * s) * loose * beat * 0.5; // even a small adjustment is a step
      const sk = ek * (1 - d); // a kick save made standing: the skate goes out after it, he does not drop
      o.position.set(
        s * (mix(0.19, BFLY.x, d) + k * 0.2 * d + pu * 0.06 + ld * 0.045 + tr * 0.03 + sk * 0.05),
        mix(0.94 - near - GST.drop, BFLY.y, d) + b * 0.5 - pu * 0.05,
        mix(0.1 + GST.fwd, 0.1, d) - pu * 0.05,
      );
      o.rotation.set(
        mix(0.02 + near + GST.knee, -0.06, d),
        s * (mix(0.16 + pu * 0.25, 0.06, d) + ld * 0.22),
        s * (mix(0.26, BFLY.r, d) + pu * 0.42 + k * 0.07 * d + ld * 0.07 + tr * 0.07 + sk * 0.3 - sway * s * 0.012),
      );
      if (ez > 0) ease(3 + i, ez);
    });
    const sink = Math.min(1, Math.abs(VG.push) * 2.5) * loose * (beat - 0.4) * 0.022; // down into each push, up as the feet come together
    torso.position.set(q * mix(0.05, 0.16, d) + sway * 0.022 + rock * 0.034 - VG.ld * rise * 0.05, mix(0.84 + GST.hipy, 0.42, d) + b - near - Math.abs(q) * 0.05 - sink + air * 0.007, mix(-0.16 + GST.hipz, -0.06, d));
    torso.rotation.set(
      mix(0.4 + GST.bow + near * 2, 0.14, d) + sad * 0.34 + VG.hunch * (gl.cover == 'C' ? 0.62 : 0.3) - VG.yay * 0.15 * (1 - VG.hunch) + Math.sin(t * 1.7) * 0.012 * idle + rise * 0.1 - air * 0.008,
      q * -0.12,
      -lean + sway * 0.018 + rock * 0.034 + VG.ld * rise * 0.1,
    );
    if (ez > 0) ease(1, ez);
    head.position.z = 0.07 + VG.hunch * 0.03;
    {
      // His eyes stay on the puck: the head turns to where it really is and tips down to it as it comes in close, follows it into the glove or out with
      // the rebound, and when he is beaten he looks back over the shoulder it went past.
      const up = S.phase == 'save' ? smooth(0.85, 1.5, S.t - gl.st) : S.phase == 'goal' ? smooth(4.6, 5.6, S.t - gl.st) : S.phase == 'miss' ? smooth(-1.2, -0.4, S.t - S.end) : 0, // it's dealt with: he looks up at you
        you = S.mode == 'play' && !S.user, // on the opening screen there is no puck: he looks at you, wherever the camera has drifted to
        gx = (you ? cam.position.x : mix(S.px, S.bx, up)) - gl.x,
        gz = Math.max(0.35, (you ? cam.position.z : mix(S.pz, S.bz, up)) - gl.z),
        gy = clamp(Math.atan2(gx, gz) - G.rotation.y, -0.95, 0.95),
        gp = clamp(Math.atan2(mix(1.5, 1.05, d) - (you ? cam.position.y : mix(S.py, 1.62, up)), Math.hypot(gx, gz)), -0.3, 0.8);
      if (Math.abs(gx) > 0.12) VG.sd = gx > 0 ? 1 : -1;
      if (anew) {
        VG.gy = gy;
        VG.gp = gp;
      } else if (dt_ > 0) {
        sp(VG, 'gy', gy, 18, dt_);
        sp(VG, 'gp', gp, 15, dt_);
      }
      const back = sad * (1 - clamp(VG.done, 0, 1)); // looking back at it in the net; after that the head comes round and hangs
      head.rotation.set(
        clamp(VG.gp - torso.rotation.x, -0.5, 0.45) * (1 - sad) + VG.hunch * 0.25 * (1 - sad) + sad * 0.22 + (sad - back) * 0.2 - VG.yay * 0.12,
        VG.gy * (1 - sad) + back * 1.15 * VG.sd + tellD * tellH * 0.5,
        lean * 0.7 - rock * 0.02,
      );
      if (ez > 0) ease(2, ez);
    }
    torso.updateMatrix();
    pads.forEach((o, i) => {
      o.updateMatrix();
      thighTo(i);
    });
    gl.n = (gl.n | 0) + 1;
    const lazy = S.mode == 'play' && S.phase == 'skate' && gl.n > 8 && !(ez > 0) ? (S.bz - gl.z > 11 ? 2 : 1) : 1;
    const tw = Math.sin(t * 5.2) * 0.018 * (1 - d);
    const pq = Math.sin(clamp(gl.poke, 0, 1) * Math.PI);
    const want = [
      // the catching glove at the ready: held out to the side and up, clear of the pad, open to the shooter (it sat low on top of the pad, tucked against his hip)
      gl.tL || V(mix(0.5, 0.54, d) + GLR.x - VG.sad * 0.1, mix(0.78, 0.62, d) + GLR.y + gl.high * 0.13 * (1 - VG.sad) + b * 2 + tw - VG.sad * 0.3, 0.32 + GLR.z + GST.hand * (1 - d)),
      gl.tR || V(mix(-0.44, -0.5, d) + VG.sad * 0.05, mix(0.66, 0.46, d) + b * 2 - tw, 0.36 + GST.hand * (1 - d) + pq * 0.62),
    ];
    mitt.position.copy(VL).add(tv(-0.005, 0.045, 0.05));
    mitt.rotation.set(-0.12, -0.2, -0.26 + GLR.roll - clamp(VL.x - 0.6, 0, 0.3) * 3);
    {
      const c = S.phase == 'save' && gl.cover ? smooth(0, 0.16, S.t - gl.st) * (1 - smooth(GUP.t + 0.25, GUP.t + 0.9, S.t - gl.st)) : 0;
      if (c) {
        CQ.setFromEuler(CE.set(gl.cover == 'T' ? 0.15 : 1.4, gl.cover == 'T' ? -2.75 : 0, gl.cover == 'T' ? 0.35 : 0));
        mitt.quaternion.slerp(CQ, c);
      }
      // a catch: the hand turns over as it shuts, so you look into the web and see the puck
      const g = S.phase == 'save' && gl.cover ? smooth(GUP.t + 0.4, GUP.t + 1.1, S.t - gl.st) : S.phase == 'save' && S.shot?.hold ? smooth(0.05, 0.42, S.t - gl.st) : 0;
      if (g) mitt.quaternion.multiply(CQ.setFromEuler(CE.set(0.2 * g, 0.8 * g, 0.1 * g)));
    }
    block.position.copy(VR).add(tv(0.01, 0.02, 0.03));
    // you carried it into him: the same "poke checked" as when he stabs at it, so the blade jabs out at the puck and follows it away
    const tm = S.t - gl.st,
      jab = S.phase == 'miss' && S.shot && S.shot.a.z - gl.z > 0.3 && S.shot.a.z - gl.z < 0.9 ? smooth(0, 0.07, tm) * (1 - smooth(0.16, 0.55, tm)) : 0,
      pk = Math.max(Math.sin(clamp(gl.poke, 0, 1) * Math.PI), jab * 0.5),
      B = V(-0.17 + d * 0.19 + VG.hunch * 0.03 + pk * clamp(S.px - gl.x + 0.17, -0.6, 0.85), 0.05, mix(0.52, 0.41, d) - VG.hunch * 0.13 + pk * 0.95); // down, the handle leans out past his shoulder
    // His hand holds the stick at the top of the paddle and stays there (it gives a few centimetres, no more). So the stick goes where the hand goes:
    // reach out low and the heel slides over the ice after it; lift the blocker and the whole stick comes up off the ice, hanging down and in from the hand.
    // Only on a poke check does he let it run through his hand, out to the knob, and then the arm goes after it.
    {
      let hx = VR.x + 0.018, // (the hand is behind the board now: it was 0.08, at the board's inner edge)
        hz = VR.z + 0.032,
        nx = B.x - hx,
        nz = B.z - hz,
        n0 = Math.hypot(nx, nz);
      const hy = VR.y + 0.016,
        h = Math.max(0, hy - B.y),
        far = anew || !(dt_ > 0) ? (VG.far = 0) : sp(VG, 'far', pk * Math.max(0, Math.hypot(n0, h) - 1.34), 30, dt_);
      if (far > 0) {
        block.position.x += (nx / n0) * far;
        block.position.z += (nz / n0) * far;
        hx += (nx / n0) * far;
        hz += (nz / n0) * far;
        nx = B.x - hx;
        nz = B.z - hz;
        n0 = Math.hypot(nx, nz);
      }
      const w = 1 - smooth(0.1, 0.3, n0), // right over the blade there is no "toward the blade": it hangs forward and across
        ax = nx + w * 0.1,
        az = nz + w * 0.14,
        an = Math.hypot(ax, az),
        D = Math.hypot(n0, h),
        L0 = 0.7 + 0.05 * Math.tanh((D - 0.7) * 20),
        L = L0 + pk * (clamp(D, L0, 1.34) - L0), // (1.34: his hand just under the knob; it was 1.2 on the shorter stick)
        r = Math.sqrt(Math.max(L * L - h * h, L * L * 0.18));
      const zc = Math.max(hz + (az / an) * r, Math.min(B.z, hz)); // never back into his own pads: with the hand low the blade goes out along the ice instead
      HEEL.set(hx + (ax < 0 ? -1 : 1) * Math.sqrt(Math.max(r * r - (zc - hz) * (zc - hz), 0.0001)), Math.max(B.y, hy - Math.sqrt(L * L - r * r)), zc);
      // the far end of a stick has weight: it follows the hand a moment late and settles, it does not whip
      if (anew) {
        VG.hx = HEEL.x;
        VG.hy = HEEL.y;
        VG.hz = HEEL.z;
      } else if (dt_ > 0) {
        sp(VG, 'hx', HEEL.x, 42, dt_);
        sp(VG, 'hy', HEEL.y, 42, dt_);
        sp(VG, 'hz', HEEL.z, 42, dt_);
      }
      HEEL.set(VG.hx, Math.max(B.y, VG.hy), VG.hz);
      if (ez > 0) HEEL.lerp(EZ.h, ez);
    }
    // a blocker save is a punch: the board meets the puck, turns it away to the corner and gives a little
    const punch = S.phase == 'save' && !gl.cover && !gl.ks && !gl.caught ? smooth(0, 0.045, S.t - gl.st) * (1 - smooth(0.12, 0.55, S.t - gl.st)) : 0;
    block.position.x -= punch * 0.035;
    block.position.z += punch * 0.05;
    block.rotation.set(-0.12 - punch * 0.12, 0.18 - punch * 0.55, clamp(0.2 + (Math.atan2(HEEL.x - VR.x, Math.max(0.1, VR.y - HEEL.y)) - 0.32) * 0.9, -0.3, 0.7)); // the board follows the slope of the shaft
    if (ez > 0) ease(5, ez), ease(6, ez);
    mitt.updateMatrix();
    block.updateMatrix();
    {
      // Arms do not stretch. When a hand goes further from its shoulder than the arm is long (a low wide reach while he is still up, a poke check), the body goes with it:
      // he leans and bends over that way from the hips, and what is still missing the hips give.
      for (let n = 0; n < 2; n++) {
        let ex = 0,
          ey = 0,
          ez_ = 0;
        for (let i = 0; i < 2; i++) {
          const s = i ? -1 : 1,
            sh = tv(s * 0.31, 0.52, 0.04).applyMatrix4(torso.matrix),
            h = (i ? tv(-0.083, -0.1, -0.1) : tv(-0.05, -0.19, -0.075)).applyMatrix4((i ? block : mitt).matrix).sub(sh),
            l = h.length(),
            x = l - GST.arm,
            e = (x < -0.07 ? 0 : x > 0.07 ? x : ((x + 0.07) * (x + 0.07)) / 0.28) / l; // eased in over the last few centimetres: the body does not start with a jerk
          ex += h.x * e;
          ey += h.y * e;
          ez_ += h.z * e;
        }
        if (!(ex || ey || ez_)) break;
        if (n == 0) {
          torso.rotation.z -= 0.5 * Math.tanh(ex * 3);
          torso.rotation.x += 0.45 * Math.tanh(Math.max(0, ez_ - ey * 0.6) * 2.7);
        } else {
          torso.position.x += ex;
          torso.position.y += Math.max(ey, -0.12);
          torso.position.z += ez_;
        }
        torso.updateMatrix();
      }
      thighTo(0), thighTo(1);
    }
    [
      [VL, 1],
      [VR, -1],
    ].forEach(([h, s], i) => {
      const sh = tv(s * 0.31, 0.52, 0.04).applyMatrix4(torso.matrix);
      if ((gl.n + i) % lazy == 0) {
        // the forearm always runs straight into the cuff
        const o = i ? block : mitt;
        h = (i ? tv(-0.083, -0.1, -0.1) : tv(-0.05, -0.19, -0.075)).applyMatrix4(o.matrix);
        // On his knees with the hand down by the ice the elbow comes over the cuff, so the forearm drops straight down to it between the glove and the pad
        // that is lying there (it ran in from behind and cut through the top of the pad).
        const lo = clamp(VG.d, 0, 1) * smooth(0.42, 0.2, h.y),
          m = tc(sh)
            .lerp(h, 0.5)
            .add(tv(s * 0.2, -0.12, -0.18))
            .lerp((i ? tv(-0.105, -0.24, -0.27) : tv(-0.06, -0.38, -0.27)).applyMatrix4(o.matrix), 0.5)
            .lerp(tv(s * -0.05, 0.3, -0.26).add(h), lo);
        gkArm(i, sh, m, h);
      }
      gl['w' + i] = want[i];
    });
    GSU.set(0.009, -0.004, 0.002).applyMatrix4(block.matrix).sub(HEEL).normalize();
    gStick.position.copy(HEEL);
    gStick.quaternion.setFromUnitVectors(Y, GSU);
    gBlade.rotation.set(-0.12, -0.06, 0);
    gBlade.position.set(0, -0.05, 0);
    {
      // On the ice the blade lies flat. In the air it is one piece with the shaft: it takes the angle it was made at, toe never below the ice.
      const up = smooth(0.0, 0.16, HEEL.y - 0.05);
      if (up > 0) {
        const c = clamp(GSW.set(0.998, 0.007, 0.06).dot(GSU), -0.95, 0.95),
          e = GSN.copy(GSU).addScaledVector(GSW, -c).normalize().y, // how much of "along the shaft" is up, seen from the blade
          f = Math.max((Math.acos(c) - 1.92) * up, -Math.asin(clamp((HEEL.y - 0.045) / (0.4 * Math.max(e, 0.3)), 0, 1)));
        CQ.setFromAxisAngle(GSN.crossVectors(GSW, GSU).normalize(), f);
        gBlade.quaternion.premultiply(CQ);
        gBlade.position.applyQuaternion(CQ);
      }
    }
    gBlade.position.add(HEEL);
    G.updateMatrix();
    gBlade.updateMatrix();
    for (let i = 0; i < 3; i++) {
      const o = i < 2 ? pads[i] : gBlade,
        A = iceU.uA.value[i],
        E = iceU.uB.value[i];
      (i < 2 ? A.set(0, -0.88, 0.13) : A.set(0, 0.02, 0.02)).applyMatrix4(o.matrix).applyMatrix4(G.matrix);
      (i < 2 ? E.set(0, 0, 0.13) : E.set(0.37, 0.02, 0.02)).applyMatrix4(o.matrix).applyMatrix4(G.matrix);
      A.set(outX(A.x, A.z), outZ(A.x, A.z), Math.max(0, A.y - 0.04));
      E.set(outX(E.x, E.z), outZ(E.x, E.z), Math.max(0, E.y - 0.04));
    }
    suit.pose();
  }

  // ---------- the goalie as he is shown ----------
  // The play keeps the goalie it has always had: poseGoalie() stands him where saves are judged, and what the puck hits is tested against that pose (gkHit).
  // What you see is worked out here, after it: a man with weight. He sits deep with his chest over his knees, his skates bite and push and glide, a deke takes his weight with it, beaten he
  // stretches, topples, ends on his side or his heels, looks back at it and gathers himself up over one knee. Where the puck is about to meet him each part goes to where the play has it
  // (see kmeet), so it is stopped by what you see stopping it and never goes in through him. Nothing here is read by the play. GKX.on = 0: he is drawn as he was before, to the last digit.
  const GKX = (window.GKX = Object.assign({ on: 1, glove: 1 }, window.GKX));
  await breathe();
  const KN = [torso, head, pads[0], pads[1], thigh[0], thigh[1], mitt, block, gStick, gBlade],
    kset = () => ({ P: KN.map(() => V()), Q: KN.map(() => new T.Quaternion()), L: [1, 1], A: [0, 1].map(() => [V(), V(), V()]) }),
    KJ = kset(), // where the play has each part
    KS = kset(), // where it is shown
    KE = kset(); // where it was shown when a new rush was called for
  const ktake = (K) => {
      for (let i = 0; i < KN.length; i++) {
        K.P[i].copy(KN[i].position);
        K.Q[i].copy(KN[i].quaternion);
      }
      K.L[0] = thigh[0].scale.y;
      K.L[1] = thigh[1].scale.y;
    },
    kput = (K) => {
      for (let i = 0; i < KN.length; i++) {
        KN[i].position.copy(K.P[i]);
        KN[i].quaternion.copy(K.Q[i]);
      }
      thigh[0].scale.y = K.L[0];
      thigh[1].scale.y = K.L[1];
    };
  // What is kept from frame to frame. X: the numbers of his pose, U: how fast each is going, T: where each is heading, W: how quickly, Z: how much it is held back (under 1 it swings past and settles).
  // 0-2 hips, 3-5 chest (bow, turn, tip), 6-10 and 11-15 the pads when down (own side, ahead, lean, toe out, flare), 16 17 how far down on each leg, 18 19 pad lifted,
  // 20-22 glove, 23-25 blocker, 26-28 head (turn, down, tilt), 29-31 blade of the stick (across, up, ahead), 32 33 stance: half width, hips' height; 34 the hands and board turned as the play has them; 35 36 toes out
  const KOLD = ICEMSG ? 0 : 1, // the old barn: he stands up more, feet closer, and kicks at it rather than going down
    KST = new Float64Array(37), // his stance, for when he gets back up into it
    KX = 37,
    K = {
      X: new Float64Array(KX), U: new Float64Array(KX), T: new Float64Array(KX), W: new Float64Array(KX), Z: new Float64Array(KX),
      on: false, run: -1, ph: '', t1: 0, m: 1, how: 0, wx: 0, wz: 0, wd: 0, vl: 0, va: 0, vz: 0, F: [0.45, -0.45], fu: [1, 1], ft: [0.2, 0.2], fl: [0, 0], cc: 0, ca: 0, w: 0, _w: 0, hx: 0, hy: 0, hz: 0, _hx: 0, _hy: 0, _hz: 0, nu: false, up: 0, rx: 0, rv: 0, nod: 0, shake: 0, la: -9, cn: 0, dl: 0, sl: 0, r0: 0.5, r1: 0.5, r2: 0.5, ex: 0, ez: 0, ey: 0, et: -99, hi: 0, pk: 0,
    };
  // The key poses, given for the side it happens on (m): p hips [toward m, up, ahead], t chest [bow, turn toward m, tip toward m], a the pad on that side and b the other one
  // [out to its own side, ahead, lean, toe out and back, flare], A the hand on that side and B the other one [out to its own side, up, ahead]
  const KP = {
    fly: { p: [0, 0.47, -0.14], t: [0.34, 0, 0], a: [0.08, 0.1, -0.06, 0.06, 1.3], b: [0.08, 0.1, -0.06, 0.06, 1.3], A: [0.53, 0.62, 0.5], B: [0.5, 0.5, 0.5] },
    slide: { p: [0.1, 0.42, -0.12], t: [0.42, 0.22, 0.26], a: [0.16, 0.18, -0.08, 0.06, 1.36], b: [0.2, -0.04, 0.05, 0.25, 0.98], A: [0.6, 0.5, 0.58], B: [0.42, 0.5, 0.52] },
    split: { p: [0.14, 0.3, -0.12], t: [0.5, 0.28, 0.5], a: [0.34, 0.2, -0.1, 0.02, 1.47], b: [0.1, -0.06, 0.0, 0.4, 1.24], A: [0.86, 0.46, 0.5], B: [0.2, 0.34, 0.56] },
    hip: { p: [0.2, 0.35, -0.16], t: [0.62, 0.42, 0.62], a: [0.36, 0.12, -0.1, 0.0, 1.5], b: [0.2, -0.16, 0.0, 0.7, 1.3], A: [0.86, 0.1, 0.42], B: [-0.18, 0.13, 0.62], s: [0.72, 0.98, -0.28, 0.85] },
    fours: { p: [0.12, 0.42, -0.2], t: [1.02, 0.6, 0.1], a: [0.16, 0.02, 0.0, 0.0, 1.32], b: [0.16, -0.12, 0.0, 0.6, 1.25], A: [0.62, 0.1, 0.52], B: [0.0, 0.12, 0.66], s: [0.62, 1.0, -0.1, 0.95] },
    heels: { p: [0, 0.36, -0.2], t: [0.16, 0.12, 0.05], a: [0.1, 0.08, -0.06, 0.02, 1.32], b: [0.1, 0.08, -0.06, 0.02, 1.32], A: [0.44, 0.36, 0.3], B: [0.46, 0.34, 0.34], s: [-0.1, 0.8, -0.1, 0.8] },
    fold: { p: [0, 0.38, -0.24], t: [1.12, 0.08, 0.04], a: [0.02, 0.06, -0.06, 0.04, 1.25], b: [0.02, 0.06, -0.06, 0.04, 1.25], A: [0.3, 0.1, 0.62], B: [0.3, 0.12, 0.62], s: [0.3, 0.98, 0.3, 0.98] },
    knee: { p: [-0.05, 0.5, -0.12], t: [0.42, 0.05, -0.08], a: [0.3, 0.4, 0.3, 0.1, 0.12], b: [0.08, -0.04, 0.0, 0.3, 1.2], A: [0.4, 0.62, 0.34], B: [0.46, 0.42, 0.44] },
    lunge: { p: [0, 0.42, 0.02], t: [0.86, 0, 0], a: [0.12, 0.06, 0, 0.05, 1.28], b: [0.1, -0.1, 0, 0.3, 1.15], A: [0.5, 0.4, 0.5], B: [0.4, 0.4, 0.7] },
    smother: { p: [0, 0.42, -0.12], t: [1.08, 0, 0.05], a: [0.06, 0.1, -0.06, 0.06, 1.3], b: [0.06, 0.1, -0.06, 0.06, 1.3], A: [0.2, 0.1, 0.6], B: [0.4, 0.2, 0.62] },
  };
  function kpose(p, m, k) {
    const { T: D } = K,
      go = (i, v) => (D[i] += (v - D[i]) * k),
      a = m > 0 ? 0 : 1,
      b = 1 - a;
    go(0, m * p.p[0]), go(1, p.p[1]), go(2, p.p[2]);
    go(3, p.t[0]), go(4, m * p.t[1]), go(5, m * p.t[2]);
    for (let j = 0; j < 5; j++) go(6 + a * 5 + j, p.a[j]), go(6 + b * 5 + j, p.b[j]);
    go(20 + a * 3, m * p.A[0]), go(21 + a * 3, p.A[1]), go(22 + a * 3, p.A[2]);
    if (p.s) go(29, p.s[m > 0 ? 0 : 2]), go(31, p.s[m > 0 ? 1 : 3]); // the blade of his stick: where it lies when he falls to the glove side, and to the other
    go(20 + b * 3, -m * p.B[0]), go(21 + b * 3, p.B[1]), go(22 + b * 3, p.B[2]);
  }
  await breathe();
  const kq = [0, 1, 2, 3, 4, 5].map(() => new T.Quaternion()),
    kv = [0, 1, 2, 3, 4, 5, 6, 7, 8].map(() => V()),
    ke = new T.Euler(),
    km = new T.Matrix4(),
    kp = [V(), V()],
    krnd = (n) => {
      const v = Math.sin(S.run * 12.9898 + n * 78.233) * 43758.5453;
      return v - Math.floor(v);
    };
  // the points of a pad that can touch the ice, and with them how high it has to be so that it lies or stands on it
  const KSP = [null, null, null]; // (pad, glove, blocker)
  function ksup(k) {
    let A = null;
    [pads[0], mitt, block][k].traverse((m) => {
      if (!A && m.isMesh && m.material !== ink) A = m.geometry.attributes.position;
    });
    const t = new Set(),
      was = mK;
    // (the glove opens and shuts: its points are looked for open, half shut and shut, and read as they stand)
    for (let f = 0; f < (k < 2 ? 3 : 1); f++) {
      if (k == 1) foldMitt(f / 2);
      for (let i = 0; i < 729; i++) {
        const x = (i % 9) - 4,
          u = (Math.floor(i / 9) % 9) - 4,
          z = Math.floor(i / 81) - 4,
          y = k ? u : u * [0.25, 1, 4][f]; // (a pad is long: the finest differences are along it, or under the skate)
        if (Math.max(Math.abs(x), Math.abs(u), Math.abs(z)) < 4 || (x + u + z) & 1) continue;
        let b = 0,
          e = -9e9;
        for (let j = 0, a = A.array; j < a.length; j += 3) {
          const d = a[j] * x + a[j + 1] * y + a[j + 2] * z;
          if (d > e) (e = d), (b = j);
        }
        t.add(b);
      }
    }
    if (k == 1) foldMitt(was);
    return [A.array, Int32Array.from(t)];
  }
  // how far the lowest point of part k (m: mirrored) is from its own middle, turned as q
  function klow(k, q, m) {
    const [P, I] = (KSP[k] ??= ksup(k)),
      { x, y, z, w } = q, // second row of the turn
      a = 2 * (x * y + w * z) * m,
      b = 1 - 2 * (x * x + z * z),
      c = 2 * (y * z - w * x);
    let l = 9;
    for (let n = 0; n < I.length; n++) {
      const i = I[n],
        d = a * P[i] + b * P[i + 1] + c * P[i + 2];
      if (d < l) l = d;
    }
    return k ? l * mitt.scale.x : l;
  }
  await breathe();
  const kground = (p, q, i) => p - klow(0, q, i ? -1 : 1);
  // ---- his parts do not go through each other ----
  // The outline of a part, height by height in its own frame, taken once from its real shape: x from, to, z from, to, every 5 cm.
  function kshape(o) {
    let g = null;
    o.traverse((m) => {
      if (!g && m.isMesh && m.material !== ink) g = m.geometry.attributes.position;
    });
    let lo = 9,
      hi = -9;
    for (let i = 0; i < g.count; i++) (lo = Math.min(lo, g.getY(i))), (hi = Math.max(hi, g.getY(i)));
    const n = Math.ceil((hi - lo) / 0.05) + 1,
      a = new Float32Array(n * 4).map((_, i) => (i % 2 ? -9 : 9));
    for (let i = 0; i < g.count; i++) {
      const u = (g.getY(i) - lo) / 0.05,
        x = g.getX(i),
        z = g.getZ(i);
      for (let k = Math.max(0, Math.floor(u)); k <= Math.min(n - 1, Math.ceil(u)); k++) {
        const j = k * 4;
        a[j] = Math.min(a[j], x);
        a[j + 1] = Math.max(a[j + 1], x);
        a[j + 2] = Math.min(a[j + 2], z);
        a[j + 3] = Math.max(a[j + 3], z);
      }
    }
    return { lo, hi, n, a };
  }
  await breathe();
  let kpadS = null,
    kbelS = null;
  await breathe();
  const KPO = V(),
    KT = V(),
    KU = V(),
    KI = new T.Quaternion();
  // How far a ball (p, r) has to go to be clear of part o (outline h, m: mirrored): into KPO. Out by the front or a side, whichever is nearer, never back through it; near an edge it turns from one to the other softly.
  function kpush(h, o, m, p, r, front, deep) {
    KU.copy(p).sub(o.position);
    if (KU.lengthSq() > 1.7) return 0;
    KU.applyQuaternion(KI.copy(o.quaternion).conjugate());
    const top = h.hi + r - KU.y,
      bot = KU.y - h.lo + r;
    if (top <= 0 || bot <= 0) return 0;
    const u = clamp((KU.y - h.lo) / 0.05, 0, h.n - 1.001),
      k = Math.floor(u),
      f = u - k,
      A = h.a,
      j = k * 4,
      x = KU.x * m,
      a = A[j + 1] + (A[j + 5] - A[j + 1]) * f + r - x,
      b = x - A[j] - (A[j + 4] - A[j]) * f + r,
      c = A[j + 3] + (A[j + 7] - A[j + 3]) * f + r - KU.z,
      e = KU.z - A[j + 2] - (A[j + 6] - A[j + 2]) * f + r;
    if (a <= 0 || b <= 0 || c <= 0 || e <= 0) return 0;
    const wa = front ? 0 : Math.exp(-a * 28),
      wb = front == 1 ? 0 : Math.exp(-b * 28),
      wc = Math.exp(-c * 20),
      wt = front ? 0 : Math.exp(-top * 28),
      w = smooth(0, deep || 0.08, e) / (wa + wb + wc + wt);
    KPO.set(m * (wa * a - wb * b) * w, wt * top * w, wc * c * w).applyQuaternion(o.quaternion);
    return 1;
  }
  // his gloves as a few balls: x, y, z, radius
  const KB = [
    [-0.08, 0.15, -0.02, 0.085, 0.1, 0.15, -0.02, 0.085, -0.08, 0.02, -0.015, 0.085, 0.11, 0.02, -0.015, 0.085, -0.07, -0.1, -0.02, 0.085, 0.06, -0.1, -0.02, 0.085, -0.04, -0.19, -0.065, 0.08],
    [-0.1, 0.15, 0.025, 0.07, 0.01, 0.15, 0.025, 0.07, -0.11, 0.01, 0.02, 0.075, 0.005, 0.01, 0.02, 0.075, -0.11, -0.11, 0.015, 0.075, 0.005, -0.11, 0.015, 0.075, -0.06, -0.08, -0.09, 0.075],
  ];
  await breathe();
  const kaway = (p, q, d, k) => {
    // p at least d from q
    KPO.copy(p).sub(q);
    const l = KPO.length();
    if (l >= d || l < 1e-5) return 0;
    KPO.multiplyScalar((k * (d - l)) / l);
    return 1;
  };
  // the point of the line a-b nearest to p, into KT
  const knear = (p, a, b) => {
    KT.copy(b).sub(a);
    const t = clamp(KPO.copy(p).sub(a).dot(KT) / (KT.lengthSq() + 1e-9), 0, 1);
    KT.multiplyScalar(t).add(a);
  };
  // an offset with some weight to it: o goes after a, its speed in v
  function kease(o, v, a, w, dt) {
    if (!(dt > 0)) return;
    if (K.nu) {
      o.copy(a);
      v.set(0, 0, 0);
      return;
    }
    const e = Math.exp(-w * dt);
    KPO.copy(o).sub(a);
    KT.copy(v).addScaledVector(KPO, w).multiplyScalar(dt);
    o.copy(a).addScaledVector(KPO, e).addScaledVector(KT, e);
    v.addScaledVector(KT, -w).multiplyScalar(e);
  }
  await breathe();
  const KLE = new Array(13).fill(0),
    lift_ = [0, 0],
    KPV = [0, 0, 1]; // ([2]: how far he comes up for it)
  const KTO = V();
  await breathe();
  const KE_ = [0, 1, 2, 3, 4].map(() => [V(), V()]), // the same as shown: hands and stick
    KHD = V(),
    KCUF = 0.075,
    KSLV = 0.085,
    KES = 60,
    KG = [V(), V()], // how far each hand is held off where it wanted to be: it is let go of softly
    KHS = V(),
    KBS = V(),
    KBT = V(),
    KBL = V(),
    KWA = V(),
    KEL = V(),
    KTB = V(),
    KTD = V(),
    KSH = [V(), V(), V()]; // where hands and heel were last shown
  // The stick stands in front of his pads: the heel goes out over the ice until shaft and blade are clear of them, and the hand lets the top of the shaft pass beside his mask.
  function kstick(dt, by) {
    KHS.multiplyScalar(dt > 0 ? Math.exp(-dt * 13) : 1);
    KWA.copy(HEEL);
    HEEL.add(KHS);
    for (let n = 0; n < 4; n++) {
      let any = 0;
      for (let k = 0; k < 8; k++)
        for (let i = 0; i < 2; i++) {
          const u = k < 6 ? k * 0.15 : 0;
          if (k < 6) KBL.copy(HEEL).lerp(block.position, u);
          else KBL.set(HEEL.x + (k - 5) * 0.19, HEEL.y, HEEL.z);
          if (!kpush(kpadS, pads[i], i ? -1 : 1, KBL, k < 6 ? 0.045 : 0.03)) continue;
          any = 1;
          HEEL.x += (0.7 * KPO.x) / (1 - u);
          HEEL.z += (0.7 * KPO.z) / (1 - u);
        }
      if (!any) break;
    }
    HEEL.y = Math.max(HEEL.y, by);
    KHS.copy(HEEL).sub(KWA);
  }
  // past his mask on the stick's side, or in front of it
  function kpast(p, r) {
    const x = p.x - KHD.x,
      y = p.y - KHD.y,
      z = p.z - KHD.z,
      a = r * r - y * y;
    if (a <= 0 || x * x + z * z >= a) return 0;
    const b = Math.sqrt(a - z * z) + x,
      c = Math.sqrt(a - x * x) - z,
      u = Math.exp(-b * 20),
      v = 0.12 * Math.exp(-c * 20);
    KPO.set((-b * u) / (u + v), 0, (c * v) / (u + v));
    return 1;
  }
  // The top end of it, above his hand, goes past his chest, his mask and his knees: the stick turns in the hand, the hand gives a little.
  function kshaft() {
    for (let n = 0; n < 8; n++) {
      let any = 0;
      for (let k = 0; k < 5; k++)
        for (let i = 0; i < 4; i++) {
          const q = 0.1 + k * 0.14;
          KEL.copy(block.position).sub(HEEL).normalize();
          KBL.copy(block.position).addScaledVector(KEL, q);
          if (!(i == 0 ? kpush(kbelS, torso, 1, KBL, 0.04, 2) : i == 3 ? kpast(KBL, 0.23) : kpush(kpadS, pads[i - 1], i == 1 ? 1 : -1, KBL, 0.035))) continue;
          any = 1;
          KPO.multiplyScalar(0.7);
          const h = 0.45,
            e = h - ((1 - h) * 0.7) / q;
          // sideways it turns in the hand, forward the whole stick goes
          block.position.x += KPO.x * h;
          HEEL.x += KPO.x * Math.max(e, -2.5);
          block.position.z += Math.max(0, KPO.z);
          HEEL.z += Math.max(0, KPO.z);
        }
      if (!any) break;
    }
  }
  // the hand, its cuff and (the blocker's) the top end of the stick stay above the ice
  function kfloor(i) {
    const o = i ? block : mitt;
    (i ? KBL.set(-0.083, -0.1, -0.1) : KBL.set(-0.05, -0.19, -0.075)).applyQuaternion(o.quaternion);
    o.position.y = Math.max(o.position.y, 0.004 - klow(1 + i, o.quaternion, 1), KCUF - KBL.y);
  }
  // KQ: where the puck comes by him, as he sees it. One that the play's own pad lets go by is let go by here too, on the same side of the leg:
  // standing the leg steps aside, a knee on its way down stays up for what goes in under it, and for what goes over it the leg is stretched flat and rolled open on its edge, toe up.
  const KQ = [0, 0],
    KJO = [0, 1].map((i) => ({ position: KJ.P[2 + i], quaternion: KJ.Q[2 + i] }));
  function kopen(i, o, w, dt) {
    let f = 0, // flat
      r = 0, // rolled open
      u = 0, // knee up
      x = 0; // aside
    if (w > 0.01) {
      const a = Math.abs(KQ[0]);
      KBL.set(KQ[0], KQ[1], 0.22);
      const hit = (KQ[1] < 0.34 && a < mix(0.33, 0.95, gl.d)) || kpush(kpadS, KJO[i], i ? -1 : 1, KBL, 0.004);
      if (!hit || KQ[0] * (i ? -1 : 1) > 0.02) {
        let side = 0;
        for (let n = 0; n < 2; n++) {
          // the pad from the front: up along it from the toe (KT), and across it (KEL, upwards)
          const p = n ? o : KJO[i];
          KT.set(0, 1, 0).applyQuaternion(p.quaternion);
          const l = Math.hypot(KT.x, KT.y) || 1,
            tx = KT.x / l,
            ty = KT.y / l,
            m = tx < 0 ? -1 : 1,
            nx = -ty * m,
            ny = tx * m,
            X_ = KQ[0] - p.position.x + 0.94 * KT.x,
            Y_ = KQ[1] - p.position.y + 0.94 * KT.y,
            c = X_ * nx + Y_ * ny;
          if (!n) {
            side = c < 0 ? -1 : 1;
            continue;
          }
          const t = X_ * tx + Y_ * ty,
            e = KT.y;
          KBL.set(1, 0, 0).applyQuaternion(p.quaternion);
          KEL.set(0, 0, 1).applyQuaternion(p.quaternion);
          const half = Math.abs(KBL.x * nx + KBL.y * ny) * 0.185 + Math.abs(KEL.x * nx + KEL.y * ny) * 0.14,
            need = (half + 0.045 - side * c) * smooth(-0.1, 0, t) * smooth(1.14, 1.04, t) * w;
          if (hit) {
            // it is this pad that stops it: on to it
            const g = Math.max(0, Math.abs(c) - half + 0.05) * smooth(-0.1, 0, t) * smooth(1.3, 1.1, t) * w * (c < 0 ? -1 : 1),
              up = smooth(0.5, 0.72, Math.abs(e));
            x = clamp(g / (Math.abs(nx) > 0.3 ? nx : 0.3 * Math.sign(nx)), -0.2, 0.2) * up;
            if (tx * (i ? 1 : -1) > 0) u = clamp(g / Math.max(0.3, t), -Math.asin(clamp(e, 0, 1)), 0.3) * (1 - up);
          } else if (need > 0) {
            const up = smooth(0.5, 0.72, Math.abs(e));
            x = clamp((-side * need) / (Math.abs(nx) > 0.3 ? nx : 0.3 * Math.sign(nx)), -0.22, 0.22) * up;
            if (side < 0 && tx * (i ? 1 : -1) > 0) u = clamp(need / Math.max(0.3, t), 0, 0.4) * (1 - up);
            else {
              const on = smooth(0, 0.03, need) * (1 - up) * w,
                b = Math.max(0, e) * clamp(t, 0.05, 1.05),
                h = KQ[1] - 0.035;
              f = clamp((0.36 + b - h) / Math.max(b, 0.02), 0, 1) * on;
              r = h < 0.36 ? clamp(0.47 + Math.acos(clamp(h / 0.4, 0, 1)), 0, 1.48) * on : 0;
            }
            // past his skate: the leg is not stretched as far
            const q = smooth(0.3, 0.16, t) * (1 - up);
            x = mix(x, clamp(t * Math.abs(tx) + 0.08, 0, 0.2) * (i ? 1 : -1) * w, q);
            f *= 1 - q;
            r *= 1 - q;
            u *= 1 - q;
          }
        }
      }
    }
    for (let k = 0; k < 4; k++) {
      const v = k ? (k == 1 ? r : k == 2 ? u : x) : f,
        j = 5 + k * 2 + i;
      if (K.nu) (KLE[j] = v), (KLE['_' + j] = 0);
      else if (dt > 0) sp(KLE, j, v, w > 0 ? 36 : 14, dt);
    }
    f = KLE[5 + i];
    r = KLE[7 + i];
    u = KLE[9 + i];
    o.position.x += KLE[11 + i];
    if (f < 1e-3 && r < 1e-3 && Math.abs(u) < 1e-3) return;
    KT.set(0, 1, 0).applyQuaternion(o.quaternion);
    KBL.set(KT.z, 0, -KT.x).normalize(); // the line on the ice across the pad
    KEL.copy(KT).multiplyScalar(-0.94);
    o.quaternion.premultiply(kq[3].setFromAxisAngle(KBL, Math.asin(clamp(KT.y, -1, 1)) * f - u));
    // (about the toe: that stays where it is)
    KT.set(0, -0.94, 0).applyQuaternion(o.quaternion);
    o.position.x += KEL.x - KT.x;
    o.position.z += KEL.z - KT.z;
    KBL.set(1, 0, 0).applyQuaternion(o.quaternion);
    o.quaternion.multiply(kq[3].setFromAxisAngle(Y, KBL.y > 0 ? r : -r));
  }
  await breathe();
  const KLM = [0, 1, 2].map(() => [V(), new T.Quaternion()]);
  function kslow(k, o, dt, ax, ay, az, bx, by, bz, top) {
    const [p, q] = KLM[k];
    if (!K.nu && dt > 0) {
      let l = 0;
      for (let n = 0; n < 2; n++) {
        n ? KBL.set(bx, by, bz) : KBL.set(ax, ay, az);
        KEL.copy(KBL).applyQuaternion(q).add(p);
        l = Math.max(l, KBL.applyQuaternion(o.quaternion).add(o.position).distanceTo(KEL));
      }
      const m = top * dt;
      if (l > m) {
        const f = (m + (l - m) * 0.3) / l;
        o.position.lerpVectors(p, KT.copy(o.position), f);
        o.quaternion.slerpQuaternions(q, kq[3].copy(o.quaternion), f);
      }
    }
    p.copy(o.position);
    q.copy(o.quaternion);
  }
  function khands(i, dt) {
    const o = i ? block : mitt,
      B = KB[i],
      g = KG[i];
    g.multiplyScalar(dt > 0 ? Math.exp(-dt * 13) : 1);
    KWA.copy(o.position);
    o.position.add(g);
    for (let n = 0; n < 5; n++) {
      let any = 0;
      for (let j = 0; j < B.length; j += 4) {
        const r = B[j + 3];
        for (let k = 0; k < 7; k++) {
          KBL.set(B[j], B[j + 1], B[j + 2]).applyQuaternion(o.quaternion).add(o.position);
          let y = 0;
          if (k < 2) y = kpush(kpadS, pads[k], k ? -1 : 1, KBL, r);
          else if (k == 2) y = kpush(kbelS, torso, 1, KBL, r);
          else if (k < 5) {
            const t = thigh[k - 3];
            KEL.set(0, 0.9 * t.scale.y, 0).applyQuaternion(t.quaternion).add(t.position);
            knear(KBL, t.position, KEL);
            y = kaway(KBL, KT, r + 0.1, 0.8);
          } else if (k == 5) y = kaway(KBL, KHD, r + 0.17, 1);
          else if (!i) {
            // the catching hand keeps off the stick
            knear(KBL, HEEL, KBT);
            y = kaway(KBL, KT, r + 0.035, 1);
            if (!y) {
              KTB.set(HEEL.x + 0.4, HEEL.y - 0.01, HEEL.z);
              knear(KBL, HEEL, KTB);
              y = kaway(KBL, KT, r + 0.03, 1);
            }
          }
          if (y) o.position.addScaledVector(KPO, 0.7), (any = 1);
        }
      }
      kfloor(i);
      if (!any) break;
    }
    g.copy(o.position).sub(KWA);
    const [e, v] = KE_[i];
    kease(e, v, g, KES, dt);
    o.position.copy(KWA).add(e);
  }
  // before poseGoalie: everything back where the play had it
  function gkBack() {
    if (!K.on) return;
    if (gl.vrun != S.run && (S.pre > 0 || !S.user)) {
      for (let i = 0; i < KN.length; i++) KE.P[i].copy(KS.P[i]), KE.Q[i].copy(KS.Q[i]);
      K.ex = G.position.x;
      K.ez = G.position.z;
      K.ey = G.rotation.y;
      K.ea = EZ.a;
      K.et = S.t;
    }
    kput(KJ);
    K.on = false;
    if (!GKX.on) gl.n = 0; // (switched off in the middle: his sleeves are drawn afresh at once)
  }
  // the play asks what the puck has touched: that is judged where it always was
  function gkHit(judge) {
    if (!K.on) return;
    const k = judge ? KJ : KS;
    kput(k);
    foldMitt(judge ? 0 : KC.f); // (it is judged open)
    for (let i = 0; i < 2; i++) skin(arms[i], k.A[i][0], k.A[i][1], k.A[i][2]);
  }
  function gkArm(i, a, b, c) {
    const A = KJ.A[i];
    A[0].copy(a);
    A[1].copy(b);
    A[2].copy(c);
    if (!GKX.on || S.mode != 'play') skin(arms[i], A[0], A[1], A[2]);
  }
  function ksnow(x, z, vx, vy, vz, n, k) {
    const was = Math.random; // (the play's own luck is not touched)
    Math.random = krand;
    if (n) spray(x, 0, z, vx, vy, vz, n, k);
    else puff(x, z, vx, vy, vz, k);
    Math.random = was;
  }
  await breathe();
  let kseed = 7;
  await breathe();
  const krand = () => (kseed = (kseed * 16807) % 2147483647) / 2147483647;
  await breathe();
  const bump = (x) => (x <= 0 || x >= 1 ? 0 : 0.5 - 0.5 * Math.cos(x * 6.28319));
  function gkShow(t) {
    if (!GKX.on || S.mode != 'play') return;
    ktake(KJ);
    K.on = true;
    const { X, U, T: D, W, Z, F } = K,
      dt = Math.min(S.dt || 0, 0.05),
      fresh = K.run != S.run,
      yaw = G.rotation.y,
      cy = Math.cos(yaw),
      sy = Math.sin(yaw),
      dx = S.px - G.position.x,
      dz = S.pz - gl.z,
      rx = dx * cy - dz * sy, // the puck, seen from him
      rz = dx * sy + dz * cy,
      gap = dz,
      ox = (gl.x - G.position.x) * cy, // the play rocks him a little as he shuffles; his own feet do that here
      sk = S.phase == 'skate',
      sh = S.phase == 'shot',
      sv = S.phase == 'save',
      go = S.phase == 'goal',
      mi = S.phase == 'miss',
      wave = Math.sin(t * 0.83 + K.r0 * 6) * 0.6 + Math.sin(t * 0.31 + 1.3) * 0.4;
    // ---- what is going on ----
    if (fresh) {
      K.run = S.run;
      K.ph = '';
      K.w = K._w = K.sl = K.pk = K.up = 0;
      KG[0].set(0, 0, 0);
      KTD.set(0, 0, 0);
      KG[1].set(0, 0, 0);
      KHS.set(0, 0, 0);
      KBS.set(0, 0, 0);
      KTO.set(0, 0, 0);
      for (const [e, v] of KE_) e.set(0, 0, 0), v.set(0, 0, 0);
      KLE.fill(0);
      K.nu = true;
      K.r0 = krnd(1);
      K.r1 = krnd(2);
      K.r2 = krnd(3);
      K.cc = K.r0 * 6;
      K.m = K.r1 < 0.5 ? -1 : 1;
    }
    if (K.ph != S.phase) {
      K.ph = S.phase;
      K.t1 = S.t;
      if (go) {
        const at = S.bx2 === undefined || !S.tw ? rx : onTable(S.bx2, 0, 0).x - gl.x;
        K.m = Math.abs(at) > 0.06 ? Math.sign(at) : gl.side || 1;
        K.hi = S.by2 > 0.55 ? 1 : 0;
        // how he ends up: on his hip, on all fours, back on his heels, folded over
        K.how = Math.abs(at) < 0.26 ? (K.hi ? 2 : 3) : K.hi ? (K.r2 < 0.55 ? 2 : 0) : K.r2 < 0.5 ? 0 : 1;
      }
    }
    const t1 = S.t - K.t1,
      // sideways over the ice as he feels it, round the net included
      A_ = yaw + arc.a,
      wx = outX(gl.x, gl.z),
      wz = outZ(gl.x, gl.z);
    if (fresh || !(dt > 0)) K.vl = K.va = K.vz = 0;
    else {
      const e = 1 - Math.exp(-dt * 30),
        v = clamp(((wx - K.wx) * Math.cos(A_) - (wz - K.wz) * Math.sin(A_)) / dt, -4, 4),
        o = K.vl;
      K.vl += (v - K.vl) * e;
      K.va += (clamp((K.vl - o) / dt, -20, 20) - K.va) * (1 - Math.exp(-dt * 14));
      K.vz += (clamp((K.wd - gl.z) / dt, -1, 2) - K.vz) * (1 - Math.exp(-dt * 8));
    }
    K.wx = wx;
    K.wz = wz;
    K.wd = gl.z;
    const vl = K.vl,
      sp_ = Math.abs(vl),
      set = S.user ? 0.35 + 0.65 * smooth(17, 11.5 - 1.5 * K.r0, S.bz - gl.z) : 0.55, // from waiting for you to down in his crouch
      over = sv || go || mi;
    let dn = clamp(gl.d, 0, 1); // how far down the play has him
    if (gl.flinch > 0 && sk) dn = Math.max(dn, 0.5 * gl.flinch * (1 - gl.flinch) * 2);
    // a save made on his feet: a kicked leg takes him down on the other knee, a blocker save carries him that way, with the puck in the glove he goes down on one knee or stands and shows it
    if (sv && !gl.cover) {
      const e = gl.ks ? (1 - 0.6 * KOLD) * smooth(0, 0.13, t1) * (1 - smooth(0.5, 0.95, t1)) : gl.caught ? (K.r0 < 0.55 ? smooth(0.1, 0.4, t1) * (1 - smooth(1.5, 2.1, t1)) : 0) : 0.9 * smooth(0, 0.22, t1) * (1 - smooth(0.5, 0.95, t1));
      dn = Math.max(dn, e);
    }
    // ---- the stance: hips back and low, chest over the knees, gloves out in front ----
    const step = Math.max(K.fu[0] < 1 ? bump(K.fu[0]) : 0, K.fu[1] < 1 ? bump(K.fu[1]) : 0),
      idle = smooth(0.5, 0.1, sp_),
      wide = mix(0.46, 0.6, set) - KOLD * 0.07 + (K.r1 - 0.5) * 0.05,
      lead = clamp(vl * 0.05, -0.1, 0.1);
    D[32] = wide;
    D[33] = mix(0.78, 0.64, set) + KOLD * 0.065 + (K.r2 - 0.5) * 0.03;
    // his weight goes from skate to skate with the cuts he makes to hold his place and to back in (kdraw turns the skates)
    const live = K.ca * (Math.max(0, Math.sin(K.cc)) - Math.max(0, -Math.sin(K.cc)));
    D[0] = lead + wave * 0.03 * idle - live * 0.09 + 0.16 * (F[0] + F[1]);
    D[1] = D[33] - 0.02 * step - 0.018 * Math.abs(live) - 0.2 * Math.max(0, F[0] - F[1] - 1.14) + Math.sin(t * 2.3) * 0.005;
    D[2] = mix(-0.22, -0.28, set);
    D[3] = mix(0.46, 0.62, set) - KOLD * 0.09 + Math.sin(t * 2.3) * 0.012;
    D[4] = clamp(rx * 0.05, -0.12, 0.12);
    D[5] = clamp(vl * 0.05 + K.va * 0.012, -0.22, 0.22) - wave * 0.02 * idle - live * 0.07;
    D[20] = mix(0.55, 0.6, set) + clamp(vl * 0.05, -0.08, 0.1);
    D[21] = mix(0.76, 0.77, set) - live * 0.02 + (K.r0 - 0.5) * 0.08 + gl.high * 0.1 + Math.sin(t * 2.3 + 0.6) * 0.008;
    D[22] = mix(0.5, 0.62, set);
    D[23] = -mix(0.5, 0.55, set) + clamp(vl * 0.05, -0.1, 0.08);
    D[24] = mix(0.7, 0.63, set) + live * 0.02;
    D[25] = mix(0.5, 0.62, set);
    if (dt > 0) {
      const v = fresh ? 0 : clamp((rx - K.rx) / dt, -6, 6);
      K.rv += (v - K.rv) * (1 - Math.exp(-dt * 16));
    }
    K.rx = rx;
    {
      const a = clamp(K.va * 0.007, -0.045, 0.045),
        j = clamp((K.rv + vl) * 0.022, -0.06, 0.06) * smooth(11, 6, gap);
      D[20] += j - a;
      D[23] += j - a;
      D[21] += Math.abs(j) * 0.35;
      D[22] += Math.abs(j) * 0.4;
      D[25] += Math.abs(j) * 0.3;
    }
    // the blade of his stick: flat on the ice ahead of his skates, sweeping after the puck; now and then he raps the ice with it
    const tap = sk || !S.user ? ((t * 0.42 + K.r1 * 3) % 1) * 2.4 : 9,
      rap = (bump(tap / 0.2) + 0.8 * bump((tap - 0.26) / 0.2)) * (S.user ? smooth(6, 9, gap) : 1);
    D[29] = -0.18 + clamp(rx * 0.22, -0.2, 0.2) + wave * 0.05 * idle + live * 0.05;
    D[30] = 0.05 + rap * 0.07;
    D[31] = mix(0.8, 0.92, set);
    D[35] = D[36] = 0.12;
    for (let i = 0; i < KX; i++) KST[i] = D[i];
    // ---- down: from here on the poses, laid over each other ----
    if (dn > 0.001) {
      const s0 = D[1],
        s3 = D[3];
      kpose(KP.fly, 1, 1);
      // (hips and chest come down with the legs)
      const e = smooth(0, 0.8, dn);
      D[1] = mix(s0, D[1], e);
      D[3] = mix(s3, D[3], e);
      D[0] = lead;
      D[30] = 0.05;
      D[31] = 0.62;
    } else kpads();
    let fast = 26,
      ks_ = 0,
      kx_ = 0,
      m = K.m;
    if (sk) {
      if (gl.bite > 0 && gl.dir) {
        if (gl.bite > gl.bt) {
          m = gl.dir;
          ks_ = 1;
        } else {
          m = Math.sign(rx) || 1;
          kx_ = smooth(0.25, 0.7, Math.abs(rx)) * smooth(6, 4, gap);
          ks_ = (1 - kx_) * 0.6;
        }
      } else if (gl.bite > 0) {
        m = Math.sign(gl.ba) || 1;
        ks_ = 0.5 * Math.abs(gl.ba);
      } else if (dn > 0.3) {
        m = Math.sign(rx) || 1;
        kx_ = smooth(0.42, 0.85, Math.abs(rx)) * smooth(3.4, 2.6, gap);
        ks_ = smooth(0.5, 1.4, sp_) * (1 - kx_);
        if (sp_ > 0.5 && kx_ < 0.1) m = Math.sign(vl);
      }
    } else if (sh && S.shot && S.t >= gl.st + gl.blind) {
      const s = S.shot,
        k = clamp((s.a.z - gl.z - 0.2) / (s.a.z - s.b.z), 0, 1),
        lx = mix(s.a.x, s.b.x, k) - gl.x;
      m = Math.sign(lx) || 1;
      const lo = smooth(0.6, 0.35, s.b.y);
      kx_ = smooth(0.4, 0.8, Math.abs(lx)) * lo * 0.8;
      ks_ = smooth(0.2, 0.5, Math.abs(lx)) * (1 - kx_) * 0.6;
    } else if (sv && gl.ks) {
      m = gl.ks;
      kx_ = 0.9 * (1 - smooth(0.4, 0.75, t1));
      ks_ = 0;
    } else if (sv && !gl.cover) {
      m = gl.caught ? 1 : -1;
      ks_ = (gl.caught ? 0.4 : 0.85) * (1 - smooth(0.4, 0.8, t1));
    } else if (go) {
      m = K.m;
      kx_ = 1 - smooth(0.35, 0.7, t1);
    }
    K.m = m;
    if (dn > 0.001) {
      if (ks_ > 0) kpose(KP.slide, m, ks_ * smooth(0.1, 0.7, dn));
      if (kx_ > 0) kpose(KP.split, m, kx_ * smooth(0.1, 0.7, dn));
      if (sv && gl.caught && K.r0 < 0.55) kpose(KP.knee, -1, smooth(0.15, 0.5, t1));
      if (sv && gl.cover) kpose(gl.cover == 'C' ? KP.smother : KP.heels, 1, smooth(0, 0.25, t1) * (1 - smooth(GUP.t, GUP.t + 0.5, t1)));
      if (go) {
        const e = smooth(0.35, 0.75, t1),
          p = [KP.hip, KP.fours, KP.heels, KP.fold][K.how];
        if (e > 0) kpose(p, m, e);
        const q = smooth(1.5, 2.1, t1);
        if (q > 0) kpose(K.how == 2 ? KP.heels : KP.fours, m, q * (K.how == 2 ? 1 : 0.6));
        fast = mix(26, 7, smooth(0.25, 0.8, t1));
      }
    }
    // getting up: over one knee
    const rise = over && gl.d < VGd() + 0.02 ? 1 : 0;
    D[16] = D[17] = dn;
    if (over || (sk && gl.bite <= 0)) {
      // the leg on the far side of where he fell comes under him first
      const a = m > 0 ? 1 : 0,
        going = (go && t1 > 2.3) || (!go && gl.d < X[16 + (1 - a)] - 0.02);
      K.up += ((going ? 1 : 0) - K.up) * (dt > 0 ? 1 - Math.exp(-dt * 9) : 0);
      if (K.up > 0.01) {
        const e_ = K.up;
        const f = go ? 1 - smooth(2.4, 3.4, t1) : dn;
        const up = go ? 1 - smooth(2.4, 4.2, t1) : dn;
        D[16 + a] = mix(D[16 + a], smooth(0.55, 1, go ? f : dn), e_);
        D[17 - a] = mix(D[17 - a], smooth(0, 0.6, up), e_);
        const k = bump(clamp(1 - up, 0, 1) * 0.9 + 0.05);
        kpose(KP.knee, a ? -1 : 1, k * 0.9 * e_);
        fast = mix(fast, Math.min(fast, go ? 6 : 12), e_);
        // and with his legs under him the rest of him comes up over them, a little lower and slower than before if he was beaten
        const st = smooth(0.35, 1, 1 - up) * e_;
        for (let i = 0; i < 32; i++) if (i < 6 || i > 19) D[i] = mix(D[i], KST[i] + (go ? (i == 1 ? -0.03 : i == 3 ? 0.12 : 0) : 0), st);
      }
    }
    // a poke check comes from the whole body: down on a knee and out after it
    if (gl.poke > 0 && sk) kpose(KP.lunge, -1, Math.sin(clamp(gl.poke, 0, 1) * Math.PI) * 0.85);
    else if (mi && KJ.P[7].z > 0.6) kpose(KP.lunge, -1, 1 - smooth(0.05, 0.45, t1));
    snowy(dt, m, Math.max(ks_, kx_), dn, vl, gap);
    if (GKX.dbg) GKX.dbg(D, kpose, KP);
    // his reach stops short of a puck that is going round him
    // the hands go to the puck when a shot is on its way and stay with it in a save
    const shot = (sh && S.t >= gl.st) || (sv && (gl.caught || gl.cover || t1 < 0.4)),
      pk = K.pk = Math.max(Math.sin(clamp(gl.poke, 0, 1) * Math.PI), K.pk + ((mi ? smooth(0.6, 0.85, KJ.P[7].z) : 0) - K.pk) * (dt > 0 ? 1 - Math.exp(-dt * 14) : 0));
    if (over && t1 > 0.5) {
      // out of breath
      const e = smooth(0.5, 1.2, t1),
        b = Math.sin(t * 5.2);
      D[3] += 0.03 * e * b;
      D[1] += 0.008 * e * b;
      D[21] += 0.012 * e * b;
      D[24] += 0.01 * e * b;
    }
    if (go && K.hi) {
      // beaten up high: the hand on that side goes up after it, too late
      const e = smooth(0, 0.12, t1) * (1 - smooth(0.5, 0.95, t1));
      if (m > 0) (D[20] = mix(D[20], 1.04, e)), (D[21] = mix(D[21], 0.84, e)), (D[22] = mix(D[22], 0.5, e));
      else (D[23] = mix(D[23], -0.98, e)), (D[24] = mix(D[24], 0.76, e)), (D[25] = mix(D[25], 0.44, e));
    }
    // forty pounds of gear come down on his knees, and give
    if (X[16] > 0.86 && K.dl <= 0.86 && !fresh) K.la = S.t;
    K.dl = X[16];
    if (S.t - K.la < 0.42) {
      const e = bump((S.t - K.la) / 0.42 + 0.12) * (1 - K.w);
      D[1] -= 0.045 * e;
      D[3] += 0.09 * e;
      D[21] -= 0.05 * e;
      D[24] -= 0.04 * e;
    }
    kchar(sv, go, t1, m);
    if (sv) {
      // he gives with the puck, he is not a wall
      const e = bump(t1 / 0.34);
      D[2] -= 0.06 * e;
      D[3] += 0.04 * e;
    }
    if (shot) {
      D[20] = KJ.P[6].x;
      D[21] = KJ.P[6].y;
      D[22] = KJ.P[6].z;
      D[23] = KJ.P[7].x;
      D[24] = KJ.P[7].y;
      D[25] = KJ.P[7].z;
      if (sv && gl.caught && !gl.cover) {
        // what he has caught he shows (up and out), or takes in to his chest
        const e = 1 - smooth(1.5, 2.1, t1),
          up = K.r2 < 0.5;
        D[20] = mix(D[20], up ? 0.66 : 0.3, e);
        D[21] = mix(D[21], X[1] + (up ? 0.52 : 0.2), e);
        D[22] = mix(D[22], up ? 0.36 : 0.52, e);
      }
    }
    D[34] = shot || gl.poke > 0 ? 1 : 0;
    // ---- the head: eyes on the puck ----
    {
      const VG = gl.vis,
        up = sv ? smooth(0.85, 1.5, t1) : go ? smooth(4.6, 5.6, t1) : 0,
        you = !S.user,
        X_ = you ? cam.position.x : mix(S.px, S.bx, up),
        Z_ = you ? cam.position.z : mix(S.pz, S.bz, up),
        Y_ = you ? cam.position.y : mix(S.py, 1.62, up),
        a = X_ - gl.x,
        b = Z_ - gl.z,
        lx = a * cy - b * sy,
        lz = a * sy + b * cy;
      D[26] = clamp(Math.atan2(lx, Math.max(0.3, lz)), -1.1, 1.1);
      D[27] = clamp(Math.atan2(X[1] + 0.62 - Y_, Math.hypot(lx, Math.max(0.3, lz))), -0.25, 0.75);
      D[28] = X[5] * 0.35;
      if (go) {
        // back over his shoulder at it, then it hangs, and in the end he looks up at you
        const l = smooth(0.5, 0.95, t1) * (1 - smooth(1.35 + K.r0 * 0.6, 2.1 + K.r0 * 0.6, t1)),
          h = smooth(1.35 + K.r0 * 0.6, 2.1 + K.r0 * 0.6, t1) * (1 - smooth(4.6, 5.6, t1));
        D[26] = mix(D[26], m * 1.9, l);
        D[27] = mix(D[27], 0.2, l);
        D[26] = mix(D[26], 0, h);
        D[27] = mix(D[27], 0.6, h);
      }
      D[27] += K.nod;
      D[26] += K.shake;
      K.nod = K.shake = 0;
    }
    // ---- how quickly each part answers ----
    for (let i = 0; i < KX; i++) (W[i] = fast), (Z[i] = 1);
    W[1] = fast * 1.25;
    W[3] = W[4] = W[5] = fast * 0.7;
    Z[3] = Z[5] = 0.8;
    W[16] = W[17] = go && t1 > 2 ? 9 : 34;
    for (let i = 20; i < 26; i++) (W[i] = shot ? (sv && (gl.caught || t1 > 0.35) ? 12 : 40) : go && t1 < 0.5 ? 36 : fast * 0.75), (Z[i] = shot ? 1 : 0.85);
    W[26] = go && t1 > 0.4 ? 7 : 18;
    W[27] = go && t1 > 0.4 ? 6 : 15;
    W[28] = 10;
    W[29] = 9;
    W[30] = 40;
    W[31] = 9;
    W[32] = W[33] = 7;
    Z[33] = 0.65;
    W[34] = 25;
    if (fresh) {
      for (let i = 0; i < KX; i++) (X[i] = D[i]), (U[i] = 0);
      F[0] = D[32];
      F[1] = -D[32];
      K.fu[0] = K.fu[1] = 1;
    } else if (dt > 0) {
      const n = Math.ceil(dt * 240 - 0.01),
        h = dt / n;
      for (let i = 0; i < KX; i++) {
        let x = X[i],
          u = U[i];
        const w = W[i],
          c = 2 * Z[i] * w,
          a = w * w,
          d = D[i];
        for (let k = 0; k < n; k++) {
          u += (a * (d - x) - c * u) * h;
          x += u * h;
        }
        X[i] = x;
        U[i] = u;
      }
      kstep(dt, vl);
    }
    kdraw(t, dt, ox, pk, sh, sv, go, t1);
  }
  // A little of the man, once it is decided; never the same twice running.
  function kchar(sv, go, t1, m) {
    const { T: D, X } = K,
      a = K.r1,
      b = (t, d) => bump((t1 - t) / d);
    if (sv && !gl.cover) {
      // a short nod to himself; or he raps the ice with his stick, left, right
      if (a < 0.45) K.nod = 0.3 * b(1.1, 0.34) + 0.2 * b(1.42, 0.3);
      else {
        const e = b(1.15, 0.3) + b(1.5, 0.3);
        D[24] += 0.1 * e;
        D[30] += 0.13 * e;
        D[29] += 0.16 * smooth(1.1, 1.4, t1) * (1 - smooth(1.5, 2, t1));
      }
      // and he shrugs the pads back into place
      const s = b(1.9 + a * 0.4, 0.5);
      D[1] += 0.03 * s;
      D[5] += 0.06 * s * m;
    } else if (go) {
      if (K.how == 2) {
        // back on his heels: head back, the breath goes out of him, his hands drop on his pads
        const e = smooth(0.7, 1.15, t1) * (1 - smooth(1.7, 2.2, t1));
        D[3] -= 0.16 * e;
        D[1] += 0.02 * e;
        D[2] -= 0.05 * e;
        K.nod = -0.5 * e;
        const f = smooth(1.7, 2.15, t1) * (1 - smooth(2.5, 3, t1));
        D[3] += 0.3 * f;
        D[21] -= 0.06 * f;
      }
      if (a > 0.42) {
        // the stick comes up and down on the ice, once
        const u = smooth(1.62, 1.86, t1) * (1 - smooth(1.9, 1.99, t1));
        D[24] += 0.3 * u;
        D[30] += 0.3 * u;
        D[25] += 0.06 * u;
        if (t1 > 1.95 && t1 - (S.dt || 0) <= 1.95) ksnow(gl.x + X[29], gl.z + 0.75, 0, 0.7, 0.5, 6, 0.6);
      } else {
        // or he only shakes his head
        K.shake = 0.28 * Math.sin((t1 - 2.3) * 9) * smooth(2.3, 2.6, t1) * (1 - smooth(3, 3.5, t1));
      }
    }
  }
  // the snow he throws: the pad that goes down and slides, the skate that pushes off
  function snowy(dt, m, k, dn, vl, gap) {
    if (!(dt > 0) || gap > 15) return;
    const go = k > 0.45 && dn > 0.55 ? m : 0;
    if (go && K.sl != go && S.phase != 'save') ksnow(gl.x + go * 0.75, gl.z + 0.22, go * 2.2, 1.5, 0.8, 12, 0.8);
    K.sl = go || (dn > 0.3 ? K.sl : 0);
    const s = Math.abs(vl);
    if (dn > 0.6 && s > 0.7 && (K.snow += dt * s) > 0.09) {
      K.snow = 0;
      const e = Math.sign(vl);
      ksnow(gl.x + e * (0.5 + 0.4 * krand()), gl.z + 0.2, vl * 0.7, 0.35, 0.5, 0, 0.09);
      ksnow(gl.x + e * 0.6, gl.z + 0.2, vl * 0.9, 0.9, 0.7, 2, 0.6);
    }
    if (S.phase == 'skate' && dn < 0.3 && K.ca > 0.4) {
      const c = Math.floor(K.cc / Math.PI);
      if (c != K.cn) {
        const i = c & 1 ? 1 : 0;
        ksnow(gl.x + K.F[i] + (i ? -0.12 : 0.12), gl.z + 0.2, (i ? -1 : 1) * 0.9, 0.5, 0.9, 3, 0.45);
      }
      K.cn = c;
    }
    for (let i = 0; i < 2; i++) {
      // pushing off: a little off the edge of the skate that is left behind
      const e = i ? -1 : 1;
      if (dn < 0.4 && s > 0.9 && vl * e < 0 && K.fu[i] === 0) ksnow(gl.x + K.F[i], gl.z + 0.1, -vl * 0.9, 0.9, 0.3, 4, 0.6);
    }
  }
  await breathe();
  const VGd = () => (gl.vis ? gl.vis.d : 0);
  // the pads' numbers for when he goes down, while he stands
  function kpads() {
    const { T: D } = K;
    for (let i = 0; i < 2; i++) for (let j = 0; j < 5; j++) D[6 + i * 5 + j] = KP.fly.a[j];
  }
  // His skates. One bites and pushes while the other glides out ahead, then it is drawn in after him: he goes across in steps, never at one even slide.
  function kstep(dt, vl) {
    const { X, F, fu, ft, fl } = K,
      s = Math.abs(vl),
      dn = Math.max(X[16], X[17]);
    let pick = -1,
      far = 0.055 + 0.06 * Math.min(1, s / 1.5);
    for (let i = 0; i < 2; i++) {
      const e = i ? -1 : 1,
        ahead = vl * e > 0,
        to = e * X[32] + 0.05 * Math.sin(S.t * (1.9 + 0.5 * K.r2) + i * 2.4 + K.r0 * 9) + clamp(vl * (ahead ? 0.13 : 0.05), -0.2, 0.2),
        u = fu[i];
      if (u < 1) {
        const v = Math.min(1, u + dt / ft[i]);
        F[i] += (to - F[i]) * (1 - Math.exp((-3.4 * 1.5708 * dt * Math.sin(3.14159 * (u + v) * 0.5)) / ft[i]));
        fu[i] = v;
      } else {
        F[i] -= vl * dt * (ahead ? 0.55 : 1) * (1 - clamp(dn, 0, 1));
        const q = Math.abs(to - F[i]) * (ahead ? 1.25 : 1);
        if (fu[1 - i] > 0.6 && q > far) (far = q), (pick = i);
      }
      F[i] += (e * X[32] - F[i]) * Math.min(1, dt * 12 * clamp(dn, 0, 1));
      F[i] = e * clamp(F[i] * e, 0.28, 0.95);
    }
    if (pick >= 0 && dn < 0.4) {
      fu[pick] = 0;
      ft[pick] = mix(0.24, 0.17, Math.min(1, s / 1.8));
      fl[pick] = 0.006 + 0.02 * Math.min(1, s);
    }
  }
  await breathe();
  const KLS = 0.52,
    KLT = 0.46;
  function kdraw(t, dt, ox, pk, sh, sv, go, t1) {
    const { X, F } = K,
      [H, A, N, P, U_, B, E, O, C] = kv,
      sway = 0;
    // hips and chest
    torso.position.set(X[0] + ox, X[1] + 0.03, X[2]);
    torso.quaternion.setFromEuler(ke.set(X[3], X[4], -X[5], 'YXZ'));
    torso.updateMatrix();
    // the cuts he backs in with: one skate and then the other draws a C, out and in again
    const cc = sh || S.phase != 'skate' ? 0 : Math.max(S.user ? 0.6 : 0.35, smooth(0.1, 0.6, K.vz)) * smooth(1.6, 0.6, Math.abs(K.vl));
    K.ca += (cc - K.ca) * (1 - Math.exp(-dt * 6));
    K.cc += dt * (S.user ? 7.4 + K.r1 * 1.6 : 4.5);
    for (let i = 0; i < 2; i++) {
      const s = i ? -1 : 1,
        d = clamp(X[16 + i], 0, 1),
        j = 6 + i * 5,
        o = pads[i];
      const cut = Math.max(0, Math.sin(K.cc + i * Math.PI)) * K.ca,
        lift = K.fu[i] < 1 ? bump(K.fu[i]) * K.fl[i] : 0,
        fast = smooth(1.1, 2.4, K.vl * s);
      // standing: skate, knee and hip
      H.set(s * 0.14, -0.06, 0).applyMatrix4(torso.matrix);
      A.set(F[i] + ox + s * 0.2 * cut, 0.02, 0.12 + 0.07 * Math.sin(K.cc * 2 + 0.6) * (cut > 0 ? K.ca : 0) * cut);
      N.copy(H).sub(A);
      let l = N.length();
      const L = Math.min(l, (KLS + KLT) * 0.985);
      N.divideScalar(l);
      const e = (KLS * KLS + L * L - KLT * KLT) / (2 * L);
      P.set(s * 0.3, 0.25, 1);
      P.addScaledVector(N, -P.dot(N)).normalize();
      U_.copy(N).multiplyScalar(e).addScaledVector(P, Math.sqrt(Math.max(0, KLS * KLS - e * e))).normalize(); // up the shin
      const toe = s * (X[35 + i] + cut * 0.5 + fast * 0.55);
      B.set(Math.sin(toe), 0, Math.cos(toe));
      B.addScaledVector(U_, -B.dot(U_)).normalize();
      kq[0].setFromRotationMatrix(km.makeBasis(C.crossVectors(U_, B), U_, B));
      P.set(0, -0.94, 0.05).applyQuaternion(kq[0]);
      P.set(A.x - P.x, 0, A.z - P.z);
      // down
      kq[1].setFromEuler(ke.set(X[j + 2], s * X[j + 3], s * X[j + 4], 'YZX'));
      E.set(X[0] * 0.6 + ox + s * X[j], 0, X[j + 1]);
      const k = d * d * (3 - 2 * d);
      o.quaternion.copy(kq[0]).slerp(kq[1], k);
      o.position.copy(P).lerp(E, k);
      // knees do not go through each other: the more upright a pad is the more room it takes
      A.set(0, 1, 0).applyQuaternion(o.quaternion);
      const room = 0.175 * Math.abs(A.y) + 0.1 * Math.abs(A.x) + 0.005 - s * (o.position.x - ox - X[0] * 0.6 * k);
      if (room > 0) o.position.x += s * room;
      lift_[i] = lift * (1 - d) + X[18 + i];
      o.position.y = kground(lift_[i], o.quaternion, i);
      kp[i].copy(o.position);
    }
    // ---- where the puck is about to meet him, each part goes to where the play has it ----
    const w = kmeet(dt, sh, sv, go, t1);
    // head
    head.position.set(0, 0.735, 0.07);
    kq[2].setFromEuler(ke.set(X[27], X[26], -X[28], 'YXZ'));
    // The moment it meets him, or goes by, he is as tall, as wide and as far over as the play has him: out of his crouch he comes up to a high one, or drops onto a low one, in good time (see kmeet).
    if (w)
      for (const j of [0, 2, 3]) {
        const k = j ? w : w * KPV[2];
        KN[j].position.lerp(KJ.P[j], k);
        KN[j].quaternion.slerp(KJ.Q[j], k);
      }
    kslow(2, torso, dt, 0, 0, 0, 0, 0.87, 0.1, 3.4);
    torso.updateMatrix();
    kpadS ??= kshape(pads[0]);
    kbelS ??= kshape(torso);
    torso.position.y += KLE[4] * 0.5 * (1 - w);
    torso.position.z -= KLE[4] * 0.6 * (1 - w);
    torso.updateMatrix();
    let rest = 0;
    // lying on his pads, not in them
    KTO.multiplyScalar(dt > 0 ? Math.exp(-dt * 6) : 1);
    KWA.copy(torso.position);
    torso.position.add(KTO);
    for (let n = 0; n < 4; n++)
      for (let i = 0; i < 2; i++) {
        const d = smooth(0.4, 0.9, X[16 + i]) * (1 - w);
        if (d < 0.01) continue;
        for (let k = 0; k < 4; k++) {
          KBL.set(0.01 * (i ? -1 : 1), 0.02 - 0.16 * k, 0.04).applyQuaternion(pads[i].quaternion).add(pads[i].position);
          KBL.y += 0.07;
          if (!kpush(kbelS, torso, 1, KBL, 0.12)) continue;
          torso.position.x -= KPO.x * d * 0.5;
          torso.position.z -= KPO.z * d * 0.5;
          torso.position.y += Math.max(0, -KPO.y) * d * 0.5 + Math.hypot(KPO.x, KPO.z) * d * 0.2;
        }
      }
    KTO.copy(torso.position).sub(KWA);
    if (KTO.length() > 0.3) KTO.setLength(0.3);
    kease(KE_[4][0], KE_[4][1], KTO, 22, dt);
    torso.position.copy(KWA).add(KE_[4][0]);
    torso.updateMatrix();
    // The pads stand in front of his belly, not in it: on his feet the knees go forward until they are clear of it, on the ice they lie in front of it.
    for (let i = 0; i < 2; i++) {
      const o = pads[i],
        d = clamp(X[16 + i], 0, 1) * (1 - w) + clamp(gl.vis ? gl.vis.d : 0, 0, 1) * w,
        s = i ? -1 : 1;
      let lean = 0,
        fwd = 0;
      KWA.copy(o.position);
      kq[4].copy(o.quaternion);
      KEL.set(0, -0.94, 0.05).applyQuaternion(kq[4]);
      const set = () => {
        o.quaternion.copy(kq[4]).premultiply(kq[3].setFromAxisAngle(C.set(Math.cos(torso.rotation.y), 0, -Math.sin(torso.rotation.y)), lean));
        KBL.set(0, -0.94, 0.05).applyQuaternion(o.quaternion);
        o.position.copy(KWA).add(KEL).sub(KBL);
        o.position.z += fwd;
      };
      for (let n = 0; n < 5; n++) {
        let f = 0;
        for (let k = 0; k < 6; k++) {
          KBL.set(s * (((k % 3) - 1) * 0.12 + 0.01), k < 3 ? 0.04 : -0.16, k < 3 ? 0.03 : 0).applyQuaternion(o.quaternion).add(o.position);
          if (kpush(kbelS, torso, 1, KBL, 0.055, 1, 0.16)) f = Math.max(f, KPO.length() / (k < 3 ? 0.98 : 0.78));
        }
        if (f < 1e-4) break;
        fwd += f * d * 0.8;
        lean += f * (1 - d) * 0.8;
        if (lean > 0.42 || fwd > 0.22) {
          rest = Math.max(rest, KLE[4] + Math.max(lean - 0.42, fwd - 0.22));
          lean = Math.min(lean, 0.42);
          fwd = Math.min(fwd, 0.22);
          set();
          break;
        }
        set();
      }
      if (K.nu) (KLE[i] = lean), (KLE[i + 2] = fwd), (KLE['_' + i] = KLE['_' + (i + 2)] = 0);
      else if (dt > 0) sp(KLE, i, lean, 58, dt), sp(KLE, i + 2, fwd, 58, dt);
      lean = KLE[i] * (1 - 0.4 * w);
      fwd = KLE[i + 2] * (1 - 0.4 * w);
      set();
      // It always lies or stands on the ice, never in it.
      o.position.y = kground(lift_[i], o.quaternion, i);
      kopen(i, o, sh ? w : 0, dt);
      o.position.y = kground(lift_[i], o.quaternion, i);
      kslow(i, o, dt, 0, 0, 0, 0, -0.94, 0.05, 4.4);
      o.position.y = kground(lift_[i], o.quaternion, i);
    }
    // knees and shins do not go through each other: each leg gives half
    for (let n = 0; n < 3; n++) {
      let e = 0;
      for (let k = 0; k < 12; k++) {
        const i = k & 1,
          s = i ? -1 : 1;
        KBL.set(s * (k % 4 < 2 ? -0.14 : 0), 0.03 - 0.16 * (k >> 2), 0.05 * (k % 4 < 2 ? 1 : 2)).applyQuaternion(pads[i].quaternion).add(pads[i].position);
        if (kpush(kpadS, pads[1 - i], i ? 1 : -1, KBL, 0.02)) e = Math.max(e, Math.min(0.2, Math.hypot(KPO.x, KPO.y)));
      }
      if (e < 1e-3) break;
      pads[0].position.x += e * 0.4;
      pads[1].position.x -= e * 0.4;
    }
    rest = Math.min(0.4, Math.max(rest, KLE[4] * 0.9));
    if (K.nu) KLE[4] = rest;
    else if (dt > 0) sp(KLE, 4, rest, 20, dt);
    for (let i = 0; i < 2; i++) pads[i].updateMatrix(), thighTo(i);
    // hands
    const wh = go && K.hi ? w * (1 - smooth(0, 0.07, t1)) : w;
    mitt.position.set(X[20] + (sh || sv ? 0 : ox), Math.max(0.09, X[21]), X[22]);
    block.position.set(X[23] + (sh || sv ? 0 : ox), Math.max(0.12, X[24]), X[25]);
    const q = clamp(X[34], 0, 1),
      flat = smooth(0.34, 0.12, mitt.position.y);
    mitt.quaternion.setFromEuler(ke.set(-0.12 + flat * 1.35, -0.2, -0.04 - clamp(X[20] - 0.6, 0, 0.3) * 3 * (1 - flat), 'XYZ')).slerp(KJ.Q[6], q);
    kfold(dt, sh, sv);
    {
      // at the ready: fingers up and out, the palm on the puck wherever it goes
      const px = S.px - G.position.x,
        pz = S.pz - gl.z,
        cy = Math.cos(G.rotation.y),
        sy = Math.sin(G.rotation.y),
        a = Math.atan2(px * cy - pz * sy - mitt.position.x, Math.max(0.5, px * sy + pz * cy - mitt.position.z)),
        e = GKX.glove * (1 - flat) * (S.phase == 'skate' || sh ? 1 : 0) * (1 - q * (sh ? 0 : 1));
      if (dt > 0 && !K.nu) (KC.rz += ((S.phase == 'skate' || sh ? 1 : 0) - KC.rz) * (1 - Math.exp(-dt * 7))), (KC.ry += (clamp(a, -0.5, 0.35) - KC.ry) * (1 - Math.exp(-dt * 12)));
      else (KC.rz = 1), (KC.ry = clamp(a, -0.5, 0.35));
      if (KC.rz > 0.01) mitt.quaternion.multiply(kq[3].setFromEuler(ke.set(0.1 * KC.rz * e, (KC.ry + 0.2) * 0.8 * KC.rz * e, -0.26 * KC.rz * e, 'XYZ')));
    }
    if (w) mitt.position.lerp(KJ.P[6], wh), mitt.quaternion.slerp(KJ.Q[6], wh * (1 - KC.w));
    {
      // held low, the fingers go out to the side (or in, across him): so the forearm comes into the cuff, not through the palm
      const y = mitt.position.y,
        x = mitt.position.x,
        l = smooth(0.56, 0.36, y) * (1 - smooth(0.2, 0.12, y)) * (sv && gl.cover ? 0 : GKX.glove),
        to = l * (x > (KC.rl < 0 ? 0.3 : 0.16) ? 1.7 : -1.5);
      if (K.nu) KC.rl = to;
      else if (dt > 0) KC.rl += (to - KC.rl) * (1 - Math.exp(-dt * 16));
      if (Math.abs(KC.rl) > 1e-3) mitt.quaternion.multiply(kq[3].setFromAxisAngle(KBL.set(0, 0, 1), -KC.rl));
    }
    kreach(dt, sh, sv, t1);
    if (pk > 0) {
      block.position.lerp(KJ.P[7], smooth(0, 0.85, pk));
    } else if (w) block.position.lerp(KJ.P[7], wh);
    const swp = GKX.glove && sv && !gl.cover && !gl.ks && !gl.caught ? smooth(0.03, 0.15, t1) * (1 - smooth(0.24, 0.62, t1)) : 0; // the blocker steers it off to the corner and carries through
    if (swp) (block.position.x -= 0.13 * swp), (block.position.y += 0.03 * swp), (block.position.z += 0.02 * swp);
    KHD.set(0, 0.87, 0.1).applyMatrix4(torso.matrix);
    KTB.copy(KHD);
    KHD.add(KTD); // (where it was once his arms had pulled him over, a moment ago)
    KTD.copy(KTB);
    khands(1, dt);
    // the stick goes where the hand goes (see poseGoalie)
    {
      const by = Math.max(0.05, X[30]),
        hx = block.position.x + 0.008,
        hy = block.position.y - 0.004,
        hz = block.position.z + 0.002,
        nq = X[29] + ox - hx - 0.14,
        nx = 0.14 + (nq + Math.sqrt(nq * nq + 0.015)) / 2, // (the blade is always further in than the hand)
        nz = X[31] - hz,
        n0 = Math.hypot(nx, nz),
        h = Math.max(0, hy - by),
        u = 1 - smooth(0.1, 0.3, n0),
        ax = nx + u * 0.1,
        az = nz + u * 0.14,
        an = Math.hypot(ax, az),
        dd = Math.hypot(n0, h),
        L = 0.7 + 0.05 * Math.tanh((dd - 0.7) * 20),
        r = Math.sqrt(Math.max(L * L - h * h, L * L * 0.18)),
        zc = Math.max(hz + (az / an) * r, Math.min(X[31], hz));
      HEEL.set(hx + (ax < 0 ? -1 : 1) * Math.sqrt(Math.max(r * r - (zc - hz) * (zc - hz), 1e-4)), Math.max(by, hy - Math.sqrt(L * L - r * r)), zc);
      // the far end of a stick follows the hand a moment late
      if (K.nu) (K.hx = HEEL.x), (K.hy = HEEL.y), (K.hz = HEEL.z), (K._hx = K._hy = K._hz = 0);
      else if (dt > 0) sp(K, 'hx', HEEL.x, 30, dt), sp(K, 'hy', HEEL.y, 42, dt), sp(K, 'hz', HEEL.z, 30, dt);
      HEEL.set(K.hx, Math.max(by, K.hy), K.hz);
      const k = Math.max(wh, smooth(0, 0.85, pk));
      if (k > 0) HEEL.lerp(KJ.P[8], k);
      kstick(dt, by);
      KT.copy(HEEL);
      KTB.copy(block.position);
      KBS.multiplyScalar(dt > 0 ? Math.exp(-dt * 13) : 1);
      block.position.add(KBS);
      kshaft();
      KBS.copy(block.position).sub(KTB);
      block.position.copy(KTB);
      KHS.add(HEEL).sub(KT);
      const [e, v] = KE_[2];
      HEEL.sub(KHS);
      kease(e, v, KHS, KES, dt);
      HEEL.add(e);
      kease(KE_[3][0], KE_[3][1], KBS, KES, dt);
      block.position.add(KE_[3][0]);
      HEEL.y = Math.max(HEEL.y, by);
    }
    block.quaternion.setFromEuler(ke.set(-0.12, 0.18, clamp(0.2 + (Math.atan2(HEEL.x - block.position.x, Math.max(0.1, block.position.y - HEEL.y)) - 0.32) * 0.9, -0.3, 0.9), 'XYZ')).slerp(KJ.Q[7], Math.max(q, wh));
    if (swp) block.quaternion.multiply(kq[3].setFromEuler(ke.set(0, -0.5 * swp, 0.12 * swp, 'XYZ')));
    KBT.set(0.009, -0.004, 0.002).applyQuaternion(block.quaternion).add(block.position);
    khands(0, dt);
    // coming out of the last rush he moves over into his stance
    if (EZ.t == K.et && S.t >= EZ.t && S.t - EZ.t < EZ.d && (S.pre > 0 || !S.user)) {
      const u = (S.t - EZ.t) / EZ.d,
        e = 1 - u * u * u * (u * (u * 6 - 15) + 10);
      if (e > 0) {
        for (const i of [0, 2, 3, 6, 7]) {
          KN[i].position.lerp(KE.P[i], e);
          KN[i].quaternion.slerp(KE.Q[i], e);
        }
        HEEL.lerp(KE.P[8], e);
        for (let i = 0; i < 2; i++) pads[i].position.y = kground(lift_[i] * (1 - e), pads[i].quaternion, i);
      }
    }
    // no hand moves faster than a hand can
    for (let i = 0; i < 3; i++) {
      const p = i ? (i == 1 ? block.position : HEEL) : mitt.position,
        o = KSH[i];
      if (!K.nu && dt > 0) {
        KT.copy(p).sub(o);
        const l = KT.length(),
          m = (i == 2 ? 4.9 : i == 0 && !go && (KC.w > 0.05 || KC.s) ? 5.4 : 4.2) * dt;
        if (l > m) p.copy(o).addScaledVector(KT, (m + (l - m) * (i == 0 && go ? 0.1 : 0.25)) / l);
      }
      o.copy(p);
    }
    kfloor(0);
    kfloor(1);
    block.position.y = Math.max(block.position.y, HEEL.y - 0.48 * (HEEL.y - 0.03)); // (and so does the top end of his stick)
    mitt.updateMatrix();
    block.updateMatrix();
    torso.updateMatrix();
    // arms do not stretch: a hand too far away takes the body with it
    for (let n = 0; n < 2; n++) {
      let ex = 0,
        ey = 0,
        ez = 0;
      for (let i = 0; i < 2; i++) {
        O.set(i ? -0.31 : 0.31, 0.52, 0.04).applyMatrix4(torso.matrix);
        (i ? E.set(-0.083, -0.1, -0.1) : E.set(-0.05, -0.19, -0.075)).applyMatrix4((i ? block : mitt).matrix).sub(O);
        const l = E.length(),
          x = l - GST.arm,
          e = (x < -0.07 ? 0 : x > 0.07 ? x : ((x + 0.07) * (x + 0.07)) / 0.28) / l;
        ex += E.x * e;
        ey += E.y * e;
        ez += E.z * e;
      }
      if (!(ex || ey || ez)) break;
      if (n == 0) {
        kq[3].setFromEuler(ke.set(0.45 * Math.tanh(Math.max(0, ez - ey * 0.6) * 2.7), 0, -0.5 * Math.tanh(ex * 3), 'XYZ'));
        torso.quaternion.premultiply(kq[3]);
      } else torso.position.set(torso.position.x + ex, torso.position.y + Math.max(ey, -0.12), torso.position.z + ez);
      torso.updateMatrix();
    }
    KTD.negate().add(KBL.set(0, 0.87, 0.1).applyMatrix4(torso.matrix));
    // the neck: his face goes where he looks, as far as a neck will turn
    head.quaternion.copy(kq[4].copy(torso.quaternion).invert()).multiply(kq[2]);
    {
      const a = 2 * Math.acos(clamp(Math.abs(head.quaternion.w), 0, 1));
      if (a > 1.15) head.quaternion.slerp(kq[4].identity(), 1 - 1.15 / a);
    }
    if (w) head.quaternion.slerp(KJ.Q[1], w * 0.6);
    // his chin stays off his chest and his shoulders
    for (let n = 0; n < 5; n++) {
      let f = 0;
      for (let k = -1; k < 3; k++) {
        KBL.set(k == 2 ? 0 : k * 0.07, k == 2 ? -0.06 : 0, 0.13).applyQuaternion(head.quaternion).add(head.position).applyMatrix4(torso.matrix);
        if (kpush(kbelS, torso, 1, KBL, 0.055)) f = Math.max(f, KPO.length());
      }
      if (!f) break;
      if (n < 2) head.quaternion.multiply(kq[3].setFromEuler(ke.set(-Math.min(0.3, f * 3), 0, 0, 'XYZ')));
      else (head.position.y += Math.min(0.02, f * 0.6)), (head.position.z += Math.min(0.015, f * 0.4));
    }
    for (let i = 0; i < 2; i++) {
      pads[i].updateMatrix();
      thighTo(i);
    }
    // arms: shoulder, elbow out and back, wrist
    KC.c = K.nu ? 0 : KC.c + ((KC.s == 1 ? 1 - smooth(0.2, 0.6, S.t - KC.t) : KC.s ? 1 : KC.w) - KC.c) * (1 - Math.exp(-dt * 30));
    const lazy = S.phase == 'skate' && gl.n > 8 && S.bz - gl.z > 11 ? 2 : 1;
    for (let i = 0; i < 2; i++) {
      if ((gl.n + i) % lazy && !(dt == 0)) continue;
      const s = i ? -1 : 1,
        o = i ? block : mitt,
        [a, b, c] = KS.A[i];
      a.set(s * 0.31, 0.52, 0.04).applyMatrix4(torso.matrix);
      (i ? c.set(-0.083, -0.1, -0.1) : c.set(-0.05, -0.19, -0.075)).applyMatrix4(o.matrix);
      const cl = i ? 0 : Math.max(KC.c, smooth(0, 1, Math.abs(KC.rl))),
        lo = smooth(0.42, 0.2, c.y) * clamp(Math.max(X[16], X[17]), 0, 1) * (1 - cl);
      b.copy(a).lerp(c, 0.5);
      b.x += s * 0.2;
      b.y -= 0.12;
      b.z -= 0.18;
      (i ? E.set(-0.105, -0.24, -0.27) : E.set(-0.06, -0.38, -0.27)).applyMatrix4(o.matrix);
      b.lerp(E, 0.5 + 0.35 * cl);
      E.set(s * -0.05, 0.3, -0.26).add(c);
      b.lerp(E, lo);
      if (w) b.lerp(KJ.A[i][1], w * (1 - cl));
      // the sleeve goes round the pads and the belly, elbow out
      for (let n = 0, any = 1; n < 4 && any; n++) {
        any = 0;
        for (let k = 0; k < 3; k++) {
          const u = k ? (k == 1 ? 0.68 : 0.84) : 0.5,
            v = 1 - u;
          for (let j = 0; j < 3; j++) {
            KBL.set(0, 0, 0).addScaledVector(a, v * v).addScaledVector(b, 2 * u * v).addScaledVector(c, u * u);
            if (!j && KBL.y < KSLV) (any = 1), (b.y += (KSLV - KBL.y) / (2 * u * v));
            if (j < 2 ? kpush(kpadS, pads[j], j ? -1 : 1, KBL, 0.075) : kpush(kbelS, torso, 1, KBL, 0.05)) (any = 1), b.addScaledVector(KPO, (1 - 0.5 * w) * Math.min(1.6, 0.4 / (u * v)));
          }
        }
      }
      skin(arms[i], a, b, c);
    }
    // the stick
    GSU.set(0.009, -0.004, 0.002).applyMatrix4(block.matrix).sub(HEEL).normalize();
    gStick.position.copy(HEEL);
    gStick.quaternion.setFromUnitVectors(Y, GSU);
    gBlade.rotation.set(-0.12, -0.06, 0);
    gBlade.position.set(0, -0.05, 0);
    {
      const up = smooth(0.0, 0.16, HEEL.y - 0.05);
      if (up > 0) {
        const c = clamp(GSW.set(0.998, 0.007, 0.06).dot(GSU), -0.95, 0.95),
          e = GSN.copy(GSU).addScaledVector(GSW, -c).normalize().y,
          f = Math.max((Math.acos(c) - 1.92) * up, -Math.asin(clamp((HEEL.y - 0.045) / (0.4 * Math.max(e, 0.3)), 0, 1)));
        CQ.setFromAxisAngle(GSN.crossVectors(GSW, GSU).normalize(), f);
        gBlade.quaternion.premultiply(CQ);
        gBlade.position.applyQuaternion(CQ);
      }
    }
    gBlade.position.add(HEEL);
    gBlade.updateMatrix();
    for (let i = 0; i < 3; i++) {
      const o = i < 2 ? pads[i] : gBlade,
        a = iceU.uA.value[i],
        e = iceU.uB.value[i];
      o.updateMatrix();
      (i < 2 ? a.set(0, -0.88, 0.13) : a.set(0, 0.02, 0.02)).applyMatrix4(o.matrix).applyMatrix4(G.matrix);
      (i < 2 ? e.set(0, 0, 0.13) : e.set(0.37, 0.02, 0.02)).applyMatrix4(o.matrix).applyMatrix4(G.matrix);
      a.set(outX(a.x, a.z), outZ(a.x, a.z), Math.max(0, a.y - 0.04));
      e.set(outX(e.x, e.z), outZ(e.x, e.z), Math.max(0, e.y - 0.04));
    }
    suit.pose();
    ktake(KS);
    K.nu = false;
    // a puck he holds goes with the hand (or the chest) that holds it
    khold(dt, sh, sv);
    if (sv && S.shot && ((S.shot.hold && !(gl.caught && GKX.glove)) || gl.cover == 'C')) {
      const lf = smooth(GUP.t, GUP.t + 0.22, S.t - gl.st),
        T_ = gl.cover == 'T' && lf < 1,
        k = gl.cover == 'C' ? smooth(0.1, 0.24, S.t - gl.st) : smooth(0, 0.055, S.t - gl.st);
      kcarry(6, T_ ? k * lf : k);
      if (T_) kcarry(0, k * (1 - lf));
    }
  }
  // moves the drawn puck by as much as part i is drawn away from where the play has it
  function kcarry(i, k) {
    if (!(k > 0)) return;
    const [H] = kv,
      q = kq[5];
    H.copy(puck.position);
    H.x -= G.position.x;
    H.z -= G.position.z;
    H.applyAxisAngle(Y, -G.rotation.y).sub(KJ.P[i]);
    q.copy(KJ.Q[i]).invert().premultiply(KS.Q[i]);
    H.applyQuaternion(q).add(KS.P[i]).applyAxisAngle(Y, G.rotation.y);
    H.x += G.position.x;
    H.z += G.position.z;
    puck.position.lerp(H, k);
  }
  // ---- the catch ----
  // The play calls it a glove save when a high puck on his glove side meets any of him: more often his pad or his chest than the glove. What you see is a hand that is there: as soon as it is certain
  // (ksure: worked out from where the puck comes by and how the play moves the hand, nothing of it is read by the play) the glove goes to meet the puck, open, turned to it and in line with the forearm.
  // It shuts on it, gives with it and keeps it. If the puck gets to him before the hand can, it drops off him and the hand traps it there.
  const KC = {
    w: 0, // how far the hand is over to where the puck comes
    t: -9, // when the puck met the glove
    s: 0, // 1 met, 2 off his body and not in the glove yet
    rl: 0, // how far the hand is turned over, held low
    rz: 1, // the ready hand
    ry: 0,
    n: 0, // it will hit him somewhere near
    g: 1, // how hard it came
    f: 0, // how far it is shut
    p: V(), // where the pocket has to be
    q: new T.Quaternion(), // and how the hand is turned there
    h: V(), // the pocket as it was last shown
    c: 0, // how much the arm is laid in line with the glove
    m: V(), // where the hand was as they met
    d: V(), // which way the puck was going
    a: V(), // where the puck is (his frame)
    v: V(),
    o: V(), // how far the puck still is from its place in the pocket
  };
  await breathe();
  const KPK = V(),
    KZ = V(),
    KPA = V(),
    KPB = V(),
    KYY = V(),
    KXX = V(),
    KQQ = new T.Quaternion();
  // the place of the puck in the glove as far as it is shut, into KPK (his frame)
  const kpocket = () => KPK.set(mix(0.004, -0.06, KC.f), mix(0.062, 0.128, KC.f), mix(-0.04, 0.05, KC.f)).multiplyScalar(mitt.scale.x).applyQuaternion(mitt.quaternion).add(mitt.position);
  await breathe();
  const kown = (o, v) => o.copy(v).sub(G.position).applyAxisAngle(Y, -G.rotation.y); // a place on the table, as he sees it
  function ksure(s, tta) {
    const k = clamp((s.a.z - gl.z - 0.2) / (s.a.z - s.b.z), 0, 1),
      x = mix(s.a.x, s.b.x, k) - gl.x,
      y = mix(s.a.y, s.b.y, Math.sin(k * 1.57));
    KC.n = s.iron || Math.abs(x) > 0.4 || y < 0.34 || y > 1.12 ? 0 : smooth(-0.07, 0, x) * smooth(0.31, 0.27, x) * smooth(0.34, 0.42, y); // (it will hit him, hand or no hand)
    if (x < 0.04 || y < 0.43 || s.iron) return 0;
    let c = smooth(0.33, 0.29, x) * smooth(1.12, 1.04, y);
    if (c < 1) {
      // where the play's own hand will be by then
      const rate = gl.set > 0 ? 11 : gl.bite > 0 ? 5 : 7.5,
        t0 = clamp(gl.blind ? gl.st + gl.blind - S.t : 0, 0, tta),
        e0 = Math.exp(-rate * t0),
        e1 = Math.exp(-rate * Math.max(0, tta - t0)),
        hi = s.b.y > 0.62,
        w0 = gl.w0 || gl.hL,
        hx = mix(clamp(x, 0.14, 0.72), mix(hi ? 0.37 : w0.x, gl.hL.x, e0), e1),
        hy = mix(clamp(y, 0.25, 1.15) - 0.05, mix(hi ? 0.55 : w0.y, gl.hL.y, e0), e1);
      c = Math.max(c, smooth(0.19, 0.165, Math.hypot(x - hx, y - hy - 0.05)));
      // or it is about to hit his pad there
      if (c < 1 && tta < 0.07 && y > 0.45 && kpush(kpadS, KJO[0], 1, KBL.set(x, y, 0.2), -0.025)) c = Math.max(c, 0.9);
    }
    if (c < 1 && tta < 0.1 && y > 0.5) {
      // or his arm
      const A = KJ.A[0];
      let l = 9;
      KBL.set(x, y, 0);
      for (let n = 0; n < 2; n++) {
        KEL.copy(A[n]).setZ(0);
        knear(KBL, KEL, KTB.copy(A[n + 1]).setZ(0));
        l = Math.min(l, KBL.distanceTo(KT));
      }
      c = Math.max(c, 0.9 * smooth(0.07, 0.045, l));
    }
    return c * smooth(0.04, 0.07, x) * smooth(0.43, 0.48, y);
  }
  // how the hand is turned to take a puck at p that comes along d: the palm to it, the fingers on from the forearm
  function kface(p, d, o) {
    KZ.copy(d).multiplyScalar(-1).add(KT.set(-0.22 * smooth(0.45, 0.75, p.x), 0, 0.15)).normalize();
    KYY.set(p.x - 0.5, p.y - clamp(torso.position.y + 0.1, 0.4, 0.78), 0.1).multiplyScalar(1.5);
    KYY.y = Math.max(KYY.y, -0.1) + 0.42;
    KYY.addScaledVector(KZ, -KYY.dot(KZ)).normalize();
    KXX.crossVectors(KYY, KZ);
    return o.setFromRotationMatrix(km.makeBasis(KXX, KYY, KZ));
  }
  // in kdraw, for the glove: where it goes instead
  function kreach(dt, sh, sv, t1) {
    const s = S.shot,
      has = sv && gl.caught && !gl.cover;
    if (!GKX.glove) {
      // (switched off: the catch as it was)
      KC.s = KC.w = 0;
      if (sv && gl.caught) (mitt.position.z -= 0.1 * bump(t1 / 0.32)), (mitt.position.x += 0.04 * bump(t1 / 0.32));
      return;
    }
    if (K.nu || !(sh || has)) {
      if (KC.s || K.nu) KC.s = 0;
      KC.w = K.nu ? 0 : KC.w * Math.exp(-dt * 9);
      if (!has) return;
    }
    if (sh && s && !KC.s) {
      kown(KPA, s.a);
      kown(KPB, s.b);
      kpocket();
      const KZ = KPA,
        KT = KPB,
        k = clamp((KZ.z - 0.44) / (KZ.z - KT.z || 1), 0, 1.2),
        tta = k * s.T - s.t,
        c = ksure(s, Math.max(0, tta)),
        b = Math.max(c, 0.85 * KC.n);
      if (b > 0.02) {
        const y = mix(KZ.y, KT.y, Math.sin(Math.min(k, 1) * 1.57));
        KC.d.set((KT.x - KZ.x) / s.T, ((KT.y - KZ.y) * 1.57 * Math.cos(Math.min(k, 1) * 1.57)) / s.T, (KT.z - KZ.z) / s.T).normalize();
        KC.p.set(Math.max(mix(KZ.x, KT.x, k), 0.13 * (1 - c)), Math.max(y, 0.44), 0.44);
        kface(KC.p, KC.d, KC.q);
      }
      const far = KC.p.distanceTo(KPK),
        on = b * smooth(clamp(far / 2.6, 0.12, 0.4), 0.025, tta);
      KC.w += (Math.max(on, b > 0.5 ? KC.w : 0) - KC.w) * (1 - Math.exp(-dt * 60));
    }
    if (KC.w > 0.002 && !KC.s) {
      KPK.set(0.004, 0.062, -0.04).multiplyScalar(mitt.scale.x).applyQuaternion(KC.q);
      mitt.position.lerp(KPK.negate().add(KC.p), KC.w);
      mitt.quaternion.slerp(KC.q, Math.min(1, KC.w * 1.2));
    }
    if (!KC.s) return;
    // ---- he has it
    if (KC.s == 2) {
      // off his body: it drops, the hand is after it
      KC.v.y -= 7 * dt;
      KC.a.addScaledVector(KC.v, dt);
      KC.a.y = Math.max(KC.a.y, 0.06);
      KC.a.lerp(KC.h, 1 - Math.exp(-dt * 16 * smooth(0.02, 0.09, S.t - K.t1)));
      KC.p.copy(KC.a);
      KC.p.z = Math.max(KC.p.z, 0.44);
      kface(KC.p, KC.d, KQQ);
      KC.q.slerp(KQQ, 1 - Math.exp(-dt * 30));
      KPK.set(0.004, 0.062, -0.04).multiplyScalar(mitt.scale.x).applyQuaternion(KC.q);
      KC.m.copy(KC.p).sub(KPK);
      KT.copy(KSH[0]).sub(KE_[0][0]);
      mitt.position.copy(KT.lerp(KC.m, 1 - Math.exp(-dt * 32)));
      mitt.quaternion.copy(KIN.slerp(KC.q, 1 - Math.exp(-dt * 30)));
      return;
    }
    const t = S.t - KC.t,
      // it gives: back with the puck at once, then slowly up to where he wants it
      e = smooth(0, 0.07, t) * (1 - smooth(0.1, 0.42, t)),
      u = smooth(0.13, 0.52, t);
    KBL.copy(KC.m).addScaledVector(KC.d, 0.16 * e * KC.g);
    KBL.y -= 0.045 * e;
    KBL.x += 0.02 * e;
    mitt.position.lerpVectors(KBL, KT.copy(mitt.position), u);
    KQQ.copy(KC.q).multiply(kq[3].setFromEuler(ke.set(-0.35 * e, 0, 0.12 * e, 'XYZ')));
    mitt.quaternion.copy(KQQ.slerp(kq[3].copy(mitt.quaternion), u));
  }
  await breathe();
  const KIN = new T.Quaternion(); // how the hand was last shown
  // how far it is shut now (before the hand is put down anywhere: shut it is deeper)
  function kfold(dt, sh, sv) {
    const has = sv && gl.caught && !gl.cover && S.shot && S.shot.hold;
    if (!GKX.glove) KC.f = mPK;
    else if (!has && !(sh && KC.s)) KC.f = sh || S.phase == 'goal' ? 0 : sv && gl.cover ? mPK : Math.max(0, KC.f - dt * 3); // (covered: as the play has it)
    else if (KC.s == 1) KC.f = 0.6 * smooth(-0.012, 0.045, S.t - KC.t) + 0.35 * smooth(0.04, 0.15, S.t - KC.t);
    else KC.f = 0.12;
    foldMitt(KC.f);
  }
  // at the end of a frame: has the puck met the glove, how far is it shut, and where is the puck
  function khold(dt, sh, sv) {
    if (!GKX.glove) return;
    const has = sv && gl.caught && !gl.cover && S.shot && S.shot.hold,
      s = S.shot;
    KIN.copy(mitt.quaternion);
    KC.h.copy(kpocket());
    if (sh && s && !(s.w > 0) && !KC.s && KC.w > 0.5) {
      kown(KC.a, puck.position);
      kpocket();
      // already at the glove, and it is certain: here it stays
      if (KC.a.z < KPK.z + 0.02 && Math.hypot(KC.a.x - KPK.x, KC.a.y - KPK.y) < 0.13 && ksure(s, 0) > 0.98) kmet(KC.a.sub(KPK), 1);
    }
    if (has && !KC.s) {
      kown(KC.a, s.a);
      kpocket();
      KT.copy(KC.a).sub(KPK);
      KT.addScaledVector(KC.d, -KT.dot(KC.d));
      if (KT.length() < 0.11) kmet(KT, 1);
      else {
        KC.s = 2;
        KC.q.copy(mitt.quaternion);
        KC.v.set(KPK.x - KC.a.x, KPK.y - KC.a.y, 0).multiplyScalar(2.2).clampLength(0, 1.4).add(KT.set(0, 0.2, 1.6));
      }
    } else if (has && KC.s == 2) {
      kpocket();
      KT.copy(KC.a).sub(KPK);
      if (KT.length() < 0.06 || S.t - K.t1 > 0.25) kmet(KT, 0.35);
    }
    if (!has && !(sh && KC.s)) return;
    if (KC.s == 1) KC.o.multiplyScalar(dt > 0 ? Math.exp(-dt * 45) : 1);
    if (KC.s == 1) KC.a.copy(kpocket()).add(KC.o);
    KT.copy(KC.a).applyAxisAngle(Y, G.rotation.y).add(G.position);
    puck.position.copy(KT);
    // flat against the leather
    KQQ.copy(G.quaternion).multiply(mitt.quaternion).multiply(kq[3].setFromUnitVectors(Y, KT.set(0.66 * KC.f, 0.12, 1 - 0.25 * KC.f).normalize()));
    if (KC.s == 1) puck.quaternion.slerp(KQQ, smooth(0, 0.07, S.t - KC.t));
  }
  function kmet(o, g) {
    KC.s = 1;
    KC.t = S.t;
    KC.g = g;
    KC.o.copy(o).clampLength(0, 0.12);
    KC.m.copy(mitt.position).sub(KE_[0][0]); // (without what khands holds it off by: that comes on top again)
    KC.q.copy(mitt.quaternion);
    KC.w = 1;
  }
  // How much of him is where the play has him: it comes on from the moment the shot is being let go, until the puck has gone by or he has it.
  function kmeet(dt, sh, sv, go, t1) {
    let w = 0;
    const s = S.shot;
    if (sh && s) {
      const cy = Math.cos(G.rotation.y),
        sy = Math.sin(G.rotation.y),
        l0 = (s.a.x - G.position.x) * sy + (s.a.z - G.position.z) * cy,
        l1 = (s.b.x - s.a.x) * sy + (s.b.z - s.a.z) * cy;
      const k = clamp((0.25 - l0) / (l1 || -1), 0, 1.2),
        x = mix(s.a.x, s.b.x, k) - G.position.x,
        z = mix(s.a.z, s.b.z, k) - G.position.z,
        X_ = x * cy - z * sy,
        y = mix(s.a.y, s.b.y, Math.sin(Math.min(k, 1) * 1.57));
      w = smooth(0.36, 0.08, k * s.T - s.t); // (seconds until it is at his pads)
      KPV[2] = mix(0.4, 1, smooth(0.35, 0.7, y)); // (he only comes up for a puck that does)
      KQ[0] = X_;
      KQ[1] = y;
    } else if (sv) w = K.w > 0.01 ? 1 - smooth(0.06, 0.5, t1) : 0;
    else if (go) w = K.w > 0.01 ? 1 - smooth(0.02, 0.32, t1) : 0;
    if (!(dt > 0)) return K.w;
    sp(K, 'w', w, sh ? 48 : 26, dt);
    if (K.w < 1e-3 && w == 0) K.w = K._w = 0;
    return clamp(K.w, 0, 1);
  }

  // ---------- puck trail: the shape of your deke on the ice ----------
  const TN = 46,
    trail = [],
    trG = new T.BufferGeometry(),
    trP = new Float32Array(TN * 6),
    trC = new Float32Array(TN * 8);
  await breathe();
  {
    trG.setAttribute('position', new T.BufferAttribute(trP, 3));
    trG.setAttribute('color', new T.BufferAttribute(trC, 4));
    const I = [];
    for (let i = 0; i < TN - 1; i++) I.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 2, i * 2 + 1, i * 2 + 3);
    trG.setIndex(I);
  }
  await breathe();
  const trM = new T.Mesh(trG, new T.MeshBasicMaterial({ vertexColors: true, transparent: true, side: T.DoubleSide, depthWrite: false }));
  await breathe();
  trM.frustumCulled = false;
  await breathe();
  trM.renderOrder = -3;
  await breathe();
  scene.add(trM);
  await breathe();
  const trc = new T.Color('#5d7da6'); // the path of the puck reads as a mark in the ice
  let trWas = null;
  function drawTrail() {
    if (trail[0] && trail[0] === trWas) return; // nothing new to draw
    trWas = trail[0];
    for (let i = 0; i < TN; i++) {
      const a = trail[Math.min(i, trail.length - 1)] || [outX(S.px, S.pz), outZ(S.px, S.pz)],
        b = trail[Math.min(i + 1, trail.length - 1)] || a,
        p = trail[Math.max(0, Math.min(i, trail.length - 1) - 1)] || a;
      let dx = b[0] - p[0],
        dz = b[1] - p[1],
        l = Math.hypot(dx, dz) || 1;
      const w = 0.013 * (1 - i / TN);
      const q = i * 6;
      trP[q] = a[0] - (dz / l) * w;
      trP[q + 2] = a[1] + (dx / l) * w;
      trP[q + 3] = a[0] + (dz / l) * w;
      trP[q + 5] = a[1] - (dx / l) * w;
    }
    trG.attributes.position.needsUpdate = true;
  }
  await breathe();
  for (let i = 0; i < TN; i++) {
    // height and fade never change
    trP[i * 6 + 1] = trP[i * 6 + 4] = 0.006;
    trC.set([trc.r, trc.g, trc.b, 0.5 * Math.pow(1 - i / TN, 1.4)], i * 8);
    trC.copyWithin(i * 8 + 4, i * 8, i * 8 + 4);
  }
  // snow
  const TINT = 'mix(vec3(.62,.76,.94),vec3(1.)'; // cool in the hollows, white on top
  const SN = 1700,
    // one flat block of numbers, ten to a flake, so throwing snow never makes garbage: x y z, speed x y z, life, full life, size if it's a puff, size if it's a flake
    SW = new Float32Array(SN * 10),
    snowLie = new Uint8Array(SN), // stays on the ice once it lands
    snowK = new T.BufferAttribute(new Float32Array(SN), 1).setUsage(T.DynamicDrawUsage),
    snowA = new T.BufferAttribute(new Float32Array(SN * 3), 3).setUsage(T.DynamicDrawUsage),
    snowM = (() => {
      const g = new T.BufferGeometry();
      g.setAttribute('position', snowA);
      g.setAttribute('aK', snowK);
      g.setDrawRange(0, 0);
      return new T.Points(
        g,
        new T.ShaderMaterial({
          transparent: true,
          depthWrite: false,
          uniforms: { uH: { value: 800 }, uF: { value: 1 } }, // (uF: fine)
          vertexShader:
            `uniform float uH,uF;varying float a,soft,vS,vR;void main(){vS=vR=0.;vec4 p=modelViewMatrix*vec4(position.xyz,1.);float k=SIZE;if(k<0.){k=-k;float q=floor(k);a=(k-q)*.74;vS=floor(q/256.);q-=vS*256.;gl_PointSize=min(uH*q*.0125/-p.z,uH*.2);vR=clamp(uH*.0085/gl_PointSize,.09,.4);soft=1.;vec4 n=projectionMatrix*vec4(p.xy,p.z+q*.0032,1.);near_=n.z/n.w;}else{soft=0.;a=min(1.,k*1.4);gl_PointSize=mix(clamp(uH*k*.017/-p.z,1.4,uH*mix(.0066,.012,step(1.6,k))),clamp(uH*k*.0066/-p.z,1.5,uH*mix(.0030,.0042,step(1.6,k))),uF);}gl_Position=projectionMatrix*p;if(soft>.5)gl_Position.z=near_*gl_Position.w;}`
              .replace('float k=SIZE;', 'float k=SIZE,near_=0.;')
              .replace('SIZE', 'aK')
              .replace('uniform', 'attribute float aK;uniform'),
          // fine: a puff is a handful of grains that drift apart as it opens, in a breath of mist (one look at each dot; it was a cloud of three layers). Which grains, goes by the puff (vS), so none of them blinks
          fragmentShader: `uniform float uF;varying float a,soft,vS,vR;
#define J(p) fract(sin(dot(p,vec2(41.3,17.9)))*24634.6)
void main(){float d=length(gl_PointCoord-.5)*2.;if(soft>.5&&uF>.5){float r=1.-d;if(r<=0.)discard;vec2 u=gl_PointCoord*9.+vS*vec2(11.,23.),c=floor(u);float h=J(c),e=J(c+7.),R=vR*(.55+.7*fract(e*13.)),g=(1.-smoothstep(R*.5,R,length(fract(u)-.5-(vec2(e,fract(h*29.))-.5)*.44)))*step(h,.16+r*.75);
gl_FragColor=vec4(TINT,mix(fract(h*61.),1.,.35)),a*max(g*min(1.,.35+r*1.3),r*r*.34));return;}if(soft>.5){vec2 u=gl_PointCoord*5.;float n=0.,w=.5;for(int i=0;i<3;i++){vec2 c=floor(u),f=fract(u);f=f*f*(3.-2.*f);
#define H(p) fract(sin(dot(p,vec2(12.9,78.2)))*43758.5)
n+=w*mix(mix(H(c),H(c+vec2(1.,0.)),f.x),mix(H(c+vec2(0.,1.)),H(c+vec2(1.)),f.x),f.y);u*=2.1;w*=.5;}
float k=smoothstep(.1,.62,(1.-d)*(.3+n*1.3));if(k<.01)discard;gl_FragColor=vec4(TINT,smoothstep(.95,.35,gl_PointCoord.y+(.5-n)*.7)),k*a*.92);return;}
float s=1.-smoothstep(.45,1.,d);if(s<.02)discard;gl_FragColor=vec4(mix(vec3(1.),vec3(.52,.68,.87),clamp(smoothstep(.5,1.,d)*.75+(gl_PointCoord.y-.45)*.8,0.,1.)),s*a*.92);}`.replaceAll('TINT', TINT),
        }),
      );
    })();
  await breathe();
  snowM.renderOrder = 2;
  await breathe();
  snowM.frustumCulled = false;
  await breathe();
  scene.add(snowM);
  await breathe();
  let sn = 0;
  function spray(x, y, z, vx, vy, vz, n, k = 1, lie = 0) {
    const X = outX(x, z),
      Z = outZ(x, z),
      VX = outX(vx, vz),
      VZ = outZ(vx, vz);
    while (n-- > 0) {
      const o = sn * 10,
        q = Math.random();
      snowLie[sn] = lie;
      sn = (sn + 1) % SN;
      SW[o] = X + (Math.random() - 0.5) * 0.1;
      SW[o + 1] = y + 0.01;
      SW[o + 2] = Z + (Math.random() - 0.5) * 0.1;
      SW[o + 3] = VX + (Math.random() - 0.5) * 1.1;
      SW[o + 4] = vy * Math.random() + 0.4;
      SW[o + 5] = VZ + (Math.random() - 0.5) * 1.1;
      SW[o + 6] = 0.35 + Math.random() * 0.4;
      SW[o + 8] = 0;
      SW[o + 9] = k * (0.5 + q * q * 1.1); // mostly dust, a few crumbs
      if (FPX.spray) {
        // a second, finer grain with each, a little off its way (thrown with dice of its own)
        const p = sn * 10;
        snowLie[sn] = lie;
        sn = (sn + 1) % SN;
        for (let i = 0; i < 7; i++) SW[p + i] = SW[o + i];
        SW[p + 3] += (dice() - 0.5) * 1.4;
        SW[p + 4] *= 0.5 + dice();
        SW[p + 5] += (dice() - 0.5) * 1.4;
        SW[p + 8] = 0;
        SW[p + 9] = SW[o + 9] * (0.4 + dice() * 0.4);
      }
    }
  }
  await breathe();
  let die = 77;
  await breathe();
  const dice = () => (die = (die * 16807) % 2147483647) / 2147483647;

  function puff(x, z, vx, vy, vz, k) {
    const o = sn * 10;
    sn = (sn + 1) % SN;
    SW[o] = outX(x, z);
    SW[o + 1] = 0.05;
    SW[o + 2] = outZ(x, z);
    SW[o + 3] = outX(vx, vz) + (Math.random() - 0.5) * 0.7;
    SW[o + 4] = vy;
    SW[o + 5] = outZ(vx, vz) + (Math.random() - 0.5) * 0.7;
    SW[o + 6] = SW[o + 7] = 0.26 + Math.random() * 0.24;
    SW[o + 8] = k * (0.8 + Math.random() * 0.6);
  }
  // its own small function, so the engine compiles it properly within the first rush
  function fall(dt) {
    let i = 0;
    const A = snowA.array,
      K = snowK.array,
      drag = Math.exp(-dt * 2.2);
    for (let q = 0, o = 0; q < SN; q++, o += 10) {
      let l = SW[o + 6];
      if (l <= 0) continue;
      l -= dt;
      const g = SW[o + 8];
      if (SW[o + 4] || SW[o + 1] > 0) {
        if (g) {
          SW[o + 3] *= drag;
          SW[o + 5] *= drag;
          SW[o + 4] = SW[o + 4] * drag - 1.6 * dt;
        } else SW[o + 4] -= 7 * dt;
        SW[o] += SW[o + 3] * dt;
        SW[o + 1] += SW[o + 4] * dt;
        SW[o + 2] += SW[o + 5] * dt;
        if (SW[o + 1] < 0) {
          if (!g) l = snowLie[q] ? 30 : 0.25 + SW[o + 9] * 0.55; // what the stop throws up stays on the ice until the next rush
          SW[o + 1] = SW[o + 3] = SW[o + 4] = SW[o + 5] = 0;
        }
      }
      SW[o + 6] = l;
      if (l <= 0) continue;
      let k;
      if (g) {
        const u = l / SW[o + 7];
        k = -((q % 13) * 256 + Math.max(1, Math.round(100 * g * (1.9 - u * 1.1))) + 0.98 * u * smooth(0, 0.1, 1 - u)); // opens out as it thins (and which one it is)
      } else k = Math.min(1.5, l * 4) * SW[o + 9];
      A[i * 3] = SW[o];
      A[i * 3 + 1] = SW[o + 1] + 0.01;
      A[i * 3 + 2] = SW[o + 2];
      K[i++] = k;
    }
    snowM.geometry.setDrawRange(0, i);
    snowM.material.uniforms.uF.value = FPX.spray;
    if (i) {
      snowA.clearUpdateRanges();
      snowK.clearUpdateRanges();
      snowA.addUpdateRange(0, i * 3);
      snowK.addUpdateRange(0, i);
      snowA.needsUpdate = snowK.needsUpdate = true;
    }
  }
  // crumbs of snow lying on the ice, only drawn near you: at speed they smear a little along the way you are going and stream past
  const crumb = (() => {
    const N = 260,
      p = [],
      k = [],
      I = [];
    let q = 23;
    const n = () => (q = (q * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < N; i++) {
      const x = (n() + n() - 1) * 4.2,
        z = 3.4 + n() * 26,
        r = 0.005 + n() * n() * 0.014,
        o = i * 4;
      for (const [a, b] of [
        [-1, -1],
        [1, -1],
        [1, 1],
        [-1, 1],
      ]) {
        p.push(x, 0.004, z);
        k.push(a, b, r);
      }
      I.push(o, o + 2, o + 1, o, o + 3, o + 2);
    }
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.Float32BufferAttribute(p, 3));
    g.setAttribute('k', new T.Float32BufferAttribute(k, 3));
    g.setIndex(I);
    const m = new T.Mesh(
      g,
      new T.ShaderMaterial({
        transparent: true,
        depthWrite: false,
        uniforms: { v: { value: V() } },
        vertexShader: `attribute vec3 k;uniform vec3 v;varying vec3 u;void main(){vec3 p=position;float l=length(v.xy),s=1.+min(l*.011/k.z,7.);vec2 d=l>.01?v.xy/l:vec2(0.,1.);p.xz+=k.z*(vec2(d.y,-d.x)*k.x+d*k.y*s);vec4 e=modelViewMatrix*vec4(p,1.);u=vec3(k.xy,smoothstep(8.5,3.,-e.z)*mix(1.,.62,smoothstep(1.,5.,s)));gl_Position=projectionMatrix*e;}`,
        fragmentShader: `varying vec3 u;void main(){float d=dot(u.xy,u.xy);if(d>1.)discard;gl_FragColor=vec4(mix(vec3(.72,.82,.94),vec3(1.),smoothstep(.8,.25,d-u.x*.3)),u.z*smoothstep(1.,.55,d));}`,
      }),
    );
    m.frustumCulled = false;
    m.renderOrder = -2.7;
    scene.add(m);
    return m;
  })();
  // shaved strip the skates leave in a hockey stop
  const skidM = new T.Mesh(
    new T.PlaneGeometry(1, 1).rotateX(-Math.PI / 2),
    new T.MeshBasicMaterial({
      transparent: true,
      depthWrite: false,
      map: canvasTex(256, 512, (x) => {
        let q = 5;
        const n = () => (q = (q * 16807) % 2147483647) / 2147483647;
        // across the strip: frosted ice with ragged sides. Along it: hair-fine scratches, and faint ribs where the blades chattered
        const soft = (X) => Math.min(1, Math.min(X, 256 - X) / 60);
        for (let i = 0; i < 260; i++) {
          const X = 30 + n() * 196,
            Y = n() * 512,
            w = 14 + n() * 34,
            g = x.createRadialGradient(X, Y, 0, X, Y, w);
          g.addColorStop(0, 'rgba(255,255,255,' + soft(X) * 0.14 + ')');
          g.addColorStop(1, 'rgba(255,255,255,0)');
          x.fillStyle = g;
          x.fillRect(X - w, Y - w, w * 2, w * 2);
        }
        for (let i = 0; i < 900; i++) {
          const X = n() * 256,
            Y = n() * 512;
          x.strokeStyle = (n() < 0.7 ? 'rgba(255,255,255,' : 'rgba(150,180,214,') + soft(X) * (0.15 + n() * 0.35) + ')';
          x.lineWidth = 0.6 + n() * 1.4;
          x.beginPath();
          x.moveTo(X, Y);
          x.lineTo(X + (n() - 0.5) * 8, Y + 12 + n() * 60);
          x.stroke();
        }
        for (let y = 6; y < 512; y += 15 + n() * 16) {
          x.strokeStyle = 'rgba(255,255,255,.22)';
          x.lineWidth = 2 + n() * 2.5;
          x.beginPath();
          for (let X = 24; X < 236; X += 8) n() < 0.85 ? x.lineTo(X, y + Math.sin(X * 0.035 + y) * 4) : x.moveTo(X, y);
          x.stroke();
        }
      }),
    }),
  );
  // the sheet of snow a blade peels off the ice: rises off the edge, opens into a fan and tears into rags at the lip. x runs along the blade, y outward
  const plumes = [0, 1].map((i) => {
    const m = new T.Mesh(
      new T.PlaneGeometry(1, 1, 14, 9).translate(0, 0.5, 0),
      new T.ShaderMaterial({
        transparent: true,
        depthWrite: false,
        side: T.DoubleSide,
        uniforms: { k: { value: 0 }, t: { value: 0 }, uF: { value: 1 } },
        vertexShader: `uniform float k;varying vec2 u;void main(){u=position.xy;float v=u.y,r=v*(.16+.72*k);vec3 p=vec3(u.x*(.34+v*(.3+.95*k)),(.05+.4*k)*v*(1.75-v),-r+u.x*u.x*v*.5*k);gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}`,
        fragmentShader: `uniform float k,t,uF;varying vec2 u;
#define H(p) fract(sin(dot(p,vec2(12.9,78.2)))*43758.5)
float N(vec2 p){vec2 c=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(H(c),H(c+vec2(1.,0.)),f.x),mix(H(c+vec2(0.,1.)),H(c+vec2(1.)),f.x),f.y);}
void main(){float x=u.x*(1.+u.y*.5);vec2 q=vec2(x*mix(17.,46.,uF)+SEED,u.y*mix(1.7,2.6,uF)-t),g=vec2(x*mix(70.,170.,uF)+SEED,u.y*mix(16.,46.,uF)-t*6.);
float n=N(q)*.6+N(q*2.7+7.)*.4,d=N(g)*.6+N(g*2.1)*.4,e=pow(abs(u.x)*2.,2.6),a=.98-u.y*(.92+u.x*u.x*2.4)-e*(.3+u.y*.3)-(1.-smoothstep(0.,.45,k))*.45+(n-.5)*.7;
float b=a+(d-.5)*(.25+u.y*.75)*(1.+uF*u.y*1.3),s=smoothstep(.14,.32,b);if(s<.02)discard;gl_FragColor=vec4(COOL,smoothstep(.02,.6,a+(d-.5)*.5+(n-.5)*.5))*mix(.86,1.,smoothstep(.2,.4,b)),s*mix(.97,.8,u.y)*mix(1.,mix(1.,.68,u.y),uF));}`
          .replace(/SEED/g, i + '.7')
          .replace('COOL', TINT),
      }),
    );
    m.visible = false;
    m.frustumCulled = false;
    m.renderOrder = 1;
    m.layers.set(1); // not in the reflection
    low.add(m);
    return m;
  });
  // the ridge of shavings that ends up in front of the blades
  const bank = new T.Mesh(
    (() => {
      const g = new T.PlaneGeometry(1, 1, 16, 5).rotateX(-Math.PI / 2),
        p = g.attributes.position;
      for (let i = 0; i < p.count; i++) {
        const x = p.getX(i) * 2,
          z = p.getZ(i) * 2,
          e = Math.max(0, 1 - x * x) * Math.max(0, 1 - z * z);
        p.setY(i, e * (0.7 + 0.3 * Math.sin(x * 9 + Math.sin(z * 5 + x * 4) * 1.6) * Math.cos(x * 17 + z * 6)));
      }
      return g;
    })(),
    new T.MeshBasicMaterial({
      transparent: true,
      depthWrite: false,
      map: canvasTex(256, 128, (x) => {
        // loose shavings: thick along the middle, breaking up into crumbs at the edges, each with a cool underside
        let q = 11;
        const n = () => (q = (q * 16807) % 2147483647) / 2147483647;
        for (let i = 0; i < 1500; i++) {
          const a = n() * 6.283,
            d = Math.pow(n(), 0.7) * (0.8 + 0.2 * Math.sin(a * 5 + 1)),
            X = 128 + Math.cos(a) * d * 122,
            Y = 64 + Math.sin(a) * d * 58,
            w = 1 + n() * 4.5 * (1.15 - d);
          x.fillStyle = 'rgba(158,184,216,.55)';
          x.beginPath();
          x.arc(X, Y + w * 0.45, w, 0, 7);
          x.fill();
          x.fillStyle = n() < 0.8 ? '#fbfdff' : '#e3edf8';
          x.beginPath();
          x.arc(X, Y - w * 0.2, w * 0.9, 0, 7);
          x.fill();
        }
      }),
    }),
  );
  await breathe();
  bank.visible = false;
  await breathe();
  bank.renderOrder = -2.4;
  await breathe();
  bank.frustumCulled = false;
  await breathe();
  low.add(bank);
  await breathe();
  skidM.renderOrder = -2.5;
  // the same strip of scraped ice, but one narrow band under each blade: thin where the edge first caught, as wide as the blade where it held. One shape, moved in place
  const BAND = { n: 7, w: 0.3 },
    skidG = [
      skidM.geometry,
      ((g) => {
        // (made at the start: making it in play would use up a throw of the play's own dice, every new shape is named with them)
        const I = [];
        for (let f = 0; f < 2; f++)
          for (let i = 0; i < BAND.n - 1; i++) {
            const p = (f * BAND.n + i) * 2;
            I.push(p, p + 2, p + 1, p + 1, p + 2, p + 3, p, p + 1, p + 2, p + 1, p + 3, p + 2); // (both ways up: which side the toes point to turns them over)
          }
        g.setAttribute('position', new T.BufferAttribute(new Float32Array(BAND.n * 12), 3));
        g.setAttribute('uv', new T.BufferAttribute(new Float32Array(BAND.n * 8), 2));
        g.setIndex(I);
        return g;
      })(new T.BufferGeometry()),
    ],
    bands = () => {
      const P = skidG[1].attributes.position,
        U = skidG[1].attributes.uv;
      let far = 0;
      for (let f = 0; f < 2; f++) {
        const { a } = legs[f],
          x0 = HX.m[f * 2],
          z0 = HX.m[f * 2 + 1],
          dx = a.position.x - x0,
          dz = a.position.z - z0,
          l = Math.hypot(dx, dz),
          tx = -Math.sin(a.rotation.y),
          tz = -Math.cos(a.rotation.y);
        far = Math.max(far, l);
        for (let i = 0; i < BAND.n; i++) {
          const t = i / (BAND.n - 1),
            d = t * l,
            w = BAND.w * 0.5 * (0.1 + 0.9 * smooth(0.05, 0.75, t)),
            p = (f * BAND.n + i) * 2;
          P.setXYZ(p, x0 + dx * t - tx * w, 0, z0 + dz * t - tz * w);
          P.setXYZ(p + 1, x0 + dx * t + tx * w, 0, z0 + dz * t + tz * w);
          U.setXY(p, 0.08 + f * 0.04, d / 3.4 + f * 0.37);
          U.setXY(p + 1, 0.92 + f * 0.04, d / 3.4 + f * 0.37);
        }
      }
      P.needsUpdate = U.needsUpdate = true;
      skidM.position.set(0, 0.004, 0);
      skidM.rotation.y = 0;
      skidM.scale.set(1, 1, 1);
      skidM.material.map.repeat.y = 1;
      skidM.material.opacity = smooth(0.02, 0.4, far);
    };
  await breathe();
  skidM.visible = false;
  await breathe();
  low.add(skidM);

  const TR = new T.Mesh(
    new T.CylinderGeometry(1, 0.35, 1, 8, 1, true).translate(0, 0.5, 0),
    new T.MeshBasicMaterial({ color: '#fff', transparent: true, opacity: 0, depthWrite: false }),
  );
  await breathe();
  TR.frustumCulled = false;
  await breathe();
  TR.renderOrder = 3;
  await breathe();
  scene.add(TR);
  await breathe();
  const halo = new T.Mesh(
    new T.RingGeometry(0.075, 0.1, 32),
    new T.MeshBasicMaterial({ color: '#ffb02e', transparent: true, opacity: 0, depthTest: false }),
  );
  await breathe();
  halo.renderOrder = 8;
  await breathe();
  scene.add(halo);
  function tracer(dt) {
    const on = S.phase == 'shot' && !(S.shot?.w > 0);
    if (on && S.shot) S.tr = { a: S.shot.a.clone(), b: V(S.px, (FPX.ice ? puck.position.y : S.py) + 0.02, S.pz), t: 0, c: '#ffffff' };
    const r = S.tr;
    if (!r) {
      TR.material.opacity = halo.material.opacity = 0;
      return;
    }
    r.t += dt;
    if (!on) {
      r.c = S.won ? '#ffb02e' : '#8fd0ff';
    }
    const o = on ? 0.75 : 0.8 * Math.pow(Math.max(0, 1 - r.t / 0.55), 1.5);
    TR.material.opacity = o;
    TR.material.color.set(r.c);
    const d = r.b.clone().sub(r.a),
      l = Math.max(0.01, d.length());
    TR.position.set(outX(r.a.x, r.a.z), r.a.y, outZ(r.a.x, r.a.z));
    TR.quaternion.setFromUnitVectors(Y, d.set(outX(d.x, d.z), d.y, outZ(d.x, d.z)).divideScalar(l));
    TR.scale.set(0.03, l, 0.03);
    const h = S.phase == 'goal' ? clamp(2 - r.t, 0, 1) : 0;
    halo.material.opacity = h;
    if (h) {
      halo.position.set(outX(S.px, S.pz), S.py + 0.03, outZ(S.px, S.pz));
      halo.quaternion.copy(cam.quaternion);
      halo.scale.setScalar(1 + 0.35 * Math.sin(r.t * 9) + Math.max(0, 0.5 - r.t) * 5);
    }
  }

  // ---------- state + rules ----------
  // Everything kept from frame to frame is listed here from the start, fractions as -0: the engine then settles on one fast layout instead of rebuilding it mid-rush.
  const S = new (class {
    constructor() {
      this.lat = -0; // speed sideways, round the net
      this._lat = -0;
      this.swung = false;
      this.hs = 1; // which side the puck is being held out on, and for how long
      this.hw = -0;
      this.ov = -0; // how far the thumb has gone past the edge of his reach
      this.tilt = -0;
      this._tilt = -0;
      this.cy = -0;
      this._cy = -0;
      this.v = -0;
      this.kick = -0;
      this.go = -0;
      this.wait = false;
      this.mode = 'play';
      this.user = false;
      this.phase = 'skate';
      this.t = -0;
      this.ts = 1;
      this.slow = -0;
      this.bx = -0;
      this.bz = 17;
      this.ox = -0;
      this.oy = -0;
      this.tx = -0;
      this.ty = -0;
      this.px = -0;
      this.pz = 15.4;
      this.py = -0;
      this.vx = -0;
      this.eye = {};
      this.foc = -0;
      this.tr = null;
      this.won = false;
      this.side = -1;
      this.face = -1;
      this.by = -0;
      this.look = -0;
      this.skid = -0;
      this.swing = -0;
      this.pv = -0;
      this.pf = -0;
      this.dm = 'hold';
      this.dd = 1;
      this.ovx = -0;
      this.ovy = -0;
      this.sd = -1;
      this.aim = 0.75;
      this.sl = -0;
      this.ld = -0;
      this.cup = 1;
      this.yw = 0.5;
      this.reach = -0;
      this.tw = -0;
      this.bh = false;
      this.bq = -0; // (drawn) how far the hands have gone over to a backhand swing: follows bh softly once a swing is under way, so a shot out of a fake dragged across doesn't jump
      this._bq = -0;
      this.p0 = -0;
      this.ct = -0;
      this.tch = false;
      this.tx1 = -0;
      this.tdr = 1;
      this.run_ = -0;
      this.dwn = -0;
      this.txo = -0;
      this.idle = -0;
      this.wob = -0;
      this.wv = -0; // the rattle as it is shown
      this._wv = -0;
      this.spin = -0;
      this.free = false;
      this.pr = -0;
      this.fz = -0;
      this.td = -0;
      this.tyv = -0;
      this.tyo = -0;
      this.txp = -0;
      this.dt0 = -0;
      this.dragged = false;
      this.sold = false;
      this.run = 0;
      this.moves = '';
      this.pokeTry = false;
      this.hold = false;
      this.goals = 0;
      this.shots = 0;
      this.end = 0;
      this.hand = 1;
      this.ox0 = -0;
      this.rev = -0;
      this.shot = null;
      this.bul = -0;
      this.bx2 = -0;
      this.by2 = -0;
      this.cheer = 0.03;
      this.lamp = -0;
      this.orb = [0.5, 0.12];
      this.auto = 0;
      this._ts = -0;
      this._bx = -0;
      this._td = -0;
      this._al = -0;
      this._ld = -0;
      this.w0 = -0;
      this.u0 = -0;
      this.ut = -0;
      this.dt = -0;
      this.cx = -0; // how far the body rides to the side of the puck's line, so the puck is carried on the forehand side (as shown: it eases home for the stop)
      this.fk = -0; // seconds left of a fake shot
      this.fa = -0; // the side a fake is thrown at
      this.fo = -0; // the fake's swing as last drawn: ahead,
      this.fl = -0; // and up
      this.fq = -0; // how much of a fake's swing is shown: a thumb already dragging it across cuts it short
      this.fb = 0; // the goalie has made up his mind about it
      this.ft = -0; // how firmly a fake ties the blade to the puck
      this.fw = -0; // how far the fake is wound up (it bends the shaft like a real one)
      this.fv = -0; // the fake as the eyes feel it: the dip of the shoulder as it loads,
      this.fu = -0; // and the lunge at the net as it snaps
      this.fs = -0; // and how far its snap has swung that way, as drawn
      this._fs = -0;
      this.sy = -0; // how high the shot just taken was sent (0 along the ice .. 1 under the bar): it shapes the finish
      this.cl = -0; // how far the wrists have turned the blade over the puck (closed, above 0) or laid it open under it (below 0), as drawn
      this._cl = -0;
      this.fc = -0; // a fake on the backhand: the hands drawn back and out to that hip as it loads,
      this.fd = -0; // and driven across in front of him as it snaps
      this._fc = -0;
      this._fd = -0;
      this._fv = -0;
      this._fq = -0;
      this._fo = -0;
      this._fl = -0;
      this._kg = -0;
      this._fu = -0;
      this.kg = -0; // the leg going up behind a forehand shot (above 0 the far one, below 0 the stick-side one)
      this.kk = -0; // how far this one lifts it
      this.hk = 0; // 1 once the toe has hooked the puck in this drag
      this.kn = false; // poked off the blade (set in step; here so the state keeps one shape)
      this.pa = 0; // 1 once the thumb has moved sideways while skating on to the puck
      this.cw = -0; // the same, before the puck's own place has its say
      this._cw = -0;
      this.cg = -0; // the quicker give that keeps the puck in the picture
      this._cg = -0;
      this.pre = -0; // seconds still to skate before the blade reaches the puck lying at centre (first rush from the opening screen)
      this.stopD = -0;
      this.stopZ = -0;
      this.stopV = -0;
      this.skT = -0;
      this.dl = -0;
      this._ln = -0;
      this._by = -0;
      this._skid = -0;
      this._br = -0;
      this.br0 = -0; // how far into the edges, before easing
      this._br0 = -0;
      this._up = -0;
      this.vo = -0;
      this.vy = -0;
      this._go = -0;
      this._vy = -0;
      this._vo = -0;
      this._vw = -0;
      this.qx = -0;
      this.qy = -0;
      this.qv = -0; // the blade's speed forward as the puck leaves it
      this.vw = -0;
      this.fx = -0;
      this.fy = -0;
      this.gx = -0;
      this._yw = -0;
      this._reach = -0;
      this.ovl = -0;
      this._gw = -0;
      this.cvx = -0;
      this._cv = -0;
      this._hd = -0;
      this._lb = -0;
      this._busy = -0;
      this._dwn = -0;
      this._foc = -0;
      this.ya = -0;
      this._nod = -0;
      this._hx = -0;
      this._bf = -0;
      this._bl = -0;
      this._pi = -0;
      this._pd = -0;
      this._tx = -0;
      this._look = -0;
      this.veer = -0;
      this.sk0 = -0;
      this.cv = -0;
      this.hd = -0;
      this.lb = -0;
      this.lt = -0;
      this.busy = -0;
      this.opn = -0;
      this._opn = -0;
      this.rest = -0;
      this.br = -0;
      this.ln = -0;
      this.up = -0;
      this.dc = -0;
      this.stopX = -0;
      this.hard = -0;
      this.nod = -0;
      this.spr = -0;
      this.aim_ = -0;
      this.pd = -0;
      this.pi = -0;
      this.al = -0;
      this.bf = -0;
      this.bl = -0;
      this.vf = -0;
      this.vl = -0;
      this.dg = -0;
      this.hx = -0;
      this.ha = -0;
      this.sv = -0;
      this.sa = -0;
      this.nd = -0;
      this.na = -0;
      this.nt = -0;
      this.nn = -0;
      this.ny = -0;
      this.calm = -0;
      this.cu = -0;
      this.rch = -0;
      this._rch = -0;
      this.shl = -0;
      this._shl = -0;
      this._cu = -0;
      this.txv = -0;
      this.far = false;
      this.fr = 0;
      this.vrun = 0;
      this.crun = 0;
      this.lead = undefined;
      this.hit = undefined;
      this.mark = [0, 0];
    }
  })();
  await breathe();
  const tally = [];
  function score() {
    const e = $('score'),
      n = e.querySelector('.n');
    let run = 0; // goals in a row
    while (run < tally.length && tally[tally.length - 1 - run]) run++;
    n.textContent = S.goals;
    e.dataset.shots = S.shots;
    e.setAttribute('aria-label', `${S.goals} goals in ${S.shots} rushes, ${run} in a row`);
  }
  function call(big, small) {
    const e = $('call'),
      up = e.classList.contains('on'),
      later = !still && !trying, // each letter is made ready just before it lands, see below
      L = [...big.toUpperCase()],
      n = L.length,
      g = big == 'Goal!',
      mid = (n - 1) / 2,
      row = (k) =>
        `<i class="${k}" aria-hidden="true">` +
        L.map((c, i) => {
          const u = (i - mid) / mid;
          return `<s${i && later ? ' class="w"' : ''} style="--i:${i};--y:${(u * u * (n > 5 ? 0.1 : 0.15)).toFixed(3)}em;--r:${(u * (n > 5 ? 4 : 6)).toFixed(1)}deg">${c == ' ' ? '&nbsp;' : c}</s>`;
        }).join('') +
        '</i>';
    e.className = g ? 'goal' : '';
    const q = g
      ? ['#fff0a0', '#ffbe35', '#ff8420', '#fff4e0', 'min(23vw,150px,17vh)']
      : big == 'Save'
        ? ['#e4f6ff', '#8fd0ff', '#4a9df0', '#fff', 'min(19vw,124px,15vh)']
        : ['#fff', '#cfd9e2', '#9fb0bf', '#5b6c7c', 'min(12.5vw,96px,12vh)'];
    ['a', 'c', 'd', 'rim', 'fs'].forEach((k, i) => e.style.setProperty('--' + k, q[i]));
    e.innerHTML = `<b role="text" aria-label="${big}">${row('k') + row('m') + row('f')}</b><span></span>`;
    e.lastChild.textContent = small;
    if (up) void e.offsetWidth; // only when the last call is still showing does the page have to be told it went away first
    e.classList.toggle('on', S.user);
    // The letters land 55 ms apart, and each is three layers for the phone to paint. All of them at once made the frame of the call several times heavier than
    // any other; now a letter is painted two frames before its turn. Its bounce is then put on the first letter's clock, so it lands exactly when it always did.
    if (later && S.user) {
      const now = () => document.timeline?.currentTime ?? performance.now(),
        t0 = now(),
        rows = e.firstChild.children;
      let i = 1;
      const soon = (f) => window.requestAnimationFrame(f); // the page's own, also where the game's frames go through a gate (two rinks in one page)
      soon(function next() {
        if (rows[0].parentNode?.parentNode != e) return; // another call has taken its place
        const T = rows[0].firstChild.getAnimations?.()[0]?.startTime ?? t0;
        for (; i < n && T + i * 55 - now() < 34; i++) {
          for (const r of rows) r.children[i].classList.remove('w');
          for (const r of rows) {
            const a = r.children[i].getAnimations?.()[0];
            if (a) a.startTime = T;
            else r.children[i].style.animationDelay = (T + i * 55 - now()).toFixed(1) + 'ms';
          }
        }
        if (i < n) soon(next);
      });
    }
  }
  function dots() {
    const e = $('tally').children;
    for (let i = 0; i < 5; i++) e[i].className = i < tally.length ? (tally[i] ? 'g' : 's') : '';
  }
  // How sharp the goalie is (0 to FORM.most; it bears on how readily he bites and how fast he gets back across). It used to be your goals so far, up to 8,
  // and never came down: after a while he was simply hard. Now it is your goals in your last FORM.n shots, and a run of misses takes it down further
  // (below nothing: he gets a little generous), so he tightens up when you are hot and eases off when you are not.
  const FORM = { n: 8, most: 5, least: -3, miss: 2, drop: 1.5 },
    form = [];
  // How much of what he has learned about you he acts on: he gets wise to you slowly. A third of it on the first shot, all of it by the 40th, and no more
  // after that ("it should take longer to get to where he is after 20 shots. And he should reach a maximum too": he used to be at his sharpest within
  // eight shots; that same sharpest is now the most he ever is).
  const PACE = 8.817; // your one skating speed, m/s (was 9: "skate 3% slower than now", then "Make him 1% faster")
  const ken = () => 0.3 + 0.5 * smooth(0, 40, S.shots - (S.dry || 0)); // ("Let's make the goalie a bit easier": he acts on 0.3 of it at first and 0.8 at most; was 0.35 and all of it) // (30 was tried and taken back: "Actually don't adjust the difficulty. Your previous adjustment was good")
  function sharp() {
    let g = 0,
      run = 0;
    for (const k of form) g += k ? 1 : 0;
    while (run < form.length && !form[form.length - 1 - run]) run++;
    return clamp(g - Math.max(0, run - FORM.miss) * FORM.drop, FORM.least, FORM.most);
  }
  function mark(g) {
    form.push(g);
    if (form.length > FORM.n) form.shift();
    tally.push(g);
    if (tally.length > 5) tally.shift();
    dots();
    const e = $('score');
    e.classList.remove('hit');
    if (g) e.classList.add('hit');
  }
  function reset() {
    if (RP.L) rpStop();
    RP.n = RP.wait = 0;
    RP.hit = RP.off = -1;
    RP.done = false;
    for (const e of RP.A || []) e.was = null;
    SLOW.ice = SLOW.has(2);
    for (const o of [S, gl]) for (const k in o) if (k[0] == '_') o[k] = 0;
    for (let o = 6; o < SW.length; o += 10) SW[o] = 0;
    snowM.geometry.setDrawRange(0, 0); // none left lying about on the opening screen either
    S.wait = false;
    tellT = -9;
    S.pre = 0;
    S.fk = S.fq = S.fo = S.fl = S.fb = S.kg = S.kk = S.fw = S.ft = S.fv = S.fu = S._fv = S._fu = S.fc = S.fd = S._fc = S._fd = S.fa = S.fs = S._fs = S.cl = S._cl = 0;
    S.pa = 0;
    cut.k = 1;
    seatBottle();
    screen(S.user ? 'play' : 'title');
    Object.assign(S, {
      phase: 'skate',
      bx: 0,
      bz: S.user ? 28.2 : 22,
      v: 4.2,
      go: S.t,
      ox: 0,
      oy: 0,
      tx: 0,
      ty: 0,
      py: 0,
      vx: 0,
      veer: 0,
      foc: 0,
      tr: null,
      won: false,
      by: 0,
      skid: 0,
      look: 0,
      sk0: 0,
      cv: 0,
      hd: 0,
      lb: 0,
      lt: 0,
      busy: 0,
      opn: 0,
      rest: 0,
      br: 0,
      br0: 0,
      ln: 0,
      up: 0,
      dc: 0,
      stopX: 0,
      hard: 0,
      mark: [0, 0],
      nod: -0.49,
      spr: 0,
      side: -S.hand, // the blade starts on the forehand side of the puck, whichever hand
      face: -S.hand,
      shot: null,
      end: 0,
      rev: 0,
      slow: 0,
      swing: 0,
      auto: 0,
      lamp: 0,
      tw: 0,
      aim_: 0,
    });
    S.run++;
    Object.assign(S, {
      td: 0,
      tyv: 0,
      tyo: 0,
      txp: 0,
      dragged: false,
      pd: 0,
      pi: 0,
      al: 0.2,
      bf: 0,
      bl: 0,
      vf: 0,
      vl: 0,
      sold: false,
      dg: 0,
      pv: 0,
      pf: 0,
      fz: 0,
      dm: 'hold',
      dd: S.hand,
      ct: 1, // held a while: every rush starts from the same grip, whatever the last one ended in
      tch: false,
      idle: 0,
      wob: 0,
      wv: 0,
      spin: 0,
      tx1: 0,
      tdr: 1,
      run_: 0,
      dwn: 0,
      txo: 0,
      hx: 0,
      ha: 0,
      sv: 0,
      sa: 0,
      nd: S.hand,
      na: 0.1,
      nt: 0.2,
      nn: 3,
      ny: 0,
      calm: 1,
      txv: 0,
      ovx: 0,
      ovy: 0,
      sd: -S.hand,
      // the blade as it is shown starts at rest too (it used to start with the twist and flex the last stop left in it, and after skating on to the puck it was put back to that for a frame)
      ld: 0,
      yw: 0.62,
      ovl: 0,
    });
    S.px = 0;
    S.cx = S.cw = CARRY;
    S.cg = 0;
    S.pz = S.bz - 1.82;
    S.lat = S.hw = S.ov = S.cy = S.tilt = gl.yl = gl.late = gl.blind = 0;
    S.swung = false;
    gl.slip = Math.max(1, 1.65 + Math.random() * 0.95 - gl.mem.slice(-5).filter((m) => m.endsWith('W')).length * 0.18 * ken()); // some nights he pushes off well, some he doesn't; keep swinging out on him and he starts to cheat that way
    turn(0);
    trail.length = 0;
    Object.assign(gl, {
      x: 0,
      z: 1.7,
      v: 0,
      d: 0,
      bite: 0,
      cool: 0,
      stun: 0,
      tL: null,
      tR: null,
      reach: 0,
      sad: 0,
      hunch: 0,
      ks: 0,
      cover: '',
      yay: 0,
      kick: 0,
      push: 0,
      caught: false,
      sx: 0,
      poke: 0,
      eye: 0,
      set: 0,
      seen: null,
      flinch: 0,
    });
    S.moves = '';
    S.pokeTry = false;
    $('call').classList.remove('on');
  }
  // Which leg a forehand shot lifts, and how far. Down his own side it goes off the proper foot: weight on the front leg, the stick-side leg stretched out low behind (below 0).
  // Coming down his off wing it goes off the wrong foot: he stays on the stick-side skate and the other leg kicks up high behind him (above 0).
  const legUp = () => {
    if ((S.px - S.bx) * S.hand > 0.3) return -0.6;
    const x = outX(S.px, S.pz) * S.hand;
    return x > 0.25 ? 0.35 + 0.65 * smooth(0.25, 0.95, x) : -0.5 - 0.5 * smooth(0.1, 1.1, -x);
  };
  // A big flick that stops dead with the thumb still down: he takes the shot and holds on to it. The goalie decides as it snaps (see step).
  // It is the game's own wrist shot for as long as it can be: drawn back onto the heel and the shaft loaded (to FL), snapped at the net with the low shoulder behind it (to FN),
  // held there with the blade closed over the puck (to FH), and brought home.
  const BK = { w: 40, out: 0.5, in: 0.2, dl: 0, dt: -0.08, yl: 0.05, yt: 0.04, rl: 0.02, rt: 0.02, cx: 0.04, ay: 0.6, ah: 0.3, at: 0.3, ax: 0.06, av: 0.07 };
  // How a shot is drawn once it has gone (the play is not touched): the finish is low and rolled over for one along the ice (lo, shut), high and open for one under the bar (hi, open);
  // the stick points where it went (aim); the head sinks into the shot and goes with it (dip, go)
  const SH = { lo: 0.3, hi: 0.8, t: 0.17, aim: 1.1, shut: 0.4, open: -0.3, ylo: 0.2, yhi: 0.8, dip: 0.8, go: 0.8, bx: 0.18, bo: -0.5, back: 0.3, lead: 0.7 };
  await breathe();
  const FAKE = 0.48,
    FL = 0.08,
    FN = 0.17,
    FH = 0.24;
  function fake(aim = 0) {
    if (S.phase != 'skate' || S.mode != 'play' || S.pre > 0 || S.fk > 0 || S.dm == 'drag') return;
    if (S.user && outZ(S.px, S.pz) > 17.6) return; // like a shot: not until the puck is over the blue line (a flick held out there is nothing)
    S.fa = aim; // which side of the net it is thrown at (-1 left .. 1 right, 0 straight): for the picture
    S.fk = FAKE;
    S.fq = 1;
    S._fq = 0;
    S.fb = 0;
    S.kk = legUp();
    S.bh = (S.px - S.bx) * S.hand > 0.3;
  }
  await breathe();
  const SHARP = { a: 0.34, b: 0.6, most: 0.92 }; // how much of the mouth must be in sight (see shoot): below a, all but hopeless; above b, no matter
  const IRON = { x: 0.1, y: 0.085, most: 0.16, in: 0.4, force: '' }; // how often a corner shot and a high one find the frame or miss, at most, and how many of those go in off it
  function shoot(flick = 0.4, aim = 0) {
    if (S.phase != 'skate' || (S.user && outZ(S.px, S.pz) > 17.6)) return; // not until the puck is over the blue line
    // in tight the deke has already picked the side: a thumb drifting back as it lets go mustn't put the puck into him
    if (S.pz - gl.z < 5.2 && aim * (S.px * 0.72 + S.vx * 0.017) < 0) aim = 0;
    const near = clamp((S.pz - gl.z - 1) / 1.6, 0, 1),
      p0 = S.px - S.bx,
      bh = p0 * S.hand > 0.3,
      fc = bh ? S.hand : -S.hand,
      far = Math.abs(S.side - fc) > 0.6,
      W = (far ? 0.15 : 0.1) * near;
    S.p0 = p0;
    S.bh = bh;
    S.face = fc;
    S.far = far;
    S.tw = S.t + W;
    S.w0 = W;
    S.u0 = clamp(S.pv - (S._bx || 0), -9, 9);
    S.ut = Math.min(0.028, 0.12 / (Math.abs(S.u0) + 0.01));
    S.phase = 'shot';
    S.fk = 0;
    S.kk = legUp();
    S.swing = 1;
    gl.st = S.tw;
    gl.caught = false;
    const dg = S.dragged && S.t - S.dt0 < 0.85 ? S.hand * 0.47 : 0,
      at0 = S.px * 0.72 + S.vx * 0.017 + dg,
      nx = clamp((aim || mix(at0, Math.sign(at0) * 0.76, smooth(3.6, 5, S.pz - gl.z) * smooth(0.2, 0.4, Math.abs(p0)))) / Math.max(0.55, arc.c), aim ? -0.84 : -0.82, aim ? 0.84 : 0.82), // where it crosses the goal line, from post to post
      y = clamp(0.12 + flick * 0.95, 0.06, 1.08),
      b = onTable(nx, y, -0.1),
      x = b.x,
      d = Math.hypot(S.px - x, S.pz - b.z),
      sp = 23;
    // from here on the table stands still: what was turning becomes plain sideways speed, and the head eases out of the turn
    S._bx = (S._bx || 0) + S.lat;
    S._cy = S.lat / Math.max(S.bz, 1.6);
    S.cy = 0;
    S.v = Math.sqrt(S.v * S.v - S.lat * S.lat);
    S.lat = 0;
    S.shot = { a: V(S.px, 0.02, S.pz), b, nx, T: d / sp, t: -W, w: W, f: S.pf, done: false, sharp: 0, open: 1 };
    SND && SND(bh ? 'back' : 'shot', y, W);
    gl.sx = x - gl.x;
    // A clean shot is a real chance from about the faceoff circles: in tight he fills the net, from way out he sees it all the way.
    // It has to be put near a post, and it is best while he is still sliding the other way. The same corner again and he is waiting for it.
    {
      const gap = S.pz - gl.z,
        zone = smooth(3.4, 4.6, gap) * smooth(12, 9, gap),
        corner = smooth(0.36, 0.62, Math.abs(nx)) * (aim ? 1 : 0.9),
        away = clamp(-gl.v * Math.sign(gl.sx) * 0.6 + (gl.bite > 0 && gl.dir * gl.sx < 0 ? 0.6 : 0) + (gl.bite > 0 && gl.ba * gl.sx < 0 ? LEAN.open * Math.abs(gl.ba) : 0), 0, 1),
        at = (nx > 0 ? 'r' : 'l') + (y > 0.5 ? 'h' : 'l'),
        same = gl.spots.reduce((n, k) => n + (k == at ? 1 : k[0] == at[0] ? 0.4 : 0), 0);
      gl.late = zone * corner * Math.max(0, 1 - same * 0.3) * (0.905 + 0.575 * away) * mix(0.38, 1, Math.random()); // (a shade more than before the frame could be hit: what the posts take away, a beaten goalie gives back)
      if (gl.bite > 0.1 && !gl.dir) gl.late = Math.min(1, gl.late * 1.2 + (y > 0.5 ? 0.62 : 0.08) * corner * smooth(2.2, 3.6, gap) * Math.max(0, 1 - same * 0.3) * (gl.ba * gl.sx > 0 ? 1 - LEAN.shut * Math.abs(gl.ba) : 1)); // down on a fake: upstairs is open, closer in than usual too; along the ice he has covered
      // how long he is frozen: up to nearly the whole flight
      gl.blind = gl.late * ((S.pz - gl.z) / sp) * 1.3;
      if (S.user && zone > 0.3 && corner > 0.2) {
        gl.spots.push(at);
        if (gl.spots.length > 4) gl.spots.shift();
      } else if (S.user) gl.spots.shift(); // he forgets
    }
    // From beside the net there is next to nothing to shoot at ("in really tight next to the post you can score from almost zero angle, which should be almost impossible").
    // How much of the mouth the puck can see is the sine of its angle to the goal line: from square on all of it, from along the goal line none. Under about a third of it
    // (20 degrees) the shot all but always finds the outside of the net or the near post, and he is never late for it: he is standing on that post. It eases off to nothing by about 37 degrees.
    {
      // (the net's own frame is the rink turned by the swing wide: see onTable. In it the mouth lies along x at z = 0)
      const qx = S.px * arc.c + S.pz * arc.s,
        qz = -S.px * arc.s + S.pz * arc.c,
        open = Math.max(0, qz) / Math.max(0.01, Math.hypot(qx, qz)),
        sharp = 1 - smooth(SHARP.a, SHARP.b, open);
      S.shot.open = open;
      S.shot.sharp = sharp;
      if (sharp > 0 && S.mode == 'play') {
        gl.late *= 1 - sharp;
        gl.blind = gl.late * ((S.pz - gl.z) / sp) * 1.3;
        if (Math.random() < sharp * SHARP.most) {
          const e = Math.sign(qx) || 1,
            k = Math.random() < 0.6 ? 'side' : 'post',
            w = S.shot,
            X = k == 'side' ? e * 1.035 : e * 0.945;
          w.iron = k;
          w.nx = X;
          w.b = onTable(X, Math.min(y, 0.7), k == 'side' ? -0.1 : 0);
          w.T = Math.hypot(S.px - w.b.x, S.pz - w.b.z) / sp;
        }
      }
    }
    // And never through the side of the net. The spot it is shot at lies a little behind the goal line, so from out wide the line to it could pass outside the near post:
    // then it is shot at the spot that has it cross the line just inside that post. From right beside the net there is no such line, and it hits the outside of the netting.
    if (S.mode == 'play' && !S.shot.iron) {
      const qx = outX(S.px, S.pz),
        qz = outZ(S.px, S.pz),
        t = 0.1 / (0.1 + Math.max(0, qz)),
        X = nx + (qx - nx) * t,
        e = Math.sign(X) || 1,
        w = S.shot;
      if (Math.abs(X) > 0.86) {
        const beside = qz < 0.3 && Math.abs(qx) > 0.9;
        if (beside) w.iron = 'side';
        w.nx = beside ? e * 1.035 : (e * 0.86 - qx * t) / (1 - t);
        w.b = onTable(w.nx, beside ? Math.min(y, 0.7) : y, -0.1);
        w.T = Math.hypot(S.px - w.b.x, S.pz - w.b.z) / sp;
      }
    }
    // A greedy shot can catch iron or miss the net: picking a corner, going upstairs, more so from far out and on the backhand. One at the body of the net never does.
    // Two in five of them still go in off it, and corner shots beat him a shade more often than before, so on the whole the chances stay where they were.
    {
      const gap = S.pz - gl.z,
        cx = (aim ? 1 : 0.3) * smooth(0.62, 0.84, Math.abs(nx)) * IRON.x,
        cy = smooth(0.82, 1.08, y) * IRON.y,
        p = Math.min(IRON.most, (cx + cy) * (1 + 0.35 * smooth(6, 12, gap) + (bh ? 0.3 : 0)));
      if (IRON.force || (!S.shot.iron && p > 0 && S.mode == 'play' && Math.random() < p)) {
        const r = Math.random(),
          side = IRON.force ? /post|side/.test(IRON.force) : Math.random() * (cx + cy) < cx,
          e = Math.sign(nx) || 1,
          k = IRON.force || (side ? (r < IRON.in ? 'postin' : r < 0.6 ? 'post' : 'side') : r < IRON.in ? 'barin' : r < 0.62 ? 'bar' : 'high'),
          w = S.shot,
          X = k == 'side' ? e * 1.035 : side ? e * 0.945 : nx;
        w.iron = k;
        w.nx = X;
        w.b = onTable(X, k == 'high' ? 1.37 : side ? y : 1.22, k == 'side' || k == 'high' ? -0.1 : 0);
        w.T = Math.hypot(S.px - w.b.x, S.pz - w.b.z) / sp;
      }
    }
    if (S.user) learn();
    gl.side = gl.sx > 0 ? 1 : -1;
    if (S.user) S.shots++;
    score();
  }
  // How high a dropped puck is, t seconds after it was let go from h: free fall, then skips that each keep four tenths of the speed. Notes in w how many times it has landed, and how hard the last time.
  function hop(w, t, h) {
    const g = 9.8;
    let v = Math.sqrt(2 * g * Math.max(h, 0));
    if (t < v / g) return ((w.n = 0), t > 0 ? h - (g * t * t) / 2 : h);
    t -= v / g;
    for (let n = 1; n < 4; n++) {
      w.n = n;
      w.v = v;
      v *= 0.4;
      if (t < (2 * v) / g) return v * t - (g * t * t) / 2;
      t -= (2 * v) / g;
    }
    return 0;
  }
  await breathe();
  let trying = false; // running through a rush out of sight, see rehearsal()
  let SNDr = null; const SND = (a, b, c) => { host.heard?.(a, b, c); if (!SNDr) { const E = window.DANGLESND; if (!E || !(SNDr = E.rink(host, S, gl, () => (trying ? NaN : stride)))) return; } SNDr(a, b, c); }; // sound: none here. The two-look page gives each rink its own when the address asks for it (duo/sound.js); every call below is `SND && SND(what, how hard)`
  // The puck is carried on the forehand side, not dead ahead: a left shot has it to the left of his feet, a right shot to the right. Nothing in the play
  // itself moves: puck, blade and goalie are where they always were, and the skater (eyes, shoulders, feet) rides this far to the other side of them.
  const CARRY = 0.36;
  // After a goal, one of a few celebrations in his own view (never the same twice running). Each: when it starts (s after the goal), up, held, down;
  // st: the stick is raised, top hand held at x,y,z from the eyes (own side, up, ahead) with the shaft running dx,dy,dz from blade to knob;
  // fist: the low hand lets go and is held at fx,fy,fz (its own side, up, ahead) with one punch of fd; el: the low elbow comes under a raised stick; kn: how far he sinks (m)
  const CELS = [
    { t: 0.45, up: 0.42, hold: 1.5, dn: 0.6, st: 1, x: 0.28, y: 0.25, z: 0.74, dx: -0.2, dy: -0.86, dz: 0.3, fist: 1, fx: 0.27, fy: 0.23, fz: 0.74, fd: 0, el: 0, kn: 0, nd: 0.07, sk: 0.035 }, // both arms up, stick high, shaken
    { t: 0.3, up: 0.34, hold: 1.05, dn: 0.45, st: 0, x: 0, y: 0, z: 0, dx: 0, dy: 0, dz: 0, fist: 1, fx: 0.2, fy: -0.19, fz: 0.7, fd: 0.13, el: 0, kn: 0, nd: 0, sk: 0 }, // two pumps of the fist
    { t: 0.45, up: 0.45, hold: 1.4, dn: 0.6, st: 1, x: 0.18, y: 0.4, z: 0.7, dx: 1, dy: 0.08, dz: -0.1, fist: 0, fx: 0, fy: 0, fz: 0, fd: 0, el: 1, kn: 0, nd: 0.07, sk: 0.04 }, // the stick lifted overhead in both hands, twice
    { t: 0.35, up: 0.5, hold: 1.3, dn: 0.6, st: 1, x: 0.3, y: -0.06, z: 0.56, dx: -0.12, dy: 0.6, dz: -0.79, fist: 1, fx: 0.1, fy: -0.3, fz: 0.66, fd: 0.13, el: 0, kn: 0.58, nd: -0.1, sk: 0 }, // down on one knee, the stick planted out in front in the top hand (it lay through his thigh), two pumps of the fist
  ]; // (nd: the head tips up or down with it, rad; sk: how far the raised hands shake, m)
  // Stopped or wide: his head drops and gives a slow shake (t: seconds after the call that it begins; up, hold, dn; nd: how far it drops, rad; shake, w: the shake)
  const SAD = { t: 0.85, up: 0.4, hold: 0.7, dn: 0.6, nd: 0.085, shake: 0.03, w: 6.5 },
    sadUp = () => {
      const q = (S.phase == 'save' || S.phase == 'miss') && S.mode == 'play' && S.user ? S.t - S.end + 2.1 - SAD.t : 0;
      return q > 0 ? smooth(0, SAD.up, q) * (1 - smooth(SAD.up + SAD.hold, SAD.up + SAD.hold + SAD.dn, q)) : 0;
    };
  await breathe();
  const celF = -1; // (a test copy sets this to film one of them)
  let celK = 0,
    celR = (Date.now() % 9973) + 1;
  await breathe();
  const celUp = () => {
    const c = CELS[celK],
      q = S.phase == 'goal' && S.won && S.mode == 'play' && S.user ? S.t - S.end + 2.1 - c.t : 0;
    return q > 0 ? smooth(0, c.up, q) * (1 - smooth(c.up + c.hold, c.up + c.hold + c.dn, q)) : 0;
  };
  await breathe();
  const PUMP = { el: -0.16, cut: -1.2 };
  await breathe();
  const TUCK = { z: -0.3, x: 0.6, y: 0.2 }; // through the stop the low shoulder goes back and down (m) and across toward the low hand (share), so the arm comes up to the hand from below it // the fist pump after a goal: when it starts (s after the goal), how long the hand takes to come up, stay and go back; where it is held from the eyes (across to its own side, down, ahead; m) and how far the punch drives down
  // What is said under the call: a line picked from a few for what just happened (never the same one twice running; picked off the clock, so the game's own dice are left alone)
  const SAY = {
    dangle: ['Sick mitts, bro', 'What a dangle', 'Nice flow', 'Silky mitts', 'Filthy hands', 'Undressed him', 'Dirty dangle, bud', 'Sat him down', 'Pure sauce', 'Hands like butter'],
    top: ['Top cheddar', 'Bar down', 'Roofed it', 'Top shelf', 'Where the cookies are', 'Cheese!'],
    snipe: ['Sniped it', 'What a snipe', 'Picked the corner', 'Laser beam', 'Labelled it', 'Pinpoint'],
    wrong: ['He went the wrong way', 'Sent him for popcorn', 'Froze him', 'Had him guessing', 'Sold it'],
    clean: ['Beat him clean', 'Beauty, eh', 'Buried it', 'Light the lamp', 'No chance'],
    around: ['Walked right around him', 'Had all day', 'Out for a skate', 'Left him in the dust', 'Around the world'],
    glove: ['Robbed!', 'Flashed the leather', 'Snagged it', 'Highway robbery', 'Glove save, and a beauty', 'Picked it clean'],
    blocker: ['Blocker says no', 'Punched it away', 'Swatted', 'Blocker side, shut', 'Batted away'],
    pad: ['Kicked it out', 'Pad save', 'Shut the door', 'Toe save!', 'Got a leg on it'],
    chest: ['Right in the bread basket', 'Swallowed it up', 'Off the crest', 'Nothing doing', 'Ate it'],
    poke: ['Poke checked', 'Picked your pocket', 'Not in his house', 'Stole your lunch', 'Stick on puck', 'Get that outta here'],
    bottle: ['Popped the bottle!', 'Bottle rocket', 'Water bottle, gone', 'Knocked his drink off', 'Bottle service', 'Top shelf, bottle and all', 'Hydration break', 'He needs a new bottle'],
    post: ['Off the post!', 'Rang it off the iron', 'Post. So close', 'Off the pipe', 'Drew iron'],
    bar: ['Crossbar!', 'Off the bar and out', 'Rang the crossbar', 'Bar down... and out', 'So close'],
    postin: ['Post and in!', 'In off the post', 'Off the iron and in', 'Kissed the post'],
    barin: ['Bar down!', 'Bar and in!', 'Off the crossbar and in', 'Bar-down beauty'],
    side: ['Side of the net', 'Just wide', 'Outside netting', 'Missed by an inch'],
    high: ['Over the bar', 'Just high', 'Sailed it', 'Into the glass'],
    wide: ['Went wide', 'Missed the net, bud', 'Wide right there', 'Off the glass', 'Not even close'],
  };
  await breathe();
  let said = '';
  await breathe();
  const say = (k) => {
    const a = SAY[k];
    SND && SND(k);
    let t = a[Math.floor(performance.now() * 7.31) % a.length];
    if (t == said) t = a[(a.indexOf(t) + 1) % a.length];
    return (said = t);
  };
  function finish(k, t, c) {
    if (S.lat) {
      S._bx = (S._bx || 0) + S.lat;
      S._cy = S.lat / Math.max(S.bz, 1.6);
      S.lat = 0;
    }
    if (S.user && S.phase == 'skate') {
      // poked off, or past the net with no shot: the count is of rushes, so this one goes up too ('The shot counter should still go up even if you don't shoot')
      S.shots++;
      if (k != 'goal') S.dry = (S.dry || 0) + 1; // (the goalie still learns from shots only)
    }
    S.phase = k;
    S.end = S.t + 2.1;
    call(k == 'goal' ? 'Goal!' : k == 'save' ? 'Save' : 'No goal', t, c);
    if (S.user && !trying) mark(k == 'goal');
    S.won = k == 'goal';
    if (k == 'goal') {
      if (S.user && !trying) {
        celR = (celR * 16807) % 2147483647;
        celK = celF >= 0 ? celF : (celK + 1 + (celR % (CELS.length - 1))) % CELS.length;
        $('edge').classList.add('on');
        setTimeout(() => $('edge').classList.remove('on'), 260);
      }
      S.cheer = 0.32;
      S.lamp = 1;
      if (S.user) S.goals++;
    }
    score();
  }
  /* The thumb asks for a puck position; the hands get it there by tapping. Three states:
   push  - blade is behind the puck and drives it, then lets go
   catch - puck slides free across the ice while the blade hops over and waits on the far side
   hold  - puck has landed on the blade and rides there until the next move */
  // a spring that builds up speed and settles without overshoot: nothing on screen starts moving at full speed
  const VN = {}; // the name each spring's speed is kept under
  function sp(o, k, to, w, dt) {
    const n = (VN[k] ??= '_' + k),
      v = o[n] || 0,
      d = o[k] - to,
      m = (v + w * d) * dt,
      e = Math.exp(-w * dt);
    o[k] = to + (d + m) * e;
    o[n] = (v - w * m) * e;
    return o[k];
  }
  // Stickhandling as drawn (dangle13); nothing here changes where the puck goes or when. meet: how far ahead of its easing the drawn blade runs while closing on the puck (s; 2/62 is all the way; KEEP = as before)
  // flat: how much flatter the stick lies with the puck far out on the forehand (rad): the hands go down and out after it, a reach and not a swing of a bar from the hip
  // lean, dip: how far the shoulders go across and down with the puck (m at full reach), eased, so the arms come from a body that leans into each pull
  // bite, lay: in a toe drag the wrists roll further over as the toe bites (rad), then lay the blade down as the puck comes home, so the pull is not one held pose sliding
  const SICK = { meet: 0.0323, flat: 0.1, lean: 0.14, dip: 0.03, bite: 0.3, lay: 0.22 };
  await breathe();
  const KEEP = 0.016; // the drawn blade runs this far ahead of its own easing (s), so it is not left behind the play's blade as that swings into the puck (see poseGear)
  const QK = 2.4; // a quick thumb (its speed, in widths of the puck's range a second) for the purposes of turning the blade back
  // Runs in 1/240 s slices, so it feels the same at any frame rate. The blade has weight: the hands push it, it hits the puck, both feel it.
  function dangle(dt) {
    if (!dt) return;
    const n = Math.max(1, Math.ceil(dt * 240 - 0.01)),
      h = dt / n,
      F = 1 - Math.exp(-dt * 30.6);
    // a resting thumb gets an easy side-to-side rhythm; as soon as it moves, the puck just goes with it (extra touches there look like stutter)
    {
      const u = (S.tx - S.txo) / dt,
        v = Math.abs(u);
      S.txo = S.tx;
      S.txv = mix(S.txv, clamp(u, -5, 5), 1 - Math.exp(-dt * 28)); // which way the thumb is heading
      // how far it has come since it last rested or turned round: a short deke is aimed only a little ahead, a long sweep a lot
      if (v < 0.25 || u * S.tdr < 0) S.tx1 = S.tx - u * dt;
      if (v > 0.05) S.tdr = Math.sign(u);
      S.run_ = mix(S.run_, Math.min(0.18, Math.abs(S.tx - S.tx1) * 0.24), 1 - Math.exp(-dt * (v < 0.25 ? 14 : 40)));
      S.idle = mix(S.idle, v, 1 - Math.exp(-dt * (v > S.idle ? 40 : 4.5)));
      S.nt -= S.dm == 'hold' ? dt : dt * 0.15; // the next touch waits until this one has landed
      if (S.nt < 0) {
        S.nd = -S.nd;
        const rest = --S.nn < 0; // now and then he just cups it
        if (rest) S.nn = 2 + ((Math.random() * 4) | 0);
        S.na = 0.135 + Math.random() * 0.03;
        S.nt = rest ? 0.4 + Math.random() * 0.3 : 0.13 + Math.random() * 0.05;
        S.ny = rest ? 0.02 : S.nd * S.hand * 0.035 + (Math.random() - 0.5) * 0.02;
      }
    }
    if (S.fk > 0) {
      S.ty += (0 - S.ty) * (1 - Math.exp(-dt * 14)); // the thumb starts again from here
      S.tyo = S.ty;
      S.pd = S.pi = 0;
    }
    const calm = 1 - smooth(0.1, 0.6, S.idle),
      X = S.dm == 'drag' ? clamp(S.tx, -0.72, 0.72) : clamp(S.tx * 1.0 + S.nd * S.na * calm + clamp(S.txv * 0.06, -S.run_, S.run_), -0.74, 0.74);
    S.calm = calm;
    S.tyv = mix(S.tyv, (S.ty - S.tyo) / dt, F);
    // add up how far the thumb has been pulled back, and how far in or out it went on the way
    {
      const dy = S.ty - S.tyo,
        k = dy > 0.002 || S.dm == 'drag' ? 0 : Math.exp(-dt * 3);
      S.pd = (S.pd + Math.max(0, -dy)) * k;
      S.pi = (S.pi + (S.tx - S.txp) * S.hand) * k;
    }
    S.txp = S.tx;
    S.tyo = S.ty;
    if (S.dm != 'drag') {
      S.ty += (0 - S.ty) * Math.min(1, dt * (S.tyv < -0.3 ? 0 : 1.1));
      S.tyo = S.ty;
    }
    // pull the thumb back with the puck on the forehand and the wrists roll into a toe drag, quick or slow. Side to side in an arc doesn't count.
    if (S.dm != 'drag' && (S.px - S.bx) * S.hand < 0.2 && S.ty < 0.15 && S.pd > 0.175 && S.pi > -0.3 * S.pd && S.pd > S.pi * 0.44) {
      S.dm = 'drag';
      S.dt0 = S.t;
      S.dragged = true;
      S.tch = false;
      S.wob *= 0.3;
      S.hk = 0;
      S.tlow = S.ty; // the furthest back the thumb has been in this drag, and the furthest in
      S.tin = S.tx * S.hand;
      SND && SND('drag');
    }
    for (let k = 0; k < n; k++) hands(h, X);
    const vb = S._bx || 0,
      d = S.dm == 'drag';
    sp(S, 'td', d ? 1 : 0, d ? 25 : 13, dt);
    // the puck rolls along the blade: taken near the heel, off nearer the toe, right out on the toe in a drag
    sp(S, 'al', d ? 0.29 : S.dm == 'push' && !S.free ? 0.265 : S.dm == 'catch' ? 0.205 : 0.235, d ? 11 : 16, dt);
    sp(S, 'ld', clamp((S.pv - vb) * 0.055, -0.2, 0.2), 14, dt);
    S.spin *= Math.exp(-dt * (S.free ? 1 : 9));
    S.pz = S.bz - 1.82 - S.pf;
    S.py = 0;
    S.vx = mix(S.vx, S.pv, 1 - Math.exp(-dt * 41.6));
    if (Math.abs(S.pv - vb) > 0.5 && Math.sign(S.pv - vb) != S.rev) {
      if (S.rev && Math.abs(S.px - S.ox0) > 0.4) spray(S.px, 0, S.pz, -S.rev * 1.4, 1.1, -1.3, 12, 0.3);
      S.rev = Math.sign(S.pv - vb);
      S.ox0 = S.px;
    }
  }
  // Taking the blade over to the other side of the puck: eased in and out, with no kink in speed or force
  function swap(to, w, h) {
    S.sa += (w * w * (w * (to - S.sd) - 3 * S.sv) - 3 * w * S.sa) * h;
    S.sv += S.sa * h;
    S.sd += S.sv * h;
    if (Math.abs(S.sd) > 1.15) ((S.sd = Math.sign(S.sd) * 1.15), (S.sv = S.sa = 0)); // a stiff spring must never run away
  }
  // Hands and puck are two weights with a springy wrist between them: the blade gives when the puck lands on it and builds up speed before it lets go.
  function hands(h, X) {
    const E = (k) => 1 - Math.exp(-h * k);
    const v0 = S._bx || 0;
    sp(S, 'bx', S.tx * 1.05, 7.5, h);
    const vb = S._bx,
      ab = (vb - v0) / h;
    let p = S.px - S.bx;
    const err = X - p,
      dir = Math.sign(err) || 1,
      rel = S.pv - vb;
    let touch = false;
    S.lead = smooth(0.5, 1.6, S.txv * S.dd);
    const snap = smooth(4, 9, S.idle); // a flick of the thumb gets everything he has
    // the blade goes over the puck in one eased arc: quicker for a hard pull than for a loose touch
    {
      const w = mix(92, 44, S.calm) + 12 * snap,
        past = (S.hx - p) * S.face,
        // it only comes down once it is past the puck, or near enough to be run into softly
        to =
          S.dm == 'drag' || S.sd * S.face > 0.5
            ? S.face
            : S.face * Math.max(smooth(-0.13, 0.02, past), S.dm == 'catch' ? (1 - S.lead) * smooth(-0.2, -0.08, past) : 0);
      swap(to, w, h / 2);
      swap(to, w, h / 2);
    }
    // where the hands want the blade, fore and aft
    {
      const w = S.dm == 'drag' ? 24 : 30,
        to = S.dm == 'drag' ? S.ty + 0.09 * Math.max(0, 1 - (S.t - S.dt0) / 0.14) : S.pf + clamp(S.ty + S.ny * S.calm - S.pf, -0.17, 0.17),
        a = (to - S.oy) * w * w - 2 * w * S.ovy;
      S.ovy += clamp(a, -210, 210) * h;
      S.oy += S.ovy * h;
    }
    // hands: steer to a place, or up to a speed. The force itself builds and fades, so nothing starts with a jolt.
    const go = (to, v, w, a = 0) => {
        S.ha += (w * w * (w * (to - S.hx) + 3 * (v - S.ovx)) + 3 * w * (a - S.ha)) * h;
        S.ha = clamp(S.ha, -200, 200);
      },
      drive = (v, a) => {
        S.ha += (clamp((v - S.ovx) * 60, -a, a) - S.ha) * E(95 + 110 * snap);
      };
    if (S.dm == 'drag') {
      // the toe hooks over the puck and drags it; the puck is heavy, so it trails the blade and swings in on an arc
      S.face = -S.hand;
      const w = 21;
      const arc = X - S.hand * 0.13 * Math.sin(Math.PI * Math.min(1, (S.t - S.dt0) / 0.38));
      S.ovx += clamp((arc - S.ox) * w * w - 2 * w * S.ovx, -150, 150) * h;
      S.ox += S.ovx * h;
      const hook = smooth(0.2, 0.65, S.td) * smooth(0.3, 0.8, -S.sd * S.hand);
      touch = hook > 0.3;
      if (hook > 0.5 && !S.hk) {
        // the toe bites into it: the puck rocks and turns under the blade
        S.hk = 1;
        S.wob = Math.max(S.wob, 0.45);
        S.spin = clamp(S.spin - S.hand * 5, -9, 9);
      }
      const ax = (S.ox - p) * 620 - (rel - S.ovx) * 44,
        ay = (S.oy - S.pf) * 620 - (S.fz - S.ovy) * 44,
        m = Math.hypot(ax, ay),
        g = hook * Math.min(1, 125 / (m || 1));
      S.pv += ax * g * h;
      S.fz += ay * g * h;
      const gx = S.ox - p,
        gy = S.oy - S.pf,
        l = Math.hypot(gx, gy);
      if (l > 0.1 && hook > 0.5) {
        S.ox = p + (gx / l) * 0.1;
        S.oy = S.pf + (gy / l) * 0.1;
      }
      S.hx = S.ox;
      S.ha = 0;
      const a = S.t - S.dt0;
      // Held back, the drag holds: the toe stays over the puck for as long as the thumb rests down there or only slides slowly. Every other drag ends as it always has: pushed
      // forward, or stickhandled on with. (A thumb springs forward a little by itself after a pull: that is not a push.)
      S.tlow = Math.min(S.tlow, S.ty);
      S.tin = Math.max(S.tin, S.tx * S.hand);
      const up = S.ty - S.tlow,
        held = up < 0.13 && Math.abs(S.txv) < 2 && X * S.hand < 0.35 && S.tx * S.hand > S.tin - 0.35;
      if (a > 0.16 && ((S.tyv > 0.6 && (up > 0.09 || S.tyv > 1.6)) || (!held && Math.abs(S.tyv) < 0.2 && (a > 0.5 || (X * S.hand > 0.2 && a > 0.3))))) {
        S.dm = 'hold';
        S.ct = 0;
        S.wob = Math.max(S.wob, 0.25); // let go of: it settles flat again
      }
    } else {
      S.ct += h;
      const lead = S.txv * 2.05 - vb, // the body is about to follow the thumb too, so a loose puck has to run faster than either
        rush = smooth(2.6, 4.5, S.idle), // an easy thumb gets an easy puck; a hard flick gets the full pull
        want = clamp(Math.abs(err) * mix(3.15, 6.9, rush) + 0.4 * rush + Math.max(0, lead * dir) * mix(0.3, 0.9, rush), 0, 5);
      if (S.dm == 'push') {
        // behind it: lean on it until it is moving, stay with it through a long pull, then let it run
        if (dir != S.dd && Math.abs(err) > 0.05) {
          S.dd = dir;
          S.ct = 0;
          S.hit = false;
        }
        S.face = -S.dd;
        const gap = (p - S.hx) * S.dd;
        if (S.sd * S.dd < -0.5) {
          drive(S.dd * (want + clamp(gap * 14, 0, 1.2)), 140 + 70 * snap);
          // let go once it outruns the thumb and there is just time to get round in front of it
          if (S.hit && (gap > 0.05 || (rel * S.dd > Math.min(3.3, Math.max(lead * S.dd * 0.95, want * 0.9)) && err * S.dd < rel * S.dd * mix(0.094, 0.17, rush) + 0.03))) {
            S.dm = 'catch';
            S.ct = 0;
            S.tch = false;
          }
        } else go(p - S.dd * 0.025, rel, 49.714, -ab);
      } else if (S.dm == 'catch') {
        // over the top and out in front, waiting where it is going
        S.face = S.dd;
        const on = S.sd * S.dd > 0.5,
          lo = on ? 0.17 * S.lead - 0.04 : 0.06 + 0.07 * S.lead, // chase it until the blade is down in front; thumb still running: keep out of its way
          a = (X - p) * S.dd,
          ride = a < lo ? (on ? S.lead : 1) : smooth(0.12, 0.3, a);
        go(p + S.dd * clamp(a, lo, 0.26), rel * ride, 34, -ab * ride);
        if (dir == S.dd && rel * S.dd < want * 0.55 && S.idle > QK && a > 0.2) {
          // a sudden flick while the blade is still on its way over: drop straight back down behind the puck and go
          // (and a quick thumb that wants a slow puck sent on the way it is already going does not wait for the blade to settle in front of it first:
          // that wait, and the trip back over, made the puck answer a quarter of a second late about one time in twelve)
          S.dm = 'push';
          S.hit = false;
          S.ct = 0;
        } else if (on && (p - S.hx) * S.dd > 0) {
          S.dm = 'hold';
          S.ct = 0;
          S.dd = dir;
        } else if (dir != S.dd && Math.abs(err) > 0.09 && on) {
          S.dd = dir;
          S.dm = 'push';
          S.hit = false;
          S.ct = 0;
        } else if (S.ct > 0.1 && ((dir == S.dd && Math.abs(err) > 0.32 && S.txv * S.dd > (S.idle > 2 ? 0.8 : -0.3) && rel * S.dd < 0.9) || rel * S.dd < Math.min(0.35, Math.abs(err) * 2))) {
          S.dd = dir;
          S.dm = 'push';
          S.hit = false;
          S.ct = 0;
        }
      } else {
        // on the blade: bring it to rest where the thumb is
        go(clamp(X, p - 0.05, p + 0.05), 0, 26);
        S.pv += (S.ovx + vb - S.pv) * E(6);
        // already behind it: go. In front of it: only worth hopping back if there is some way to go
        if (S.face == -dir ? Math.abs(err) > 0.058 : Math.abs(err) - rel * dir * 0.16 > 0.08 && S.ct > 0.05 * (1 - snap)) {
          S.dd = dir;
          S.dm = 'push';
          S.hit = false;
          S.ct = 0;
        }
      }
      S.ovx += S.ha * h;
      S.hx += S.ovx * h;
      // the touch itself: the wrists are soft, so the puck sinks into the blade and is pushed back out
      const s = S.face,
        on = S.sd * s > 0.5,
        pen = (p - S.hx) * s;
      if (on && pen > 0) {
        S.hit = true;
        const u = (rel - S.ovx) * s,
          f = Math.max(0, pen * (3000 + 3500 * snap) + u * (84 + 30 * snap));
        if (!S.tch) {
          S.tch = true;
          tapped(Math.max(0, u), -s);
          S.fz += (Math.random() - 0.35) * Math.max(0, u) * 0.2;
        }
        S.pv -= s * f * h;
        S.ovx += s * f * h * 0.12;
        if (pen > 0.13) S.hx = p - s * 0.13;
        touch = true;
      } else if (pen < -0.02) S.tch = false;
      touch ||= on && pen > -0.012;
      S.ox = on && pen > 0 ? p : S.hx;
    }
    // ice: next to no drag, so a loose puck keeps going
    S.pv -= (S.pv - vb) * Math.min(1, h * 0.35);
    S.px += S.pv * h;
    p = S.px - S.bx;
    if (Math.abs(p) > 0.8) {
      // end of his reach: the puck is gathered in, not stopped by a wall
      S.pv -= ((p - Math.sign(p) * 0.8) * 800 + Math.max(0, (S.pv - vb) * Math.sign(p)) * Math.sign(p) * 22) * h;
      if (Math.abs(p) > 0.92) S.px = S.bx + Math.sign(p) * 0.92;
    }
    if (S.dm != 'drag') {
      S.fz += ((S.oy - S.pf) * (touch ? 330 : 60) - S.fz * (touch ? 33 : 8)) * h;
    } else S.fz *= 1 - E(3);
    if (S.fk > 0) {
      // the fake: drawn back, snapped at the net, cupped before it can leave, held a moment and brought home
      const u = FAKE - S.fk,
        to = u < FL ? -0.16 : u < FH ? 0.42 : 0,
        w = u < FL ? 40 : u < FH ? 46 : 20;
      S.fz += clamp((to - S.pf) * w * w - 2 * w * S.fz, -320, 320) * h;
      S.oy = S.pf - 0.01;
      S.ovy = S.fz;
    }
    S.pf = clamp(S.pf + S.fz * h, -0.86, 0.52);
    S.free = !touch;
  }
  // Off the heel or the toe the puck squirts and spins; off the middle it runs true. dir: which way the blade pushes it.
  function tapped(v, dir) {
    SND && SND('tap', v);
    const q = clamp((S.al + S.pf - S.oy) / 0.36, 0, 1) - 0.62;
    S.wob = Math.min(1, S.wob * 0.4 + v * 0.17);
    S.spin = clamp(S.spin * 0.3 + dir * v * (q * 7 + 0.5), -9, 9);
    S.fz += q * v * 0.16;
  }
  // Does he buy it? Speed, distance and layered moves sell a fake; repeating yourself doesn't. He remembers your last five rushes.
  function sell(kind, dir, force, gap, lv) {
    const M = gl.mem,
      same = M.slice(-5).reduce((a, r, i) => a + (r.startsWith(S.moves + kind) ? 0.6 + i * 0.14 : r.includes(kind) ? 0.3 + i * 0.08 : 0), 0),
      fresh = M.length < 2,
      tight = 1 - smooth(2.6, 6, gap),
      range = gap > 8 ? 0.72 : mix(1, 0.35, tight);
    let p = (0.768 + force * 0.16 + (kind == 'D' ? -0.05 : 0)) * range - same * ken() * 0.215 - lv * 0.02 + [0, 0.06, 0, -0.09, -0.15][Math.min(4, S.moves.length)];
    p = fresh ? Math.max(p, (kind == 'D' ? 0.364 : 0.578) * mix(1, 0.45, tight)) : clamp(p, 0.09, 0.678);
    S.moves += kind;
    if (Math.random() < p) {
      gl.bite = (kind == 'D' ? 0.74 : 0.97) - tight * 0.22;
      gl.bt = gl.bite - mix(0.27, 0.18, tight);
      gl.dir = dir;
      tell(dir);
      gl.cool = 1.05;
      spray(gl.x, 0, gl.z, dir * -1.5, 1.6, 0.6, 20);
    } else {
      gl.set = 0.8;
      gl.cool = 0.45;
      gl.read = Math.abs(gl.lean) > 0.5 && Math.random() < 0.75 ? Math.sign(gl.lean) : S.moves.length % 2 ? -dir : dir;
    }
  } // read it: stays on his feet and leans to where the puck is really going
  // Does he go down for a fake shot? From shooting range, and from someone who really shoots. Not from way out, not in tight, and less each time he has seen it.
  // A fake thrown at a side (S.fa): when he bites he leans that way. He slides a little toward it and rolls, which opens the other side and closes the one faked at.
  // slide: m/s while he is down; roll: how far he tips; open: what a shot to the other side gains; shut: what one to the faked side loses of the usual gift upstairs; p: how much less often an aimed fake is believed
  const LEAN = { slide: 0.55, roll: 0.5, open: 0.3, shut: 0.6, p: 0.12 };
  function believe(gap, lv) {
    const last = gl.mem.slice(-5),
      zone = smooth(2.4, 4.6, gap) * (1 - smooth(9, 11.5, gap)),
      seen = last.reduce((a, r, i) => a + (r.includes('F') ? 0.13 + i * 0.035 : 0), 0) + (S.moves.includes('F') ? 0.26 : 0),
      real = last.reduce((a, r) => a + (r.includes('F') ? 0 : 0.03), 0),
      aimed = smooth(0.2, 0.5, Math.abs(S.fa)),
      p = clamp((0.5 + real) * zone - seen * ken() - lv * 0.012, 0.04, 0.62) * (1 - LEAN.p * aimed);
    S.moves += 'F';
    gl.ba = 0;
    if (Math.random() < p) {
      // down he goes, to a puck that never comes: square, or leaning to the side it was thrown at
      gl.bite = 0.6;
      gl.bt = 0.2;
      gl.dir = 0;
      gl.ba = Math.sign(S.fa) * aimed;
      gl.cool = 0.9;
      tell(0);
    } else {
      gl.set = 0.45;
      gl.cool = 0.35;
      gl.read = 0;
      gl.flinch = 1; // not fooled, but he felt it: the knees give for an instant and he is up again
    }
  }
  function learn() {
    gl.mem.push((S.moves || '-') + (S.swung ? 'W' : ''));
    if (gl.mem.length > 8) gl.mem.shift();
    const a = S.shot?.b;
    if (a) {
      gl.lean = clamp(gl.lean * 0.7 + Math.sign(a.x) * 0.3, -1, 1);
      gl.high = gl.high * 0.7 + (a.y > 0.55 ? 0.3 : 0);
    }
  }
  // Wrist shot: draw it back onto the heel, sweep it forward and let it roll out to the toe, snap. Runs after the body has moved.
  function windup(s, dt) {
    s.t += dt;
    const k = clamp(1 + s.t / s.w, 0, 1),
      j = S.far ? clamp((k - 0.4) / 0.6, 0, 1) : k,
      c = Math.min(1, s.w / 0.1);
    S.px = S.bx + S.p0 * (1 - 0.12 * j * j) + S.u0 * S.ut * (1 - Math.exp(-(s.t + S.w0) / S.ut)); // it comes to the blade, it doesn't stop dead
    S.pf = s.f + c * (0.24 * j * j * (1.5 - 0.5 * j) - 0.07 * Math.sin(j * 3.1416) * (1 - j));
    S.pz = S.bz - 1.82 - S.pf;
    S.py = 0;
    // the flight is timed from a touch behind the blade: that is the puck gathering speed, and it keeps the goalie's chances as they were
    s.a.set(S.px, 0.02, S.pz + 0.15);
    s.T = Math.hypot(S.px - s.b.x, s.a.z - s.b.z) / 23;
    if (s.t >= 0) {
      // what is left of this frame after the release counts as flight, so the puck is away at the same moment at any frame rate
      // (it used to be dropped: nothing on a steady 60, up to a whole frame late at 30, 90 or 120)
      s.w = 0;
      s.r0 = V(S.px, S.pf, S.pz);
      S.spin = clamp(S.spin + (S.bh ? -9 : 9) * S.hand, -9, 9); // rolled off the blade from heel to toe: it flies spinning
      spray(S.px, 0, S.pz + 0.1, (s.b.x - S.px) * 1.5, 1.3, -2.6, 14, 0.6);
    }
  }
  // Did the puck touch him on the way from (x,y,z) to where it is now? His real shape is tested, in small patches so most of it is skipped.
  const solids = [],
    RAY = new T.Ray(),
    INV = new T.Matrix4(),
    BOX = new T.Box3();
  function patches(o) {
    const { p, I } = o.hit || { p: o.geometry.attributes.position, I: o.geometry.index.array }, // (his head and neck are drawn finer than what the puck hits)
      L = [],
      v = V(),
      b = new T.Box3(),
      moving = arms.some((a) => a.o === o || a.o?.children?.includes(o));
    for (let i = 0; i < I.length; i += 90) {
      const e = Math.min(I.length, i + 90),
        c = V();
      b.makeEmpty();
      for (let k = i; k < e; k++) b.expandByPoint(v.fromBufferAttribute(p, I[k]));
      b.getCenter(c);
      let r = 0;
      for (let k = i; k < e; k++) r = Math.max(r, c.distanceTo(v.fromBufferAttribute(p, I[k])));
      L.push([i, e, c, moving || p.usage == T.DynamicDrawUsage ? 9 : r + 0.03]);
    }
    return { o, p, I, L };
  }
  await breathe();
  const solidify = () =>
    solids.length ||
    G.traverse((o) => {
      if (o.isMesh && o.material !== ink) solids.push(patches(o));
    });
  function solid(x, y, z) {
    solidify();
    gkHit(true);
    sim.updateWorldMatrix(true, false);
    G.updateMatrixWorld(true);
    const x1 = outX(S.px, S.pz),
      z1 = outZ(S.px, S.pz),
      x0 = outX(x, z),
      z0 = outZ(x, z);
    const a = tv(),
      b = tv(),
      A = tv(),
      B = tv(),
      C = tv(),
      q = tv();
    let best = 1,
      hit = null;
    for (const { o, p, I, L } of solids) {
      if (!o.visible) continue;
      INV.copy(o.matrixWorld).invert();
      a.set(x0, y, z0).applyMatrix4(INV);
      b.set(x1, S.py, z1).applyMatrix4(INV).sub(a);
      const l = b.length();
      if (l < 1e-5) continue;
      RAY.origin.copy(a);
      RAY.direction.copy(b).divideScalar(l);
      {
        // whole part first: cloth that moves is measured from a few of its points
        BOX.makeEmpty();
        const n = p.count,
          e = L[0][3] == 9 ? 7 : 23;
        for (let i = 0; i < n; i += e) BOX.expandByPoint(q.fromBufferAttribute(p, i));
        BOX.getCenter(C);
        const R = BOX.min.distanceTo(BOX.max) / 2 + 0.06;
        if (q.copy(a).addScaledVector(RAY.direction, clamp(B.copy(C).sub(a).dot(RAY.direction), 0, l)).distanceToSquared(C) > R * R) continue;
      }
      for (const [i, e, c, r] of L) {
        // nearest point of the puck's path to this patch
        const t = clamp(q.copy(c).sub(a).dot(RAY.direction), 0, l);
        if (r < 9 && q.copy(a).addScaledVector(RAY.direction, t).distanceToSquared(c) > r * r) continue;
        for (let k = i; k < e; k += 3) {
          A.fromBufferAttribute(p, I[k]);
          B.fromBufferAttribute(p, I[k + 1]);
          C.fromBufferAttribute(p, I[k + 2]);
          if (RAY.intersectTriangle(A, B, C, true, q)) {
            const d = q.distanceTo(a) / l;
            if (d < best) {
              best = d;
              hit = q.clone().applyMatrix4(o.matrixWorld);
            }
          }
        }
      }
    }
    gkHit(false);
    return hit && onTable(hit.x, hit.y, hit.z);
  }
  // Skate where you hold the puck. A deke passes through the edge of your reach and is gone; holding it out there, or pushing past the edge, leans you that way.
  // Always at full speed: what goes sideways comes off what goes forward. Let the puck come back in and you head for the net from wherever you are.
  function carve(dt) {
    const w = Math.abs(S.tx),
      side = Math.sign(S.tx) || S.hs || 1; // a thumb exactly on the middle counts for the side it came from, either hand
    if (side != S.hs) {
      S.hs = side;
      S.hw = S.ov = 0;
    }
    // the further out, the harder the cut: a drift at first, a proper lean at full reach, everything he has beyond it
    const past = S.ov / HOLD.past,
      hard = HOLD.edge * Math.pow(clamp((w - HOLD.in) / (0.66 - HOLD.in), 0, 1), 1.25) + (1 - HOLD.edge) * past;
    const back = S.lat * side < -0.8; // cutting back against the way you are going answers at once
    S.hw = w > HOLD.in ? Math.min(S.hw + dt * (back ? 2.6 : 1 + 1.6 * past), HOLD.full + 0.1) : Math.max(0, S.hw - dt * 4);
    const x = S.bz * arc.s * side, // how far out over the rink already
      room = (1 - smooth(0.62, 0.92, arc.a * side)) * (1 - smooth(6.5, 9.5, x));
    sp(S, 'lat', side * HOLD.v * smooth(HOLD.wait, HOLD.full, S.hw) * hard * room * smooth(3, 8, S.v), (back ? 5.6 : 4.4) + 1.2 * past, dt);
    const d = (S.lat * dt) / Math.max(S.bz, 1.6);
    turn(arc.a + d);
    // he doesn't come round with you for free: he has to push across and turn to face you
    gl.x = clamp(gl.x - gl.z * d * gl.slip, -0.88, 0.88);
    gl.yl = clamp(gl.yl - d, -0.6, 0.6);
    if (Math.abs(S.lat) > 4 && S.bz < 11) S.swung = true;
  }
  await breathe();
  const HOLD = { in: 0.3, wait: 0.12, full: 0.36, v: 7.3, edge: 0.62, past: 0.42 };
  await breathe();
  let lineX = 0,
    lineZ = 9; // where the carried puck was a step ago, in the rink's own frame (see the goal line in step)
  function step(raw) {
    {
      const w = S.shot,
        near =
          S.mode == 'play' &&
          ((S.phase == 'shot' && !(w?.w > 0) && S.pz < gl.z + 2) || ((S.phase == 'save' || S.phase == 'goal') && S.t - S.end + 2.1 < 0.1));
      sp(S, 'ts', near ? 0.7 : 1, near ? 24 : 11, raw);
    }
    const dt = raw * S.ts;
    let moved = false; // he only covers a frame's worth of ice once, even when the rush ends inside it
    // What was just drawn: the puck's last stretch of flight against him as he stood in that picture. He is posed after the puck has moved, so a pad that closed
    // over the stretch in the same frame was missed by the test in flight (about one goal in 150 went in through a pad). Before anything moves again, test that.
    if (S.mode == 'play' && S.phase == 'shot' && S.shot && !(S.shot.w > 0) && S.shot.fz !== undefined && S.pz < gl.z + 1.1 && S.pz > gl.z - 1.3)
      S.shot.late = solid(S.shot.fx, S.shot.fy, S.shot.fz);
    S.t += dt;
    if (S.mode == 'play' && !S.user) {
      // the opening screen: nobody skating, just the goalie shifting about in his crease while the camera drifts
      S.v = S.kick = 0;
      S.bz = S.pz = 11.5;
      S.bx = 0;
      S.px = Math.sin(S.t * 0.55) * 1.1;
      sp(gl, 'x', Math.sin(S.t * 0.55 - 0.5) * 0.26, 2.2, dt);
      gl.v = gl._x || 0;
      gl.eye = S.px;
      gl.z += (1.15 - gl.z) * (1 - Math.exp(-dt * 2));
      return;
    }
    if (S.phase == 'skate' && S.mode == 'play') {
      S.v += (PACE - S.v) * (1 - Math.exp(-dt * 2.6));
      if (S.user) carve(dt);
      S.bz -= Math.sqrt(S.v * S.v - S.lat * S.lat) * dt;
      moved = true;
    }
    S.kick += ((S.phase == 'skate' && S.mode == 'play' ? smooth(4, 11, S.v) : 0) - S.kick) * (1 - Math.exp(-dt * 5));
    if (S.kick > 0.2 && Math.random() < S.kick * 28 * dt)
      spray(
        S.bx + (Math.random() < 0.5 ? -1 : 1) * (0.5 + Math.random() * 1.3),
        0.1 + Math.random() * 1.3,
        S.bz - 3.5 - Math.random() * 2,
        0,
        0.2,
        2,
        1,
        0.3,
      );
    // hands: springy follow of the thumb
    if (S.phase == 'skate') {
      dangle(dt);
      if (S.mode == 'play') {
        const l = trail[0],
          wx = outX(S.px, S.pz),
          wz = outZ(S.px, S.pz);
        if (!l || Math.hypot(l[0] - wx, l[1] - wz) > 0.045) {
          trail.unshift([wx, wz]);
          trail.length = Math.min(trail.length, TN);
        }
      }
      const gd = S.pz - gl.z,
        dx = Math.abs(S.px - gl.x);
      if (gd < (S.pokeTry ? 2 : 2.95) && gd > 0.9 && gl.bite <= 0 && gl.poke <= 0 && (S.pokeTry | 0) < 2 && S.mode == 'play') {
        S.pokeTry = (S.pokeTry | 0) + 1;
        if (Math.random() < 0.5) {
          gl.poke = 1;
          gl.pt = 0;
        }
      }
      if (gl.poke > 0 && !gl.pt && gl.poke < 0.55) {
        gl.pt = 1;
        if (dx < 0.85 && gd < 2.05 && S.mode == 'play') {
          S.kn = true;
          finish('miss', say('poke'), '#8fd0ff');
          gl.st = S.t;
          S.spin = 8;
          spray(S.px, 0, S.pz, S.px > gl.x ? 2 : -2, 1.4, 1, 16);
          S.shot = { a: V(S.px, 0.02, S.pz), b: V(S.px + 3.2 * (S.px > gl.x ? 1 : -1), 0.02, S.pz + 2.6), T: 0.8, t: 0, done: true };
        }
      }
      // Carried in, it only counts over the goal line and between the posts, from in front. (Neil, on the promo: "he scores from behind the net": swung wide, the puck went
      // past the outside of the post and then in through the side of the net, and that was a goal.) So: where did it cross the line, on this very step? Outside the post
      // the chance is gone, and it slides on behind the net.
      const wx = outX(S.px, S.pz),
        wz = outZ(S.px, S.pz),
        over = S.mode == 'play' && wz < 0.02,
        cr = over ? (lineZ > 0.02 && lineZ > wz ? mix(lineX, wx, (lineZ - 0.02) / (lineZ - wz)) : wx) : 0;
      lineX = wx;
      lineZ = wz;
      if (over && Math.abs(cr) >= 0.86) {
        const e = Math.sign(cr);
        finish('miss', say('wide'), '#8fd0ff');
        gl.st = S.t;
        S.shot = { a: V(S.px, 0.02, S.pz), b: onTable(e * Math.max(1.7, Math.abs(cr) + 0.5), 0.02, -2.3), T: 0.75, t: 0, done: true };
      } else if (over) {
        const x = S.px,
          z = S.pz;
        finish('goal', say('around'), '#ffb02e');
        gl.st = S.t;
        gl.side = Math.sign(x - gl.x) || 1;
        S.bul = 0.7;
        S.bx2 = wx;
        S.by2 = 0.1;
        S.shot = { a: V(x, 0.02, z), b: onTable(wx * 0.7, 0.02, -0.8), T: 0.22, t: 0, done: true, r: 1, k: 2, n: 0, v: 0, d0: 0, d1: 0.8 };
      } else if ((S.pz < gl.z + 0.62 && dx < (gl.bite > 0 ? 0.72 : 0.98)) || S.pz < 0.02) {
        if (S.pz < 0.02 && dx >= 0.72) finish('miss', say('wide'), '#8fd0ff');
        else finish('miss', say('poke'), '#8fd0ff');
        gl.st = S.t;
        S.shot = { a: V(S.px, 0.02, S.pz), b: V(S.px + 3 * (S.px > gl.x ? 1 : -1), 0.02, S.pz + 4), T: 0.9, t: 0, done: true };
      }
    }
    if (S.phase != 'skate' && dt) for (let n = Math.max(1, Math.ceil(dt * 240 - 0.01)), i = 0; i < n; i++) swap(S.face, 52, dt / n);
    S.side = S.sd;
    S.wob *= Math.exp(-dt * 5);
    sp(gl, 'yl', 0, 5, dt);
    sp(S, 'cy', 0, 7, dt);
    sp(S, 'tilt', S.lat * 0.009, 7, dt); // the picture leans with you
    // goalie brain: tracks late, and bites on a hard fake
    const gap = S.pz - gl.z,
      lv = sharp() * (sharp() > 0 ? ken() : 1);
    gl.cool -= dt;
    gl.flinch = Math.max(0, gl.flinch - dt * 3.6);
    gl.poke = Math.max(0, gl.poke - dt * 3);
    if (S.mode == 'play') {
      if (S.phase == 'skate' || S.phase == 'shot') gl.z += (clamp(0.42 + S.bz * 0.12, 0.75, 1.5) - gl.z) * dt * 2.4;
      gl.eye += (S.px - gl.eye) * (1 - Math.exp(-dt * (gl.set > 0 ? 20 : gap < 4.5 ? 18 : 11)));
      gl.set -= dt; // he sees the puck a beat late, so quick hands leave him behind
      if (
        S.phase == 'skate' &&
        gap < 10 &&
        gl.bite <= 0 &&
        gl.cool <= 0 &&
        Math.abs(S.vx) > 1.25 &&
        Math.abs(S.px - S.ox0) > 0.32 &&
        gl.seen != S.ox0
      ) {
        gl.seen = S.ox0;
        sell(S.vx > 0 ? 'R' : 'L', Math.sign(S.vx), clamp((Math.abs(S.vx) - 1.25) / 2, 0, 1), gap, lv);
      }
      if (S.fk > 0) {
        const was = S.fk;
        S.fk = Math.max(0, S.fk - dt);
        // the blade bites as he holds it back: a little snow off its edge, toward the net
        if (was > FAKE - FN - 0.03 && S.fk <= FAKE - FN - 0.03 && S.phase == 'skate') spray(S.px, 0, S.pz - 0.12, S.pv - (S._bx || 0), 1.3, -3.2, 9, 0.6);
        if (!S.fb && S.fk < FAKE - 0.16) {
          SND && SND('fake');
          S.fb = 1;
          if (S.phase == 'skate' && gap < 11.5 && gl.bite <= 0 && gl.cool <= 0 && outZ(S.px, S.pz) < 17.6) believe(gap, lv);
        }
      }
      if (S.phase == 'skate' && S.dm == 'drag' && !S.dg && gap < 10 && S.t - S.dt0 > 0.05) {
        S.dg = 1;
        const n = gl.mem.slice(-5).filter((m) => /[Dd]/.test(m)).length;
        if (!S.sold && Math.abs(S.px) <= 0.28) S.moves += 'd';
        if (n && Math.random() < (0.3 + n * 0.2) * ken()) {
          S.sold = true;
          S.moves += 'd';
          gl.bite = 0;
          gl.set = 1.1;
          gl.cool = 1;
          gl.read = S.hand;
        }
      }
      if (S.phase == 'skate' && S.dm == 'drag' && !S.sold && gap < 10 && gl.bite > 0 && gl.dir == Math.sign(S.px) && S.t - S.dt0 > 0.06) {
        S.sold = true;
        S.moves += 'D';
        if (Math.random() < 0.5 - gl.mem.slice(-5).filter((m) => m.includes('D')).length * 0.15 * ken()) ((gl.bite = Math.max(gl.bite, 0.62)), (gl.bt = 0.2), tell(gl.dir));
      }
      if (S.phase == 'skate' && S.dm == 'drag' && !S.sold && gap < 10 && gl.bite <= 0 && S.t - S.dt0 > 0.06) {
        S.sold = true;
        if (Math.abs(S.px) > 0.28) sell('D', Math.sign(S.px), 0.9, gap, lv);
      }
      const ang = clamp((gl.z / Math.max(S.pz, 0.5)) * 1.3, 0.16, 0.8);
      let want;
      const back = 1.2 + lv * 0.09;
      if (gl.bite > 0) {
        gl.bite -= dt;
        want = gl.bite > gl.bt ? gl.dir * (S.dm == 'drag' ? 2.3 : 1.85) || gl.ba * LEAN.slide : clamp((gl.eye * ang - gl.x) * 4.2, -back, back);
      } // sold, then scrambles back across on his knees
      else if (S.phase == 'shot')
        want = S.t - gl.st < Math.max(gl.set > 0 ? 0.06 : 0.14, gl.blind) ? gl.v : clamp((S.shot.b.x - gl.x) * 7, -2.3, 2.3); // reaction time
      else if (S.phase == 'skate' && gap < 4) want = clamp((gl.eye * ang - gl.x) * 10, -3.2, 3.2);
      else if (S.phase == 'skate')
        want =
          gl.set > 0
            ? clamp((gl.eye * ang + gl.read * 0.1 - gl.x) * 8, -2.6, 2.6)
            : clamp((gl.eye * Math.min(ang * 1.2, 0.6) + gl.lean * 0.1 - gl.x) * 4.5, -1.6, 1.6);
      else want = 0;
      gl.v += (want - gl.v) * (1 - Math.exp(-dt * (S.phase == 'shot' ? 16 : gap < 4 ? 11 : 7)));
      gl.x = clamp(gl.x + gl.v * dt, -0.88, 0.88);
      const D =
        gl.bite > 0 ||
        (S.phase == 'skate' && gap < 2.7) ||
        (S.phase == 'shot' && S.t >= gl.st + gl.blind) ||
        (S.phase == 'save' && S.t - gl.st < (gl.cover ? GUP.t + 0.3 : 0.7) && (gl.cover == 'C' || gl.d > 0.3)) || // (a save made on his feet is finished on his feet: he does not drop after the puck has already been stopped; a puck at his feet he still goes down to cover)
        S.phase == 'goal'
          ? 1
          : 0;
      gl.d += (D - gl.d) * (1 - Math.exp(-dt * (D ? (gl.set > 0 ? 15 : 9) : 4)));
    }
    {
      const sh = (S.phase == 'shot' && S.t >= gl.st + gl.blind) || S.phase == 'goal' || S.phase == 'save',
        tx = gl.sx || 0,
        rq = gl.bite > 0 ? (gl.dir || gl.ba * LEAN.roll) * 0.75 : sh && S.t - gl.st < 1.1 ? clamp(tx * 1.6, -1, 1) : 0,
        e = (k) => 1 - Math.exp(-dt * k);
      if (S.mode == 'play') {
        gl.reach += (rq - gl.reach) * e(9);
        gl.kick += ((sh ? rq : gl.bite > 0 ? -gl.dir * 0.3 : 0) - gl.kick) * e(13);
        gl.push += (clamp(gl.v * 0.75, -1, 1) - gl.push) * e(10);
      }
      gl.sad += ((S.phase == 'goal' && S.t - gl.st > 0.75 ? 1 : 0) - gl.sad) * e(3.5);
      gl.yay += ((S.phase == 'save' && S.t - gl.st > 0.6 ? 1 : 0) - gl.yay) * e(5);
    }
    gl.hunch += ((S.phase == 'save' && gl.cover && S.t - gl.st < GUP.t ? 1 : 0) - gl.hunch) * (1 - Math.exp(-dt * (gl.cover ? 13 : 6)));
    if (S.phase == 'save' && !gl.cover && S.t - gl.st > (gl.caught ? 0.3 : 0.55)) {
      gl.tR = null;
      gl.tL = gl.caught ? V(0.5, 0.98, 0.42) : null;
    } else if (S.phase == 'save' && gl.cover && S.t - gl.st > GUP.t + 0.2) {
      // the whistle has gone: he gathers it into the glove and gets up with it
      gl.tR = null;
      gl.tL = GUP.h;
    } else if (S.phase == 'goal' && S.t - gl.st > 0.6) gl.tL = gl.tR = null;
    else if (S.phase == 'miss' && S.t - gl.st > 0.45) gl.tL = gl.tR = null; // poked away or off the iron: his hands come back to the ready too (they stayed where they had reached)
    if (S.phase == 'shot' && S.shot && gl.blind && S.t < gl.st + gl.blind) {
      // hasn't picked it up: on a high one he starts to drop and his hands go with him
      const h = S.shot.b.y > 0.62;
      gl.tL = h ? V(0.37, 0.55, 0.36) : null;
      gl.tR = h ? V(-0.4, 0.56, 0.34) : null;
    }
    else if (S.phase == 'shot' && S.shot) {
      const s = S.shot,
        k = clamp((s.a.z - gl.z - 0.2) / (s.a.z - s.b.z), 0, 1),
        lx = mix(s.a.x, s.b.x, k) - gl.x,
        y = clamp(mix(s.a.y, s.b.y, Math.sin(k * 1.57)), 0.25, 1.15);
      if (lx > 0.03) gl.tL = V(clamp(lx, 0.14, 0.72), y - 0.05, 0.35);
      else if (lx < -0.03) gl.tR = V(clamp(lx, -0.72, -0.14), y, 0.35);
    }
    for (const [h, w] of [
      [gl.hL, gl.w0],
      [gl.hR, gl.w1],
    ])
      if (w) h.lerp(w, 1 - Math.exp(-dt * (S.phase == 'shot' ? (gl.set > 0 ? 11 : gl.bite > 0 ? 5 : 7.5) : gl.cover ? (S.phase == 'save' && S.t - gl.st > GUP.t + 0.2 ? 4 : 17) : gl.tL || gl.tR ? 13 : 9)));
    if (S.phase == 'skate' && S.mode == 'play') {
      const r = S.px - gl.x,
        w = gap < 3.4 && gl.bite <= 0;
      gl.tL = w && r > 0.22 ? V(clamp(r, 0.36, 0.74), 0.52, 0.42) : null;
      gl.tR = w && r < -0.22 ? V(clamp(r, -0.74, -0.36), 0.5, 0.42) : null;
      if (gl.bite > 0 && !gl.dir) {
        // down on a fake shot: his hands went down with him
        gl.tL = V(0.4, 0.44, 0.38);
        gl.tR = V(-0.42, 0.44, 0.36);
      }
    }
    // flight
    if (S.shot && !(S.shot.w > 0)) {
      const s = S.shot,
        x0 = S.px,
        y0 = S.py,
        z0 = S.pz;
      s.t += dt;
      const u = s.t / s.T;
      if (S.phase == 'shot' || S.phase == 'miss') {
        // in flight it holds its speed; knocked off the stick it slides away and slows on the ice, it doesn't stop dead
        const v = Math.min(u * 0.5, 1),
          q = S.phase == 'miss' ? v * (2 - v) : Math.min(u, 1);
        S.px = mix(s.a.x, s.b.x, q);
        S.pz = mix(s.a.z, s.b.z, q);
        S.py = mix(s.a.y, s.b.y, Math.sin(q * 1.57));
      }
      const touch = S.phase == 'shot' && S.pz < gl.z + 1.1 && S.pz > gl.z - 1.3 ? // from a little further back: a pad that swung over the puck since the last frame still counts
          s.late || solid(x0 - (S.px - x0) * 0.4, y0 - (S.py - y0) * 0.4, z0 - (S.pz - z0) * 0.4) : null;
      s.late = null;
      s.fx = x0;
      s.fy = y0;
      s.fz = z0;
      if (touch) {
        S.px = touch.x;
        S.py = Math.max(0.02, touch.y);
        S.pz = touch.z + 0.03;
      }
      if (S.phase == 'shot' && (touch || (!s.done && z0 >= (s.pl ??= Math.min(gl.z + 0.2, s.a.z - 0.05)) && S.pz < s.pl))) {
        s.done = true;
        const x = S.px - gl.x,
          y = S.py,
          a = Math.abs(x),
          d = gl.d,
          hit =
            !!touch ||
            (a < 0.33 && y < mix(1.5, 1.12, d) && !(a < 0.07 && y < 0.3 && d < 0.45)) ||
            (y < 0.34 && a < mix(0.33, 0.95, d)) ||
            Math.hypot(x - gl.hL.x, y - gl.hL.y - 0.05) < (gl.set > 0 ? 0.22 : 0.2) ||
            Math.hypot(x - gl.hR.x, y - gl.hR.y) < (gl.set > 0 ? 0.22 : 0.2);
        if (hit) {
          const gv = y > 0.42 && x > 0.03,
            bl = y > 0.42 && x < -0.03;
          gl.st = S.t;
          gl.caught = gv;
          if (gv) {
            gl.hL.lerp(V(x - 0.03, y - 0.12, 0.27), 0.85);
            gl.tL = V(Math.max(x + 0.05, 0.24), y - 0.2, 0.27);
          }
          finish('save', say(gv ? 'glove' : bl ? 'blocker' : y < 0.36 && a > 0.06 ? 'pad' : 'chest'), '#8fd0ff');
          const ch = !gv && !bl && !(y < 0.36 && a > 0.06),
            pd = !gv && !bl && !ch;
          gl.ks = pd ? Math.sign(x) || 1 : 0;
          if (pd) $('call').lastChild.textContent = a > 0.3 ? 'Kick save' : 'Pad';
          gl.cover = ch ? (y > 0.45 ? 'T' : 'C') : '';
          if (ch) {
            $('call').lastChild.textContent = gl.cover == 'T' ? 'Smothered it' : 'Covered up';
          }
          const o = a < 0.2 ? (x < 0 ? -1 : 1) * 0.8 : Math.sign(x) * 1.9;
          S.shot = { a: V(S.px, S.py, gl.z + 0.32), b: V(S.px + o, 0.02, gl.z + 1.3), T: 0.5, t: 0, done: true, r: 1, hold: gv, k: gv ? 0 : 1, n: 0, v: 0 };
          if (!pd) S.spin = clamp(S.spin + Math.sign(o) * 5, -9, 9); // it comes off him turning
          if (ch) {
            S.shot.k = 0;
            S.shot.hold = gl.cover == 'T';
            S.shot.b = V(gl.x + clamp(x * 0.7, -0.2, 0.24) + 0.06, 0.018, gl.z + 0.66);
            S.shot.T = 0.26;
            const p = V(gl.x + clamp(x * 0.6, -0.16, 0.18) + 0.02, 0.62, gl.z + 0.24).sub(G.position);
            gl.chest = p;
            gl.tR = V(-0.3, gl.cover == 'T' ? 0.5 : 0.3, 0.42);
            gl.tL = gl.cover == 'T' ? p.clone().add(V(0.05, -0.1, 0.13)) : V(S.shot.b.x - gl.x + 0.0, 0.0, 0.54);
          }
          if (pd) {
            const e = gl.ks;
            S.shot.b = V(S.px + e * 3.6, 0.018, gl.z + 1.15);
            S.shot.T = 0.6;
            S.spin = e * 9;
            gl.reach = e * 0.9;
            spray(gl.x + e * 0.75, 0, gl.z + 0.2, e * 2.6, 1.9, 0.7, 26, 0.9);
          }
          if (bl) {
            gl.hR.lerp(V(x + 0.03, y - 0.03, 0.3), 0.9);
            gl.tR = V(x - 0.14, y + 0.06, 0.42);
          }
          spray(S.px, S.py, gl.z + 0.3, x * 2, 1, 1.5, gv ? 3 : 12);
        }
      }
      if (S.phase == 'shot' && u >= 1 && s.iron) {
        // off the frame, or past it
        const k = s.iron,
          e = Math.sign(s.nx) || 1,
          x = s.nx,
          y = s.b.y,
          R = Math.random();
        if (k == 'postin' || k == 'barin') {
          finish('goal', say(k), '#ffb02e');
          S.bul = 1;
          S.bx2 = x * (k == 'postin' ? 0.55 : 0.8);
          S.by2 = Math.min(y, 0.95);
          S.shot = { a: s.b.clone(), b: onTable(x * (k == 'postin' ? 0.3 : 0.85), 0.02, k == 'postin' ? -0.6 : -0.45), T: 0.36, t: 0, done: true, r: 1, k: 2, n: 0, v: 0, d0: 0, d1: k == 'postin' ? 0.6 : 0.45 };
        } else {
          finish('miss', say(k), '#8fd0ff');
          gl.st = S.t;
          S.cheer = Math.max(S.cheer, 0.2); // the building gasps
          S.shot =
            k == 'post'
              ? { a: s.b.clone(), b: onTable(e * (2.3 + R * 1.4), 0.018, 1.2 + R * 1.6), T: 0.7, t: 0, done: true, r: 1, k: 1, n: 0, v: 0 } // out to the corner
              : k == 'bar'
                ? { a: s.b.clone(), b: onTable(x * 0.5 + (R - 0.5) * 0.8, 0.018, 1.1 + R * 0.9), T: 0.55, t: 0, done: true, r: 1, k: 1, n: 0, v: 0 } // straight down and out through the crease
                : k == 'side'
                  ? { a: s.b.clone(), b: onTable(e * 1.13, 0.018, -0.7), T: 0.3, t: 0, done: true, r: 1, k: 1, n: 0, v: 0 } // along the outside of the net
                  : { a: s.b.clone(), b: onTable(x * 1.15, 0.018, -2.7), T: 0.5, t: 0, done: true, r: 1, k: 1, n: 0, v: 0 }; // over everything, down behind the net
          if (k == 'side') {
            S.bul = 0.55;
            S.bx2 = e * 0.93;
            S.by2 = y;
          }
        }
        S.spin = clamp(S.spin - e * 7, -9, 9);
        if (k != 'side' && k != 'high') spray(s.b.x, s.b.y, s.b.z, -e * 0.8, 0.9, 1.3, 9, 0.5);
        if (k[0] == 'b' && x * S.hand < -0.12) popBottle(x); // the bar rings and his water bottle jumps off
      } else if (S.phase == 'shot' && u >= 1) {
        finish('goal', say(s.b.y > 0.8 && s.nx * S.hand < -0.12 ? 'bottle' : S.moves == 'F' && S.py <= 0.75 ? 'wrong' : S.moves.length >= 2 || S.dragged || (FPX.quick && HX.qb > QCK.min) ? (S.py > 0.75 && performance.now() % 2 < 1 ? 'top' : 'dangle') : S.py > 0.75 ? 'top' : gl.late > 0.3 ? 'snipe' : gl.x * s.b.x < -0.05 ? 'wrong' : S.moves.length ? 'dangle' : 'clean'), '#ffb02e');
        S.bul = 1;
        S.bx2 = s.nx;
        S.by2 = s.b.y;
        if (s.b.y > 0.8 && s.nx * S.hand < -0.12) popBottle(s.nx); // top shelf, where he keeps the water bottle
        S.shot = { a: s.b.clone(), b: onTable(s.nx * 0.8, 0.02, -0.75), T: 0.4, t: 0, done: true, r: 1, k: 2, n: 0, v: 0, d0: 0.1, d1: 0.75 };
      }
      if (S.shot.hold) {
      } else if (S.shot.r) {
        const w = S.shot,
          u = Math.min(w.t / w.T, 1),
          n = w.n;
        let q = u;
        if (w.k == 1) {
          // loose off the goalie: it drops as things drop, skips once or twice, and slides out to rest on the ice
          const v = Math.min(w.t / (2 * w.T), 1);
          q = v * (2 - v);
          S.py = w.b.y + hop(w, w.t, w.a.y - w.b.y);
        } else if (w.k == 2) {
          // in the net: the mesh takes the speed out of it, then it drops down the back of the net
          q = 1 - (1 - u) * (1 - u) * (1 - u);
          S.py = w.b.y + hop(w, w.t - 0.07, w.a.y - w.b.y);
          const x = outX(mix(w.a.x, w.b.x, q), mix(w.a.z, w.b.z, q)) / 0.96,
            deep = mix(1.1, 0.56, clamp((S.py - 0.04) / 1.16, 0, 1)) * Math.pow(Math.max(0.02, 1 - x * x), 0.3) - 0.13; // how far back the net lets it go at this height
          q = Math.min(q, (deep - w.d0) / (w.d1 - w.d0));
        } else S.py = mix(w.a.y, w.b.y, q * q);
        S.px = mix(w.a.x, w.b.x, q);
        S.pz = mix(w.a.z, w.b.z, q);
        if (w.n > n) S.wob = Math.min(1, S.wob + w.v * 0.22); // it lands on its edge and rattles flat
        if (w.n > n) SND && SND('land', w.v);
        if (w.n) S.spin *= Math.exp(-dt * (w.k == 2 ? 7 : 1.8)); // and the ice slowly takes the spin off it
      }
    }
    if (!S.user && S.end && S.t > S.end - 0.4) $('call').classList.remove('on');
    S.swing = Math.max(0, S.swing - dt * 2.6);
    if (S.phase != 'skate' && S.mode == 'play') {
      S.veer = S.veer || ((S.bx + (S._bx || 0) * 0.35 - gl.x) * S.hand >= 0 ? S.hand : -S.hand); // round him on the side he is already heading for; dead level, the side his body is on
      // hockey stop: glide in at full speed, throw the feet sideways, dig in and scrape to a halt
      const BR = 7.6,
        on = S.bz < BR && S.v > 0;
      if (on && !S.sk0) {
        S.sk0 = S.bz;
        // room to stop in: 3 m from out here, about 1.8 m right in tight
        S.stopD = clamp(1.7 + (S.bz - 4.4) * 0.45, 1.5, 3.2);
        S.stopZ = S.bz - S.stopD;
        S.stopV = S.v;
        S.skT = S.t;
        S.dl = 0;
        S.stopX = S.veer * Math.max(mix(2.2, 1.05, smooth(2.4, 4.3, S.stopZ)), S.veer * (S.bx + (S._bx || 0) * 0.3));
        S.hard = 1 - smooth(1.5, 2.6, S.stopD); // no room left: dig in harder
        SND && SND('stop', S.hard);
      }
      if (on) {
        // speed follows the ground left to cover, so it bites hard, bleeds off and always ends on the mark
        const left = Math.max(0, S.bz - S.stopZ) / S.stopD,
          goal = S.stopV * Math.pow(1 - Math.pow(1 - Math.min(1, left), 1.72 - S.hard * 0.3), 0.66), // keeps gliding while the feet come round, then the edges bite
          v0 = S.v;
        S.dl += dt * 260; // the edges take hold over a tenth of a second, not all at once
        S.v = goal < 0.1 ? 0 : Math.min(S.v, Math.max(goal, S.v - S.dl * dt));
        if (dt) S.dc = clamp((v0 - S.v) / dt / 15, 0, 1.2);
      } else S.dc = 0;
      if (!moved) S.bz -= dt * S.v;
      {
        // the body hangs back against the pull of the edges, and rocks up over the feet when it lets go
        const n = Math.max(1, Math.ceil(dt * 240)),
          e = dt / n;
        for (let i = 0; i < n; i++) {
          S._ln = (S._ln || 0) + ((S.dc - S.ln) * 100 - 12.5 * (S._ln || 0)) * e;
          S.ln += S._ln * e;
        }
      }
      if (!moved && (S.v > 0.3 || Math.abs(S._bx || 0) > 0.02))
        sp(S, 'bx', S.v > 0.3 ? S.stopX || S.veer * 1.6 : S.bx + (S._bx || 0) * 0.12, S.v > 0.3 ? (S.sk0 ? 5.2 : 2.6) : 9, dt);
      const sq = !!S.sk0;
      sp(S, 'by', sq ? clamp(S.ya || 0, -1.25, 1.25) * 0.9 + S.veer * 0.1 : 0, sq ? 15 : 7, dt);
      sp(S, 'skid', sq ? smooth(-0.03, 0.1, S.t - S.skT) : 0, 19 + S.hard * 4, dt);
      // light on the feet as they swing round, then sink into the edges. The sinking eases in as well as out: a body can't drop faster than it falls
      sp(S, 'br0', on && S.skid > 0.3 ? 0.7 + 0.3 * smooth(0, 4, S.v) : 0, on ? 11 : 5, dt);
      S.br = S.br0 * S.br0 * (3 - 2 * S.br0);
      if (on && S.v > 0.25) {
        // shaved ice off both blades, thrown the way we were going: it breaks off the lip of the plume, flies on ahead and lies where it lands
        const w = S.v / 9,
          bite = smooth(0.15, 0.6, S.br) * smooth(0, 0.5, S.dc),
          fx = -Math.sin(S.hd),
          fz = -Math.cos(S.hd);
        S.spr = (S.spr || 0) + dt * (120 + w * (2600 + S.hard * 1200)) * bite;
        const n = S.spr | 0;
        S.spr -= n;
        for (let q = 0; q < n; q++) {
          const dust = q % 9 == 0 && w > 0.25,
            { a } = legs[dust || q % 5 < 3 ? (S.veer > 0 ? 0 : 1) : S.veer > 0 ? 1 : 0],
            l = Math.random() - 0.5,
            tx = -Math.sin(a.rotation.y),
            tz = -Math.cos(a.rotation.y),
            x = a.position.x + tx * l * 0.34 + fx * 0.07,
            z = a.position.z + tz * l * 0.34 + fz * 0.07,
            f = Math.random(),
            go = S.v * (1 + f * 0.22) + 0.3 + f * f * 1.6,
            fan = l * (1.6 + w * 3.6);
          if (dust) puff(x + fx * 0.12, z + fz * 0.12, fx * (S.v + 0.5 + f) + tx * fan, 0.3 + w * 1.5 * f, fz * (S.v + 0.5 + f) + tz * fan, 0.035 + w * 0.045);
          else {
            spray(x, 0, z, fx * go + tx * fan, 0.2 + w * 3 * f, fz * go + tz * fan, 1, f > 0.88 ? 2 : 0.7 + w * 0.6 * f, 1);
          }
        }
      }
      if (!on && S.v == 0 && !S.rest) S.rest = S.t;
      sp(S, 'up', S.rest ? 1 : 0, 5, dt);
      if (S.end && !S.wait && S.rest && S.t > S.rest + (S.user ? 0.35 : 1.1) && S.t > S.end - (S.user ? (S.phase == 'goal' ? 1.35 : 0.9) : 0)) {
        if (S.user) {
          S.wait = true;
          screen('wait');
        } else reset();
      }
    }
    if (S.phase == 'shot' && S.shot.w > 0) windup(S.shot, dt);
    if (bottle.live & 1) flyBottle(dt);
    if (S.bul > 0) {
      S.bul = Math.max(0, S.bul - dt * 1.7);
      bulge(S.bx2, S.by2, Math.sin(S.bul * 9) * S.bul * S.bul * 0.3 + S.bul * 0.1);
    }
    S.cheer += (0.03 - S.cheer) * dt * 0.5;
    S.lamp = Math.max(0, S.lamp - dt * 0.45);
    fall(dt);
  }
  // ---------- first-person rig (solved in left-shot space, mirrored for right) ----------
  const mx = new T.Matrix4();
  // side: +1 right hand, -1 left hand. That sign decides which way the wrist lies, so each glove is always the correct hand.
  // GS: glove size, top and low. The top glove sits nearer the eyes, so it is a touch smaller and leaves the shaft in view.
  const BULK = { arm: 1.14, glove: 1.05, leg: 1.1 }; // how thick the skater's own sleeves, gloves and legs are drawn (1: as sculpted)
  const GS = [1.2 * BULK.glove, 1.27 * BULK.glove],
    gsv = V(),
    put = (g, x, y, z, o, s) => {
      mx.makeBasis(x, y, z)
        .scale(gsv.set(s, s, s))
        .setPosition(o);
      g.matrix.copy(mx);
      g.matrixWorldNeedsUpdate = true;
    };
  // One arm: the glove closes on the shaft, the elbow comes from two fixed bones, and the body leans the shoulder in when the hand is far.
  const ARM_U = 0.34,
    ARM_F = 0.36,
    // the shaft lies diagonally across the palm, from the first finger to the heel of the hand: more in the top hand, which holds the butt end
    GRIP = [0.9, 0.35],
    // and it shifts a little in the palm (this far back, this far up) before the wrist has to bend
    GRIPV = [
      [0.3, 0.12],
      [0.2, 0.2],
    ],
    TROLL = 0.65; // the top hand lies over the shaft, back of the hand up: turned this far round it from square to the forearm
  const TOPG = 0.8,
    TOPAT = [0.0112, 0.0127];
  await breathe();
  const gb = V(),
    gw = V(),
    hx = V(),
    hy = V(),
    gj = V(),
    gS = V(),
    gE = V(),
    gf = V(),
    gq = V(),
    gat = V(),
    gx = V(),
    gz = V(),
    gy = V(),
    lipX = V(1, 0, 0), // the stick as it is drawn in this frame: one side of its box, and which way it runs
    lipD = V(0, 1, 0);
  await breathe();
  let stride = 0;
  function setGlove(g, sl, on, shaft, back, side, body, pole, dt, open) {
    const b = gb.copy(back).addScaledVector(shaft, -back.dot(shaft)).normalize(),
      w = gw,
      j = gj,
      S0 = gS,
      E = gE,
      f = gf,
      q = gq,
      hi = side > 0 ? 0 : 1,
      gs = GS[hi];
    // the shoulders and elbows trail the hands a touch, so a quick deke starts in the wrists and rolls up the arm
    q.set(on.x - S.bx * S.hand, on.y, on.z - S.bz);
    if (g.run !== S.run) {
      g.run = S.run;
      g.lag = q.clone();
      g.roll = g.cz = undefined;
      g.tilt = GRIP[hi];
      g._tilt = 0;
      g.slip = g._slip = 0;
      g.v = S.ovx;
    }
    if (dt > 0) {
      // a hard pull drags the hand a little way along the shaft, then the grip settles back
      const hard = S.phase == 'skate' ? smooth(12, 90, Math.abs(S.ovx - g.v) / dt) : 0;
      g.v = S.ovx;
      sp(g, 'slip', hard * (side > 0 ? 0.006 : 0.022), hard > 0.3 ? 16 : 9, dt);
    }
    g.lag.lerp(q, 1 - Math.exp(-dt * 9));
    f.copy(g.lag).sub(q);
    f.multiplyScalar(0.4 / (1 + f.length() * 2));
    body.add(f);
    pole.addScaledVector(f, 2);
    body.y += Math.sin(stride * 2 + side) * 0.012 * S.go;
    body.x += Math.sin(stride) * 0.02 * S.go;
    for (let n = 0; n < 2; n++) {
      const ct = Math.cos(g.tilt),
        st = Math.sin(g.tilt);
      w.copy(shaft).cross(b).multiplyScalar(side);
      hx.copy(w).multiplyScalar(ct).addScaledVector(shaft, st);
      hy.copy(shaft).multiplyScalar(ct).addScaledVector(w, -st);
      // the shaft runs through the middle of the fist; the top glove is sculpted with its fist turned TOPG on the heel of the hand, round the point TOPAT
      if (side > 0)
        gat
          .copy(on)
          .addScaledVector(shaft, g.slip)
          .addScaledVector(hx, -TOPAT[0] * gs)
          .addScaledVector(hy, -TOPAT[1] * gs);
      else
        gat
          .copy(on)
          .addScaledVector(shaft, g.slip);
      put(g.h, hx, hy, b, gat, gs);
      if (n) {
        // (turned as the stick's box is; in a hand that has let go it stays as it was in that hand, and comes back to the stick's faces by the shortest way)
        const k = smooth(0.995, 0.93, shaft.dot(lipD)),
          at = Math.atan2(lipX.dot(b), lipX.dot(w)),
          near = k < 1 ? (g.lt ?? at) : (g.la ?? at);
        g.lt = at + Math.round((near - at) / Math.PI) * Math.PI;
        if (!(k > 0) || g.la === undefined) g.la = g.lt;
        const an = mix(g.lt, g.la, k),
          u = gx.copy(w).multiplyScalar(Math.cos(an)).addScaledVector(b, Math.sin(an));
        mx.makeBasis(u, shaft, gz.copy(u).cross(shaft))
          .scale(gsv.set(1, 1 - 0.3 * k, 1))
          .setPosition(gy.copy(on).addScaledVector(shaft, g.slip));
        g.l.matrix.copy(mx);
        g.l.matrixWorldNeedsUpdate = true;
      }
      j.set(0.078, 0.02, 0.03).applyMatrix4(g.h.matrix);
      // shoulder: where the body carries it, pulled in softly so the arm never runs out of length, and kept back so it never folds shut
      q.copy(body).sub(j);
      const d0 = q.length(),
        k = d0 / (ARM_U + ARM_F),
        d = open * (ARM_U + ARM_F) * (k > 0.8 ? 0.8 + 0.17 * (1 - Math.exp((0.8 - k) / 0.35)) : 0.57 + 0.23 * Math.pow(k / 0.8, 1.7));
      q.multiplyScalar(1 / d0);
      S0.copy(j).addScaledVector(q, d);
      const a = (ARM_F * ARM_F - ARM_U * ARM_U + d * d) / (2 * d),
        h = Math.sqrt(Math.max(0, ARM_F * ARM_F - a * a));
      E.copy(pole).addScaledVector(q, -pole.dot(q)).normalize().multiplyScalar(h).addScaledVector(q, a).add(j);
      f.copy(E).sub(j).normalize();
      if (!n) {
        // a wrist only folds so far: past that the whole hand rolls round the shaft
        const fb = f.dot(b),
          fw = f.dot(w),
          flat = Math.hypot(fb, fw),
          z = Math.atan2(fb, fw),
          // measured from where that side of the grip never goes, so the roll never flips over
          l = side > 0 ? 0.5 : 0, // the lower wrist stays straight: that hand turns round the shaft with the forearm
          y = side < 0 && z < -1.9 ? z + 6.2832 : z,
          roll = 1.45 * Math.tanh((Math.sign(y) * Math.max(0, Math.abs(y) - l) * smooth(side > 0 ? 0.3 : 0.15, side > 0 ? 0.65 : 0.6, flat)) / 1.45) * (side > 0 ? 1 - smooth(2.3, 3, Math.abs(y)) : 1), // a hand only turns so far round the stick (the top one lets go of the turn where it would have to flip right over, so it never snaps round)
          tilt = GRIP[hi] + clamp((Math.atan2(f.dot(shaft), flat) - GRIP[hi]) * 0.8, -GRIPV[hi][0], GRIPV[hi][1]);
        if (g.roll === undefined) ((g.roll = roll), (g._roll = 0));
        else if (dt > 0) sp(g, 'roll', roll, 13, dt); // starts and stops softly
        b.applyAxisAngle(shaft, hi ? g.roll : -TROLL - (g.roll < 0 ? g.roll * 0.4 : g.roll));
        // and the shaft shifts in the palm to line the hand up with the forearm
        if (dt > 0) sp(g, 'tilt', tilt, 14, dt);
      }
    }
    const x = gx.copy(f).multiplyScalar(6).add(hx).normalize(),
      z = gz.copy(b).addScaledVector(x, -b.dot(x)).normalize(),
      cz = (g.cz ??= z.clone()),
      sk = S.phase == 'skate';
    if (dt > 0) {
      // with the hand folded in, the cuff has no clear side to face: it turns there at an even pace, never in a flash
      cz.addScaledVector(x, -cz.dot(x)).normalize();
      const an = Math.atan2(gy.crossVectors(cz, z).dot(x), cz.dot(z));
      z.copy(cz).applyAxisAngle(x, clamp(an * (1 - Math.exp(-dt * (sk ? 34 : 18))), (sk ? -8 : -4) * dt, (sk ? 8 : 4) * dt));
    }
    cz.copy(z);
    put(g.c, x, gy.copy(z).cross(x).multiplyScalar(side), z, j, gs);
    // the sleeve carries on past the shoulder to the player's own chest, out of sight below the eyes, so an outstretched arm never shows an end
    // (on a shot the low arm reaches out: there it drops away steeply, so it leaves the picture at the bottom, not as one long tube across it)
    const out = hi ? S.reach : 0;
    q.set(S.bx * S.hand + side * 0.3, Math.min(1.2, S0.y - 0.05) - out * 0.4, Math.max(S.bz + 0.62, S0.z + 0.32));
    armSkin(sl, q, S0, E, gat.copy(j).addScaledVector(x, 0.098 * gs), side * S.yw * 0.35);
    const A = (g.arm ??= [V(), V(), V(), V()]); // read by the test tools
    A[0].copy(S0);
    A[1].copy(E);
    A[2].copy(j);
    A[3].copy(hx);
  }
  // the same as eyeOwn below while the head is still turning after the puck (x counts to the top hand's side; n_: how far he looks up, if it is not to be his own: 0 along the ice)
  function finEye(v, x, y, z, o, n_) {
    const a = S.ya,
      n = S.nod;
    S.ya *= S.foc;
    S.nod = n_ ?? mix(-0.49, n, S.foc);
    eyeOwn(v, x * S.hand, y, z, o);
    S.ya = a;
    S.nod = n;
    return v;
  }
  // A point (o = 1) or a direction (o = 0) given as across, up and ahead of the eyes, put into the skater's own frame (turned with the body in the stop, mirrored for the other hand)
  function eyeOwn(v, x, y, z, o) {
    const h = S.hand,
      cy = Math.cos(S.ya),
      sy = Math.sin(S.ya),
      cp = Math.cos(S.nod),
      sn = Math.sin(S.nod),
      cb = Math.cos(S.by),
      sb = Math.sin(S.by),
      X = x * cy + y * sy * sn - z * sy * cp + o * h * S.cx,
      Z = -x * sy + y * cy * sn - z * cy * cp + o * S.ln * 0.17;
    return v.set((X * cb - Z * sb + o * S.bx) * h, (y * cp + z * sn + o * cam.position.y) / (o ? inner.scale.y : 1), X * sb + Z * cb + o * S.bz);
  }
  // A small soft shade, painted on the ice where something stands on it: his skates, pads and stick blade, your skates and blade, the puck, the posts and the foot of the net. One draw, some hundred triangles,
  // no look at the shadow map. Where each one lies is read from the parts as they are drawn, the moment they are drawn (so a replay has it too); it goes as they leave the ice.
  // It takes the place of the strip under puck and blade (contact). Colours go toward one deep tone, so on top of the shadow it does not go black.
  const TCH = { col: LIT ? '#1d4468' : '#4f3b24', skate: 0.62, wide: 0.3, pad: 0.45, blade: 0.6, his: 0.9, puck: 0.72, net: 0.8 };
  await breathe();
  const touch = (() => {
    const N = 11, // his skates, pads and blade, yours (a tight one and a wide one each), puck, your blade
      P = Array.from({ length: N }, () => new T.Vector4()), // x, z, how strong, bend
      K = Array.from({ length: N }, () => new T.Vector4(0, 1, 0.1, 0.1)), // the way it lies, half its width and length
      pos = [],
      V4 = [],
      I = [],
      quad = (o) => I.push(o, o + 1, o + 2, o + 1, o + 3, o + 2);
    for (let i = 0; i < N; i++) {
      quad(pos.length / 3);
      for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) pos.push(0, 0, 0), V4.push(a, b, i, 0);
    }
    // the net does not move: two spots at the posts, a band along its foot
    for (const s of [-1, 1]) {
      quad(pos.length / 3);
      for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) pos.push(s * 0.945 + a * 0.13, 0, b * 0.13), V4.push(a, b, -1, TCH.net);
    }
    {
      const c = new T.CatmullRomCurve3([[-0.945, 0], [-1.05, -0.5], [-0.7, -1.02], [0, -1.1], [0.7, -1.02], [1.05, -0.5], [0.945, 0]].map(([x, z]) => V(x, 0, z))),
        n = 20;
      for (let i = 0; i <= n; i++) {
        const p = c.getPoint(i / n),
          t = c.getTangent(i / n);
        if (i < n) quad(pos.length / 3);
        for (const a of [-1, 1]) pos.push(p.x - t.z * a * 0.085, 0, p.z + t.x * a * 0.085), V4.push(a, 0, -1, TCH.net * 0.8);
      }
    }
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.Float32BufferAttribute(pos, 3));
    g.setAttribute('aV', new T.Float32BufferAttribute(V4, 4));
    g.setIndex(I);
    const U = { P: { value: P }, K: { value: K }, c: { value: new T.Color(TCH.col) }, on: { value: 1 } },
      m = new T.Mesh(
        g,
        new T.ShaderMaterial({
          transparent: true,
          depthWrite: false,
          side: T.DoubleSide,
          polygonOffset: true,
          polygonOffsetFactor: -2,
          polygonOffsetUnits: -2,
          uniforms: U,
          vertexShader: `attribute vec4 aV;uniform vec4 P[${N}],K[${N}];varying vec4 L;varying float A;void main(){vec3 p=position;L=vec4(aV.xy,0.,1.);A=aV.w;if(aV.z>=0.){int i=int(aV.z+.5);vec4 q=P[i],k=K[i];vec2 e=vec2(aV.x*(k.z+abs(q.w)),aV.y*k.w);p=vec3(q.x-k.y*e.x+k.x*e.y,0.,q.y+k.x*e.x+k.y*e.y);A=q.z;L=vec4(e.x/k.z,e.y/k.z,q.w/k.z,k.w/k.z);}p.y=.0034;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
          fragmentShader: `uniform vec3 c;uniform float on;varying vec4 L;varying float A;void main(){float t=clamp((L.y/L.w*.5+.32)/.82,0.,1.),d=length(vec2(L.x-L.z*t*t,max(0.,abs(L.y)-L.w+1.))),s=max(0.,1.-d);s*=s*(3.-2.*s);if(s*A<.004)discard;gl_FragColor=vec4(c,s*A*on);}`,
        }),
      ),
      a = V(),
      b = V();
    m.frustumCulled = m.visible = false;
    m.renderOrder = -3.9;
    m.layers.set(1); // not in the mirror
    m.matrixAutoUpdate = false;
    scene.add(m);
    // a line on a part, from x0,y0,z0 to x1,y1,z1: r: how far off the ice its middle is when it lies there; w: half as wide as the shade; as much of the line counts as is near the ice
    const lay = (i, M, x0, y0, z0, x1, y1, z1, r, w, k, fade, bend = 0) => {
      a.set(x0, y0, z0).applyMatrix4(M);
      b.set(x1, y1, z1).applyMatrix4(M);
      let ya = Math.max(0, a.y - r),
        yb = Math.max(0, b.y - r);
      const up = 0.17,
        ta = ya > up && ya > yb ? 1 - (up - Math.min(yb, up)) / Math.max(1e-3, ya - Math.min(yb, up)) : 0,
        tb = yb > up && yb > ya ? (up - Math.min(ya, up)) / Math.max(1e-3, yb - Math.min(ya, up)) : 1,
        ax = mix(a.x, b.x, ta),
        az = mix(a.z, b.z, ta),
        bx = mix(a.x, b.x, tb),
        bz = mix(a.z, b.z, tb),
        dx = bx - ax,
        dz = bz - az,
        l = Math.hypot(dx, dz),
        h = Math.min(ya, yb);
      P[i].set((ax + bx) / 2, (az + bz) / 2, k * Math.exp(-h * fade), bend);
      if (l > 1e-3) K[i].set(dx / l, dz / l, w + h * 0.25, l / 2 + w);
      else K[i].set(0, 1, w + h * 0.25, w + h * 0.25);
    };
    m.onBeforeRender = () => {
      U.on.value = FPX.shade;
      for (let i = 0; i < 2; i++) {
        const M = pads[i].matrixWorld;
        lay(i, M, 0, -0.945, -0.08, 0, -0.945, 0.21, 0.015, 0.085, TCH.his, 14);
        lay(2 + i, M, 0, -0.8, 0.1, 0, -0.06, 0.1, 0.13, 0.17, TCH.pad, 7);
      }
      lay(4, gBlade.matrixWorld, 0.01, 0.01, 0, 0.36, 0.01, 0, 0.015, 0.085, TCH.his * 0.85, 14);
      // your own: in a replay the skater has his
      const me = S.user && rig.visible && lower.visible && sleeves.visible;
      for (let i = 0; i < 2; i++) {
        if (!me) P[5 + i].z = P[7 + i].z = 0;
        else {
          const M = legs[i].a.matrixWorld;
          lay(5 + i, M, 0, 0, -0.16, 0, 0, 0.13, 0.01, 0.05, TCH.skate, 20);
          lay(7 + i, M, 0, 0, -0.14, 0, 0, 0.11, 0.01, 0.16, TCH.wide, 8);
        }
      }
      if (me) lay(10, blade.matrixWorld, 0, 0.002, 0.03, 0, 0.002, -BLEN, 0.012, 0.05, TCH.blade, 22, CURVE * S.hand);
      else P[10].z = 0;
      a.setFromMatrixPosition(puck.matrixWorld);
      const k = puck.visible ? clamp(1 - a.y / 0.3, 0, 1) : 0;
      P[9].set(a.x, a.z, TCH.puck * k * k, 0);
      K[9].set(0, 1, 0.085 + a.y * 0.1, 0.085 + a.y * 0.1);
      m.material.uniformsNeedUpdate = true;
    };
    return m;
  })();
  await breathe();
  const STOPLEG = 0.7;
  // Drawn only, each behind its own switch (0 .. 1, read every frame; at 0 the picture is what it was): slide: the low hand slides on the shaft; toe: the stick stands up in a toe drag.
  // All of it is added after the blade has been put down: nothing in the play reads it.
  const FPX = (window.FPX = Object.assign({ slide: 1, toe: 1, cross: 1, stop: 1, ice: 1, thru: 1, load: 1, spray: 1, shade: link('noshade') ? 0 : 1, mini: link('notoe') ? 0 : 1, feet: 1, vary: 1, quick: 1, glide: link('noglide') ? 0 : 1, reach: link('reach') ? 1 : 0, step: link('nostep') ? 0 : 1, still: link('still') ? 1 : 0, close: link('close') ? 1 : 0, solid: link('nosolid') ? 0 : 1, ends: link('noends') ? 0 : 1 }, window.FPX));
  // slide: how far up the shaft on a reach to the forehand and to the backhand, how far down with the puck in front of him or in tight, and in a toe drag, where he holds it lower already (m); k: how quickly
  // toe: where the top hand is held in a drag (from his own middle: across; ahead), how steep the stick stands (rad)
  const HND = { up: 0.155, ub: 0.11, ct: 0.05, dt: 0.025, k: 20, tx: 0.34, tz: 0.2, el: 0.73, tk: 60, cf: 0.2, cb: 0.21, ck: 14 }, // cross: the top hand swings to the far side of him as the puck goes wide: how far the shaft turns round the blade (rad), to the forehand (cf) and to the backhand (cb)
    // stop: where his feet are planted (to the top hand's side, and where he turns the toes that way: there the arms cover more; ahead; less of it with no room to stop), half the stance, how far each foot is set along its blade, in the same two cases, how far both turn (rad), how far they lie over
    STP = { x: 0.03, xb: -0.06, z: 0.94, hz: 0.12, w: 0.2, st: 0.06, sb: 0.15, turn: 1.55, lean: 0.5 },
    HX = { run: -1, sl: -0, _sl: -0, te: -0, _te: -0, bo: -0, _bo: -0, cr: -0, _cr: -0, tn: -0, _tn: -0, frun: -1, fw: -0, _fw: -0, hw: -0, _hw: -0, fl: -0, _fl: -0, ft: -0, fd: -0, qrun: -1, qx: -0, _qx: -0, qz: -0, _qz: -0, qm: -0, qt: -0, qs: -0, _qs: -0, qr: -0, qb: -0, mrun: -1, mi: -0, _mi: -0, pp: -0, pw: -0, v: V(), m: new Float64Array(4) };
  // What the rest of him does while the hands work (drawn only):
  // glide: hands at work, feet at rest. Once the puck is being moved for a while (v0..v1 m/s across; up, dn: how quickly that counts, and is forgotten) he lets the strides go, each leg finishing the push it is in,
  //   and stands on both feet, this much wider (w m) and lower (sit m), the foot on the puck's side a little behind
  // reach: the puck held far out (r0..r1 m): eyes down and over to it (y, x m), the far leg set out wide (w m) and back (z m). Unhurried (k), so quick hands don't rock the view
  // step: a big pull right across (from at least `from` m out, faster than v m/s): the foot on the side it goes to comes off the ice and is set down further over (x, z, y m, in t s), he rides up with it and sinks as it lands (up, dn m)
  // still: quick hands don't roll the head (roll: that share of it taken out) nor drag it along (x: share, at most m metres)
  // close: the blade never runs far ahead of a puck on its way across: it goes over with it, at most about m metres off (in the clips 5 to 10 cm, here it was up to 20). Only the drawn stick; the puck goes where it went
  const WRK = { v0: 1.1, v1: 2.6, up: 4.5, dn: 1.5, w: 0.075, sit: 0.035, z: 0.05 },
    RCH = { r0: 0.5, r1: 0.74, k: 6, y: 0.035, x: 0.03, w: 0.07, z: 0.07 },
    STEP = { from: 0.42, v: 1.8, t: 0.36, x: 0.17, z: -0.1, y: 0.065, up: 0.016, dn: 0.026, rest: 0.75 },
    CLS = { m: 0.08 },
    STL = { roll: 0.65, x: 0.4, m: 0.03 },
    WK = { run: -1, w: -0, g: -0, r: -0, _r: -0, side: 0, far: -0, t: 9, h: 1, on: -0, bs: -0, hx: -0, _hx: -0, cl: -0 };
  function fpWork(dt, skating) {
    if (WK.run !== S.run) {
      WK.run = S.run;
      WK.w = WK.g = WK.r = WK._r = WK.far = WK.on = WK.hx = WK._hx = WK.cl = legs[0].w = legs[1].w = legs[0].so = legs[1].so = legs[0]._so = legs[1]._so = -0;
      WK.side = 0;
      WK.t = 9;
      WK.bs = S.bx;
    }
    if (!(dt > 0)) return;
    const p = S.px - S.bx,
      v = S.pv - (S._bx || 0),
      on = skating && !(S.pre > 0) && S.fk <= 0 && !S.sk0 ? 1 : 0,
      to = on * smooth(WRK.v0, WRK.v1, Math.abs(v)) * (1 - smooth(0.5, 2.5, Math.abs(S.lat))) * smooth(4, 7, S.v);
    WK.w += (to - WK.w) * (1 - Math.exp(-dt * (to > WK.w ? WRK.up : on ? WRK.dn : 6)));
    WK.g = smooth(0.25, 0.6, WK.w);
    for (const o of legs) {
      // (a push once begun is finished: a leg goes over to the glide, and back, only while it is under him)
      const c = fract(stride / 6.28319 + (o.s > 0 ? 0 : 0.5));
      if (c < STR.p0 - 0.02 || c > STR.rz || o.g < 0.05) o.w += (WK.g - o.w) * (1 - Math.exp(-dt * 14));
    }
    sp(WK, 'r', on && S.dm != 'drag' ? smooth(RCH.r0, RCH.r1, Math.abs(p)) * (p < 0 ? -1 : 1) : 0, RCH.k, dt);
    // a pull right across
    const sd = p < 0 ? -1 : 1;
    if (sd != WK.side) {
      if (on && WK.side && WK.far > STEP.from && Math.abs(v) > STEP.v && WK.t > STEP.rest) {
        WK.t = 0;
        WK.h = sd;
        WK.on = FPX.glide ? WK.g : 1;
      }
      WK.side = sd;
      WK.far = 0;
    }
    WK.far = Math.max(WK.far, Math.abs(p));
    WK.t += dt;
    if (!on) WK.on *= Math.exp(-dt * 12);
    for (const o of legs) {
      const t = o.s == WK.h && WK.t < STEP.t + 0.2 ? WK.on : 0;
      sp(o, 'so', t, t ? 15 : 4.5, dt); // (and he drifts back over his feet)
    }
    WK.bs += (S.bx - WK.bs) * (1 - Math.exp(-dt * 2.2));
    sp(WK, 'hx', on ? clamp((WK.bs - S.bx) * STL.x, -STL.m, STL.m) * WK.g : 0, 12, dt);
  }
  await breathe();
  const stepUp = () => (WK.t < STEP.t ? Math.sin((WK.t / STEP.t) * Math.PI) : 0) * WK.on,
    stepSet = () => bell(STEP.t * 0.8, STEP.t + 0.3, WK.t) * WK.on;
  // A small pull back from the forehand side: how much of a toe drag it is drawn as. Read from how far the puck has come back from where it was furthest out (which is let go of slowly).
  function fpMini(dt, skating, p) {
    if (!FPX.mini) return 0;
    if (HX.mrun !== S.run) {
      HX.mrun = S.run;
      HX.mi = HX._mi = HX.pw = 0;
      HX.pp = S.pf;
    }
    if (dt > 0) {
      const drag = S.dm == 'drag',
        off = !skating || S.pre > 0 || S.fk > 0 || S.fq > 0.02 || drag;
      HX.pp += (S.pf - HX.pp) * (1 - Math.exp(-dt * mix(1.6, 0.25, smooth(-0.04, -0.2, S.fz)))); // (not while it is still on its way back)
      if (off || S.pf >= HX.pp) ((HX.pp = S.pf), (HX.pw = off ? 0 : smooth(0, -0.14, p)));
      sp(HX, 'mi', drag && S.td < MIN.k ? HX.mi : MIN.k * smooth(MIN.a, MIN.b, HX.pp - S.pf) * HX.pw, MIN.w, dt); // (a real drag that comes out of it takes over)
    }
    return FPX.mini * HX.mi;
  }
  // How busy the puck is: not how wide it goes but how quickly it changes its way, side to side and back and forth, as the replay finds his best move. Summed up over a stretch of it, one move after another; the best
  // stretch counts, a little less the longer it was before the shot. Only while the thumb is at work: the easy rhythm of a puck just carried is nobody's move. Read after a goal only, for the line under the call
  const QCK = { w: 34, a: 28, hold: 0.16, off: 0.42, old: 0.3, min: 0.3 };
  function fpQuick(dt, skating) {
    if (HX.qrun !== S.run) {
      HX.qrun = S.run;
      HX.qx = HX._qx = HX.qz = HX._qz = HX.qm = HX.qt = HX.qs = HX._qs = HX.qr = HX.qb = 0;
    }
    if (!(dt > 0) || !skating || S.pre > 0) return;
    sp(HX, 'qx', S.pv, QCK.w, dt);
    sp(HX, 'qz', S.fz, QCK.w, dt);
    const q = Math.tanh(Math.hypot(HX._qx, HX._qz * 1.2) / QCK.a) * (1 - S.calm);
    HX.qt -= dt;
    if (q >= HX.qm || HX.qt <= 0) ((HX.qm = q), (HX.qt = QCK.hold)); // (between two touches he is still at it)
    sp(HX, 'qs', HX.qm, 30, dt);
    HX.qr = Math.max(0, HX.qr + (HX.qs - QCK.off) * dt);
    HX.qb = Math.max(HX.qb * Math.exp(-dt * QCK.old), HX.qr);
  }
  function fpHands(dt, skating, ox, oy, td) {
    fpQuick(dt, skating);
    if (HX.run !== S.run) {
      HX.run = S.run;
      HX.sl = HX._sl = HX.te = HX._te = HX.bo = HX._bo = HX.cr = HX._cr = HX.tn = HX._tn = 0;
    }
    if (!(dt > 0)) return;
    if (S.sk0) sp(HX, 'tn', smooth(-0.03, 0.1, S.t - S.skT), 15 + S.hard * 3, dt); // the feet turning in the stop
    if (skating ? S.fk > 0 || S.fq > 0.02 : S.shot?.w > 0) return; // loading a shot or a fake the hands stay where they are on the stick
    const in_ = Math.max(smooth(0.05, 0.5, -oy), td),
      fr = smooth(0.14, 0.6, -ox),
      bk = smooth(0.14, 0.6, ox),
      far = skating ? 1 - in_ : 0;
    sp(HX, 'sl', skating ? (HND.up * fr + HND.ub * bk) * far - (HND.ct + (HND.dt - HND.ct) * td) * (1 - Math.max(fr, bk) * far) : 0, skating ? HND.k : 7, dt);
    sp(HX, 'te', skating ? td * (0.06 + 0.94 * smooth(0.08, -0.62, oy)) : 0, skating ? HND.tk : 9, dt);
    sp(HX, 'cr', (HND.cf * fr - HND.cb * bk) * far, skating ? HND.ck : 9, dt);
    sp(HX, 'bo', skating ? td * smooth(0.05, -0.35, oy) : 0, skating ? 20 : 9, dt); // the shoulder and elbow follow the hand up (not before the puck is on its way home: with the hand still out ahead the raised upper arm came into the picture)
  }
  // The shot as it is shown (nothing here is read by the play: aim, flight, posts and saves are worked out as ever, and the puck is drawn where they have it again well before it gets to him).
  // ice: the blade stays down and pushes, the puck leaves along the ice and climbs after that: how long its climb is held back (s), how long until it is back on its true way (s, and at most this share
  // of the way to the goalie), how much later the blade comes up (s)
  const RLS = { lag: 0.021, join: 0.17, share: 0.62, late: 0.045 },
    // thru: the stick swings on until it points where the puck went (t: s; fh, bh: how far to the top hand's side the blade is as it gets there and where it drifts on to, forehand and backhand, dl, dh: how
    // far ahead, low and high shot; from his eyes, m), comes up late and softly (r0..r1 s, to lo..hi m; bk: that much of it on the backhand), lies flatter for a low one (rad), stays there and then comes home (hold..home s)
    FIN = { t: 0.17, dl: 2.3, dh: 2.25, fh: [-0.1, -0.05], bh: [0.14, 0.3], r0: 0.045, r1: 0.3, lo: 0.055, hi: 0.5, bk: 1.15, flat: 0.12, hold: 0.33, home: 0.78,
      // and his arms open: the top hand goes out to its own side, the shaft lies aslant across the picture, one sleeve comes in from each side and there is ice between them (o0..o1 s; on a backhand, where both start on the same side of him, quicker: the hands until b1, and his arms first, a0..a1). Where things
      // are held then is told from his eyes (to the top hand's side, up, ahead; m), so it looks the same wherever the shot went. hb, hf: top hand, backhand and forehand; us: that much higher for a high shot;
      // sh, el: the shoulder the top arm comes from and the way its elbow points; ls, le: the same of the low arm
      o0: -0.02, o1: 0.2, b1: 0.13, a0: -0.08, a1: 0.05, hb: [0.32, -0.42, 0.64], hf: [0.17, -0.42, 0.7], us: 0.05,
      sh: [0.42, -0.5, -0.05], el: [1, -0.1, -0.2], ls: [-0.78, -0.42, 0.1], le: [-1, -0.2, 0.1] },
    // load: how far the middle of the shaft bows (m, forehand and backhand) and how much flatter the stick lies, the top hand lower (rad)
    LOD = { fh: 0.08, bh: 0.055, side: -1.1, flat: 0.085, back: 0.2 },
    // mini: a small pull back from the forehand side (from .. all of it, m), how much of a drag it is drawn as, how quickly, how far the toe turns in
    MIN = { a: 0.05, b: 0.135, k: 0.55, w: 15, yw: -1.5 };
  await breathe();
  const CUP = 0.36; // how far the blade leans over the puck in a toe drag (rad)
  let toeBit = 0; // (drawn only) whether the toe had already bitten the puck on the last frame
  const DCUP = 0.24; // and while stickhandling, on either side of it
  // where the blade's lower edge is measured to sit it on the ice (see poseGear): half way along and near the toe, each as how far it has curled across, how far up the face and how far along
  const SEAT = { cm: CURVE * Math.pow(0.28 / 0.78, 1.75), zm: BLEN * 0.5, ct: CURVE * Math.pow(0.68 / 0.78, 1.75), bt: 0.0078, zt: BLEN * 0.9 },
    seatQ = new T.Quaternion();
  await breathe();
  const LIE = 0.55, // angle between shaft and ice
    BEND = 0.8; // angle between blade and shaft: it never changes, so rolling the wrists is what turns the blade
  // Shaft flex, a springy bow with a forward (bf) and a sideways (bl) part: loaded by a shot or a hard pull, it whips back when let go
  function bend(dt, h) {
    if (!dt) return;
    const s = S.shot,
      load = S.phase == 'shot' && s?.w > 0 ? smooth(0.15, 0.85, 1 + s.t / s.w) : S.fk > 0 ? S.fw : 0,
      sk = S.phase == 'skate',
      tf = load * 0.3 - (sk ? S.td * clamp(-S.ovy * 0.04, 0, 0.09) : 0),
      ax = sk ? clamp((S.ovx - (S.ovl ?? S.ovx)) / dt, -160, 160) * 0.0006 * h : 0,
      n = Math.max(1, Math.ceil(dt * 240)),
      e = dt / n,
      w = S.phase == 'shot' && !load ? 70 : 46, // let go, it springs straight as the puck leaves and whips on past
      z = load ? 1.4 : 0.55;
    S.ovl = S.ovx;
    for (let i = 0; i < n; i++) {
      S.vf += ((tf - S.bf) * w * w - z * w * S.vf) * e;
      S.bf += S.vf * e;
      S.vl += ((ax - S.bl) * 900 - 48 * S.vl) * e;
      S.bl += S.vl * e;
    }
  }
  // How the feet are being used: go = striding (0 is a two-foot glide), cv = lean into the turn, hd = the way the body is really travelling
  function skate(dt) {
    const v = (S._bx || 0) + S.lat,
      on = S.phase == 'skate' && S.mode == 'play';
    if (S.crun != S.run) {
      S.crun = S.run;
      S.cvx = v;
    }
    const a = dt > 1e-4 ? (v - S.cvx) / dt : 0;
    S.cvx = v;
    sp(S, 'cv', S.mode == 'play' && !S.sk0 ? clamp(a * 0.034 + S.lat * 0.034, -0.4, 0.4) : 0, 11, dt);
    if (S.v > 1.5) sp(S, 'hd', S.mode == 'play' ? clamp(Math.atan2(-v, Math.sqrt(Math.max(1, S.v * S.v - S.lat * S.lat))), -0.7, 0.7) : 0, 14, dt);
    if (S.v > 0.6)
      sp(S, 'lb', S.by, 20, dt), (S.lt = S.lb + (S._lb || 0) / 20);
    else sp(S, 'lb', S.lt, 20, dt); // once stopped the feet are planted, whatever the head does
    sp(S, 'busy', on ? clamp((Math.abs(v) - 0.5) / 1.6, 0, 1) : 0, 4, dt);
    // gliding in, the hips open to the side the puck is carried on (a little to the forehand when it is in front of him): unhurried, so quick hands don't shuffle the feet
    sp(S, 'opn', on ? clamp((S.px - S.bx) / GLD.w - GLD.fh * S.hand, -1, 1) : 0, on ? GLD.k : 2, dt); // (he shoots from the stance he was in: it is let go of slowly)
    // long pushes up the ice, then feet apart and on the edges once there is a goalie to beat
    sp(S, 'go', on ? smooth(6.5, 10.5, S.bz - gl.z) * (1 - S.busy * 0.35) : 0, on ? 6 : 9, dt);
    stride += dt * mix(STR.fast, 5.7, smooth(4.2, 8.6, S.v)) * (S.go > 0.02 || legs[0].g + legs[1].g > 0.02 ? 1 : 0); // short quick strides off the mark, long ones at speed
    // a push once begun is finished: each leg keeps the drive it set off with until it is back under him, and sets off again only from far enough out to be home before he is on the goalie (g0..g1 m);
    // so the last stride into the glide is a whole one, not a row of smaller and smaller ones. (Under the hip nothing of the stride shows, so the drive can change there unseen.)
    for (const o of legs) {
      const c = (((stride / 6.28319 + (o.s > 0 ? 0 : 0.5)) % 1) + 1) % 1,
        to = S.go * smooth(STR.g0, STR.g1, S.bz - gl.z);
      if (!on) sp(o, 'g', 0, 9, dt); // (once the puck is gone the legs are let go of the way the striding is)
      else (o.g = c < STR.p0 - 0.04 || c > STR.rz ? to : Math.max(o.g, Math.min(to, o.g + dt * 6))), (o._g = 0);
    }
    // ice off the edges: a flick out and back as each push finishes, a thin curl off the outside foot in a hard turn
    if (on && dt > 1e-4)
      for (const o of legs) {
        const p = o.a.position,
          carve = o.s * S.cv < 0 ? clamp(Math.abs(S.cv) * 5 - 0.7, 0, 1) * (1 - S.go) : 0;
        if (Math.random() < 90 * dt * smooth(0.55, 0.95, o.push || 0)) spray(p.x + o.way * 0.03, 0, p.z + (o.w * FPX.glide > 0.5 ? 60 : 0), o.way * 1.9, 1.1, -S.v * 0.7, 1, 0.6); // off the edge that is pushing, the way it pushes
        if (Math.random() < 110 * dt * carve) spray(p.x + o.s * 0.03, 0, p.z - 0.1, o.s * 2.2, 1.3, -S.v * 0.86, 1, 0.65);
        if (Math.random() < 9 * dt * (carve + smooth(0.6, 1, o.push || 0))) puff(p.x + o.way * 0.06, p.z - 0.1 + (o.w * FPX.glide > 0.5 && carve < 0.3 ? 60 : 0), o.way * 1.7, 0.25, -S.v * 0.8, 0.045);
      }
  }
  // The stride: when a leg starts to push (p0) and is right out (p1), when it leaves the ice (r0), is back in beside the other (rx) and forward under the hip again (rz);
  // how far out and back it drives (m), how far the toe turns out (rad; q times that for the first quick strides), how much it rolls on to the inside edge,
  // how high it comes home and how far the heel leads, how far the other foot and the hips move under him, how far he sits into the push;
  // crossing over in a turn: how far the inside foot pushes under him (xu), where the outside foot lands across (xc) and ahead (fc), how far back it drives from there (zc), how much higher it steps (over)
  const STR = { p0: 0.14, p1: 0.5, r0: 0.52, rx: 0.78, rz: 0.9, x: 0.4, z: 0.25, yaw: 0.5, q: 1.5, edge: 0.4, up: 0.06, heel: 0.36, in: 0.035, hip: 0.045, sit: 0.025, xu: -0.26, xc: 0.095, zc: 0.44, fc: 0.24, over: 0.05, fast: 8.8, short: 0.8, drive: 0.6, g0: 12.4, g1: 13.4 };
  // The glide in on the goalie: how far across the puck must be for the hips to be right open to it (m), how far open they are with it in front of him, how quickly they come round;
  // how far the foot on the puck's side trails and the other leads (m), how far both toes turn to the puck and how much further the trailing one turns out (rad)
  const GLD = { w: 0.45, fh: 0.3, k: 5, z: 0.08, yaw: 0.12, out: 0.07 };
  await breathe();
  const bell = (a, b, t) => (t <= a || t >= b ? 0 : Math.sin(((t - a) / (b - a)) * Math.PI));
  // feet, in a toe drag: as the toe bites, his weight goes over the leg on the stick's side, which pushes out and back; the far skate comes off the ice and steps ahead and across (t0..t1 s; x across, z ahead, y up; m), then the
  // weight goes over to it. Held, the far one is set out wide again (wx, wz), where he sees it, and the two keep him in balance: small cuts out and in, one after the other (cut m, at f a second), his weight with them (sway m), now and then the far one is set anew (re);
  // the arms breathe (br: as a share of the slope of the shaft) and the wrists keep correcting (wr rad), the blade stays over the puck
  const FTW = { t0: 0.05, t1: 0.33, x: 0.075, z: 0.09, y: 0.034, nx: 0.08, nz: 0.08, wx: 0.17, wz: -0.09, cut: 0.05, f: 0.75, sway: 0.04, re: 0.022, br: 0.014, wr: 0.05 },
    // vary: each stride a little different: in size (sz) and in timing (tm), all a little longer (ln); the toe leaves last (toe: how far the heel is up by then, rad), the foot comes home low over the ice (up m) with the knee bent (heel rad)
    VRY = { sz: 0.17, rc: 0.22, tm: 0.03, ln: 1.1, toe: 0.44, heel: 0.3, up: 0.016, z: 1.18 },
    TOEZ = 0.15; // from the middle of the skate to the tip of its blade (m)
  const fract = (v) => v - Math.floor(v);
  // a small step of its own for each stride of each leg (not the play's dice)
  const chance = (n, s, k) => fract(Math.sin(n * 127.1 + s * 31.7 + k * 74.7) * 43758.55);
  function fpFeet(dt, skating, mi) {
    if (HX.frun !== S.run) {
      HX.frun = S.run;
      HX.fw = HX._fw = HX.hw = HX._hw = HX.fl = HX._fl = HX.ft = HX.fd = 0;
    }
    if (!(dt > 0)) return;
    const on = skating && S.dm == 'drag' ? 1 : skating && mi > 0.2 ? 0.55 : 0;
    if (on && !HX.fd) HX.ft = 0;
    HX.fd = on;
    HX.ft += dt;
    sp(HX, 'fw', on, on ? 30 : skating ? 9 : 16, dt);
    sp(HX, 'hw', on == 1 ? smooth(0.3, 0.75, HX.ft) : 0, on ? 12 : 9, dt);
    sp(HX, 'fl', on ? smooth(0.12, 0.36, HX.ft) * 2 - 1 : 0, on ? 16 : 5, dt); // his weight: -1 over the stick's side, 1 over the other
    if (!on && HX.fw < 1e-3) HX.fw = HX._fw = 0;
  }
  await breathe();
  const edgeP = (t) => t * FTW.f * 6.2832 + 0.7 * Math.sin(t * 1.9); // (the cuts while it is held: not by the clock)
  function poseLegs() {
    const vy = FPX.vary,
      vx = vy * (1 - S.go * smooth(0.5, 3.4, Math.abs(S.lat))), // (crossing over in a turn the steps keep the shape they have)
      GW = FPX.glide * WK.g,
      go_ = S.go * (1 - FPX.glide * 0.5 * (legs[0].w + legs[1].w)),
      RW = FPX.reach * WK.r,
      SU = FPX.step * stepUp(),
      fw = FPX.feet * HX.fw * (1 - S.skid) * (1 - 0.8 * go_), // (still striding, the strides are his footwork)
      hw = FPX.feet * HX.hw * (1 - S.skid),
      ph = edgeP(HX.ft);
    for (const o of legs) {
      // where each leg is in its stride, and which one of its strides it is
      const q = stride / 6.28319 + (o.s > 0 ? 0 : 0.5),
        n = Math.floor(q);
      o.sc = q - n;
      o.sm = o.sr = 1;
      if (vy) {
        o.sc += vy * VRY.tm * (chance(n, o.s, 1) * 2 - 1) * Math.sin(o.sc * 3.14159) ** 2;
        o.sm = mix(1, VRY.ln + VRY.sz * (chance(n, o.s, 2) * 2 - 1), vx);
        o.sr = mix(1, VRY.z + VRY.rc * (chance(n, o.s, 3) * 2 - 1), vx);
      }
    }
    const go = go_,
      k0 = S.skid,
      cs = Math.cos(S.hd),
      sn_ = Math.sin(S.hd),
      // in the stop the feet kick out ahead, to the side the arms leave open
      fd = 0.84 - S.hard * 0.14,
      gx = Math.cos(S.lb) * S.hand * 0.33 - Math.sin(S.lb) * fd,
      gz = -Math.sin(S.lb) * S.hand * 0.33 - Math.cos(S.lb) * fd,
      // the edges grab and let go many times a second while they scrape
      dig = S.br * smooth(0.2, 3, S.v) * (0.8 + S.hard * 0.5),
      turnTo = S.lat < 0 ? -1 : 1,
      turnIn = smooth(0.5, 3.4, Math.abs(S.lat)),
      opn = S.opn * (1 - go);
    legs.forEach((o) => {
      const { s, a, hip, pole } = o,
        // one full cycle per leg: ride it under the body, push out and back, lift and bring it home
        // (the leg drives out to the side and back with the toe turned out, on its inside edge; it comes home in a loop, in first and low, then forward
        // under the hip; meanwhile the other foot carries him, a little nearer the middle, and the hips ride over it)
        c0 = (((stride / 6.28319 + (s > 0 ? 0 : 0.5)) % 1) + 1) % 1, // (as the play's dice know it: they are thrown by how hard a leg pushes)
        c = vy ? o.sc : c0,
        c2 = vy ? legs[s > 0 ? 1 : 0].sc : c < 0.5 ? c + 0.5 : c - 0.5,
        og = o.g * (1 - FPX.glide * o.w),
        ext = og * smooth(STR.p0, STR.p1, c),
        out = ext * (1 - smooth(STR.r0, STR.rx, c)),
        back = ext * (1 - smooth(STR.r0 + 0.07, STR.rz, c)),
        oo = legs[s > 0 ? 1 : 0],
        other = oo.g * (1 - FPX.glide * oo.w) * smooth(STR.p0, STR.p1, c2) * (1 - smooth(STR.r0, STR.rx, c2)),
        air = og * bell(STR.r0 - 0.02, STR.rz - 0.01, c),
        toe = og * smooth(STR.p0 - 0.04, STR.p0 + 0.16, c) * (1 - smooth(STR.r0 + 0.02, STR.rz - 0.06, c)),
        push = o.g * smooth(STR.p0 + 0.14, STR.p1 - 0.02, c0) * (1 - smooth(STR.r0 - 0.01, STR.r0 + 0.07, c0)),
        tip = vx * og * smooth(STR.p1 - 0.1, STR.r0 + 0.02, c) * (1 - smooth(STR.r0 + 0.04, STR.rx, c)), // off the toe
        fr_ = s * RW < 0 ? Math.abs(RW) : 0, // (the leg on the far side of a long reach)
        st_s = s == WK.h ? 1 : 0,
        wide = 0.15 + S.td * 0.05 + Math.abs(S.cv) * 0.16 + GW * WRK.w + fr_ * RCH.w,
        lead = s * S.veer > 0 ? 1 : -1,
        k = lead > 0 ? k0 : k0 * k0,
        n = 1 - k;
      // carving: the feet swing out from under the body, the inside foot leads, both blades lie over the same way and point down the path
      // swinging wide with the legs still going he crosses over: the outside foot drives out, steps over in front and lands across the inside one, which then
      // pushes back under him and comes home on the inside of the turn
      const xo = go * turnIn,
        ins = s * turnTo > 0 ? xo : 0,
        ous = xo - ins,
        reach = mix(STR.short, 1, smooth(4.2, 8.6, S.v));
      let x = s * mix(wide, 0.075, go) + s * (out * reach * mix(STR.x * o.sm, STR.xu, ins) - other * STR.in) + turnTo * (ous * STR.xc + ins * 0.025) * (1 - out) - S.cv * 0.62,
        z = -0.76 + back * mix(STR.z * o.sr, STR.zc, ous) + air * 0.03 - ous * STR.fc * (1 - back) + ins * 0.04 - s * S.cv * 0.34 * (1 - go) + s * opn * (GLD.z + GW * WRK.z) + fr_ * RCH.z * (1 - go) + FPX.step * o.so * STEP.z * (1 - go);
      x += s * FPX.step * o.so * STEP.x * (1 - go);
      const quick = mix(STR.q, 1, smooth(3, 8, S.v)),
        yaw = S.hd * 0.9 - s * (0.05 + toe * STR.yaw * quick) - opn * GLD.yaw - s * Math.max(0, s * opn) * GLD.out,
        edge = -S.cv * 1.1 + s * (out * STR.edge - (1 - out) * 0.03),
        y = air * (STR.up + ous * STR.over) + 4 * k * (1 - k) * 0.03 + st_s * SU * STEP.y * n * (1 - go),
        // stop: across the slide, a shoulder width apart, front foot a touch ahead, both leaning back on their uphill edges
        along = lead * (0.19 + S.hard * 0.03),
        ch = dig * (Math.sin(S.t * 91 + s) * 0.65 + Math.sin(S.t * 57 + s * 2) * 0.35),
        across = S.veer * (lead > 0 ? 0.05 : -0.03);
      let fy = 0, // (this foot in a toe drag: how far up, its heel up, turned out, over on its edge)
        fp = 0,
        ft = 0,
        fe = 0;
      if (fw > 0) {
        const h = S.hand,
          far = s == h,
          u = clamp((HX.ft - FTW.t0) / (FTW.t1 - FTW.t0), 0, 1),
          e = u * u * (3 - 2 * u) * smooth(0.15, -0.15, (S.px - S.bx) * h), // (pulled across to his side, it makes room for the stick)
          cut = hw * Math.max(0, Math.sin(ph + (far ? 0 : 3.14159))),
          way = hw * Math.cos(ph + (far ? 0 : 3.14159)) * smooth(0, 0.25, cut);
        if (far) {
          const st = hw * bell(0.62, 0.9, fract(HX.ft * 0.42 + 0.35)); // set anew
          fy = Math.sin(u * 3.14159) * FTW.y + st * FTW.re;
          fp = Math.sin(Math.min(1, u * 1.35) * 3.14159) * 0.2 + st * 0.1;
          const wd = smooth(0.1, 0.9, hw); // (out again: a second small step)
          fy += Math.sin(wd * 3.14159) * FTW.y * 0.7;
          fp += Math.sin(wd * 3.14159) * 0.12;
          x -= h * fw * (FTW.x * e * (1 - wd) - FTW.wx * wd);
          z -= fw * (FTW.z * e * (1 - wd) + FTW.wz * wd + st * 0.012);
        } else {
          const p = smooth(0, 0.55, u) * (1 - 0.55 * smooth(0.5, 1, u));
          x -= h * fw * FTW.nx * p;
          z += fw * FTW.nz * p;
          ft = 0.16 * p;
          fe = 0.14 * p;
        }
        x += s * cut * FTW.cut;
        z += cut * 0.02;
        // (never on the puck or the blade that holds it: with the puck right in front of this foot it stays back)
        z += fw * Math.max(0, 0.27 - (1.82 + S.pf) - z + 0.19) * smooth(0.52, 0.3, Math.abs(S.px - S.bx - h * S.cx - x));
        ft += way * 0.1;
        fe += cut * 0.1;
        fy *= fw;
        fp *= fw;
        ft *= fw;
        fe *= fw;
      }
      const x0 = x,
        z0 = z;
      x = mix(x, gx - sn_ * along - cs * across, k) + s * k * n * 0.4;
      z = mix(z, gz - cs * along + sn_ * across, k);
      // a forehand shot: one leg comes off the ice behind him
      const kick = Math.max(0, S.kg * S.hand * s) * n,
        low = s == -S.hand ? 1 : 0;
      x += s * kick * mix(0.14, 0.26, low);
      z += kick * mix(0.5, 0.66, low);
      a.position.set(S.bx + S.hand * S.cx + x - sn_ * ch * 0.007, y + kick * mix(0.42, 0.13, low) + Math.abs(ch) * 0.003, S.bz + z - cs * ch * 0.007);
      const pt = tip * VRY.toe + air * mix(STR.heel, VRY.heel, vx) + fp; // the heel up
      if (vx || fp || fy) a.position.y += (vx * (air * (VRY.up - STR.up) + Math.sin(pt) * TOEZ) + (1 - vx) * Math.sin(fp) * TOEZ) * n + fy; // (the tip of the blade on the ice, or just over it)
      a.rotation.set(-pt * n - kick * mix(0.95, 0.5, low), mix(yaw - s * ft, S.hd + S.veer * (lead > 0 ? 1.5 : 1.42), k), mix(edge + s * fe, S.veer * (0.1 + S.br * (0.4 + S.hard * 0.08) + ch * 0.02), k), 'YXZ');
      const st_ = FPX.stop,
        K = st_ && k0 > 0 ? HX.tn * HX.tn * (3 - 2 * HX.tn) : 0; // (slowly at first: the stride is brought home, the feet come together, then they turn)
      if (K) {
        // The two feet are one stance turned round its own middle: beside each other as he glides, then the one on the side he turns away from ends up ahead, the way he is going, and the other
        // behind it, both blades across the ice, parallel, a shoulder width apart. They stay as they are planted.
        const th = S.hd + S.veer * STP.turn * K,
          w = mix(0.095, STP.w + S.hard * 0.02, K),
          out_ = S.veer * S.hand < 0,
          al = (out_ ? STP.sb : -STP.st) * lead * K, // (the front foot a little to the top hand's side, the other a little to the stick's side, so he sees both past his own knee)
          kk = Math.max(0, S.kg * S.hand * s) * (1 - K),
          f2 = STP.z - S.hard * STP.hz,
          fx_ = S.hand * (out_ ? STP.xb : STP.x),
          cx = Math.cos(S.lb) * fx_ - Math.sin(S.lb) * f2,
          cz = -Math.sin(S.lb) * fx_ - Math.cos(S.lb) * f2,
          ct = Math.cos(th),
          sn = Math.sin(th),
          e = S.veer * (0.08 + S.br * (STP.lean + S.hard * 0.06) + ch * 0.02);
        a.position.x = mix(a.position.x, S.bx + S.hand * S.cx + mix(x0, cx + s * w * ct - al * sn, K) + s * kk * mix(0.14, 0.26, low) - sn_ * ch * 0.007, st_);
        a.position.z = mix(a.position.z, S.bz + mix(z0, cz - s * w * sn - al * ct, K) + kk * mix(0.5, 0.66, low) - cs * ch * 0.007, st_);
        a.position.y = mix(a.position.y, air * (STR.up + ous * STR.over) * (1 - K) + 4 * K * (1 - K) * 0.014 + kk * mix(0.42, 0.13, low) + Math.abs(ch) * 0.003, st_);
        a.rotation.x = mix(a.rotation.x, -air * STR.heel * (1 - K) - kk * mix(0.95, 0.5, low), st_);
        a.rotation.y = mix(a.rotation.y, mix(yaw, th, K), st_);
        a.rotation.z = mix(a.rotation.z, mix(edge, e, K), st_);
      }
      a.scale.set(1.04 * BULK.leg, 1.04, 1.09); // the boot as wide as the leg above it is drawn thick, and a little longer
      const h = lead * 0.13,
        T = S.hd + S.veer * 1.35;
      hip.set(
        S.bx + S.hand * S.cx + (fw ? S.hand * fw * FTW.sway * (HX.fl * (1 - hw) + hw * Math.sin(ph)) : 0) + mix(s * 0.13 - S.cv * 0.2 - s * (out - other) * STR.hip, gx * 0.55 - sn_ * h + Math.sin(T) * 0.1, k),
        0.66 - (GW * WRK.sit + FPX.step * stepSet() * STEP.dn - SU * STEP.up) * n - (out + other) * STR.sit * n - k * 0.06 + k0 * (1 - S.br) * 0.1 - S.br * (0.1 + S.hard * 0.03), // up on the feet to swing them, down into the edges, then stand
        S.bz + mix(0.03, -cs * h - 0.1 + S.ln * 0.1 + S.hard * 0.14, k),
      );
      pole.set(mix(s * 0.12 - Math.sin(yaw) * 0.6, -Math.sin(T) * 0.9, k), mix(0.9, 0.3, k), mix(-0.55, -Math.cos(T) * 0.9 - 0.25, k));
      if (K) {
        // the legs lean back, away from the way he is going: hips behind the feet, both knees bent the way the toes point
        const u = st_ * K;
        hip.x = mix(hip.x, S.bx + S.hand * S.cx + (a.position.x - S.bx - S.hand * S.cx) * 0.45 + S.hand * (lead > 0 ? (S.veer * S.hand < 0 ? 0.2 : 0.1) : -0.1), u);
        hip.y = mix(hip.y, 0.66 + (1 - S.br) * 0.06 - S.br * (0.1 + S.hard * 0.03), u);
        hip.z = mix(hip.z, S.bz - 0.12 + S.ln * 0.12 - s * S.veer * 0.08, u);
      }
      pole.y -= kick * mix(1.25, 0.5, low);
      pole.z += kick * 0.3;
      hip.z += kick * 0.1;
      o.push = push * n;
      o.way = s * (1 - 2 * ins); // (crossing over, the inside foot pushes under him: its snow goes that way)
      o.long = 1 + k0 * STOPLEG; // in the stop he looks down at his own legs: the pants carry on up to the body, so no leg ends in the picture
      poseLeg(o);
    });
    boots.pose();
    socks.pose();
    if (S.br < 0.4 && S.v > 1) {
      // the edges haven't bitten yet: the scrape will start from here
      const p = legs[0].a.position,
        q = legs[1].a.position;
      S.mark[0] = (p.x + q.x) / 2;
      S.mark[1] = (p.z + q.z) / 2;
      HX.m[0] = p.x;
      HX.m[1] = p.z;
      HX.m[2] = q.x;
      HX.m[3] = q.z;
    }
  }
  await breathe();
  const KO = { o: [torso, pads[0], pads[1], mitt, block], r: [0.46, 0.4, 0.4, 0.2, 0.2], y: [0.1, 0, 0, 0, 0] },
    KOI = new T.Matrix4(),
    KOV = new T.Vector3(),
    KOO = new T.Vector3(),
    KOC = new T.Vector3(),
    KOP = new T.Vector3();
  // In tight, once the puck has gone: the goalie as he is shown, each rigid part of him a box that fits it (measured once, before anyone plays). The stick rides up over him, turning about the top hand, or is drawn back
  // toward the skater, whichever takes less; the skater himself is kept beside him. Everything is eased, and nothing the play reads is touched.
  // r: how thick the stick is taken (m); k, off: how quickly it gives, and comes back (1/s); sw: changing from one way to the other; lift, back: the most it goes up and comes back (m);
  // body: how thick a leg is taken, bk, bo: how quickly he gives and comes back, most: at most (m); arm: half an arm of the goalie's. Boxes: his ten parts, four pieces of arm, the net (not through its mouth), two posts, the bar
  const OFF = { r: 0.04, k: 60, off: 11, sw: 22, lift: 0.9, back: 0.5, body: 0.1, bk: 18, bo: 6, most: 0.6, arm: 0.07 },
    OB = [],
    OFS = { up: -0, _up: -0, aw: -0, _aw: -0, st: -0, _st: -0, by: -0, sw: -9, run: -1, x: -0, _x: -0, z: -0, _z: -0, w: -1, w_: 0 },
    ON = 18,
    OM = Array.from({ length: ON }, () => new T.Matrix4()),
    OQ = new T.Matrix4(),
    OX = new T.Vector3(),
    OY = new T.Vector3(),
    OZ = new T.Vector3(),
    OG = new T.Matrix4(),
    OA = new T.Vector3(),
    OP = new T.Vector3(),
    OU = new T.Vector3(),
    OT = new T.Vector3(),
    OF = new T.Vector3(),
    OH = new T.Vector3(),
    OR = new T.Quaternion();
  function offBoxes() {
    const v = new T.Vector3(),
      m = new T.Matrix4();
    for (const o of KN) {
      const b = new T.Box3();
      o.updateWorldMatrix(true, true);
      o.traverse((c) => {
        if (!c.isMesh || c.material === ink || c.material === farInk) return;
        const p = c.geometry.attributes.position;
        m.copy(o.matrixWorld).invert().multiply(c.matrixWorld);
        for (let i = 0; i < p.count; i++) b.expandByPoint(v.fromBufferAttribute(p, i).applyMatrix4(m));
      });
      OB.push(b);
    }
    const bx = (x0, y0, z0, x1, y1, z1) => OB.push(new T.Box3(new T.Vector3(x0, y0, z0), new T.Vector3(x1, y1, z1)));
    for (let i = 0; i < 4; i++) bx(-OFF.arm, -0.5, -OFF.arm, OFF.arm, 0.5, OFF.arm);
    bx(-0.97, 0, -1.08, 0.97, 1.2, -0.06);
    for (const e of [-1, 1]) bx(e * 0.945 - 0.034, 0, -0.034, e * 0.945 + 0.034, 1.22, 0.034);
    bx(-0.97, 1.186, -0.034, 0.97, 1.254, 0.034);
  }
  // how far along a direction (u) a point has to go to be out of box i (0: it is outside already); both in the frame OM was made for
  function offOut(i, p, u, r) {
    const b = OB[i];
    OP.copy(p).applyMatrix4(OM[i]);
    if (OP.x < b.min.x - r || OP.x > b.max.x + r || OP.y < b.min.y - r || OP.y > b.max.y + r || OP.z < b.min.z - r || OP.z > b.max.z + r) return 0;
    const e = OM[i].elements,
      x = e[0] * u.x + e[4] * u.y + e[8] * u.z,
      y = e[1] * u.x + e[5] * u.y + e[9] * u.z,
      z = e[2] * u.x + e[6] * u.y + e[10] * u.z;
    return Math.min(
      Math.abs(x) < 1e-4 ? 9 : ((x > 0 ? b.max.x + r : b.min.x - r) - OP.x) / x,
      Math.abs(y) < 1e-4 ? 9 : ((y > 0 ? b.max.y + r : b.min.y - r) - OP.y) / y,
      Math.abs(z) < 1e-4 ? 9 : ((z > 0 ? b.max.z + r : b.min.z - r) - OP.z) / z,
    );
  }
  function offFrame(from) {
    for (let i = 0; i < 10; i++) OM[i].copy(KN[i].matrixWorld).invert().multiply(from);
    for (let i = 0; i < 4; i++) {
      // a piece of arm: a box stretched from joint to joint
      const A = KS.A[i >> 1],
        a = A[i & 1],
        b = A[(i & 1) + 1];
      OY.copy(b).sub(a);
      OX.set(OY.y, OY.z, OY.x).cross(OY).normalize();
      OZ.crossVectors(OX, OY).normalize();
      OQ.makeBasis(OX, OY, OZ).setPosition((a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2);
      OM[10 + i].multiplyMatrices(G.matrixWorld, OQ).invert().multiply(from);
    }
    for (let i = 14; i < ON; i++) OM[i].copy(from);
  }
  // the stick as it is about to be drawn (heel: where the shaft meets the blade, dir up the shaft; in the gear's own frame): how far its blade end must rise (the top hand stays) or come back for all of it to be clear
  function offStick(heel, dir, dt) {
    const f = OF.set(0, 0, -1).applyQuaternion(blade.quaternion);
    let up = 0,
      aw = 0;
    const held = S.phase == 'skate';
    if (K.on && S.mode == 'play' && gl.vis !== false && S.user && !(S.pre > 0) && S.bz - gl.z < 4) {
      OB.length || offBoxes();
      gear.updateWorldMatrix(true, false);
      offFrame(gear.matrixWorld);
      OG.copy(gear.matrixWorld).invert();
      OA.set(S.bx - gl.x, 0, S.bz - gl.z).normalize(); // from him to the skater
      OA.transformDirection(sim.matrixWorld).transformDirection(OG);
      OA.y = 0;
      OA.normalize();
      OT.copy(heel).addScaledVector(dir, 1).applyMatrix4(gear.matrixWorld); // (where his low hand is, over the rink: from in front the stick may reach into the net)
      const open = OT.z > 0.02 && Math.abs(OT.x) < 1;
      for (let pass = 0; pass < 3; pass++) {
        let u = 0,
          a = 0;
        for (let k = held ? 3 : -3; k < 14; k++) {
          const d = k < 0 ? 0 : k * 0.09,
            g = k < 0 ? 1 : 1 - d / (L - 0.075); // (how much of the rise of the blade end reaches this point)
          for (let w = 0; w < (held ? 1 : 2); w++) {
            OT.copy(heel).addScaledVector(k < 0 ? f : dir, k < 0 ? (-k * BLEN) / 3 : d);
            if (w) OT.addScaledVector(OA, aw);
            else OT.y += up * (held ? 1 - g : g);
            for (let i = 0; i < ON; i++) {
              if (i == 14 && open) continue;
              const t = offOut(i, OT, w ? OA : OU.set(0, 1, 0), OFF.r);
              if (t <= 0 || t > 8) continue;
              if (w) a = Math.max(a, t);
              else u = Math.max(u, t / Math.max(0.15, held ? 1 - g : g));
            }
          }
        }
        up += u;
        aw += a;
        if (!u && !a) break;
      }
    }
    if (OFS.run != S.run) (OFS.run = S.run), (OFS.up = OFS._up = OFS.aw = OFS._aw = OFS.st = OFS._st = OFS.by = -0), (OFS.sw = -9);
    const ease = (n, to) => sp(OFS, n, to, to > OFS[n] ? OFF.k : OFF.off, dt);
    if (held) {
      // the puck is still his: the blade stays on it, his hands go up and the shaft stands steeper
      if (up > 0 || OFS.st > 1e-4) {
        sp(OFS, 'st', Math.min(up, 0.4), up > OFS.st ? 30 : OFF.off, dt);
        OT.copy(heel).addScaledVector(dir, L - 0.075);
        OT.y += OFS.st * FPX.solid;
        dir.copy(OT).sub(heel).normalize();
      }
      return 0;
    }
    if (OFS.st > 1e-4) sp(OFS, 'st', 0, OFF.off, dt);
    // (which of the two: the cheaper one; once chosen it stays unless the other is a good deal cheaper)
    const cu = up > OFF.lift ? 9 : up,
      ca = aw > OFF.back ? 9 : aw * 1.3,
      by = up > 0 || aw > 0 ? (OFS.by > 0 ? (ca < cu * 0.5 ? -1 : 1) : OFS.by < 0 ? (cu < ca * 0.5 ? 1 : -1) : cu <= ca ? 1 : -1) : OFS.by;
    if (by != OFS.by) (OFS.by = by), (OFS.sw = S.t);
    const tu = by > 0 ? Math.min(up, OFF.lift) : 0,
      ta = by < 0 ? Math.min(aw, OFF.back) : 0;
    if (S.t - OFS.sw < 0.16) sp(OFS, 'up', tu, OFF.sw, dt), sp(OFS, 'aw', ta, OFF.sw, dt);
    else ease('up', tu), ease('aw', ta);
    if (OFS.up + OFS.aw < 1e-4 && OFS.up + OFS.aw > -1e-4) return 0;
    const k = FPX.solid;
    OH.copy(heel);
    OF.copy(dir);
    OT.copy(heel).addScaledVector(dir, L - 0.075);
    heel.y += OFS.up * k;
    dir.copy(OT).sub(heel).normalize(); // turned about the top hand, as long as ever
    heel.copy(OT).addScaledVector(dir, 0.075 - L);
    heel.addScaledVector(OA, OFS.aw * k);
    blade.quaternion.premultiply(OR.setFromUnitVectors(OF, dir)); // and the blade with it
    blade.position.add(OH.subVectors(heel, OH));
    return Math.max(0, OH.y); // (how high it has come off the ice)
  }
  // the skater: his legs against the goalie as both were last shown; he is drawn that much further off (S.bx, S.bz are lent the difference while he is posed and drawn)
  function offBody(dt) {
    let bx = 0,
      bz = 0;
    if (FPX.solid && K.on && S.phase != 'skate' && S.mode == 'play' && S.user && gl.vis !== false && S.bz - gl.z < 3.2) {
      OB.length || offBoxes();
      offFrame(sim.matrixWorld);
      const p = legs[0].a.position,
        q = legs[1].a.position;
      let best = 9;
      for (let w = 0; w < 3; w++) {
        if (w == 0) OA.set((p.x + q.x) / 2 - OFS.x - G.position.x, 0, (p.z + q.z) / 2 - OFS.z - G.position.z).normalize();
        else if (w == 1) OA.set(Math.sign((p.x + q.x) / 2 - OFS.x - G.position.x) || 1, 0, 0);
        else OA.set(0, 0, 1);
        let t = 0;
        for (let pass = 0; pass < 3; pass++) {
          let m = 0;
          for (const o of legs)
            for (let k = 0; k < 4; k++) {
              OT.copy(o.a.position);
              OT.x += OA.x * t - OFS.x;
              OT.z += OA.z * t - OFS.z;
              OT.y += 0.05 + k * 0.14;
              for (let i = 0; i < ON; i++) {
                const e = offOut(i, OT, OA, OFF.body);
                if (e > 0 && e < 8) m = Math.max(m, e);
              }
            }
          t += m;
          if (!m) break;
        }
        if (w == OFS.w) t *= 0.7; // (the way he already gives)
        if (t < best) {
          best = t;
          OFS.w_ = w;
          const c = Math.min(w == OFS.w ? t / 0.7 : t, OFF.most);
          bx = OA.x * c;
          bz = OA.z * c;
        }
      }
      if (best > 0) OFS.w = OFS.w_;
      // ended up in the mouth of the goal: right out in front of it, or his stick would stand in the netting
      const gx = outX(S.bx, S.bz),
        gz = outZ(S.bx, S.bz);
      if (gz < 1.3 && Math.abs(gx) < 1.1 && bx * bx + bz * bz < (1.3 - gz) * (1.3 - gz)) {
        OA.copy(onTable(0, 0, 1.3 - gz));
        bx = OA.x;
        bz = OA.z;
      }
    }
    if (S.phase == 'skate') (OFS.x = OFS._x = OFS.z = OFS._z = -0), (OFS.w = -1);
    else {
      const k = bx * bx + bz * bz > OFS.x * OFS.x + OFS.z * OFS.z ? OFF.bk : OFF.bo;
      sp(OFS, 'x', bx, k, dt);
      sp(OFS, 'z', bz, k, dt);
    }
  }
  function poseGear(dt) {
    tvi = 0;
    const h = S.hand,
      sk = S.phase == 'skate',
      p_ = S.px - S.bx;
    if (S.vrun != S.run) {
      S.vrun = S.run;
      S.vo = S.ox - p_;
      S.vy = S.oy;
      S.go = legs[0].g = legs[1].g = 1;
      S._vo = S._vy = S._go = 0;
    }
    if (dt > 0) {
      const up = S.fk > 0 ? smooth(0.02, 0.16, S.fk) : S.phase == 'shot' || ((S.phase == 'goal' || S.phase == 'save') && S.tw) ? 1 - smooth(0.2, 0.42, S.t - S.tw) : 0;
      sp(S, 'kg', S.kk * up, up > 0.5 ? 17 : 10, dt);
      const shot = !sk && S.tw && S.shot ? 1 : 0; // a real one: he sinks into it as it loads and his weight goes through with it, as in the fake
      if (S.fk > 0 || S.fv || S.fu || shot) {
        const e = FAKE - S.fk,
          on = S.fk > 0 && sk ? S.fq : 0,
          r = S.t - S.tw;
        // (bringing a fake home he comes back up and on to his heels, a little past where he was, and settles: the weight he threw at the net has to go somewhere)
        const back = on * SH.back * bell(FH + 0.04, FAKE + 0.06, e);
        sp(S, 'fv', shot ? SH.dip * (1 - smooth(0, 0.14, r)) : on * smooth(0, FL, e) * (1 - smooth(FN, FH + 0.1, e)) - back, 26, dt);
        sp(S, 'fu', shot ? SH.go * smooth(-0.05, 0.03, r) * (1 - smooth(0.12, 0.42, r)) : on * smooth(FL, FN, e) * (1 - smooth(FH, FAKE - 0.08, e)) - back, 26, dt);
        if (!on && Math.abs(S.fv) + Math.abs(S.fu) < 2e-3 && Math.abs(S._fv) + Math.abs(S._fu) < 0.02) S.fv = S.fu = S._fv = S._fu = 0;
      }
      if (sk) {
        sp(S, 'vo', S.ox - p_, 62, dt);
        // (closing on the puck with the blade down it runs the whole way ahead of its easing, so it is at the puck when the play's blade is: it used to turn the puck back from 4 to 6 cm short of it)
        S.gx = p_ + S.vo + (S._vo || 0) * (KEEP + (SICK.meet - KEEP) * (S.vo * (S._vo || 0) < 0 ? smooth(0.5, 0.9, Math.abs(S.sd)) : 0));
        sp(S, 'vy', S.oy, 30, dt);
      }
    }
    gear.scale.x = h;
    numF.value = h; // the sleeve number is turned back over for the mirrored hand
    inner.scale.y = 1 - 0.16 * S.foc * (1 - smooth(0.3, 3.5, S.v)); // stopped: hands drop out of the way of the result
    rig.position.set(S.bx, 0, S.bz);
    rig.rotation.set(0, S.by, S.veer * S.br * 0.1, 'YXZ');
    inner.position.set(-S.bx, 0, -S.bz);
    gear.position.x = 0;
    // Holding it far out on the forehand he leans out over it, unhurried, so quick hands don't rock the view; a thumb thrown right out there from the middle
    // gets a quicker give, just enough to keep the puck in the picture on a narrow phone. Once it is gone he comes back over his feet.
    if (dt > 0) {
      sp(S, 'cw', sk || S.shot?.w > 0 ? CARRY * (1 - smooth(0.05, 0.5, -S.tx * h)) : 0, sk ? 4 : 5, dt);
      const e = sk ? (S.cw * 5) / 6 - S.tx * h - 0.7 : 0;
      S.cx = S.cw - sp(S, 'cg', e > 0 ? (e * e) / (e + 0.08) : 0, 14, dt);
    }
    const bx = S.bx * h + S.cx,
      bz = S.bz,
      skating = S.phase == 'skate';
    if (skating) {
      S.fx = mix(S.gx ?? S.ox, p_ + clamp(S.ox - p_, -0.03, 0.03), S.td);
      S.fy = mix(S.vy, S.pf + clamp(S.oy - S.pf, -0.03, 0.03), S.td);
      if (S.fq > 0) {
        // a fake: the blade is on the puck all the way, as in a real shot
        S.ft = S.fq * smooth(0, 0.05, FAKE - S.fk);
        S.fy = mix(S.fy, S.pf - 0.01, S.ft);
      } else S.ft = 0;
      S.vw = S.fy - S.pf;
      S.fr = 0;
    }
    let ox = S.fx * h,
      oy = S.fy,
      lift = 0,
      sw = S.swing;
    let load = 0,
      thru = 0,
      fin = 0, // how much of the finish there is
      opn = 0, // and how far his hands have opened
      opa = 0, // and his arms
      ld = 0, // how far the stick is loaded
      bw = 0; // and how far it bows (it snaps straight as the puck goes, and a touch past it)
    if (skating) {
      const g = (S.fx - p_) * h;
      WK.cl = FPX.close && !(S.pre > 0) ? FPX.close * (1 - S.td) * (CLS.m * Math.tanh(g / CLS.m) - g) : 0;
      ox += WK.cl;
    } else if (dt > 0) WK.cl *= Math.exp(-dt * 30);
    const rs = S.t - S.tw;
    if (!skating && S.tw && FPX.load && rs < 0.2 && S.w0 > 0) {
      const u = 1 + rs / S.w0,
        c = FPX.load * Math.min(1, S.w0 * 10);
      ld = c * (rs < 0 ? smooth(0, 0.8, u) : 1 - smooth(0, 0.12, rs));
      bw = c * (rs < 0 ? smooth(0.02, 0.8, u) : 1 - smooth(0, 0.02, rs) - LOD.back * smooth(0.004, 0.03, rs) * (1 - smooth(0.04, 0.12, rs)));
    }
    if (S.fq > 0 && skating) {
      // a fake shot is drawn as the real one: the blade stays on the puck (see S.ft), the shaft loads, the wrists turn the blade square and roll it over the puck as he holds it back
      const e = FAKE - S.fk;
      if (dt > 0) sp(S, 'fq', S.fk > 0 && (e < FN || S.idle < 1.4) ? 1 : 0, 20, dt);
      if (S.fk <= 0 && S.fq < 0.01) S.fq = 0;
      load = smooth(0, FL, e) * (1 - smooth(FL, FN - 0.02, e)) * S.fq;
      thru = smooth(FL, FN, e) * (1 - smooth(FH, FAKE, e)) * S.fq;
      S.fw = load;
      S.fo = 0;
      S.fl = 0.05 * smooth(FN - 0.03, FN + 0.04, e) * (1 - smooth(FH, FH + 0.15, e)) * S.fq;
      S._fo = S._fl = 0;
      oy += S.fo;
      lift = S.fl;
    } else if (S.fl > 1e-3) {
      // he shot while it was still going on: what was left of it flows into the real one
      sp(S, 'fo', 0, 30, dt);
      sp(S, 'fl', 0, 30, dt);
    }
    if (dt > 0 && (S.fs || (S.fa && thru > 0))) {
      // thrown at a side of the net: the snap, the hands and the eyes go that way
      sp(S, 'fs', skating ? S.fa * thru : 0, BK.w, dt);
      if (!(thru > 0) && Math.abs(S.fs) < 1e-3 && Math.abs(S._fs) < 0.01) S.fs = S._fs = 0;
    }
    if (dt > 0 && (S.fc || S.fd || (S.bh && load + thru > 0))) {
      // on the backhand side the swing runs along the view, so it is told by what crosses the picture (see BK)
      const on = skating && S.bh ? 1 : 0;
      sp(S, 'fc', on * load, BK.w, dt);
      sp(S, 'fd', on * thru, BK.w, dt);
      if (!on && Math.abs(S.fc) + Math.abs(S.fd) < 2e-3 && Math.abs(S._fc) + Math.abs(S._fd) < 0.02) S.fc = S.fd = S._fc = S._fd = 0;
    }
    if (S.pre > 0) {
      // skating on to the puck: the stick is carried just off the ice, then he sets the blade down and reaches for it, and gives as it arrives
      const r = smooth(0, 0.42, S.pre) * (1 - smooth(0.2, 0.5, S.pre));
      lift = 0.075 * smooth(0.22, 0.52, S.pre);
      oy += 0.16 * r * r;
    }
    if (!skating) {
      const r = S.t - S.tw,
        tuck = S.shot && S.tw ? S.foc * smooth(mix(0.16, FIN.hold, FPX.thru), mix(0.5, FIN.home, FPX.thru), r) : S.foc;
      if (S.tw && S.shot) {
        if (!S.fr) {
          S.fr = 1;
          S.sy = clamp(S.shot.b.y * 0.95, 0, 1);
          S.vo = S.fx - p_;
          S._vw = ((S._vy || 0) - S.fz) * (1 - S.ft) + S.fz * S.ft * 0.5; // (out of a fake the blade is already going with the puck, and has weight: it doesn't stop dead the moment the puck is gathered)
          S.qx = p_;
          S.qy = S.pf;
        }
        // the blade closes on the puck, or, with no time to load, sweeps through where it was
        const w = S.w0 > 0.11 ? 34 : 46;
        sp(S, 'vo', 0, w, dt);
        sp(S, 'vw', 0, w, dt);
        if (S.shot.w > 0) {
          S.qx = p_;
          S.qy = S.pf;
        } else if (S.shot.r0) {
          // the blade was moving with the puck when it let go: it carries on through and slows, it doesn't stop dead where the puck left it
          S.qx = S.shot.r0.x - S.bx;
          if (S.fr < 2) {
            const e = Math.exp(-clamp(S.t - S.tw, 0, dt) * 28);
            S.fr = 2;
            puff(S.shot.r0.x, S.shot.r0.z + 0.06, (S.shot.b.x - S.shot.r0.x) * 0.4, 0.45, -2.4, 0.11); // a breath of snow where the blade swept through
            S.qy = S.shot.r0.y + (3.6 * (1 - e)) / 28;
            S.qv = 3.6 * e;
          } else {
            const e = Math.exp(-dt * 28);
            S.qy += (S.qv * (1 - e)) / 28;
            S.qv *= e;
          }
        }
        S.fx = S.qx + S.vo;
        S.fy = S.qy + S.vw;
      }
      ox = S.fx * h + WK.cl;
      oy = S.fy + S.fo;
      // follow through: up and at the target, blade still square, then bring it back
      const g_ = clamp(r / 0.2, 0, 1),
        f = S.tw ? (1 - FPX.thru) * mix(smooth(0, 1, g_), 1 - (1 - g_) * (1 - g_), clamp(S.w0 * 10, 0, 1)) : 0,
        hi = S.sy, // along the ice .. under the bar
        up = S.tw ? smooth(0, SH.t, r - RLS.late * FPX.ice) - 0.12 * smooth(0.2, 0.5, r) : 0,
        aim = S.tw ? (S.aim_ = S.shot?.r0 ? clamp((S.shot.b.x - S.shot.r0.x) / Math.max(1, S.shot.r0.z), -0.4, 0.4) : S.aim_ || 0) * h : 0; // held through the save or goal, so the stick finishes its swing
      ox = mix(ox + f * (0.4 * aim - 0.05 * (S.bh ? 0 : 1)) + (S.tw ? (1 - FPX.thru) * smooth(0, 1, g_) : 0) * ((SH.aim - 0.4) * aim + (S.bh ? SH.bx : 0)), -0.46, tuck); // (a backhand sweeps on out to its own side)
      oy = mix(oy - f * 0.03, -0.42, tuck); // a short, firm finish, then the hands come home beside the hip, clear of the feet: reaching further makes the arm look long
      lift = up * (1 - tuck) * mix(SH.lo, SH.hi, hi) * (S.bh ? 0.9 : 1);
      if (FPX.thru && S.tw) {
        fin = FPX.thru * smooth(0, FIN.t, r) * (1 - tuck);
        opn = FPX.thru * smooth(FIN.o0, S.bh ? FIN.b1 : FIN.o1, r) * (1 - tuck);
        opa = FPX.thru * smooth(S.bh ? FIN.a0 : FIN.o0, S.bh ? FIN.a1 : FIN.o1, r) * (1 - tuck);
        lift = mix(lift, smooth(FIN.r0, FIN.r1, r) * (1 - tuck) * mix(FIN.lo, FIN.hi, hi) * (S.bh ? FIN.bk : 1), FPX.thru);
      }
      lift = Math.max(S.fl, lift);
    }
    {
      const sq = !skating && S.tw && S.t - S.tw < 0.3,
        fh = S.face * h < 0;
      const d_ = skating && S.dm == 'drag',
        // square to the net until it's gone, then the wrists roll over and the toe points where it went
        over = sq ? smooth(0.03, 0.12, S.t - S.tw) : 0,
        // the wrists snap as it leaves: rolled right over a low one (the toe ends pointing at it), held open under a high one
        snap = sq ? smooth(-0.025, 0.06, S.t - S.tw) : 0,
        hi = S.sy;
      sp(S, 'cl', sq ? snap * (S.bh ? mix(-0.15, SH.bo, hi) : mix(SH.shut, SH.open, hi)) : thru * SH.shut * 0.8, 30, dt); // (a backhand is scooped: the blade only ever opens under it)
      sp(
        S,
        'yw',
        sq ? mix(1.28, mix(SH.ylo, SH.yhi, hi), snap) * (S.bh ? -1 : 1) : load + thru > 0.02 ? mix(1.28, 0.5, smooth(FN - 0.02, FN + 0.09, FAKE - S.fk)) * (S.bh ? -1 : 1) + BK.ay * S.fa * h * thru : d_ ? -2.02 - SICK.bite * (1 - smooth(0.06, 0.2, S.t - S.dt0)) + SICK.lay * smooth(0.16, 0.4, S.t - S.dt0) : skating ? (fh ? 0.62 : -0.56 - clamp(ox, 0, 0.6) * 0.25) - S.ld * h : 0.2,
        sq ? mix(40, 30, snap) : load + thru > 0.02 ? 36 : 26,
        dt,
      );
      sp(S, 'reach', sq ? 1 - over * 0.5 : Math.min(1, load + thru) * (S.fk > 0 ? 1 - SH.lead * smooth(FH + 0.02, FAKE - 0.08, FAKE - S.fk) : 1), sq || load + thru > 0.02 ? 26 : 9, dt); // (bringing a fake home the shoulder and the low hand come back first and the blade follows them)
      if (!skating && S.shot?.w > 0) sp(S, 'al', mix(0.15, 0.28, smooth(0.3, 0.75, 1 + S.shot.t / S.shot.w)), 42, dt);
      bend(dt, h);
    }
    const mi = fpMini(dt, skating, p_ * h),
      side = mix(S.sd * h, -1, Math.min(1, mi / MIN.k)), // (a small drag: the blade comes over to the far side of the puck)
      bob = Math.sin(stride * 2) * (0.012 + S.kick * 0.012),
      hop = (1 - side * side) * 0.062;
    // One rigid stick. The hands pick the line of the shaft and roll it; the blade can only go where that takes it.
    // (The top hand stays by its own hip while the blade is out on the forehand side, so the shaft crosses in front of him: only a little of the carry is taken up by the hands.)
    if (dt > 0) {
      sp(S, 'rch', skating ? smooth(0.22, 0.72, -ox) : 0, 12, dt); // (to the forehand only: across the body the low arm would sink and take the sleeve number out of the picture)
      sp(S, 'shl', skating ? clamp(ox, -0.7, 0) / 0.7 : 0, 9, dt);
    }
    const pull = smooth(0.05, 0.6, -oy),
      td = Math.max(S.td, mi),
      yw_ = S.yw + (MIN.yw - S.yw) * Math.max(0, mi - S.td) + (FPX.feet ? FPX.feet * HX.hw * FTW.wr * (Math.sin(HX.ft * 3.1) * 0.65 + Math.sin(HX.ft * 5.3 + 1) * 0.35) : 0),
      sh_ = S.reach,
      b0 = bx - S.cw / 6, // the line the stick is aimed from, so the blade lies where it always has; the body rides a little further to the side of it
      t0 = tv(b0 - (S.cx - S.cw / 6) * 0.3 + (cam.aspect < 0.8 ? 0.33 : 0.4) + (ox > 0 ? -ox * 0.1 : ox * 0.38), 0, bz - 0.6);
    if (!skating) t0.lerp(tv(b0 + 0.46 - S.skid * 0.3, 0, bz - 0.6), S.foc);
    t0.lerp(tv(b0 + 0.4 + ox * 0.1, 0, bz - 0.36), pull);
    const near_ = skating ? 0 : S.skid * 0.1 - S.up * 0.3; // elbows in against the ribs through the stop, then the stick eases out in front again
    t0.z += near_;
    // (which side the swing is on can change while it is under way, a fake dragged across and then shot: the hands go over to the other swing, they don't jump to it)
    if (Math.abs(sh_) < 0.03 || !dt) ((S.bq = S.bh ? 1 : 0), (S._bq = 0));
    else sp(S, 'bq', S.bh ? 1 : 0, 22, dt);
    t0.x += sh_ * mix(0.1, -0.27, S.bq) + BK.out * S.fc - BK.in * S.fd - BK.ah * S.fs * h * mix(1, 0.4, S.bq);
    t0.z -= Math.abs(sh_) * 0.1;
    const pk = tv(bx - S.cx + ox, 0, bz - 1.82 - oy + near_);
    if (fin > 0) {
      // the blade sweeps on the way the puck went, and out to where the finish is held: told from his eyes, which follow the puck (so it is in the picture wherever the shot went)
      const q = S.bh ? FIN.bh : FIN.fh;
      pk.lerp(finEye(HX.v, mix(q[0], q[1], smooth(0.05, 0.36, rs)), 0, mix(FIN.dl, FIN.dh, S.sy), 1, 0).setY(0), fin);
    }
    const fw = tc(pk).sub(t0).setY(0).normalize(),
      rt = tv(-fw.z, 0, fw.x),
      el = LIE - td * 0.05 - lift * 0.7 - hop * 0.75 - BK.dl * S.fc + BK.dt * S.fd - SICK.flat * S.rch - LOD.flat * ld - FIN.flat * fin * (1 - S.sy),
      ce = Math.cos(el),
      se = Math.sin(el),
      dir = tc(fw).multiplyScalar(-ce);
    dir.y = se;
    // A goal: the stick goes up in the air ("a more standard goal celebration is stick up in the air"). The top hand takes it up beside the head, the blade high out in front,
    // it is held there, and comes back down. Placed from where the eyes are, like the fist. A matter of time since the goal only.
    const CEL = CELS[celK],
      cup_ = celUp(),
      cev = cup_ * cup_ * (3 - 2 * cup_),
      ce_ = CEL.st ? cev : 0,
      crt = S.t - S.end + 2.1 - CEL.t,
      csk = cev > 0 ? CEL.sk * cev * Math.sin(Math.max(0, crt - CEL.up * 0.7) * 13) : 0;
    if (ce_ > 0) {
      // the stick swings to where the celebration holds it by way of pointing out in front: going straight there, a stick raised blade-up passed through nothing
      // half way (the two directions are nearly opposite) and whipped round in a frame or two
      const to = eyeOwn(tv(), CEL.dx * h, CEL.dy, CEL.dz, 0).normalize(),
        by = eyeOwn(tv(), 0, 0.25, -1, 0).normalize();
      dir.multiplyScalar(1 - ce_).addScaledVector(to, ce_).addScaledVector(by, 2.4 * ce_ * (1 - ce_)).normalize();
    } // (dir runs from the blade to the knob: here down and back to the hand)
    const f = tc(dir)
      .multiplyScalar(-Math.cos(BEND))
      .addScaledVector(fw, Math.sin(BEND) * Math.cos(yw_) * se)
      .addScaledVector(Y, Math.sin(BEND) * Math.cos(yw_) * ce)
      .addScaledVector(rt, -Math.sin(BEND) * Math.sin(yw_));
    f.y = f.y * 0.5 - td * 0.13; // in a drag he goes up on the toe: the heel comes off the ice
    f.normalize();
    // loaded: the shaft bows toward the net and the blade turns with the end of it, so the two stay one piece
    const l1 = L - 0.6 - oy * 0.05 + (skating ? 0 : sh_ * 0.05 * smooth(0, 0.1, S.t - S.tw + S.w0)) + Math.min(0.6, Math.abs(ox)) * 0.06 + side * 0.008 - td * 0.045, // (in a toe drag the low hand slides a little way down the shaft)
      sb = !skating && S.tw && FPX.load ? 1 - FPX.load * smooth(0, 0.05, rs + S.w0) : 1, // (the old springy bow gives way to it)
      bow = tv(rt.x * S.bl, 0, rt.z * S.bl - S.bf * sb);
    if (bw) {
      // the hands go ahead of the blade, so the middle runs out toward the net (on the backhand a little to the low hand's side, or it would lie along the eye and not be seen)
      const v = HX.v.set(S.bh ? LOD.side : 0.1, 0, -1);
      v.addScaledVector(dir, -v.dot(dir)).normalize();
      bow.addScaledVector(v, (bw * (S.bh ? LOD.bh : LOD.fh)) / 0.39); // (0.39: how far its middle is from the straight line between top hand and blade, for a bow of 1)
    }
    bow.addScaledVector(dir, -bow.dot(dir));
    const tw = tc(dir).cross(bow).multiplyScalar(0.5 / l1);
    f.add(tv().crossVectors(tw, f)).normalize();
    const yb = tc(dir)
      .addScaledVector(f, -dir.dot(f))
      .normalize()
      .lerp(tv(0, 1, 0), mix(0.45, 0.88, td));
    yb.addScaledVector(f, -yb.dot(f)).normalize();
    const zb = tc(f).negate(),
      sx = tc(yb).cross(zb),
      at_ = (S.al * BLEN) / 0.36,
      heel = tc(pk)
        .addScaledVector(f, -at_)
        .addScaledVector(sx, side * 0.066 - CURVE * Math.pow(clamp((at_ / BLEN - 0.22) / 0.78, 0, 1), 1.75));
    heel.y = 0.004 + lift + hop + Math.max(0, -f.y) * 0.35;
    // blade and puck are both solid: if the puck has slid into the blade, the blade gives way to its own side
    if (skating || (S.phase == 'shot' && S.shot?.w > 0)) {
      const X = S.px * h - heel.x,
        Z = S.pz - heel.z,
        u = (X * f.x + Z * f.z) / BLEN,
        c = CURVE * Math.pow(clamp((u - 0.22) / 0.78, 0, 1), 1.75),
        g = side < 0 ? -1 : 1,
        d = 0.06 + (X * sx.x + (0.016 - heel.y) * sx.y + Z * sx.z - c) * g;
      const q = d > 0 ? g * d * smooth(0.35, 0.85, Math.abs(side)) * smooth(-0.2, -0.08, u) * (1 - smooth(1.02, 1.12, u)) * (1 - Math.min(1, (load + thru + S.fl * 2.5) * 6)) : 0,
        o = S._gw || 0;
      S._gw = Math.abs(q) > Math.abs(o) ? q : q + (o - q) * Math.exp(-dt * 26); // shoved aside at once, eased back
    } else S._gw = (S._gw || 0) * Math.exp(-dt * 26); // and eased back once the puck has gone, too: letting go of it at once made the blade jump at the release
    if (Math.abs(S._gw) > 1e-4) {
      heel.addScaledVector(sx, S._gw);
      dir.addScaledVector(sx, -S._gw * 0.7).normalize(); // the hands hardly move, the shaft leans
    }
    if (ce_ > 0) heel.lerp(eyeOwn(tv(), CEL.x * h, CEL.y + csk, CEL.z, 1).addScaledVector(dir, -(L - 0.075)), ce_); // the blade end, a stick's length from where the top hand is held
    // Once the puck has gone the stick is kept out of the goalie: it used to pass straight through him when you finished in tight. He is taken as a few balls
    // (body, pads, hands); whichever the blade or shaft is deepest inside pushes the whole stick out, eased so it never jumps. In a rush the blade stays where the play has it
    if (!FPX.solid) {
      let dep = 0;
      const out = KOO.set(0, 0, 0); // (its own vectors: the frame's shared ones are few, and the stick's are still in use)
      if (S.phase != 'skate' && S.mode == 'play' && gl.vis !== false) {
        KOI.copy(gear.matrixWorld).invert();
        for (let i = 0; i < KO.o.length; i++) {
          const c = KO.o[i].getWorldPosition(KOC).applyMatrix4(KOI),
            r = KO.r[i];
          c.y += KO.y[i];
          for (let k = 0; k < 5; k++) {
            const p = k == 0 ? KOP.copy(heel).addScaledVector(f, BLEN * 0.9) : KOP.copy(heel).addScaledVector(dir, (k - 1) * 0.3),
              d = p.distanceTo(c);
            if (d < r && r - d > dep) {
              dep = r - d;
              out.copy(p).sub(c).multiplyScalar(dep / Math.max(d, 1e-3));
            }
          }
        }
      }
      KOV.lerp(out, 1 - Math.exp(-(S.dt || 0.0167) * 14));
      if (KOV.lengthSq() > 1e-6) heel.add(KOV);
    }
    blade.position.copy(heel);
    // stickhandling, the wrists roll the blade over the puck on whichever side of it the blade is: closed over it on the forehand, closed the other way on the
    // backhand, upright for the moment it crosses over the top; quick hands roll it further. (Eased, so it lets go softly when a shot or a fake takes over.)
    if (dt > 0) sp(S, 'cu', skating && !(S.pre > 0) ? DCUP * (1 - S.fq) * mix(0.7, 1.25, smooth(0.6, 3.5, Math.abs(S.ovx))) : 0, 30, dt);
    if (td > 1e-3 || S.cu > 1e-3) {
      // in a drag the wrists roll the blade over the puck: its top edge leans across it, cupping it, while the edge on the ice stays where the play has it
      const cup = -mix(S.cu, CUP, td) * side;
      yb.multiplyScalar(Math.cos(cup)).addScaledVector(sx, Math.sin(cup));
      blade.quaternion.setFromRotationMatrix(mx.makeBasis(tv().crossVectors(yb, zb), yb, zb)); // (only the blade: the hands hold the shaft as they did)
    } else if (Math.abs(S.cl) > 1e-3) {
      // the same wrists close the face over the puck or lay it open (only the blade is turned: its lower edge stays where the play has it)
      const c = S.cl * clamp(-sx.z * 3, -1, 1);
      const y2 = tc(yb).multiplyScalar(Math.cos(c)).addScaledVector(sx, Math.sin(c));
      blade.quaternion.setFromRotationMatrix(mx.makeBasis(tv().crossVectors(y2, zb), y2, zb));
    } else blade.quaternion.setFromRotationMatrix(mx.makeBasis(sx, yb, zb));
    // The blade rests on the ice. Its lower edge is curved and the wrists roll and pitch it, so where that edge really is has to be worked out from the blade as drawn:
    // at the heel, half way and near the toe. Carried on the heel with the toe in the air (it rode 4 to 5 cm up, higher than the puck is thick) it is laid down flat;
    // and whatever is lowest is put on the ice (up on its toe in a drag the toe was drawn 3 cm under it). Fades out as the stick is lifted. Drawn only.
    let seH = heel.y - 0.004 - Math.max(0, -f.y) * 0.35,
      seT = f.y * BLEN;
    {
      const e = mx.elements,
        k = (1 - smooth(0.1, 0.7, heel.y)) * (1 - ce_), // (heel.y: the lift of a follow-through, and the stick going up after a goal)
        rx = e[0] * SEAT.ct + e[4] * SEAT.bt - e[8] * SEAT.zt,
        rz = e[2] * SEAT.ct + e[6] * SEAT.bt - e[10] * SEAT.zt,
        rl = Math.hypot(rx, rz) || 1,
        up = e[1] * SEAT.ct + e[5] * SEAT.bt - e[9] * SEAT.zt; // the toe's lower edge above the heel's
      const fl_ = up > 0 ? 1 : !skating && S.tw ? FPX.ice * smooth(0, 0.06, rs + S.w0) * (1 - smooth(0.1, 0.3, rs)) : 0; // (in a shot the heel comes down too)
      if (k > 0 && fl_ > 0) {
        blade.quaternion.premultiply(seatQ.setFromAxisAngle(tv(rz / rl, 0, -rx / rl), k * fl_ * Math.atan2(up, rl)));
        mx.makeRotationFromQuaternion(blade.quaternion);
      }
      const yM = e[1] * SEAT.cm - e[9] * SEAT.zm,
        yT = e[1] * SEAT.ct + e[5] * SEAT.bt - e[9] * SEAT.zt,
        lo = Math.min(0, yM, yT);
      heel.y -= k * (lo + Math.max(0, -f.y) * 0.35); // (in place of the rise that was guessed from the blade's pitch alone)
      blade.position.y = heel.y;
      seH = heel.y - 0.004;
      seT = yT / 0.9;
    }
    const hos = tc(heel).addScaledVector(yb, 0.045);
    // the blade is where the play puts it; the hands carry the other end of the shaft a little higher and further across, so the top hand, its wrist and cuff are in the picture
    dir.applyAxisAngle(Y, 0.045 + S.cw * 0.1);
    dir.y += 0.045 - 0.09 * Math.max(smooth(0, 0.34, oy), smooth(0, 0.5, sh_)); // (not when he reaches far out: there it lies flatter, or the hands would cover the blade)
    dir.normalize();
    if (HX.hw > 0 && FPX.feet) {
      // a toe drag that is held: the arms breathe
      const t = HX.ft,
        w = FPX.feet * HX.hw * FTW.br;
      dir.y += w * Math.sin(t * 2.3);
      dir.addScaledVector(sx, w * 0.7 * Math.sin(t * 1.37 + 1)).normalize();
    }
    opn *= 1 - cev; // (a goal celebrated takes over)
    opa *= 1 - cev;
    if (opn) {
      const q = S.bh ? FIN.hb : FIN.hf;
      dir.lerp(finEye(HX.v, q[0], q[1] + FIN.us * S.sy, q[2], 1).sub(hos).normalize(), opn).normalize();
    }
    fpHands(dt, skating, ox, oy, td);
    const te_ = FPX.toe * HX.te,
      cr_ = FPX.cross * HX.cr,
      l2 = l1 + FPX.slide * HX.sl; // (l1 is still what the blade is worked out with)
    if (te_) {
      // toe drag: the shaft stands up round the blade, the top hand comes up and in, over the puck
      const v = HX.v.set(bx + HND.tx - hos.x, 0, bz - HND.tz - hos.z).normalize().multiplyScalar(Math.cos(HND.el));
      v.y = Math.sin(HND.el);
      dir.multiplyScalar(1 - te_).addScaledVector(v, te_).normalize();
    }
    if (cr_) dir.applyAxisAngle(Y, cr_); // the top hand to the far side of him, the shaft swings under it
    if (FPX.solid) seH += offStick(hos, dir, dt);
    sx.addScaledVector(dir, -sx.dot(dir)).normalize();
    {
      // the hands hold the straight part, so when the shaft bows they lean with it
      poseStick(hos, dir, sx, bow, l2);
      hos.addScaledVector(dir, l2);
      dir.addScaledVector(bow, -1 / l2).normalize();
      hos.addScaledVector(dir, -l2);
      lipX.copy(sx);
      lipD.copy(dir);
    }
    const a = tc(hos).addScaledVector(dir, L - 0.075),
      b = tc(hos).addScaledVector(dir, l2),
      cross = Math.max(smooth(0, 0.6, ox), sh_, skating ? 0 : S.foc); // reaching across to the backhand, or following through, the top elbow drops
    const rollW = (v, k = 0.5) => v.applyAxisAngle(dir, -k * yw_);
    const ext = smooth(0.05, 0.4, oy); // reaching out ahead, the top elbow swings out to its own side
    const thr = skating ? (S.fq > 0 ? sh_ * (0.75 + BK.at * S.fs * h) * S.fq : 0) : Math.max(sh_, 0) * (1 - S.foc * 0.5) * mix(0.75 + BK.at * S.fs * h, 1, smooth(0, 0.1, S.t - S.tw + S.w0)); // (eased up from what a fake had of it)
    const over = skating ? 0 : S.foc * clamp(b.x - bx + 0.12, 0, 0.7); // in the stop the chest turns with the stick, so the lower shoulder comes round and that arm stays short
    const topBody = tv(bx + 0.25 + ext * 0.08 + pull * 0.1 + SICK.lean * S.shl, 1.35 - pull * 0.3 - SICK.dip * Math.abs(S.shl), bz + 0.1 + pull * 0.4 + near_ * 1.2),
      topPole = tv(0.45 + ext * 0.2, 0.2 - 0.3 * cross - 0.5 * pull, 1 + 0.2 * cross);
    if (te_) {
      const u = FPX.toe * HX.bo;
      topBody.lerp(tv(bx + 0.45, 1.4, bz + 0.3), u);
      topPole.lerp(tv(1, 0.55, 0.35), u);
    }
    if (opa) {
      topBody.lerp(finEye(tv(), FIN.sh[0], FIN.sh[1], FIN.sh[2], 1), opa);
      topPole.lerp(finEye(tv(), FIN.el[0], FIN.el[1], FIN.el[2], 0), opa);
    }
    setGlove(gTop, sTop, a, dir, rollW(tv(0.4, 0.9, 0.1), 0.25).applyAxisAngle(dir, 1.96), 1, topBody, topPole, dt, 1 - 0.08 * ext);
    // A goal: the low hand lets go of the stick for one short pump of the fist, low in the picture on its own side, clear of the net and the puck, then goes back to the stick.
    // (Placed from where the eyes are, so it sits in the same corner of the picture however he has turned in the stop. A matter of time since the goal only: nothing is kept.)
    const cr = crt,
      cel = CEL.fist ? cup_ : 0,
      lowSh = tc(dir),
      lowBk = rollW(tv(-0.7, -0.6, 0), 0.08),
      lowBody = tv(bx - 0.9 + SICK.lean * S.shl, 1 - SICK.dip * Math.abs(S.shl), bz + 0.9), // the low arm comes from his own shoulder, behind the bottom of the picture on the stick's side, as the top arm does on the other (it was aimed at a point out beside his knee, so it lay across the picture like someone else's arm)
      lowPole = tv(-1, -0.5 - over, 0.3 + over * 0.5); // the elbow is out to the stick side and low, in the bottom corner: what shows is the forearm; through the stop it drops under the hand
    {
      // through the stop he sinks over his hands: the low shoulder drops in behind the low hand and the elbow bends under it, where the sleeve filled the corner of the picture
      const tk = skating ? 0 : S.br;
      lowBody.z -= TUCK.z * tk;
      lowBody.x += (b.x - lowBody.x) * TUCK.x * tk;
      lowBody.y -= TUCK.y * tk;
    }
    if (opa) {
      lowBody.lerp(finEye(tv(), FIN.ls[0], FIN.ls[1], FIN.ls[2], 1), opa);
      lowPole.lerp(finEye(tv(), FIN.le[0], FIN.le[1], FIN.le[2], 0), opa);
    }
    if (cel > 0) {
      const own = eyeOwn,
        // the punch: up as it leaves the stick, the elbow drives it down once, hard, and it eases part of the way back
        pu = cr - CEL.up,
        dn = CEL.fd * (smooth(-0.02, 0.1, pu) * (1 - smooth(0.14, 0.4, pu)) + smooth(0.43, 0.55, pu) * (1 - 0.6 * smooth(0.59, 0.95, pu))) - csk,
        at = own(tv(), -CEL.fx * h, CEL.fy - dn, CEL.fz - dn * 0.3, 1),
        e = cel * cel * (3 - 2 * cel);
      b.lerp(at, e);
      lowSh.lerp(own(tv(), h * 0.92, 0.3, 0.25, 0), e).normalize(); // the fist lies across the picture, knuckles up and away
      // (the wrist turns over round the line of the fist, always the same way: a plain blend of the two would flip through in a frame)
      const to = own(tv(), -h * 0.25, 0.35, 0.9, 0);
      lowBk.addScaledVector(lowSh, -lowBk.dot(lowSh)).normalize();
      to.addScaledVector(lowSh, -to.dot(lowSh)).normalize();
      let an = Math.atan2(tv().crossVectors(lowBk, to).dot(lowSh), lowBk.dot(to));
      if (an < PUMP.cut) an += 6.2832;
      lowBk.applyAxisAngle(lowSh, an * e);
      lowBody.lerp(tv(at.x + PUMP.el, at.y - 0.62, at.z + 0.42), e); // elbow under it and back by the ribs: the forearm comes up out of the bottom of the picture
      lowPole.lerp(tv(PUMP.el * 3, -1, 0.3), e);
    } else if (CEL.el && cev > 0) {
      lowBody.lerp(tv(b.x - 0.5, b.y - 0.36, b.z + 0.36), cev); // the low arm comes in from its own side of the picture, short (from underneath it was one long arm up the screen)
      lowPole.lerp(tv(PUMP.el * 3, -1, 0.3), cev);
    }
    setGlove(
      gLow,
      sLow,
      b,
      lowSh,
      lowBk,
      -1,
      lowBody,
      lowPole,
      dt,
      0.89, // and it is always bent
    );
    // skates
    if (dt > 0) skate(dt * S.ts);
    fpWork(dt, skating);
    fpFeet(dt, skating, mi);
    poseLegs();
    if (dt > 0 && skating && S.dm == 'drag' && !S.free) {
      // the toe scrapes a little snow off the ice as it pulls (drawn only: the play's own dice are left alone)
      // (crumbs big enough to be seen on white ice, and now and then a wisp of fine snow, which is shaded and so shows; a small burst as the toe first bites)
      const u = S.pv - (S._bx || 0),
        s = smooth(0.7, 2.6, Math.hypot(u, S.fz)),
        bite = S.hk && !toeBit;
      if (bite || Math.random() < dt * 120 * s) spray(S.px, 0, S.pz - 0.04, -u * 0.5, 0.9, S.fz * 0.3 - S.v * 0.6, bite ? 5 : 1, 0.72);
      if (bite || Math.random() < dt * 26 * s) puff(S.px - h * 0.03, S.pz - 0.05, -u * 0.35, 0.22, S.fz * 0.25 - S.v * 0.78, bite ? 0.034 : 0.025);
    }
    toeBit = skating && S.dm == 'drag' && S.hk;

    const sh = S.mode != 'gear';
    sleeves.visible = socks.visible = sh;
    for (let i = 0; i < legs.length; i++) legs[i].c.visible = sh;
    mitts.pose();
    const off = S.t - S.tw; // just off the blade it still rides ahead of it, until its own speed takes over
    const away = S.phase == 'shot' && S.shot?.r0 && off < 0.05;
    // (and it is already climbing: on the frame it leaves, the part of the frame after the release shows too)
    const fl = away ? Math.min(1, off / S.shot.T) : 0;
    puck.position.set(away ? mix(S.shot.a.x, S.shot.b.x, fl) : S.px, away ? Math.max(S.py, mix(S.shot.a.y, S.shot.b.y, Math.sin(fl * 1.57))) : S.py, away ? Math.min(S.pz, bz - 1.82 - S.shot.r0.y - off * 7) : S.pz);
    if (FPX.ice && S.phase == 'shot' && S.shot?.r0) {
      // It leaves the blade along the ice, and only then climbs: a moment behind its own way, and back on it long before it meets him
      const s = S.shot,
        j = Math.min(RLS.join, (RLS.share * Math.max(0.02, s.a.z - gl.z - 0.3)) / 23);
      if (off < j) {
        const t = off - Math.min(RLS.lag, j * 0.3) * (1 - smooth(0, j, off)),
          y = t > 0 ? s.a.y * Math.min(1, t * 40) + (s.b.y - s.a.y) * Math.sin(Math.min(1, t / s.T) * 1.57) : 0;
        puck.position.y = mix(puck.position.y, Math.min(puck.position.y, y), FPX.ice);
      }
    }
    S.pr += S.spin * dt * 3;
    // a tap sets the puck rattling: the rattle swells over a couple of frames instead of starting at full size (it used to hop 1.4 cm and tip over in one frame)
    const wb = sp(S, 'wv', S.wob, 55, dt) * (S.phase == 'skate' ? 1 : S.shot?.k == 1 ? 0.8 : 0.3),
      // flat on the blade, tilted once it is in the air; off a pad or in the net it stays tilted until it comes down, so it never snaps over
      tip = S.phase == 'shot' ? (S.shot.w > 0 ? 0 : 0.3 * Math.min(1, S.shot.t * 25)) : S.shot?.k ? 0.3 * clamp((S.py - 0.03) * 8, 0, 1) : 0;
    puck.rotation.set(tip * (FPX.ice && away ? smooth(0, 0.05, puck.position.y) : 1) + Math.sin(S.t * 41) * wb * 0.2, S.pr, Math.cos(S.t * 37) * wb * 0.24);
    puck.position.y += wb * 0.014;
    contact.m.visible = !(touch.visible = FPX.shade > 0);
    if (contact.m.visible) contact.pose(heel, f.x, f.z, seH, seT);
  }
  await breathe();
  let roll = 0,
    yaw = 0;
  // The opening screen's camera: a slow drift round the end of the rink, with the goalie low in the picture, under the logo and the switches.
  // (a0: which side it sits on, rad, 0 straight up the ice; aw, as: how far and how fast it swings; r, rw: how far off and how much that breathes;
  // y, yw: how high; f: the lens on a phone, degrees; up: how far below the middle of the picture the goalie sits.) The game uses d, the tour; the others can still be seen with #cam-a, #cam-b, #cam-c, #cam-e
  const HOMES = {
      a: { a0: 0, aw: 0.62, as: 0.1, r: 10.4, rw: 2, y: 2.1, yw: 0.95, f: 62, up: 0.31 },
      b: { a0: 0, aw: 0.5, as: 0.1, r: 7.5, rw: 1, y: 0.45, yw: 0.12, f: 62, up: 0.33 }, // down at ice level
      c: { a0: 0, aw: 0.35, as: 0.08, r: 17, rw: 1.5, y: 6.5, yw: 0.8, f: 50, up: 0.2 }, // up in the stands
      // a tour: close on the goalie, down along the ice in front of him, out to the wing, up into the stands, back down the middle, and in on him again.
      // One smooth curve through these views (leg: seconds from one to the next), never stopping
      d: {
        leg: 2.2,
        tour: [
          { a: -0.55, r: 4.3, y: 1.55, f: 58, up: 0.3, aim: 1.25 },
          { a: 0.25, r: 7.2, y: 0.45, f: 62, up: 0.33, aim: 0.9 },
          { a: 0.95, r: 8.5, y: 1.7, f: 60, up: 0.31, aim: 0.9 },
          { a: 0.3, r: 16.5, y: 6.3, f: 50, up: 0.2, aim: 0.9 },
          { a: -0.5, r: 10.4, y: 2.3, f: 62, up: 0.31, aim: 0.9 },
        ],
      },
      e: { a0: 0.95, aw: 0.25, as: 0.1, r: 8.5, rw: 1, y: 1.6, yw: 0.4, f: 60, up: 0.31 }, // from the side, off the wing
    },
    HOME = HOMES[['a', 'b', 'c', 'e'].find((k) => link('cam-' + k)) || 'd']; // the tour is the opening screen's camera (the owner's choice); the others stay behind their words
  const tourAt = (T, k, i, f) => {
    // (a Catmull-Rom curve through the views, round and round)
    const n = T.length,
      p0 = T[(i + n - 1) % n][k],
      p1 = T[i][k],
      p2 = T[(i + 1) % n][k],
      p3 = T[(i + 2) % n][k];
    return 0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f * f * f);
  };
  function drift(z = gl.z, t = S.t) {
    const A = cam.aspect;
    if (HOME.tour) {
      const T_ = HOME.tour,
        u = (t / HOME.leg) % T_.length,
        i = Math.floor(u),
        f = u - i,
        a = tourAt(T_, 'a', i, f),
        r = tourAt(T_, 'r', i, f),
        y = Math.max(0.3, tourAt(T_, 'y', i, f)),
        up = tourAt(T_, 'up', i, f);
      cam.fov = tourAt(T_, 'f', i, f) - (A < 0.8 ? 0 : 14);
      cam.position.set(Math.sin(a) * r, y, z + Math.cos(a) * r);
      cam.rotation.set(-Math.atan2(y - tourAt(T_, 'aim', i, f), r) + (A < 0.8 ? up : up - 0.18), a, 0, 'YXZ');
      return;
    }
    const a = HOME.a0 + HOME.aw * Math.sin(t * HOME.as + 0.5),
      r = HOME.r + HOME.rw * Math.sin(t * 0.073 + 4.4),
      y = HOME.y + HOME.yw * Math.sin(t * 0.087 + 4);
    cam.fov = A < 0.8 ? HOME.f : HOME.f - 14;
    cam.position.set(Math.sin(a) * r, y, z + Math.cos(a) * r);
    cam.rotation.set(-Math.atan2(y - 0.9, r) + (A < 0.8 ? HOME.up : HOME.up - 0.18), a, 0, 'YXZ');
  }
  // From the opening screen the camera travels back up the ice and down into your own eyes at centre, and out again on the way home: no cut.
  // Between shots it whips back up the ice from beside the goalie the same way, in under half a second, with the next rush already going.
  // Only the picture travels: a rush is never held up for it.
  const cut = { k: 1, d: 0.8, t: -0, t0: -0, f: -0, z: -0, w: -0, live: false, p: V(), q: new T.Quaternion(), v: V(), p1: V(), q1: new T.Quaternion() };
  function travel() {
    const dt = S.dt || 0.0167,
      k = (cut.k = Math.min(1, cut.k + dt / cut.d)),
      e = cut.live ? 1 - (1 - k) ** 3 * (1 + 3 * k) : 1 - (1 - k) ** 4 * (1 + 4 * k), // away at once, a long soft landing, and no speed of its own at either end
      // (the way in from the opening screen sets off a little less sharply: its camera can be right down at the goalie, 20 m from your eyes)
      f = cam.fov;
    cut.p1.copy(cam.position);
    cut.q1.copy(cam.quaternion);
    if (cut.live) {
      // leaving the opening screen: measured from where the opening camera is, which coasts to a stop over the first moments (it tours the rink at some speed:
      // left running, its own motion showed in the way in as a lurch)
      drift(cut.z, cut.t0 + (1 - Math.exp(-cut.t * 6)) / 6);
      cut.t += dt;
      cut.p.copy(cam.position);
      cut.q.copy(cam.quaternion);
      cut.f = cam.fov;
    } else {
      // going home, or back to centre for the next shot: from where the camera stood, carried on for a moment by any speed it had
      cut.p.addScaledVector(cut.v, Math.exp(-cut.t * 6) * dt);
      cut.t += dt;
    }
    cam.position.lerpVectors(cut.p, cut.p1, e);
    cam.quaternion.slerpQuaternions(cut.q, cut.q1, e);
    cam.fov = mix(cut.f, f, e) + cut.w * 4 * k * (1 - k); // the whip back to centre opens the view a little on the way
  }
  function poseCam() {
    const ez = (k) => 1 - Math.exp(-(S.dt || 0.0167) * k);
    if (S.mode == 'play' && !S.user) drift();
    else if (S.mode == 'play') {
      const A = cam.aspect;
      cam.fov = S.kick * 7 + (A < 0.8 ? 81 : A < 1.3 ? 76 : 72);
      roll += (clamp(-S.vx * 0.012, -0.045, 0.045) + S.td * 0.05 * S.hand - roll) * ez(7.7);
      yaw += (clamp((gl.x * 0.3 + S.px * 0.4 - S.bx) * -0.16, -0.16, 0.16) - S.lat * 0.013 - yaw) * ez(5);
      const grind = S.br * smooth(0, 3, S.v),
        jit = grind * (0.0011 + S.hard * 0.0005),
        up_ = 4 * S.skid * (1 - S.skid) * (1 - S.br), // light on the feet for a moment while they swing round
        g_ = S.go * (1 - FPX.glide * 0.5 * (legs[0].w + legs[1].w)) * Math.max(S.kick, STR.drive * (1 - smooth(4.6, 8.2, S.v))),
        rw = FPX.reach * WK.r,
        calm = 1 - FPX.still * STL.roll * WK.g, // the head rides over the gliding leg, sinks as it loads and lifts as it pushes; the first hard strides move it as much as full speed does
        sway = Math.sin(stride + 0.35);
      cam.position.set(
        S.bx + S.hand * (S.cx + BK.cx * S.fc) + BK.ax * S.fs + sway * 0.045 * g_ + S.cv * 0.13 + rw * RCH.x + FPX.still * WK.hx + (Math.sin(S.t * 53) + Math.sin(S.t * 87 + 2) * 0.6) * jit,
        1.76 -
          S.td * 0.07 -
          Math.abs(S.cv) * 0.1 -
          S.br * (0.27 + S.hard * 0.04) -
          S.skid * 0.03 +
          up_ * 0.03 +
          Math.sin(S.t * 71 + 1) * jit +
          Math.sin(stride * 2 - 0.5) * 0.028 * g_ -
          S.fv * 0.03 -
          Math.abs(rw) * RCH.y +
          FPX.step * (stepUp() * STEP.up - stepSet() * STEP.dn) -
          CELS[celK].kn * smooth(0, 1, celUp()),
        S.bz + S.ln * 0.17 - S.fu * 0.06,
      );
      // head down over the puck when it's pulled in tight, so your hands never leave the picture
      const near__ = sp(S, 'dwn', S.phase == 'skate' ? smooth(-0.08, -0.5, S.pf) : 0, 9, S.dt || 0.0167);
      const live = S.phase != 'skate' && !(S.shot?.w > 0),
        foc = live ? sp(S, 'foc', 1, 14, S.dt || 0.0167) : ((S._foc = 0), (S.foc = 0)),
        F = S.eye;
      // on a goal look at the puck in the net; on a save split the view between the puck and the goalie
      // (once a goal has sunk in, he comes back into the picture beside it)
      const in_ = S.phase == 'goal' ? smooth(0.35, 1.3, S.t - S.end + 2.1) : 1,
        w = S.phase == 'save' || S.phase == 'miss' ? (gl.ks ? 0.76 : 0.5) : S.phase == 'goal' ? in_ * 0.4 : 0,
        fy = mix(S.py + 0.12, (S.phase == 'save' && A < 0.8 ? 1.36 : 1.08) - S.br * 0.45, w);
      let fx = S.px,
        fz = S.pz;
      if (w) {
        // lean toward a rebound, but never so far that the goalie leaves the picture
        const X = cam.position.x,
          Z = cam.position.z,
          gx = gl.x - X,
          gz = gl.z - Z,
          r = Math.hypot(gx, gz),
          g = Math.atan2(-gx, -gz);
        let d = Math.atan2(X - S.px, Z - S.pz) - g;
        d = Math.atan2(Math.sin(d), Math.cos(d));
        const half = Math.atan(Math.tan(cam.fov * 0.00873) * A),
          m = Math.max(0, half - Math.atan(0.62 / r)),
          y = g + mix(d, clamp(d * 0.62, -m, m), in_);
        fx = X - Math.sin(y) * r;
        fz = Z - Math.cos(y) * r;
      }
      if (!live || !F.set3) {
        F.x = fx;
        F.y = fy;
        F.z = fz;
        F._x = F._y = F._z = 0;
        F.set3 = true;
      } else {
        // the head turns with some weight: no snap when a save changes what there is to look at
        const e = S.dt || 0.0167,
          q = S.phase == 'shot' ? 42 : mix(24, 34, smooth(0.1, 0.5, S.t - S.end + 2.1)); // sharp on the flying puck, softer as the result changes what to look at
        sp(F, 'x', fx, q, e);
        sp(F, 'y', fy, q, e);
        sp(F, 'z', fz, q, e);
      }
      const dx = F.x - cam.position.x,
        dz = F.z - cam.position.z,
        ya = Math.atan2(-dx, -dz),
        up = Math.atan2(F.y - cam.position.y, Math.hypot(dx, dz)) - (A < 0.8 ? 0.05 : 0.04);
      let pi = up;
      S.ya = live ? ya : 0;
      // through the stop look down enough to see the feet and the snow, but never lose the goalie's mask off the top
      const gd = Math.hypot(gl.x - cam.position.x, gl.z - cam.position.z),
        dn = S.br * smooth(1.5, 2.8, gd), // right on top of him there is no room to look down
        low = Math.min(pi, Math.max(-0.56, Math.atan2(1.92 - dn * 0.3 - cam.position.y, gd) + 0.24 - dn * 0.14 - cam.fov * 0.00873));
      pi = mix(pi, low, 0.55 * S.skid + 0.35 * S.br);
      pi = Math.max(pi, mix(-0.56, -0.36, S.skid * (1 - S.br))); // head up again once the feet are still
      pi += CELS[celK].nd * smooth(0, 1, celUp()) - SAD.nd * sadUp();
      if (live) pi = sp(S, 'nod', pi, 38, S.dt || 0.0167);
      else ((S.nod = pi), (S._nod = 0));
      if (foc) cam.fov -= foc * (S.won ? 8 : 4) * smooth(0, 0.5, S.t - gl.st) * (1 - S.br);
      cam.rotation.set(
        mix((A < 0.8 ? -0.49 : -0.5) - 0.15 * near__ + S.fu * 0.035, pi + Math.sin(S.t * 64) * jit * 0.5, foc),
        mix(yaw + S.hand * (BK.yt * S.fd - BK.yl * S.fc) - BK.av * S.fs, ya, foc) + SAD.shake * sadUp() * Math.sin((S.t - S.end) * SAD.w),
        (roll * calm - S.cv * 0.19 * calm - S.tilt - sway * 0.017 * g_ + S.hand * (BK.rl * S.fc - BK.rt * S.fd)) * (1 - foc) + S.veer * S.ln * (0.1 + S.hard * 0.03),
        'YXZ',
      );
    } else {
      const [a, b] = S.orb,
        g = S.mode == 'goalie',
        c = g ? V(gl.x, 0.74, gl.z + 0.1) : V(S.bx + 0.04 * S.hand, 0.38, S.bz - 1.12),
        r = (g ? 2.95 : 2.15) * (cam.aspect < 0.8 ? (g ? 1.18 : 1.6) : 1);
      cam.fov = 45;
      const e = clamp(b, 0.03, 1.35);
      cam.position.set(c.x + Math.sin(a) * Math.cos(e) * r, c.y + Math.sin(e) * r, c.z + Math.cos(a) * Math.cos(e) * r);
      cam.lookAt(c);
    }
    if (cut.k < 1) travel();
    if (arc.a || S.cy) {
      // all of the above is on the table; now turn the head with it
      const { x, z } = cam.position;
      cam.position.set(outX(x, z), cam.position.y, outZ(x, z));
      cam.rotation.y += arc.a + S.cy;
    }
    cam.updateProjectionMatrix();
    legEnds();
    const gz = S.mode == 'goalie';
    // the shadow box moves in whole shadow-map texels, so the edges of shadows don't crawl as you skate
    const sx = S.bx * 0.5,
      sz = gz ? gl.z : S.bz - 2;
    const at = sun.target.position.set(outX(sx, sz), 0, outZ(sx, sz)),
      tx = 6 / 1024,
      ty = 10 / 2048;
    shade.position.set(at.x, 0, at.z);
    shade.rotation.y = arc.a;
    const hs = S.hand < 0 ? -1 : 1; // shadows fall with it (see aimLights)
    const sunM = (sunMs[hs] ??= new T.Matrix4().lookAt(V(-1.6 * hs, 8, 1.8), V(0, 0, 0), sun.up));
    const u = tv(0, 0, 0).setFromMatrixColumn(sunM, 0),
      w = tv(0, 0, 0).setFromMatrixColumn(sunM, 1),
      a = at.dot(u),
      b = at.dot(w);
    at.addScaledVector(u, Math.round(a / tx) * tx - a).addScaledVector(w, Math.round(b / ty) * ty - b);
    sun.position.copy(at).add(tv(-1.6 * hs, 8, 1.8));
  }
  await breathe();
  let ct = 0;
  await breathe();
  let q0 = {};
  try {
    q0 = JSON.parse(localStorage.getItem('dangle-q3') || '{}');
  } catch {}
  const Q = { dpr: Math.min(window.DANGLESAFE ? 1.25 : 9, devicePixelRatio || 1, (Date.now() - (q0.t || 0) < (ENG.qc ? 12096e5 : 864e5) && q0.d && Math.min(1.8, q0.d + (SLOW.l > 2 || (ENG.qc && q0.c) ? 0 : 0.25))) || (link('sharp2') ? 2 : 1.8)), refl: true, deep: false, floor: false, n: -45, sum: 0, base: 16.7, q: 0, e: 0, off: 0, gaps: [], half: 0, fast: 0, tap: -1e4, seen: 0, miss: 0, held: 0, full: 0, cut: false, back: false, was: 0, slow: 0, hi: 0, twice: false, bad: false }; // the first moments after loading don't count; a slow day is forgotten the next
  R.setPixelRatio(Q.dpr);
  await breathe();
  Q.top = Math.min(devicePixelRatio || 1, link('sharp2') ? 2 : 1.8);
  await breathe();
  Q.ceil = ENG.qc && Date.now() - (q0.t || 0) < 12096e5 ? q0.c || 0 : 0; // (where a step back up last failed on this device)
  const inRush = () => S.user && S.mode == 'play' && !S.wait && (S.phase == 'skate' || S.phase == 'shot'),
    // a new sharpness is put in at once outside a rush, else as soon as the rush is over (nothing is judged until then)
    qset = () => {
      if (ENG.qc && inRush()) return void ((Q.late = true), (Q.n = -1e6));
      Q.late = false;
      R.setPixelRatio(Q.dpr);
      size();
      Q.n = -6;
    },
    qnote = () => JSON.stringify(Q.ceil ? { d: Q.dpr, t: Date.now(), c: Q.ceil } : { d: Q.dpr, t: Date.now() });
  await breathe();
  Q.up = window.DANGLERISE ||= { ms: 0, n: 0, late: 0, wait: 8000, cut: -1e9, at: -1e9, hold: 0, fails: 0, go: false }; // (one phone, one judgement: both rinks share it)
  // And sharpness comes back in play too, slowly (the golf game's rules): 8 s of rushes with fewer than 8 in 100 frames late, at least 30 s after the last cut, and it goes up a quarter
  // the next time he waits for a tap (never in a rush: the change itself can cost a frame). Cut again within 20 s: the wait doubles, up to a minute; twice running, and it is left alone for 10 minutes.
  function rising(ms, late) {
    const u = Q.up;
    if (!S.user || S.mode != 'play' || S.wait) return;
    u.ms += ms;
    u.n++;
    if (late) u.late++;
    if (u.ms < u.wait) return;
    const now = performance.now();
    u.go = u.late < (ENG.qc ? 0.04 : 0.08) * u.n && Q.dpr < Q.top - 0.04 && now - u.cut > 3e4 && now > u.hold && !(ENG.qc && (now - u.at < 3e4 || (Q.ceil && Q.dpr > Q.ceil - 0.04)));
    u.ms = u.n = u.late = 0;
  }
  function rise() {
    Q.up.go = Q.cut = Q.deep = Q.floor = Q.twice = false;
    Q.up.at = performance.now();
    (Q.up.st ||= []).push(Q.dpr);
    Q.dpr = Math.min(Q.top, (ENG.qc && Q.ceil) || 9, Math.round((Q.dpr + 0.25) * 20) / 20);
    R.setPixelRatio(Q.dpr);
    size();
    Q.n = -20;
    try {
      if (Q.dpr > Q.top - 0.04) localStorage.removeItem('dangle-q3');
      else localStorage.setItem('dangle-q3', qnote());
    } catch {}
  }
  // If the phone falls behind, give up sharpness at once, even mid-play: one resize is felt far less than a stutter. Back up: rising().
  function pace(ms) {
    // Until the page has been touched for the first time the phone itself holds it to 30 a second (an embedded page nobody has touched yet: his reports show a steady 33 ms on
    // the opening screen however long he waits, and 60 the moment he taps). That says nothing about the picture, so nothing is judged before the first touch.
    if (!Q.met) return;
    if (Q.late && !inRush()) return qset();
    if (Q.up.go && S.wait) return rise();
    if (ms < 90 && performance.now() - Q.tap < 130) return; // an iPhone drops a frame or two as a thumb lands, however light the picture is: not the picture's fault, so it doesn't count
    if (ms > 120) return void (Q.n = Math.min(Q.n, -3)); // came back from another app, or a one-off hiccup (a longer grace already given stands)
    if (performance.now() < (window.DANGLEBUSY || 0)) return void (Q.n = Math.min(Q.n, -3)); // the browser is busy with something that is not the picture (programs for the first replay, music being unpacked)
    if (Q.n < 0) return void (Q.n = Math.min(0, Q.n + ms / 16.7)); // a grace is a stretch of time (counted in sixtieths): not twice as long on a phone that runs at half the pace, nor half as long on a fast screen
    Q.n++;
    if (Q.n == 1) Q.sum = Q.slow = Q.hi = 0;
    Q.sum += ms;
    Q.hi = Math.max(Q.hi, ms);
    // late by the beat of the screen itself: past 22 ms on one of 60, past 14 on one of 90, where 22 ms is a whole beat missed (a 120 one is drawn at 60 before it loses any sharpness)
    const quick = Q.q > 9 && Q.q < 15,
      late = ms > (quick ? 1.3 * Q.q : 22);
    if (late) Q.slow++;
    rising(ms, late);
    if (Q.n < 30) return;
    const a = Q.sum / Q.n;
    Q.n = 0;
    if (Q.slow < 2) Q.twice = false;
    // At 1.3 and about 60 a second the judge used to be content. On a screen that ticks faster than 60 (a 90 tablet making two frames in three) that is an
    // uneven picture, 11 ms then 22: there it goes on giving up sharpness, and only sharpness (reflections and shadows stay), as long as a quarter of the
    // frames are late. If a step down buys nothing it is taken back and not tried again (Q.floor).
    const deep = Q.dpr <= 1.3 && a < 20 && Q.q > 0 && Q.q < 14 && Q.slow >= 8 && !Q.floor;
    if (Q.slow < (quick ? 8 : 4) || (Q.dpr <= 1.3 && a < 20 && !deep)) return;
    // A handful of late frames in half a second may be one hiccup (letters, a change of screen): it has to happen again in the next half second. Where every third frame is late there is no doubt
    if (Q.slow < 10 && !Q.twice) return void (Q.twice = true);
    Q.twice = false;
    if (Q.deep && a > Q.was * 0.93) {
      Q.deep = false;
      Q.floor = true;
      Q.cut = false;
      Q.dpr = Q.full;
      qset();
      return;
    }
    if (Q.held && Math.abs(a - Q.held) < 0.06 * a && Q.hi < a * 1.35) return; // still the steady beat the phone itself keeps: nothing to give up for
    // (not on a device known to be slow: his tablet went back to 1 and forth to 0.8 on every visit and at every flip, 12% late frames at the one and 5% at the other. It starts and stays where it was good)
    if (Q.cut && SLOW.l < 3 && Math.abs(a - Q.was) < 0.06 * a && Q.hi < a * 1.35) {
      // the last cut changed nothing and the frames come evenly: the phone itself holds it at 30 or 45 (battery saver, or a 30 Hz screen). Less sharpness
      // won't help, so it goes back to what it was, and it's no reason to start the next visit with less
      Q.held = a;
      Q.cut = false;
      if (Q.back) return; // once a visit: a phone whose own pace changes from screen to screen must not see the picture go soft and sharp by turns
      Q.back = true;
      Q.dpr = Q.full;
      qset();
      try {
        localStorage.removeItem('dangle-q3');
      } catch {}
      return;
    }
    if (Q.refl && Q.dpr <= 1.3 && a > 21) {
      Q.refl = false;
      return;
    }
    // how low sharpness may go: 1 as a rule. On a screen faster than 60 a second that still cannot be held, down to 0.75 (the golf game's finding on the
    // same slow tablet: fewer pixels is what buys frame rate, by a wide margin; from 1 to 0.75 took its late frames from about 30% to under 10%)
    const low = Q.q > 0 && Q.q < 14 ? 0.75 : 1;
    if (Q.dpr <= low) return;
    Q.deep = Q.dpr <= 1.3;
    Q.cut = true;
    const u = Q.up,
      now = performance.now();
    if (now - u.at < 2e4) {
      u.wait = Math.min(6e4, u.wait * 2);
      if (++u.fails > 1) (u.hold = now + 6e5), (u.fails = 0);
    }
    u.cut = now;
    u.go = false;
    u.ms = u.n = u.late = 0;
    Q.was = a;
    Q.full = Q.dpr;
    Q.dpr = Math.max(low, Math.round(Math.min(Q.dpr - (ENG.qc && Q.slow >= 10 ? 0.4 : 0.2), Q.dpr * Math.sqrt(15 / a)) * 20) / 20);
    if (ENG.qc && u.st && u.st.length) {
      // a step back up did not hold: back to where it was before that step, no more steps up this visit, and that level is this device's ceiling from now on
      Q.dpr = Q.ceil = Math.max(low, Math.min(Q.full, u.st.pop()));
      u.hold = now + 36e5;
    }
    qset();
    if (!S.user) return; // only what happens in play counts for the next visit (which then tries a step sharper: a bad moment mustn't last)
    try {
      localStorage.setItem('dangle-q3', qnote());
    } catch {}
  }
  // Is this a slow device? Counted in rounds of 900 frames in play. Slow: more than 7 in 100 late; two such rounds running make the first step, one is enough for each after it.
  // A step has to prove itself (the golf game's rule: nobody should get a plainer picture for nothing): over the next two rounds a quarter fewer late frames than before it, and at least 4 in 100
  // fewer, or it is undone and passed over from then on, until all is back to normal. (Not the first: it only softens what a late frame looks like.)
  // Smooth: fewer than 2.5 in 100, at full sharpness; so many of those running (w) and it goes one step back up. If that does not hold, the next try takes twice as many.
  function slowly(ms) {
    const o = SLOW;
    if (!S.user || S.mode != 'play' || !Q.q || Q.n < 0 || ms > 120 || performance.now() - Q.tap < 130 || /\blite/.test(location.hash)) return;
    o.n++;
    if (ms > 1.5 * Math.max(Q.q, 2 * (Q.half || 0))) o.late++;
    if (o.n < 900) return;
    const late = o.late / o.n,
      was = o.l,
      say = (s) => window.DANGLE?.prof?.event(`savings: ${s} (${(late * 100).toFixed(1)}% late)`),
      free = (k, by) => {
        for (k += by; k > 0 && k < 5; k += by) if (!((o.x >> k) & 1)) return k;
        return by < 0 ? 0 : 5;
      };
    o.n = o.late = 0;
    if (o.has(3) == o.edge && o.has(4) == o.light) {
      // (otherwise something waits for the next time the game is opened, and till then there is nothing to judge)
      o.bad = late > 0.07 ? o.bad + 1 : 0;
      o.good = late < 0.025 && !Q.cut && Q.refl ? o.good + 1 : 0;
      let on = true;
      if (o.b) {
        // the last step is on trial
        o.a += late;
        o.an++;
        on = o.an > 1;
        if (on) {
          const a = o.a / o.an;
          if (Math.abs(Q.dpr - o.d) < 0.04 && (a > 0.75 * o.b || o.b - a < 0.04)) {
            o.x |= 1 << o.l;
            say(`step ${o.l} undone: ${(o.b * 100).toFixed(1)}% late before it, ${(a * 100).toFixed(1)}% with it`);
          }
          o.b = 0;
        }
      }
      if (on && o.bad >= (o.l ? 1 : 2)) {
        const k = free(o.l, 1);
        if (k < 5) {
          o.l = k;
          if (k > 1) Object.assign(o, { b: late, a: 0, an: 0, d: Q.dpr });
          if (o.up) o.w = Math.min(32, o.w * 2);
          o.up = 0;
        }
      } else if (on && o.good >= o.w && o.l > 0) {
        o.l = free(o.l, -1);
        o.up = 1;
        if (!o.l) o.x = 0;
      }
      if (o.l != was) {
        o.good = o.bad = 0;
        say(`step ${was} -> ${o.l}`);
      }
    }
    try {
      const { l, w, up, good, bad, x, b, a, an, d } = o;
      if (l || up || bad || localStorage.getItem('dangle-slow')) localStorage.setItem('dangle-slow', JSON.stringify({ l, w, up, good, bad, x, b, a, an, d }));
    } catch {}
  }
  // Screens tick at a fixed beat and a frame is on show for whole beats, so motion steps by whole beats too. The clock's own reading wobbles:
  // what it is ahead or behind is carried over, so a frame noted late and the next one early still move the same distance. The beat is measured, not assumed.
  const beat = (gap) => {
    const raw = clamp(gap / 1000 || 0.0167, 0.004, 0.05),
      L = Q.gaps;
    if (gap > 100) return (Q.e = 0), raw;
    L.push(gap);
    if (L.length > 40) {
      L.sort((a, b) => a - b);
      // the slowest beat that nearly every gap is a whole number of: a fast screen that misses now and then shows short gaps and long ones side by side
      const N = L.filter((g) => Math.abs(g - L[20]) < 2);
      Q.q =
        [16.6667, 11.1111, 8.3333, 6.9444].find((c) => {
          const E = L.map((g) => g - Math.max(1, Math.round(g / c)) * c).filter((e) => Math.abs(e) < 0.3 * c);
          return E.length > 36 && Math.abs(E.reduce((a, b) => a + b) / E.length) < 0.5;
        }) || N.reduce((a, b) => a + b) / N.length;
      if (Q.q < 9 && L[20] > 14) Q.q = 16.6667; // sixty with a burst of 120 in it (iPhones do that when the thumb lands): it is still a screen of 60
      L.length = Q.off = 0;
    }
    if (!Q.q) return raw;
    const k = Math.max(1, Math.floor((gap + Q.e) / Q.q + 0.4)),
      e = (Q.e + gap - k * Q.q) * 0.97;
    Q.e = e;
    // A 120 Hz screen this phone can only keep up with some of the time: steady 60 looks smoother than hopping between 120 and 60, so from then on it draws every other beat.
    if (Q.q < 8.5 && Q.n > 0 && !Q.half) {
      if (k > 1) Q.miss++;
      if (++Q.seen > 119) {
        if (Q.miss > 30 && Q.bad) {
          // (two seconds running, not one busy moment: there is no way back from this)
          Q.half = Q.q;
          Q.q = L.length = 0;
        }
        Q.bad = Q.miss > 30;
        Q.seen = Q.miss = 0;
      }
    }
    if (Math.abs(e) > 0.8 * Q.q) {
      Q.e = 0;
      if (++Q.off > 2) Q.q = L.length = 0; // the screen changed its beat: listen again
      return raw;
    }
    return clamp((k * Q.q) / 1000, 0.004, 0.05);
  };
  // plain painted surfaces of the building, joined into one so the phone draws them in a single go
  function merge(group, order) {
    const L = group.children.filter((o) => {
        const m = o.material;
        return o.isMesh && !o.isInstancedMesh && m.isMeshBasicMaterial && !m.map && !m.transparent && o.visible && o.renderOrder == order && m !== lampM && !o.children.length;
      }),
      P = [],
      C = [],
      I = [],
      v = V();
    if (L.length < 2) return;
    for (const o of L) {
      const g = o.geometry,
        p = g.attributes.position,
        c = o.material.vertexColors && g.attributes.color,
        k = o.material.color,
        b = P.length / 3;
      o.updateMatrix();
      for (let i = 0; i < p.count; i++) {
        v.fromBufferAttribute(p, i).applyMatrix4(o.matrix);
        P.push(v.x, v.y, v.z);
        C.push(k.r * (c ? c.getX(i) : 1), k.g * (c ? c.getY(i) : 1), k.b * (c ? c.getZ(i) : 1));
      }
      if (g.index) for (const i of g.index.array) I.push(i + b);
      else for (let i = 0; i < p.count; i++) I.push(i + b);
      group.remove(o);
    }
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.Float32BufferAttribute(P, 3));
    g.setAttribute('color', new T.Float32BufferAttribute(C, 3));
    g.setIndex(I);
    const m = new T.Mesh(g, new T.MeshBasicMaterial({ vertexColors: true, side: T.DoubleSide, forceSinglePass: true }));
    m.frustumCulled = false;
    m.renderOrder = order;
    group.add(m);
  }
  // The shadow and the reflection don't need every triangle: a lighter set over the same points, so whatever moves or folds still moves together.
  // Points closer than `c` metres, facing the same way, are gathered onto the one nearest their middle.
  function thin(g, c) {
    const p = g.attributes.position.array,
      n = g.attributes.normal.array,
      I = g.index.array,
      N = p.length / 3,
      J = g.attributes.aB?.array, // which part, on a jointed mesh
      M = new Map(),
      id = new Uint32Array(N),
      Q = [];
    for (let i = 0; i < N; i++) {
      const x = p[i * 3],
        y = p[i * 3 + 1],
        z = p[i * 3 + 2],
        a = n[i * 3],
        b = n[i * 3 + 1],
        d = n[i * 3 + 2],
        A = Math.abs(a),
        B = Math.abs(b),
        D = Math.abs(d),
        k =
          J && g.keep[i]
            ? -1 - i
            : (((J ? J[i] * 1024 : 0) + Math.floor(x / c) + 512) * 1048576 + (Math.floor(y / c) + 512) * 1024 + Math.floor(z / c) + 512) * 6 +
              (A >= B && A >= D ? (a < 0 ? 0 : 1) : B >= D ? (b < 0 ? 2 : 3) : d < 0 ? 4 : 5);
      let q = M.get(k);
      if (q === undefined) {
        M.set(k, (q = Q.length));
        Q.push([0, 0, 0, 0, 0, 1e9]);
      }
      id[i] = q;
      const o = Q[q];
      o[0] += x;
      o[1] += y;
      o[2] += z;
      o[3]++;
    }
    for (let i = 0; i < N; i++) {
      const o = Q[id[i]],
        e = Math.hypot(p[i * 3] - o[0] / o[3], p[i * 3 + 1] - o[1] / o[3], p[i * 3 + 2] - o[2] / o[3]);
      if (e < o[5]) {
        o[5] = e;
        o[4] = i;
      }
    }
    const L = [];
    for (let i = 0; i < I.length; i += 3) {
      const a = id[I[i]],
        b = id[I[i + 1]],
        d = id[I[i + 2]];
      if (a != b && b != d && a != d) L.push(Q[a][4], Q[b][4], Q[d][4]);
    }
    return new T.BufferAttribute(new Uint16Array(L), 1);
  }
  await breathe();
  const light = []; // [mesh, its geometry, the lighter one over the same points]
  function lighten() {
    const seen = new Map();
    world.traverse((o) => {
      const g = o.geometry;
      if (!o.isMesh || o.layers.mask == 1 << UNSEEN || !o.material.isMeshToonMaterial || !g.index || g.index.count < 7500 || g.attributes.position.count > 65535) return;
      let e = seen.get(g);
      if (!e) {
        e = new T.BufferGeometry();
        e.attributes = g.attributes;
        e.setIndex(thin(g, 0.017));
        e.boundingSphere = g.boundingSphere;
        e.drawRange = g.drawRange;
        seen.set(g, e);
      }
      let w = seen.get(e);
      if (!w) {
        w = new T.BufferGeometry();
        w.attributes = g.attributes;
        w.setIndex(thin(g, 0.035));
        w.boundingSphere = g.boundingSphere;
        w.drawRange = g.drawRange;
        seen.set(e, w);
      }
      light.push([o, g, w]);
      const all = g.index,
        few = o.parent === suit ? w.index : e.index;
      o.onBeforeShadow = () => (g.index = few);
      o.onAfterShadow = () => (g.index = all);
    });
  }
  // #lite1: the picture itself from lighter shapes too: fewer triangles over the same points, chosen so that form, colour and stripes stay put; most kept for your own gloves
  // and stick, fewer for him, fewest for the ink line round things, which only shows at an edge.
  async function slim() {
    if (!window.MESHOPT)
      await new Promise((ok) => {
        const e = document.createElement('script');
        e.src = 'lite.js';
        e.onload = e.onerror = ok;
        document.head.append(e);
      });
    const MO = window.MESHOPT;
    if (!MO || !MO.supported) return;
    await MO.ready;
    solidify(); // what the puck hits stays his full shape: nothing about saves or goals may change
    const seen = new Map(),
      mine = new Set(),
      all = [];
    rig.traverse((o) => mine.add(o));
    head.traverse((o) => (o.whole = true)); // his mask: a cage of thin bars has nothing to spare
    scene.traverse((o) => o.whole || all.push(o));
    for (const o of all) {
      const g = o.geometry;
      if (!o.isMesh || !g.index || g.index.count < 900 || !g.attributes.normal || o.material.transparent) continue;
      const hull = o.material.side == T.BackSide && o.material.isShaderMaterial;
      if (!o.isInstancedMesh && !hull && !o.material.isMeshToonMaterial) continue;
      const [part, err] = o.isInstancedMesh ? [0.26, 0.09] : mine.has(o) ? (hull ? [0.22, 0.015] : [0.42, 0.007]) : hull ? [0.16, 0.03] : [0.32, 0.014],
        k = g.uuid + part;
      let e = seen.get(k);
      if (!e) {
        const A = g.attributes,
          P = A.position,
          N = P.count,
          use = [['normal', 0.35], ...(hull ? [] : [['color', 1.6], ['uv', 1]])].filter(([n]) => A[n] && A[n].count == N),
          w = use.flatMap(([n, q]) => Array(Math.min(3, A[n].itemSize)).fill(q)),
          at = new Float32Array(N * w.length),
          ps = new Float32Array(N * 3);
        for (let i = 0; i < N; i++) {
          ps[i * 3] = P.getX(i);
          ps[i * 3 + 1] = P.getY(i);
          ps[i * 3 + 2] = P.getZ(i);
          let c = i * w.length;
          for (const [n] of use) for (let d = 0; d < Math.min(3, A[n].itemSize); d++) at[c++] = A[n].getComponent(i, d);
        }
        const H = g.hold || [], // his face and his cage stay as they are, and inside the mask no ink line is drawn
          ix = new Uint32Array(hull ? g.index.array.filter((a, i, I) => !(H[I[i - (i % 3)]] & 1)) : g.index.array),
          lock = g.hold ? Uint8Array.from(H, (h) => h == 1 || h == 2) : null,
          kept = lock ? ix.reduce((n, a) => n + lock[a], 0) : 0,
          [few] = MO.simplifyWithAttributes(ix, ps, 3, at, w.length, w, lock, Math.floor(((ix.length - kept) * part + kept) / 3) * 3, err);
        e = new T.BufferGeometry();
        for (const p in g) if (Object.hasOwn(g, p) && !Object.hasOwn(e, p)) e[p] = g[p]; // whatever the game has hung on it
        e.userData = g.userData;
        e.attributes = A;
        e.setIndex(new T.BufferAttribute(N > 65535 ? few : new Uint16Array(few), 1));
        if (!g.boundingSphere) g.computeBoundingSphere();
        e.boundingSphere = g.boundingSphere;
        e.boundingBox = g.boundingBox;
        e.drawRange = g.drawRange;
        seen.set(k, e);
        await new Promise((ok) => setTimeout(ok));
      }
      if (e.index.count > 60) o.geometry = e;
    }
    light.length = 0; // (the reflection's own light shapes are worked out again, from these)
    window.SLIMMED = true;
  }
  // The ice only shows a reflection within 8 m of the camera (rf in its shader), so only the part of the mirror picture that such ice can read is drawn: everything
  // below the line where the ice is 8 m deep in the picture. How many rows of the mirror that is, the few the blur reaches over included.
  const mirrorRows = () => {
    cam.updateMatrixWorld();
    const e = cam.matrixWorld.elements,
      p = cam.projectionMatrix.elements,
      D = 8;
    if (e[5] < 0.2) return MIR.height; // looking nearly straight up or down: no such line
    const y = (D * e[9] - e[13]) / e[5] + (Math.abs(e[1] / e[5]) * D) / p[0]; // its height in the camera's own space, at whichever edge of the picture it is higher
    return clamp(Math.ceil((((y * p[5]) / D + 1) / 2) * MIR.height) + 5, 0, MIR.height);
  };
  // Is he wholly above those rows? (He is from about 18 m on.) A box round him, stick and all, upside down as the mirror shows him.
  const MB = V();
  await breathe();
  const mirrorMisses = (rows) => {
    const least = ((rows + 2) / MIR.height) * 2 - 1,
      { x, z } = G.position,
      X = outX(x, z),
      Z = outZ(x, z);
    for (let i = 0; i < 8; i++) {
      MB.set(X + (i & 1 ? 2.2 : -2.2), i & 2 ? -2.8 : 0.1, Z + (i & 4 ? 2.2 : -2.2)).applyMatrix4(cam.matrixWorldInverse);
      if (MB.z > -0.3 || MB.applyMatrix4(cam.projectionMatrix).y < least) return false;
    }
    return true;
  };
  await breathe();
  const mirC = new T.Color('#7d9fc8'),
    inkC = new T.Color(INK),
    ownAll = [mitts, sleeves, G, suit],
    ownHands = [mitts, sleeves],
    ownWas = [false, false, false, false];
  await breathe();
  const far = [],
    farInk = ink.clone(), // his outline has a thickness of its own; fine work on him (laces, stitches) carries short normals and gets that share of the line
    casts = [];
  function draw() {
    if (!far.length) {
      for (const g of [G, suit])
        g.traverse((o) => {
          if (o.isMesh && (o.material === ink || o.at)) far.push(o);
          if (o.castShadow) casts.push(o);
        });
      solid(99, 0, 99); // sort his shape into patches now, not on the first shot
      {
        // (a list made beforehand, one number after the other as the step from the last; taken only if the shell is the one it was made for)
        const few = 'DDJOKw4vTBsaSVoLTWIHWWgFYTA4N0IJN0gFQUwDBgUELWoulwEMXlVgZwhkA18GXl1kBV02LmMKLCswAys0Ay8GLi0wAS04By82AlVkBV1oAx8yAy0ELi0yAy0ELi0yAy0CMC8yAS80ATEILCsuAQYDAgYtNDM+CTMGODc+BTcEOjk8ATkEODc8AzcGNjU8BTUEODc6ATc8ATkEODc6ATc8ATk+ATsEOjk8ATkCOjk8ATkCOjk8ATkCOjk8ATk+AQQDAiUGKikuAyk2ATM0BS0CNDM2ATMEMjE0ATE2ATMGMC8yAS80ATECMjE0ATECMjE0ATECMjE0ATECMjE0ATECMjE0ATECMgw3Nh0qKwICKCcqAScCKCcqAScCKCcqAScCKCcqAScCKCcqAScCKCcqAScCKCcqAScCKCcqAScCKCcqAScCKFmwAX0xAq4BR2FgHQIkIyYBIwIkIyYBIwIkIyYBIwIkIyYBIwIkIyYBIwIkdbQBBa0BArIBsQGEAS6xAQKCAYEBiAEFgQGKAQEGBQIhAiopLAEpAiopLAEpAiopLAEpAiopLAEpAiopTiMpI3JxdAFxAnJxdAFxAnJxdAFxAnJxdAFxJ5wBmwGeAQGbAX4gNQIgHyIBHwIgHyIBHwIgHyIBHwIgHyIBHyQBDAIDEQIaGRwBGQIaGRwBGQIaGRwBGQIaGRwBGQIaGRwBGQIaExwCHR4fAgQYEQIcGxoCGwIYFxwDFwIaGRwBGQIaGRwBGQIaGTIXGRlMS04BSwJMS04BSwJMSzoSSyAaERYCFxgVAQQSERYDEQIUExYBEwIUExYBExgBCzAdChQvBB4bAQQaGTofGQI4NzoBNwI4NzoBNwI4NzoBNwI4NxwcNwIaGRwBGR4BCgcTBiABEx4BGwIcGx4BGwIcGx4BGwgWFRgBFSIJChghDwIeHSABHQIeHSABHQIeHSABHQIeHSABHQIeHSABHQIeHSABHQIeHSABHQIeHSABHSIBAhccAAIFCgMBFSYCJwIkIygDIwImJSgBJQImJSgBJQImJSgBJQImJSgBJQImJSgBJQImJSgBJQImJSgBJQImJSgBJQYiISQBIQQgHyIBHyYDBAIFCgIFBAMBDAMGAAUBHy4CLwEwLzQDLwQwLzIBLwIwLzIBLwIwLzIBLwIwLzIBLwIwLzIBLwIwLzIBLwIwLzIBLwIwLzIBLwIwLzIBLwIwLzIBLwIwLzIBLwYsKy4BKwYoJyoBJywBBAMCHSQuUQEmJSoDJQQmJSgBJQImJSgBJQImJSgBJQImJSgBJQImJSgBJQImJSgBJQImJSgBJQImJSgBJQImJSgBJQImJSgBJQImJSgBJQImJSgBJQImJSgBJQImJSgBJSoBBAMCDAIJCC0wLzIBLwQuLTABLQIuLTABLQIuLTABLQIuLTABLQIuLTABLQIuLTABLQIuLTABLQIuLTABLQIuLTABLQIuLTABLQIuLTABLQIuLTABLQIuLTABLQIuLTABLQIuLTABLTIBBAMCDAIJDgMBBgIFBD1AP0IBPwo4NzoBNwI4NzoBNwI4NzoBNwI4NzoBNwI4NzoBNwI4NzoBNwI4NzoBNwI4NzoBNwI4NzoBNwI4NzoBNwI4NzoBNwI4NzwDNwI6OQI4NzwDNwI6OQI4NzwDNwI6OTwBBAMCNUQHOzwCPQo6OT4DOQY4NwI2NToDNQI4NwI2NQI0MzoFMwI4NwI2NTgBNQI2NQI0MzoFMwI4NwI2NQI0MzoFMwI4NwQ0MzgDMwQ0MzgDMwQ0MzgDMzoBBAMCMQguLTIDLQQuLTIDLQQuLTIDLTYDMQYwLzQDLwIyMQYsKzIFKzYDMQYwLwQsKzIFKwQuLTQFLQQwLzYFLzQCLwQuLQQqKTIHKQQuLQQqKTQJKQQwLzYFLwYwLwQsKzYJKwYwLzgHLwYyMQYsBgUELQgqKTwRKQoyMQYsKzoNKwowLwgoJzgPJzYCDiYBIyQnBAYgHyIBHwYcGx4BGwYYFxoBFwYUExYBExoDBAIFCgMBBgIFDRwBGRobAgIaGRwBGQIaGRwBGQIaGRwBGQIaGRwBGQYWFRgBFQYSERQBCRQOISIjAgISERQBEQISERQBEQISERQBEQISERQBEQISERQBEQISERQBCSITDRQOIQISERQBEQISERQBEQISERQBEQISERQBEQISERQBEQISERQBBAYBAw0UEwISERQBEQISERQBEQISERQBEQISERQBEQISERQBEQISERQBCRQBERITAgISERQBEQISERQBEQISERQBEQISERQBEQISERQBEQISERQBCRQBERITAgISERQBEQISERQBEQISERQBEQISERQBEQISERQBEQISERQBCRQOISIjAgISERQBEQISERQBEQISERQBEQISERQBEQISERQBEQISERQBCRIDDRQBEQISERQBEQISERQBEQISERQBEQISERQBEQISERQBEQISERQBnAESHSwKFyoOHzUeRENQC0NWBU9aA1UYQkFMCUFUB0sgNDM8BzMGNi86BTMMLi0yAy02AzEGMC80Ay8EMCVkbRpmbQikAT1hOAMzBjIxNAExNgEzBDIxNAExBDAvNAMvBDAvNAMvL2RjaANjbgVdaANjCGBfZANfaANjbgUnBDAvNAMvAjIxNAExAjIxNAExAjIxNAExNgEzBDIxNAExNgEzBDIxNAExBDAvNAMvBi4tMgMtNgMxBDIxNgMxBDIxNgMxBDIxOAUxBjIxOgcxPgMzBDg1mgGbAQICmAGVATw9AgI6OTwBOQI6OTwBOQI6OTwBOQI6OTwBOT4BOwQ6OTwBOT4BOwQ6OTwBOT4BOwQ6OTwBOT4BOwQ6OUQDP0AFOQRAPwY6KTdqaZgBLWmcAQNPMjMCAjAvMgEvAjAvMgEvAjAvMgEvAjAvMgEvAjAvMgEvAjAvMgEvAjAvMgEvAjAvNgUvBjAjLgWNAb4BJZcBPoABf4QBA38CggF/YmMCNC4rMDECAi4tMAEtAi4tMAEtAi4tMAEtAi4tMAEtAi4tMAEtAi4tMAEtBiopMAVzpAEhgQFkQDUmJwICJCMmASMCJCMmASMCJCMmASMqAyUGJBsiAQI/RkViG0UtkAGPAXYajwEyRENkH0MCYmFkAWECYmFGHGEoHh0gAR0CHh0gAR0CHh0gAR0CHh0gAR0EHBseARsgAQQDAhMcAxUeAxMeARsCHBseARsCHBseARsCHBseARsCHBseARsCHBsiBRsEHhMdNDMgHDs8Bw0cHQICGhkcARkCGhkcARkCGhkcARkGFhUaAwsbMjE0ATECMjE0ATECMjE0ATEeFhUYARUCFhUYARUCFhUYARUCFhUYARUEGBscAw0aARcCGBcaARcCGBc2HRcCNDM2ATMCNDM2ATMCNDM2ATMCNDM2ATMCNDM2ATMEMgQDMQYcARkCGhkcARkCGhkcARkeARoCCRciAR8kASECIiEkASECIiEkASECIiEkASECIiEkASECIiEkASECIiEkASECIiEkASECIiEkASECIiEoBSEEJA4JAQwCCxADAQYCBQQ1ODc6ATcKMC8yAS8CMC8yAS8CMC8yAS8CMC8yAS8CMC8yAS8CMC8yAS8CMC8yAS8CMC8yAS8CMC8yAS8CMC8yAS8GLCsuASsyAykMJiUqAyUGJCMmASMCJCMmASMCJCMmASMCJCMmASMCJCMmASMCJCMmASMCJCMmASMCJCMmASMCJCMmASMCJCMmASMCJCMmASMCJCMmASMCJCMmASMEIiEoBTIrJwQEKCcsAycCKiksASkCKiksASkCKiksASkCKiksASkCKiksASkCKiksASkCKiksASkCKiksASkCKiksASkCKiksASkCKiksASkCKiksASkCKiksASkGJiUoASUsAwQCBTQtASMEKikuAykCLCsuASsCLCsuASsCLCsuASsCLCsuASsCLCsuASsCLCsuASsCLCsuASsCLCsuASsCLCsuASsCLCsuASsCLCsuASsCLCsuASsCLCsuASsCLCsuASsGKCcqAScuAwQCBQoDASUEMjE4BTECNjUCNDM4AzMCNjUCNDM4AzMCNjUCNDM2ATMCNDM2ATMCNDM2ATMCNDM2ATMCNDM2ATMCNDM2ATMCNDM2ATMCNDM2ATMCNDM2ATMCNDM2ATMGMC8yAS8ELi0wAS00AwQCBQoCBQQDAQwDAUA9BDUGOjlABTkEPDtAAzsEPDtAAzsCPj1CAz0CQD8CPj1CAz0CQD8CPj0CPDtCBTsCQD8CPj1CAz0CQD8CPj0CPDtCBTsCQD8GOjk+AzkGODdABzc+AgQCBQQDAS8GNjU+BzUEOjk+AzkEOjkENjU8BTUEODc+BTcGODc8AzcEODc+BTcGODc8AzcEODcIMC86CS8GNC8ILCs2CSsEMjE6BzEGNDMGLi02By0EMjE4BTEGMjEELi04CS0KLi00BSk+CTMKNDMILCs8DysINDMGLi0+Dy0KNDMGLi00BTQCBQQDAiUqAScsASkEKCcqAScGJCMmASMGIB8iAR8GHBseARsKFAQDEwQGEA8SAQ8CEA8SAQ8CEA8SAQ8CEA8SAQ8CEA8SAQ8CEA8SAQ8EDgQDDQICEA8SAQ8CEA8SAQ8CEA8SAQ8CEA8SAQ8CEA8SAQ8CEA8SAQ8EDhQTDQICEA8SAQ8CEA8SAQ8CEA8SAQ8CEA8SAQ8CEA8SAQ8CEA8SAQ8UARQTAg0CEA8SAQ8CEA8SAQ8CEA8SAQ8CEA8SAQ8CEA8SAQ8CEA8SAQ8UAQQDAg0CEA8SAQ8CEA8SAQ8CEA8SAQ8CEA8SAQ8CEA8SAQ8CEA8SAQ8EDgQDDQICEA8SAQ8CEA8SAQ8CEA8SAQ8CEA8SAQ8CEA8SAQ8CEA8SAQ8EDgQDDQICEA8SAQ8CEA8SAQ8CEA8SAQ8CEA8SAQ8CEA8SAQ8CEA8SAQ8EDhQTDQICEA8SAQ8CEA8SAQ8CEA8SAQ8CEA8SAQ8CEA8SAQ8CEA8SAQ8UAQQDAg==',
          was = [6996, 1456];
        G.traverse((o) => {
          const g = o.geometry;
          if (!o.isMesh || !g.index || g.index.count != was[0] || g.attributes.position.count != was[1]) return;
          const b = atob(few),
            I = [];
          for (let i = 0, v = 0; i < b.length; ) {
            let n = 0,
              k = 0,
              c;
            do (c = b.charCodeAt(i++)), (n |= (c & 127) << (7 * k++));
            while (c > 127);
            I.push((v += (n >> 1) ^ -(n & 1)));
          }
          g.setIndex(new T.BufferAttribute(new Uint16Array(I), 1));
        });
      }
      farInk.vertexShader = ink.vertexShader.replace('void main(){', 'void main(){float fine=min(1.,length(normal)*1.03);').replace('clamp(-m.z*k,.0016,.022)', 'clamp(-m.z*k,.0016,.022)*fine');
      for (const o of far) o.material = o.at ? bony(farInk, o.at) : farInk;
      merge(stands, 6);
      merge(world, 0);
      // the building doesn't move, so its placement is worked out once
      for (const o of world.children)
        if (![sim, glow].includes(o))
          o.traverse((c) => {
            c.updateMatrix();
            c.matrixAutoUpdate = false;
          });
      bottle.matrixAutoUpdate = true; // the one thing on the net that can leave it
    }
    {
      const d0 = S.mode == 'play' ? S.bz - gl.z : 0,
        d = cut.k < 1 ? Math.min(d0, Math.hypot(cam.position.x, cam.position.z - gl.z)) : d0, // while the camera travels, his fine lines go by where it is
        v = d0 < 9; // before that his shadow falls outside the box
      farInk.uniforms.k.value = ink.uniforms.k.value * smooth(20, 11, d); // the line thickens as you close in, it doesn't switch on
      for (let i = 0; i < far.length; i++) far[i].visible = d < 20;
      for (let i = 0; i < casts.length; i++) casts[i].castShadow = v;
    }
    rig.visible = lower.visible = puck.visible = S.mode != 'play' || S.user; // no skater on the opening screen
    skidM.visible = S.mode == 'play' && S.sk0 > 0;
    if (skidM.visible) {
      // from where the blades bit to where they are now, deepening as the weight comes down
      const p = legs[0].a.position,
        q = legs[1].a.position,
        x1 = (p.x + q.x) / 2,
        z1 = (p.z + q.z) / 2,
        m = S.mark;
      const l = Math.hypot(m[0] - x1, m[1] - z1);
      skidM.position.set((m[0] + x1) / 2, 0.004, (m[1] + z1) / 2);
      skidM.rotation.y = Math.atan2(m[0] - x1, m[1] - z1);
      skidM.scale.set(0.4, 1, l + 0.3);
      skidM.material.map.repeat.y = (l + 0.3) / 3.4; // the scratches stay where they were cut
      skidM.material.opacity = smooth(0.02, 0.6, l);
      if (FPX.stop > 0.5) bands();
      const g = skidG[FPX.stop > 0.5 ? 1 : 0];
      if (skidM.geometry !== g) ((skidM.geometry = g), (skidM.frustumCulled = g === skidG[0]));
    }
    if ((crumb.visible = S.mode == 'play')) {
      const v = (S._bx || 0) + S.lat,
        w = -Math.sqrt(Math.max(0, S.v * S.v - S.lat * S.lat));
      crumb.material.uniforms.v.value.set(outX(v, w), outZ(v, w), 0);
    }
    bank.visible = skidM.visible;
    if (bank.visible) {
      // shavings pile up ahead of the front blade while it scrapes
      const { a } = legs[S.veer > 0 ? 0 : 1],
        k = smooth(0.3, 1, (S.sk0 - S.bz) / S.stopD);
      bank.position.set(a.position.x - Math.sin(S.hd) * 0.1, 0.004, a.position.z - Math.cos(S.hd) * 0.1);
      bank.rotation.y = a.rotation.y + 1.5708;
      bank.scale.set(0.28 + k * 0.28, 0.001 + k * 0.07, 0.06 + k * 0.17);
      bank.material.opacity = smooth(0, 0.35, k);
    }
    for (let i = 0; i < plumes.length; i++) {
      const m = plumes[i],
        { a } = legs[i],
        k = clamp(S.dc * 0.75 + 0.1, 0, 1) * smooth(0.25, 0.8, S.br) * smooth(0.1, 4.5, S.v) * ((i == 0) == S.veer > 0 ? 1 : 0.36), // the back foot's snow runs into the front boot
        u = m.material.uniforms,
        grow = FPX.stop && S.sk0 > 0 ? (S.sk0 - S.bz) / S.stopD : 0,
        k2 = grow ? mix(k, clamp(S.dc * 0.75 + 0.1, 0, 1) * smooth(0.25, 0.8, S.br) * smooth(0.1, 3, S.v) * ((i == 0) == S.veer > 0 ? mix(0.12, 1.15, smooth(0.25, 0.8, grow)) : 0.5 * smooth(0.5, 0.9, grow)), FPX.stop) : k;
      if (!(m.visible = S.mode == 'play' && S.sk0 > 0 && k2 > 0.02)) continue;
      m.position.set(a.position.x - Math.sin(S.hd) * 0.05, 0.005, a.position.z - Math.cos(S.hd) * 0.05);
      m.rotation.y = S.hd;
      u.k.value = k2;
      u.uF.value = FPX.spray;
      u.t.value = (S.sk0 - S.bz) * 2.6 + S.t * 3;
    }
    gkBack();
    poseGoalie(S.t);
    pocket();
    gkShow(S.t);
    drawTrail();
    trM.visible = S.mode == 'play' && S.user;
    // the goal light comes up, holds steady and fades: nothing near the net blinks
    const f = S.lamp > 0 ? smooth(0, 0.35, (1 - S.lamp) / 0.45) * smooth(0, 0.55, S.lamp) : 0;
    lampM.color.copy(lampOff).lerp(lampOn, f);
    // The band of light. Its colour is the last thing that happened: warm white before your first shot, red after a goal, blue after a save or a miss.
    // It glows while you skate up to the puck, and once the blade is on the puck it fades to almost nothing within half a second (the band a dull strip, no
    // glow on the glass) so nothing pulls the eye from the play. A goal brings it up red, swelling four times; a save brings it up blue, swelling twice.
    // All of it eases: never off and on, never a blink.
    const ledD = S.dt || 0.016;
    if (S.phase != ledPh) {
      if (S.user && (S.phase == 'goal' || S.phase == 'save' || S.phase == 'miss')) ledNew = false;
      if (S.user && S.phase == 'goal' && S.won) ledTo.copy(ledRed);
      else if (S.user && (S.phase == 'save' || S.phase == 'miss')) {
        ledTo.copy(ledBlue);
        ledSv = 1;
      }
      ledPh = S.phase;
    }
    ledSv = Math.max(0, ledSv - ledD / 1.7);
    ledRest.lerp(ledTo, Math.min(1, ledD * 5));
    const ledR = S.user && S.mode == 'play' && (S.phase == 'skate' || S.phase == 'shot'),
      ledUp = ledR && S.pre > 0, // skating up to the puck
      ledS = ledSv > 0 ? (0.5 - 0.5 * Math.cos(6.2832 * 2 * (1 - ledSv))) * Math.sqrt(ledSv) : 0,
      ledP = 1 - 0.62 * f * (0.5 + 0.5 * Math.cos(6.2832 * 4 * (1 - S.lamp)));
    // (on your first shot there is no result to show yet, so the band stays down the whole way in)
    const ledQ = ledR && (!ledUp || ledNew);
    ledIn += ((ledQ ? 1 : 0) - ledIn) * Math.min(1, ledD * (ledQ ? 7 : 4));
    if (ledNew && S.mode == 'play') ledIn = 1; // at once, not eased: no fading glow as the first rush sets off
    ledM.color.copy(ledRest).lerp(lampOn, f).multiplyScalar(ledP * (mix(ledUp && !ledNew ? 1.4 : 1, ledNew ? 0.14 : 0.26, ledIn) * (1 - f) + f + 0.35 * ledS));
    ledG.color.copy(ledRest).lerp(lampOn, f).multiplyScalar(ledP * (mix(ledUp && !ledNew ? 1.6 : 0.8, 0, ledIn) * (1 - f) + 1.2 * f + 1.1 * ledS));
    ledX -= ledD * (0.22 + 0.7 * f + 0.4 * ledS + (ledUp ? 0.4 : 0));
    ledT.offset.x = ledH.offset.x = ledX - Math.floor(ledX);
    glow.material.opacity = f * 0.6;
    tracer(S.dt || 0.016);
    lights(S.t, f * 0.55, S.lamp > 0 ? (1 - S.lamp) / 0.45 : -1);
    LU.uNear.value = 1 - smooth(5, 19, Math.hypot(cam.position.x, cam.position.z));
    aimLights();
    board.lean();
    board.show(S.goals, Math.max(0, S.shots - S.goals - (S.user && S.phase == 'shot' ? 1 : 0)), tally); // goals, and your shots that did not go in ("no goals/saves counter": it used to show shots); a shot still in the air is not counted yet
    board.slide(!S.user ? 0 : S.phase == 'goal' && S.won ? 1 : S.phase == 'save' ? 2 : S.phase == 'miss' ? 3 : 0);
    cheer(S.t, S.cheer);
    if (!Q.refl && iceU.uR.value) iceU.uR.value = Math.max(0, iceU.uR.value - (S.dt || 0.016) * 1.5); // given up: it fades off the ice, it doesn't blink off
    paintF = f;
    paint();
  }
  let paintF = 0;
  function paint() {
    const rows = iceU.uR.value ? mirrorRows() : 0;
    if (rows) {
      R.info.render.frame++; // the shadow pass marks skinned meshes as current; without this the reflection lags a frame
      MIR.scissorTest = false;
      R.setRenderTarget(MIR);
      R.setClearColor(mirC);
      R.clear(); // all of it: wiping a whole picture is the one thing cheaper than wiping part of it
      MIR.scissorTest = true;
      MIR.scissor.set(0, 0, MIR.width, rows);
      R.setRenderTarget(MIR);
      if (!light.length) lighten();
      for (let i = 0; i < light.length; i++) light[i][0].geometry = light[i][2];
      world.scale.y = -1;
      ice.visible =
        shade.visible =
        trM.visible =
        snowM.visible =
        crowd.visible =
        stands.visible =
        glow.visible =
        TR.visible =
        halo.visible =
        skidM.visible =
        bank.visible =
        crumb.visible =
          false;
      if (RP.far) RP.far.visible = false;
      const own = mirrorMisses(rows) ? ownAll : ownHands;
      for (let i = 0; i < own.length; i++) {
        ownWas[i] = own[i].visible;
        own[i].visible = false; // your own gloves always cover their reflection
      }
      const rest = LITE[2] || SLOW.ice ? [...world.children.filter((o) => o !== sim && o !== net), rig, lower].filter((o) => o.visible) : 0; // #lite2: only him, the net and the puck
      if (rest) for (const o of rest) o.visible = false;
      cam.layers.disable(1);
      R.render(scene, cam);
      if (rest) for (const o of rest) o.visible = true;
      for (let i = 0; i < light.length; i++) light[i][0].geometry = light[i][1];
      for (let i = 0; i < own.length; i++) own[i].visible = ownWas[i];
      R.setRenderTarget(null);
      skidM.visible = bank.visible = S.mode == 'play' && S.sk0 > 0;
      crumb.visible = S.mode == 'play';
    }
    wipe = inkC; // (as soon as the shadows are drawn: see the renderer)
    cam.layers.enable(1);
    world.scale.y = 1;
    ice.visible = shade.visible = snowM.visible = crowd.visible = stands.visible = true;
    if (RP.far) RP.far.visible = RP.on;
    glow.visible = paintF > 0;
    TR.visible = TR.material.opacity > 0;
    halo.visible = halo.material.opacity > 0;
    trM.visible = S.mode == 'play' && S.user && !RP.on;
    if (RP.on) snowM.visible = skidM.visible = bank.visible = crumb.visible = false;
    R.shadowMap.needsUpdate = true;
    R.render(scene, cam);
  }

  // ---------- replays ----------
  // While you come in and shoot, where everything of his, the puck and the net stands is noted frame by frame (numbers only). Once it is over, that is shown again, slower, from another
  // place; of you only the legs, the stick and the gloves are ever in the picture (there is no more of you than that). It lies over the wait for the next shot: a tap is the same tap as ever, and cuts it short.
  const RP = { on: false, K: 320, last: -1, ph: '', n: 0, clock: 0, hit: -1, off: -1, kind: '', L: null, wait: 0, ran: 0, count: 0, cam: V(), look: V() };
  const netKid = (o) => { for (let p = o; p; p = p.parent) if (p === net) return true; return false; };
  function rpList() {
    const L = [],
      A = [],
      X = [], // (placed by hand: their whole matrix is kept)
      J = [], // (his pads, gloves and arms are one shape each, moved by numbers of their own)
      had = new Set(),
      not = new Set([sleeves, crowd, stands, cam, halo, TR, trM, snowM, skidM, bank, crumb, ...plumes]),
      walk = (o, own) => {
        if (not.has(o)) return;
        const mine = own || o === net || o === G || o === suit || o === rig || o === lower;
        if (o.matrixAutoUpdate) L.push(o);
        else if (mine && o !== net && !netKid(o)) X.push(o);
        if (o.pose) J.push(o);
        if (mine && o.geometry)
          for (const n of ['position', 'normal']) {
            const a = o.geometry.attributes[n];
            if (a && a.isBufferAttribute && !had.has(a) && a.array instanceof Float32Array) had.add(a), A.push({ a, v: a.version, s: [], at: new Int16Array(RP.K).fill(-1), was: null });
          }
        for (const c of o.children) walk(c, mine);
      };
    walk(scene, false);
    RP.L = L;
    RP.J = J;
    RP.X = X;
    RP.E = new Float32Array(RP.K * X.length * 16);
    RP.A = A;
    RP.D = new Float32Array(RP.K * L.length * 10);
    RP.B = new Uint8Array(RP.K * L.length);
    RP.T = new Float64Array(RP.K);
    RP.M = new Float32Array(RP.K);
    RP.F = new Float32Array(RP.K);
    RP.now = { x: new Float32Array(X.length * 16), d: new Float32Array(L.length * 10), b: new Uint8Array(L.length) };
  }
  const rpKeep = (D, B, o0, b0) => {
    for (let i = 0, k = o0; i < RP.L.length; i++, k += 10) {
      const { position: p, quaternion: q, scale: s, visible } = RP.L[i];
      D[k] = p.x; D[k + 1] = p.y; D[k + 2] = p.z;
      D[k + 3] = q.x; D[k + 4] = q.y; D[k + 5] = q.z; D[k + 6] = q.w;
      D[k + 7] = s.x; D[k + 8] = s.y; D[k + 9] = s.z;
      B[b0 + i] = visible ? 1 : 0;
    }
  };
  const rpKeepX = (E, o0) => {
    for (let i = 0; i < RP.X.length; i++) RP.X[i].matrix.toArray(E, o0 + i * 16);
  };
  // what was heard in the rush, and when: the replay gives it back at its own pace (each look from the side brings back what belongs to it)
  const HEARD = [];
  host.heard = (n, a, w) => {
    if (!S.user || RP.on || n == 'go') return;
    HEARD.push({ t: RP.clock + (n == 'shot' || n == 'back' ? w || 0 : 0), n, a: a || 0 });
    if (HEARD.length > 90) HEARD.shift();
  };
  function rpHear(a, b, v) {
    const f = window.DANGLE?.rps;
    if (!f) return;
    f('pace', v);
    for (const e of HEARD) if (e.t > a && e.t <= b) f('ev', v, e);
    if (RP.hit > a && RP.hit <= b) f('hit', v, RP.kind);
  }
  function rpNote(dt) {
    RP.clock += dt;
    if (RP.no) return; // (a device that showed it cannot do it: see rpFrame)
    if (trying || !S.user || S.mode != 'play' || S.wait || S.bz - gl.z > 27 || (RP.hit >= 0 && RP.clock - RP.hit > 0.95)) return;
    if (!RP.L) rpList();
    // some 60 looks a second are kept, whatever the screen does (one that draws 120 filled the store in two seconds, and the dangles before that were gone); always the ones where something begins
    if (RP.n && RP.clock - RP.last < 0.0125 && S.phase == RP.ph) return;
    RP.last = RP.clock;
    RP.ph = S.phase;
    const i = RP.n % RP.K,
      N = RP.L.length;
    rpKeep(RP.D, RP.B, i * N * 10, i * N);
    rpKeepX(RP.E, i * RP.X.length * 16);
    for (const e of RP.A) {
      if (e.a.version != e.v || !e.was) {
        // (this shape has changed since the last look: a copy of it, into a slot of its own)
        e.v = e.a.version;
        if (i || e.v0 !== e.v || !e.s[0]) (e.s[i] ||= new Float32Array(e.a.array.length)).set(e.a.array);
        if (!i) e.v0 = e.v;
        e.at[i] = i;
        e.was = true;
      } else e.at[i] = RP.n ? e.at[(RP.n - 1) % RP.K] : -1;
    }
    RP.T[i] = RP.clock;
    RP.M[i] = S.lamp;
    RP.F[i] = S.fk > 0 ? FAKE - S.fk + 1.001 + Math.round(clamp(S.fa || 0, -1, 1)) + (gl.bite > 0 ? 3 : 0) : 0; // (a fake shot: how far into it, and the side it is thrown at, 3 more once the goalie goes for it; 0: none)
    RP.n++;
    if (RP.off < 0 && S.phase == 'shot' && S.shot && !(S.shot.w > 0)) RP.off = RP.clock;
    // as the shot goes: how late he is on it, and is it going where a move has left him open? (RP.sf: the rush this was noted for)
    if (S.phase == 'shot' && RP.hit < 0 && !RP.sf) { RP.sf = 1; RP.sl = gl.late; RP.so = gl.bite > 0 && gl.dir * gl.sx < 0; }
    else if (S.phase == 'skate') RP.sf = 0;
    if (RP.hit < 0 && (S.phase == 'goal' || S.phase == 'save' || S.phase == 'miss')) {
      RP.hit = RP.clock;
      RP.kind = S.phase;
      RP.side = Math.sign(outX(S.px, S.pz)) || 1;
      // one of the best saves: beaten on paper (late on a shot that was placed, or sold the other way), and he still got across to it
      const far = Math.abs(S.px - gl.x);
      RP.best = S.phase == 'save' && !!RP.sf && ((RP.sl > 0.6 && (far > 0.4 || (gl.caught && far > 0.25))) || (RP.so && far > 0.6));
    }
  }
  const rpJoin = () => {
    for (const o of [G, suit, rig, lower]) o.updateMatrixWorld(true);
    for (const o of RP.J) o.pose();
  };
  const rpSame = (a, b) => { for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return false; return true; };
  const rpQ = [new T.Quaternion(), new T.Quaternion()];
  function rpShow(t) {
    const first = Math.max(0, RP.n - RP.K);
    let j = first;
    while (j < RP.n - 2 && RP.T[(j + 1) % RP.K] <= t) j++;
    const a = j % RP.K,
      b = (j + 1) % RP.K,
      u = clamp((t - RP.T[a]) / Math.max(1e-4, RP.T[b] - RP.T[a]), 0, 1),
      N = RP.L.length,
      D = RP.D;
    for (let i = 0, k = a * N * 10, l = b * N * 10; i < N; i++, k += 10, l += 10) {
      const o = RP.L[i];
      o.position.set(mix(D[k], D[l], u), mix(D[k + 1], D[l + 1], u), mix(D[k + 2], D[l + 2], u));
      o.quaternion.copy(rpQ[0].set(D[k + 3], D[k + 4], D[k + 5], D[k + 6]).slerp(rpQ[1].set(D[l + 3], D[l + 4], D[l + 5], D[l + 6]), u));
      o.scale.set(mix(D[k + 7], D[l + 7], u), mix(D[k + 8], D[l + 8], u), mix(D[k + 9], D[l + 9], u));
      o.visible = !!RP.B[a * N + i];
    }
    {
      const n = RP.X.length * 16,
        E = RP.E;
      for (let i = 0; i < RP.X.length; i++) {
        const m = RP.X[i].matrix.elements;
        for (let k = 0, p = a * n + i * 16, q = b * n + i * 16; k < 16; k++, p++, q++) m[k] = E[p] + (E[q] - E[p]) * u;
        RP.X[i].matrixWorldNeedsUpdate = true;
      }
    }
    rpJoin();
    for (const e of RP.A) {
      const p = e.s[e.at[a]],
        q = e.s[e.at[b]] || p;
      if (!p || (p === q && e.last === p)) continue;
      const r = e.a.array;
      if (p === q && rpSame(r, p)) { e.last = p; continue; }
      if (p === q) r.set(p);
      else for (let i = 0; i < r.length; i++) r[i] = p[i] + (q[i] - p[i]) * u;
      e.last = p === q ? p : null;
      e.a.needsUpdate = true;
    }
    return mix(RP.M[a], RP.M[b], u);
  }
  // the rest of him: made at the first replay, set after everything else has been put in its place (body.js)
  // ---- made ready ahead. What a replay needs besides the game (the man, the other half of the building, their paints, pictures and shapes) used to be made when the first replay began: 7 MB and up to ten shader programs in
  // one picture. It is one job now, in steps of a few thousandths of a second: rpWork does as many as fit in the time it is given. It runs while the opening screen stands (also for the rink behind it), and what is
  // still missing is made up in the wait after a shot, before the replay (rpFrame); the replay comes when it is done. A step that gives 1 ends the turn: the next one needs a picture in between, or is long by itself.
  const rpAll = (g) => {
    let r;
    while (!(r = g.next()).done);
    return r.value;
  };
  const rpMake = () => (RP.body ||= window.DANGLEBODYBY ? rpAll((RP.manJob ||= DANGLEBODYBY(T, 'modern', rpKit()))) : DANGLEBODY(T, 'modern', rpKit()));
  const rpKit = () => ({ lit, ink, legInk, LU, jersey, canvasTex: rpTex, col: { INK, RED, DKRED, CREAM, GOLD, PANT } });
  // a painted picture that goes over to the graphics side in strips of half a megabyte: an empty one of its size first, then it is painted, then strip after strip, the smaller copies of it last
  function rpTex(w, h, f) {
    const t = new T.FramebufferTexture(w, h);
    t.minFilter = T.LinearMipmapLinearFilter;
    t.magFilter = T.LinearFilter;
    t.colorSpace = T.SRGBColorSpace;
    t.anisotropy = Math.min(8, R.capabilities.getMaxAnisotropy());
    (RP.texJobs ||= []).push(
      (function* () {
        const a = document.createElement('canvas'),
          b = document.createElement('canvas'),
          n = Math.max(1, Math.round((w * h) / 131072)),
          q = h / n,
          at = new T.Vector2();
        a.width = b.width = w;
        a.height = h;
        b.height = q;
        f(a.getContext('2d', { willReadFrequently: true }), w, h);
        yield 1;
        const x = b.getContext('2d', { willReadFrequently: true }),
          s = new T.Texture(b);
        x.globalCompositeOperation = 'copy';
        for (let i = 0; i < n; i++) {
          x.drawImage(a, 0, h - (i + 1) * q, w, q, 0, 0, w, q);
          t.generateMipmaps = i == n - 1;
          R.copyTextureToTexture(at.set(0, i * q), s, t);
          t.generateMipmaps = false;
          yield 1;
        }
        a.width = a.height = b.width = b.height = 0;
      })(),
    );
    return t;
  }
  // a paint's program: asked for now, looked at again until the browser says it is there (where it can say so; else it is there at once)
  function* rpProg(o, to = null) {
    const m = o.material,
      two = m.transparent && m.side === T.DoubleSide && !m.forceSinglePass; // (a clear paint seen from both sides is two programs: one after the other, too)
    for (const side of two ? [T.BackSide, T.FrontSide] : [m.side]) {
      const was = R.getRenderTarget();
      if (two) (m.side = side), (m.needsUpdate = true);
      R.setRenderTarget(to);
      R.compile(o, cam, scene);
      window.DANGLEBUSY = performance.now() + 1000; // (the pace judge: a program being made is not the picture's fault)
      R.setRenderTarget(was);
      if (two) (m.side = T.DoubleSide), (m.needsUpdate = true);
      yield 1;
      const t = performance.now();
      while (performance.now() - t < 4000 && R.properties.get(m).currentProgram?.isReady?.() === false) yield 1;
    }
  }
  // Drawn once where nobody sees it, a kilometre under the ice, in an ordinary picture: its points are handed over (at most about a megabyte at a time) and the graphics side has met paint and shape together.
  // Behind the other rink nothing is drawn: there it is a picture of its own with nothing else in it, on the eight dots this rink has left.
  function* rpOnce(L) {
    const had = (RP.had ||= new WeakSet()),
      show = function* (o, g, m) {
        const q = o.isPoints ? new T.Points(g, m) : new T.Mesh(g, m);
        q.position.y = -1000;
        q.frustumCulled = false;
        q.receiveShadow = o.receiveShadow;
        q.castShadow = g === o.geometry && o.castShadow;
        q.customDepthMaterial = o.customDepthMaterial;
        q.layers.set(1);
        q.onAfterRender = () => (q.visible = false);
        scene.add(q);
        if (!host.on) {
          const L_ = scene.children.filter((c) => c.visible && !c.isLight && c !== q),
            k = cam.layers.mask;
          for (const c of L_) c.visible = false;
          cam.layers.enable(1);
          R.setRenderTarget(null);
          R.shadowMap.needsUpdate = q.castShadow;
          R.render(scene, cam);
          cam.layers.mask = k;
          for (const c of L_) c.visible = true;
          if (q.castShadow && sun.shadow.map) (sun.shadow.map.dispose(), (sun.shadow.map = null));
        }
        for (let n = 0; q.visible && n < 90; n++) yield 1;
        q.visible = false;
        scene.remove(q);
      };
    for (const o of L) {
      const g = o.geometry,
        all = Object.entries(g.attributes);
      let part = [],
        size = 0;
      const send = function* () {
        if (!part.length) return;
        const p = new T.BufferGeometry();
        for (const [k, a] of part) (p.setAttribute(k, a), had.add(a));
        p.setDrawRange(0, 0);
        part = [];
        size = 0;
        yield* show(o, p, o.material);
      };
      if (all.reduce((n, [, a]) => n + (had.has(a) || !a.array ? 0 : a.array.byteLength), 0) > 9e5)
        for (const e of all) {
          const a = e[1];
          if (had.has(a) || !a.array) continue;
          if (size + a.array.byteLength > 7e5) yield* send();
          part.push(e);
          size += a.array.byteLength;
        }
      yield* send();
      for (const [, a] of all) had.add(a);
      yield* show(o, g, o.material);
    }
  }
  const rpGood = (m) => {
    const p = R.properties.get(m).currentProgram, g = R.getContext();
    return !!p && !!g.getProgramParameter(p.program, g.LINK_STATUS);
  };
  function* rpStore() {
    if (!RP.L) rpList();
    yield 1;
    for (const e of RP.A) {
      const n = e.a.array.length;
      if (e.s[0]) continue; // (a rush came first)
      if (e.a.version > 12) {
        // (it has changed all through the run-through behind the loading screen: it will in play)
        const all = new Float32Array(n * RP.K);
        for (let i = 0; i < RP.K; i++) e.s[i] = all.subarray(i * n, i * n + n);
      } else e.s[0] = new Float32Array(n);
      e.s[0].set(e.a.array);
      e.v0 = e.a.version;
      yield;
    }
    yield 1;
  }
  function* rpJob() {
    while (!window.DANGLEBODY) yield 1; // (body.js comes in its own time)
    if (!RP.far) yield* (RP.farJob ||= rpFarBy());
    yield 1;
    if (!RP.body) RP.body = window.DANGLEBODYBY ? yield* (RP.manJob ||= DANGLEBODYBY(T, 'modern', rpKit())) : DANGLEBODY(T, 'modern', rpKit());
    yield 1;
    for (const j of RP.texJobs || []) yield* j;
    const B = RP.body,
      like = (o, m, r) => Object.assign(new T.Mesh(o.geometry, m), { receiveShadow: r });
    if (B.ahead) B.ahead(rpArgs(1));
    yield 1;
    const L = [];
    rpMats();
    if (RP.mats) L.push(like(ice, RP.mats[1], false), like(shade, RP.mats[3], true));
    rpTrail(0);
    B.group.traverse((o) => o.material && o.geometry && L.push(o));
    for (const o of [...lower.children, mitts]) if (o.pose) for (const c of o.children) L.push(like(c, c.material, true));
    L.push(RP.tr);
    for (const o of L) yield* rpProg(o);
    if (RP.mats && !(rpGood(RP.mats[1]) && rpGood(RP.mats[3]))) L.splice(0, 2), (RP.mats = null); // (this driver did not take them: the plain ones then)
    for (const o of L)
      if (o.customDepthMaterial && !o.customDepthMaterial.uniforms) {
        const d = o.customDepthMaterial;
        d.side = T.BackSide; // (as the shadow pass sets it)
        const q = sun.shadow.map || new T.WebGLRenderTarget(1, 1);
        yield* rpProg(new T.Mesh(o.geometry, d), q);
      }
    yield* rpOnce(L);
    // (of the building only the lists of triangles are new)
    for (const o of [...RP.far.children, ...RP.nearG.map((e) => ({ isMesh: 1, geometry: e[2] }))]) if (o.isMesh && !o.isInstancedMesh && o.geometry.index) for (const [, a] of Object.entries(o.geometry.attributes)) RP.had.add(a);
    yield* rpOnce([...RP.far.children.filter((o) => o.isMesh && !o.isInstancedMesh && o !== RP.farIce), ...RP.nearG.map((e) => new T.Mesh(e[2], e[0].material))]);
    RP.ready = true;
  }
  // does some of it; true when there is nothing left to do
  RP.thumb = -1e9;
  for (const k of ['pointerdown', 'pointerup', 'keydown']) addEventListener(k, () => (RP.thumb = performance.now()), { capture: true, passive: true });
  function rpWork(ms) {
    if (RP.ready) return true;
    const t = performance.now(),
      j = (RP.job ||= rpJob());
    try {
      for (;;) {
        const r = j.next();
        if (r.done) return (RP.ready = true);
        if (r.value === 1 || performance.now() - t > ms) return false;
      }
    } catch (e) {
      RP.ready = true; // (then it is all made when it is needed, as it used to be)
      console.warn(e);
      return true;
    }
  }
  // A made-up rush: one pose carried up the ice, a puck that goes from side to side and into the net. Nothing of it is ever seen. Read through once in a quiet moment, it has the browser translate all that works out his
  // moves, so that the first real replay does not pay for it (half of its work, and the longest stretches).
  const rpMade = () => {
    const P = [0,0,[0.455,0.126,1.168,0.787,0.897,-0.403,-0.872,0.875,0.245,-0.014,0.791,0.064],[0.118,0.456,1.169,0.75,0.915,-0.433,-1.006,0.736,-0.186,0.011,0.845,0.154],[-0.774,0.117,1.08,0.991,0.619,0.643,0.445,-1.175,0.446,-0.213,0.647,-0.129],[-1.053,-0.198,0.794,0.627,0.636,0.99,0.526,-1.155,0.409,-0.24,0.633,-0.019],[0.673,0.793,-0.36,0.129,0.317,0.94,0.859,-0.678,0.111,0.51,0.475,0.308],[0.113,1.063,-0.259,0.418,0.173,0.892,0.993,-0.21,-0.425,0.107,0.552,0.343],[1.1,-0.154,0.274,0.136,1.03,0.034,-0.263,0,1.058,0.419,0,0.0],[0.977,-0.492,-0.334,0.424,0.939,-0.145,0.352,0,1.032,-0.062,0,0.22],[0.566,0.013,-0.824,-0.026,1,-0.002,0.824,0.022,0.566,1.202,0.004,-1.008],0,[-0.686,0.219,-0.694,0.194,0.974,0.115,-0.701,0.055,0.711,1.022,0.054,-0.842]],
      S_ = [];
    for (let i = 0; i < 200; i++) {
      const t = i / 54, z = Math.max(3.4, 26 - 7.2 * t), k = clamp((t - 2.9) / 0.35, 0, 1), w = Math.sin(t * 5.2) * 0.55 - 0.5;
      S_.push({ t, m: P.map((a, n) => {
        if (!a) return [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];
        const g = n == 10, x = a[9] + (n == 10 || n == 12 ? w : 0), y = a[10] + (g ? 0.5 * k : 0), q = a[11] + z;
        return [a[0], a[1], a[2], 0, a[3], a[4], a[5], 0, a[6], a[7], a[8], 0, g ? mix(x, 0.5, k) : x, y, g ? mix(q, -0.5, k) : q, 1];
      }) });
    }
    return { S_, names: ['gear', 'lower', 'th', 'tc', 'lh', 'lc', 'cR', 'cL', 'aR', 'aL', 'puck', 'gl', 'blade'], gk: S_.filter((_, i) => i % 2 == 0).map((s) => [s.t, 0, 1.2]), fakes: [], first: 0, off: 2.9, hit: 3.25, kind: 'goal', side: -1, hand: -1, joy: 0, lead: 0.4, soft: false, THIGH: 0.5, net: [0, 0, 0] };
  };
  async function rpAhead() {
    if (still || !host.idle || LITE[1]) return; // (no replays)
    if (SLOW.light) {
      if (typeof slimmed == 'undefined' || !slimmed) return; // (without apply_engine.py's note of when the lighter shapes are done: as before, at the first shot)
      await slimmed;
    }
    while (!RP.ready && !RP.no) {
      await host.idle();
      if (!window.DANGLEBODY) {
        await new Promise((r) => setTimeout(r, 500));
        continue;
      }
      if (host.on && S.user && !(S.wait && RP.done)) continue;
      RP.going = true; // (the rink behind waits for this second)
      rpWork(host.soon && host.soon() ? 2.5 : 6);
    }
    RP.going = false;
    if (RP.no || !RP.body || !RP.body.bake) return;
    const o = () => new T.Object3D(),
      g = rpMade(),
      leg = (s) => ({ s, a: o(), b: o(), c: o() }),
      x = { raw: g, rec: { n: 200, K: 999, hit: g.hit, off: g.off, kind: g.kind, T: g.S_.map((q) => q.t) }, legs: [leg(1), leg(-1)], lower: o(), gear: o(), gTop: { h: o(), c: o() }, gLow: { h: o(), c: o() }, hand: -1, THIGH: 0.5 };
    while (!window.DANGLEDRY) {
      await host.idle();
      if (!host.on || (S.user && !(S.wait && RP.done))) continue;
      if (RP.count) break; // (he has seen a real one by now)
      try {
        if (RP.body.bake(x, 6)) break;
      } catch (e) {
        break; // (it was only for practice)
      }
    }
    window.DANGLEDRY = 1;
  }
  function rpBody(t) {
    if (!window.DANGLEBODY) return;
    const B = rpMake();
    if (!B.group.parent) world.add(B.group);
    const x = rpArgs(),
      o = B.read(x);
    o.t = t;
    o.speed = 7;
    o.mood = t < RP.off - 0.12 ? 'dangle' : t < RP.hit + 0.12 ? 'shot' : RP.kind == 'goal' ? 'goal' : 'miss';
    o.look = (RP.eye ||= V());
    if (t < RP.off - 0.25 || t > RP.off + 0.05) puck.getWorldPosition(o.look);
    else net.getWorldPosition(o.look).y = 0.7;
    B.pose(o);
    B.aim(x);
  }
  // where it is watched from: a goal from behind the net or from the corner of the crease by turns, a save from in front of him
  function rpEye(k) {
    const m = RP.side;
    if (RP.view == 6) {
      const g = G.getWorldPosition(RP.p2 ||= V()),
        p = puck.getWorldPosition(RP.p1 ||= V());
      // from the corner the puck goes to: him, the puck on its way and the whole net side by side; then it closes in on the net with the puck
      const w = 0.25 * smooth(RP.off + 0.05, RP.hit + 0.10, RP.t), // (wide until it is in: him, the puck and the net together)
        a = legs[0].a.getWorldPosition(RP.p3 ||= V()),
        zs = clamp(a.z, 2.2, 6);
      RP.gx = RP.segT < 0.03 ? a.x * 0.4 : mix(RP.gx, mix(a.x * 0.4, clamp(p.x, -0.9, 0.9) * 0.9, w), 0.11);
      RP.cam.set(m * (6.0 - 1.9 * w), 2.0 - 0.3 * w, zs * 0.55 + 2.4 - 0.2 * w);
      RP.look.set(RP.gx, 0.78 - 0.06 * w, mix(zs * 0.74, 0.18, w) + 0.35);
      cam.fov = mix(72, 46, w);
    } else if (RP.view == 7) {
      // the dangle itself: from in front of him and a little to the side, going back with him, on his hands, the blade and the puck
      const p = puck.getWorldPosition(RP.p1 ||= V()),
        a = legs[0].a.getWorldPosition(RP.p2 ||= V()),
        b = legs[1].a.getWorldPosition(RP.p3 ||= V()),
        x = (a.x + b.x) / 2,
        first = RP.segT < 0.03,
        z = rpZ(RP.t); // (where the puck would be if he only skated: its pulls back and forth are seen as such)
      RP.gx = first ? mix(x, p.x, 0.30 - 0.16 * smooth(0.1, 0.55, p.z - z)) : mix(RP.gx, mix(x, p.x, 0.30 - 0.16 * smooth(0.1, 0.55, p.z - z)), 0.30);
      const b7 = rpWay(RP.t, (RP.w1 ||= {})), q7 = rpSide(RP.t, 0.7, 0.7); // (on the side where the puck lies: nothing of him is ever between it and the lens)
      const sm = rpSmall(RP.t); // (small quick work: closer to it, and lower)
      rpRound(b7, q7 + 0.42 * Math.tanh(q7 / 0.3), -mix(3.55 - 0.30 * k, 2.50, sm), q7 < 0 ? -1 : 1, mix(1.72 - 0.25 * k, 1.02, sm)); // (from a little above his hands: the ice is behind his feet, and the way of the puck lies open)
      rpFrameUp(mix(0.60, 0.63, sm), 0, mix(60 - 2 * k, 62, sm), 0.2, mix(0.58, 0.68, sm));
    } else if (RP.view == 8) {
      // the toe drag, in one take: low, out in front of him on the side of the blade, going back as fast as he comes on. The puck lies far out towards the lens, comes home on the toe past his front skate
      // and goes across; the camera follows him, not the puck, so the puck does the moving. It closes in while the time runs slowly
      const d = RP.dg, b = rpWay(RP.t, (RP.w1 ||= {})), u = smooth(d.a - 0.5, d.b - 0.05, RP.t), v = smooth(d.b - 0.16, d.b + 0.22, RP.t), w = smooth(d.b + 0.05, d.b + 0.4, RP.t), q = rpSide(RP.t, 0.16, 0.22);
      rpRound(b, d.s * mix(mix(1.65, 1.22, u), -0.12, v), -mix(mix(3.00, 2.48, u), 3.15, v), d.s, mix(mix(0.90, 0.54, u), 0.86, w));
      rpFrameUp(mix(0.58, 0.62, u), 0, mix(62, 60, u), 0.2, mix(0.70, 0.82, u));
    } else if (RP.view == 12) {
      // a fake shot the goalie has read: low in front of him, a little to the side of the blade, all of him in the picture: the load, the stop, and where he takes it
      const f = RP.fk, b = rpWay(RP.t, (RP.w1 ||= {})), sd = (S.hand > 0 ? -1 : 1) * (f.bh ? -1 : 1), u = smooth(f.t - 0.45, f.t + 0.25, RP.t), w = smooth(f.t + 0.25, f.t + 0.62, RP.t);
      rpRound(b, sd * mix(mix(1.25, 0.95, u), 0.35, w), -mix(mix(3.55, 3.15, u), 3.45, w), sd, mix(mix(0.95, 0.80, u), 1.05, w));
      rpFrameUp(0.60, 0, 58, 0.2, 0.66);
    } else if (RP.view == 9 || RP.view == 11) {
      // the shot, in one take from behind and above him on the side of his stick: puck, blade, all of him, the goalie and the net in one picture, he low in it, the net above. It glides along with him
      // until the puck is gone, then it slows down and turns on to the net; he glides on in the same picture
      const F9 = RP.view == 11, off9 = F9 ? RP.fk.t + 0.10 : RP.off, let9 = F9 ? 1e6 : RP.off, seeG = RP.fk && (F9 || RP.fk.one) ? smooth(RP.fk.t - 0.10, RP.fk.t + 0.16, RP.t) * (1 - smooth(RP.fk.t + 0.50, RP.fk.t + 0.75, RP.t)) : 0; // (11: a fake he falls for; the goalie comes into it as he sells it)
      const o = rpWay(off9, (RP.w5 ||= {})), b = rpWay(RP.t, (RP.w1 ||= {})), m1 = RP.bs || m, r = Math.max(1.2, Math.hypot(o.x, o.z)), nr = smooth(6.5, 2.5, r), d = mix(4.35, 4.9, nr), sc = F9 ? RP.fk.cam : RP.body && RP.body.shotcam && RP.body.shotcam(), H = sc ? sc.H : mix(3.55, 3.35, nr), D9 = sc ? sc.d : d; // (body.js has tried every side and height: from there puck, blade, hands and shaft lie open)
      if (!sc && RP.fiK !== RP.off + RP.hit) { // (so far round him that he and the net stand side by side)
        RP.fiK = RP.off + RP.hit;
        let f = 0.1;
        while (f < 0.85 && Math.atan2(r * Math.sin(f), d + r * Math.cos(f)) < 0.205) f += 0.01;
        RP.fi = f;
      }
      const e = Math.max(0, RP.t - let9), c = rpWay(Math.min(RP.t, let9) + 0.42 * e + 0.145 * (1 - Math.exp(-e / 0.25)), (RP.w2 ||= {})), th = (() => {
          const a0 = Math.atan2(o.x, o.z); let f = sc ? sc.fi : m1 * RP.fi; if (F9 || !RPSEE) return a0 + f;
          const an = (x, z, f) => { const X = x + Math.sin(a0 + f) * D9, Z = z + Math.cos(a0 + f) * D9, v = Math.atan2(RP.g9x - X, Z) - Math.atan2(x - X, Z - z); return Math.atan2(Math.sin(v), Math.cos(v)); };
          if (RP.g9K !== RP.off + RP.hit) (RP.g9K = RP.off + RP.hit), (RP.g9x = net.getWorldPosition(RP.v1 ||= V()).x), (RP.g9 = 0.27); // (so far apart they still fit into a tall picture)
          for (let k = 0; k < 8; k++) { const v = an(c.x, c.z, f), q = Math.abs(v) - RP.g9; if (q < 0.002) break; f += Math.sign(v) * q * (an(c.x, c.z, f + 0.05) > v ? -1 : 1) * 1.1; }
          return a0 + f;
        })(), w = F9 ? 0 : smooth(RP.off - 0.03, RP.hit + 0.10, RP.t), g = rpGoal();
      RP.cam.set(clamp(c.x + Math.sin(th) * D9, -12, 12), H, c.z + Math.cos(th) * D9);
      const A = (RP.v1 ||= V()).set(b.x, 0.72, b.z).sub(RP.cam), B = (RP.v2 ||= V()).set(g.x, g.y, g.z).sub(RP.cam), la = Math.hypot(A.x, A.z), lb = Math.hypot(B.x, B.z),
        aa = Math.atan2(A.x, -A.z), dab = Math.atan2(Math.sin(Math.atan2(B.x, -B.z) - aa), Math.cos(Math.atan2(B.x, -B.z) - aa)), fit = Math.min(1, Math.max(0.40, ((F9 || !RPSEE ? 0.50 : 0.60) - 1.02 / la) / Math.max(0.01, Math.abs(dab)))), /* (never so far over to the goalie that he himself is cut off) */ ab = aa + dab * mix(0.40, 1, Math.max((F9 || !RPSEE ? seeG : 1) * (fit - 0.40) / 0.60, F9 ? 0 : smooth(RP.off - 0.16, Math.max(RP.off + 0.06, Math.min(RP.hit, RP.off + 0.14)), RP.t))), /* (while he loads it is his picture: the net only comes into it as he lets go) */ ma = mix(1.02, 0.66, w) / la, mb = mix(F9 || !RPSEE ? 0.12 : 0.62, 0.75, w) / lb, gp = F9 || !RPSEE ? null : G.getWorldPosition(RP.v4 ||= V()).sub(RP.cam), lg = gp ? Math.hypot(gp.x, gp.z) : 1, ag = gp ? aa + Math.atan2(Math.sin(Math.atan2(gp.x, -gp.z) - aa), Math.cos(Math.atan2(gp.x, -gp.z) - aa)) : 0, mg = (0.62 / lg) * (1 - w), /* (the man in the net himself, pads and all, until the puck is on its way) */ lo = gp ? mix(Math.min(aa - ma, ab - mb, ag - mg), Math.min(aa - ma, ab - mb), w) : Math.min(aa - ma, ab - mb), hi = gp ? mix(Math.max(aa + ma, ab + mb, ag + mg), Math.max(aa + ma, ab + mb), w) : Math.max(aa + ma, ab + mb), // (room for the leg behind him and for the stick; the whole net once the puck is on its way)
        asp = Math.min(1, innerWidth / innerHeight), f0 = F9 ? 51 : mix(58, mix(46, 53, nr), w), need = 114.592 * Math.atan(Math.tan(Math.min(1.2, hi - lo) / 2) / asp), n = need - f0, // (he and the mouth of the net stay in the picture together, however he glides on)
        fw = f0 + (n > 3 ? n : n > -3 ? ((n + 3) * (n + 3)) / 12 : 0), fv = fw > 60 ? 60 + 8 * Math.tanh((fw - 60) / 8) : fw, hw = Math.atan(Math.tan(fv / 114.592) * asp), sl = Math.max(0.004, hw - (hi - lo) / 2), y = (lo + hi) / 2 + sl * Math.tanh((mix(aa, ab, mix(0.34, 0.70, w)) - (lo + hi) / 2) / sl),
        pt = mix(Math.atan2(A.y, la), Math.atan2(B.y, lb), mix(0.50, 0.72, w));
      RP.look.set(RP.cam.x + Math.sin(y) * Math.cos(pt) * 6, RP.cam.y + Math.sin(pt) * 6, RP.cam.z - Math.cos(y) * Math.cos(pt) * 6);
      cam.fov = fv;
    } else if (RP.view == 10) {
      // then him: he comes on, stops and is happy, whole in the picture
      const e = rpWay(RP.body && RP.body.till ? RP.body.till() : RP.hit + 1.3, (RP.w5 ||= {})), b = rpWay(RP.t, (RP.w1 ||= {}));
      if (RP.tnK !== RP.hit + RP.off) {
        RP.tnK = RP.hit + RP.off;
        const p = RP.body && RP.body.spot && RP.body.spot(); // (found by body.js: he turns to it as he stops)
        (RP.tnX = p ? p.x : e.x * 0.8), (RP.tnZ = p ? p.z : e.z - 4.1), (RP.tnD = p ? p.d : 4.2);
      }
      RP.cam.set(RP.tnX, 1.02, RP.tnZ);
      RP.look.set(mix(b.x, e.x, 0.12), mix(0.80, 1.08, smooth(0, 0.45, k)), mix(b.z, e.z, 0.12));
      const near = Math.hypot(b.x - RP.tnX, b.z - RP.tnZ);
      cam.fov = 2 * 57.296 * Math.atan(mix(0.545, 0.53, k) * Math.max(1, 4.25 / Math.max(2.4, near))); // (as he rolls nearer it opens up: all of him stays in it, arms and stick too)
    } else if (RP.view > 2) {
      // the dangle, down by the ice: the skates, the stick and the puck, with him waiting beyond. It rides along; sideways it takes its time, so the puck does the moving
      const p = puck.getWorldPosition(RP.p1 ||= V()),
        a = legs[0].a.getWorldPosition(RP.p2 ||= V()),
        b = legs[1].a.getWorldPosition(RP.p3 ||= V()),
        x = (a.x + b.x) / 2,
        z = p.z + 1.45, // (the feet come and go as he strides: the puck runs even)
        first = RP.segT < 0.03;
      RP.gx = first ? mix(x, p.x, 0.8) : mix(RP.gx, mix(x, p.x, 0.8), 0.25);
      RP.gz = first ? z : mix(RP.gz, z, 0.5);
      if (RP.view == 5) { RP.cam.set(clamp(x + m * (4.5 - 0.5 * k), -11.8, 11.8), 0.95 + 0.15 * k, RP.gz - 0.55); RP.look.set(mix(x, p.x, 0.3), 0.80, RP.gz - 0.42); cam.fov = 56 - 3 * k; }
      else if (RP.view == 3) { RP.cam.set(RP.gx + m * (0.95 - 0.25 * k), 0.34, RP.gz + 1.75); RP.look.set(RP.gx - m * 0.12, 0.36, RP.gz - 1.9); cam.fov = 46; }
      else { // he comes on: from low down in front of him and to the side; it goes back a little slower than he comes, so he grows
        const b = rpWay(RP.t, (RP.w1 ||= {})), q = rpSide(RP.t, 0.2, 0.2), d = mix(5.3, 3.5, k);
        RP.cam.set(clamp(b.x + m * d * 0.62, -11.5, 11.5), mix(0.62, 0.80, k), b.z - d * 0.78);
        rpFrameUp(0.78, 0, mix(46, 50, k), 0.2, 0.80);
      }
    } else if (RP.view == 0) {
      // over the bar from behind the net: the puck comes in under it, he comes on behind the goalie. Once it is in the camera leaves the net and goes over to him, down to his height, as he stops
      const b = rpWay(RP.t, (RP.w1 ||= {})), e = rpWay(RP.hit + 1.3, (RP.w5 ||= {})), l = smooth(RP.off + 0.1, RP.hit + 0.1, RP.t), w = smooth(RP.hit + 0.10, RP.hit + 0.72, RP.t), q = clamp(b.x, -3, 3),
        dx = -0.22 * clamp(e.x, -3, 3) - e.x, dz = -3 - e.z, r = Math.hypot(dx, dz) || 1, f = Math.min(1, 4.1 / r), X = e.x + dx * f, Z = e.z + dz * f, over = smooth(1.7, 1.0, Math.abs(X)) * smooth(-2.0, -1.2, Z) * smooth(1.3, 0.5, Z), y1 = smooth(RP.hit + 0.42, RP.hit + 0.86, RP.t);
      RP.cam.set(mix(-q * 0.22, X, w), mix(mix(2.62, 2.45, l) + 0.75 * smooth(RP.hit + 0.10, RP.hit + 0.42, RP.t), mix(1.05, 2.45, over), y1), mix(-2.95, Z, w));
      RP.look.set(mix(q * mix(0.45, 0.60, l), b.x, w), mix(mix(0.72, 0.80, l), 0.90, w), mix(mix(Math.min(2.2, b.z * 0.35), 1.5, l), b.z, w));
      cam.fov = mix(mix(60, 56, l), 54, w);
    }
    else if (RP.view == 1) { RP.cam.set(-m * (2.9 - 0.3 * k), 0.62 + 0.1 * k, 3.1 - 0.35 * k); RP.look.set(m * 0.12, 0.78, 0.35); cam.fov = 50 - 4 * k; }
    else {
      // a save: from in front of him, and it goes along with the puck and him
      const p = puck.getWorldPosition(RP.p1 ||= V()),
        g = G.getWorldPosition(RP.p2 ||= V()),
        x = clamp(g.x * 0.55 + clamp(p.x, g.x - 1, g.x + 1) * 0.45, -1.5, 1.5);
      RP.gx = RP.ran < 0.03 ? x : mix(RP.gx, x, 0.12);
      RP.cam.set(RP.gx * 0.6 - m * (2.2 - 0.5 * k), 1.05, g.z + 3.7 - 0.5 * k); // (far enough back for all of him, gloves and pads)
      RP.look.set(RP.gx, 0.86, g.z);
      cam.fov = 60 - 4 * k;
    }
    if (innerWidth > innerHeight * 0.75) cam.fov *= 0.86;
    cam.position.copy(RP.cam);
    cam.up.set(0, 1, 0);
    cam.lookAt(RP.look);
    cam.updateProjectionMatrix();
    if (innerHeight > 480 && innerHeight > innerWidth) { cam.projectionMatrix.elements[9] = -0.15; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); } // (the picture sits a little higher: the buttons are under it)
    cam.updateMatrixWorld();
  }
  // the way of the puck over the ice, taken from the recording: for the trail behind it, and to find his best move
  const rpP = (j) => (((j % RP.K) * RP.L.length + RP.pk) * 10),
    rpAt = (t, o) => {
      let j = Math.max(0, RP.n - RP.K);
      while (j < RP.n - 2 && RP.T[(j + 1) % RP.K] <= t) j++;
      const a = rpP(j), b = rpP(j + 1), T0 = RP.T[j % RP.K], u = clamp((t - T0) / Math.max(1e-4, RP.T[(j + 1) % RP.K] - T0), 0, 1), D = RP.D;
      return o.set(mix(D[a], D[b], u), mix(D[a + 1], D[b + 1], u), mix(D[a + 2], D[b + 2], u));
    },
    // (the table under him turns with a rush that swings wide, and the puck is noted on the table: this is where it is in the building)
    rpAtW = (t, o) => {
      rpAt(t, o);
      const i = RP.L.indexOf(puck.parent);
      if (i < 0) return o;
      let j = Math.max(0, RP.n - RP.K);
      while (j < RP.n - 2 && RP.T[(j + 1) % RP.K] <= t) j++;
      const W = (k) => { const p = ((k % RP.K) * RP.L.length + i) * 10 + 3; return 2 * Math.atan2(RP.D[p + 1], RP.D[p + 3]); },
        A = W(j), B = W(j + 1), T0 = RP.T[j % RP.K], u = clamp((t - T0) / Math.max(1e-4, RP.T[(j + 1) % RP.K] - T0), 0, 1), a = A + Math.atan2(Math.sin(B - A), Math.cos(B - A)) * u, c = Math.cos(a), n = Math.sin(a), x = o.x, z = o.z;
      o.x = x * c + z * n; o.z = z * c - x * n;
      return o;
    },
    rpZ = (t) => { const a = rpAt(Math.min(t + 0.45, RP.off), (RP.q1 ||= V())).z, b = rpAt(t - 0.45, (RP.q2 ||= V())).z; return (a + b) / 2 + (t + 0.45 > RP.off ? (a - b) / 0.9 * (t + 0.45 - RP.off) / 2 : 0); };
  // how far a spot is inside the boards (m, under 0: behind them), and a place for the camera beside him that never ends up in the net: near it, it comes round him to the side instead
  const rpIn = (x, z) => { const a = Math.abs(x); return a > 5.5 && z < 4.15 ? 7.5 - Math.hypot(a - 5.5, 4.15 - z) : Math.min(13 - a, z + 3.35); },
    rpRound = (b, ox, oz, sd, y, lim = 1.75) => { const d = Math.hypot(ox, oz), s = 0.35 * Math.log(1 + Math.exp(Math.min(40, (lim - b.z - oz) / 0.35))), A = Math.atan2(ox, -oz) + sd * Math.acos(clamp(1 - s / d, -0.3, 1)); return RP.cam.set(clamp(b.x + Math.sin(A) * d, -12, 12), y, b.z - Math.cos(A) * d); };
  const rpWay = (t, o) => { if (RP.body && RP.body.way) return RP.body.way(t, o); const a = legs[0].a.getWorldPosition((RP.w3 ||= V())), b = legs[1].a.getWorldPosition((RP.w4 ||= V())); o.x = (a.x + b.x) / 2; o.z = (a.z + b.z) / 2; return o; };
  // how far to the side of him the puck lies, averaged over a moment (what comes is known here, so a camera never has to run after it)
  const rpSide = (t, a, b) => { let s = 0, m = 0; for (let k = 0; k <= 8; k++) { const h = t - a + ((a + b) * k) / 8, w = 1 - Math.abs(k - 4) / 5; s += w * (rpAtW(Math.min(h, RP.off), (RP.q1 ||= V())).x - rpWay(Math.min(h, RP.off), (RP.w2 ||= {})).x); m += w; } return s / m; };
  // the place in the net (or on the goalie) the puck goes to
  const rpGoal = () => { const p = rpP(RP.n - 1), o = (RP.v3 ||= V()); if (RP.goK !== RP.hit) { RP.goK = RP.hit; rpAtW(RP.hit, o); RP.goX = o.x; RP.goY = o.y; RP.goZ = o.z; } return o.set(mix(0, RP.goX, 0.45), 0.62, RP.kind == 'goal' ? -0.1 : Math.max(0, RP.goZ * 0.7)); };
  const rpFrameUp = (y, z, fov, lead = 0.2, wide = 0.56) => {
    let mx = 0, mz = 0, px = 0, pz = 0, m = 0;
    for (let k = 0; k <= 8; k++) {
      const h = RP.t - lead + (k * lead) / 4, w = 1 - Math.abs(k - 4) / 5, a = rpWay(h, (RP.w2 ||= {}));
      mx += w * a.x; mz += w * a.z;
      const q = rpAtW(Math.min(h, RP.off), (RP.q1 ||= V()));
      px += w * q.x; pz += w * q.z; m += w;
    }
    const c = RP.cam, dx = mx / m - c.x, dz = mz / m - c.z, ex = px / m - c.x, ez = pz / m - c.z, dm = Math.hypot(dx, dz), dp = Math.hypot(ex, ez), am = Math.atan2(dx, -dz), ap = am + Math.atan2(Math.sin(Math.atan2(ex, -ez) - am), Math.cos(Math.atan2(ex, -ez) - am)),
      lo = Math.min(am - wide / dm, ap - 0.25 / dp), hi = Math.max(am + wide / dm, ap + 0.25 / dp), mid = (lo + hi) / 2, need = 1.5 + (2 * Math.atan(Math.tan((hi - lo) / 2) / Math.min(1, innerWidth / innerHeight))) * 57.296;
    RP.look.set(c.x + Math.sin(mid) * dm, y, c.z - Math.cos(mid) * dm + z);
    const w = need - fov; // (wide enough for the two of them; from one to the other without a corner)
    cam.fov = Math.min(84, fov + (w > 3 ? w : w > -3 ? ((w + 3) * (w + 3)) / 12 : 0));
  };
  // His moves, found in the way of the puck: not by how wide they are but by how quickly it changes its way, forward and back as well as from side to side. A drag of a hand's width counts as much as one of a
  // metre, and one that comes right before the shot a little more. [from, to, how big (m)]: the stretch where he works it, one move after another
  const rpBest = (...a) => rpAll(rpBestBy(...a));
  function* rpBestBy(t0, off, max = 2.7) {
    const dt = 1 / 60, n = Math.floor((off - 0.04 - t0) / dt), F = () => new Float32Array(n);
    if (n < 40) return null;
    const soft = (a, s, on) => { // (on: past the ends as if it went on straight)
        const r = Math.ceil((s * 3) / dt), o = F(), k = [];
        for (let i = 0; i <= r; i++) k.push(Math.exp(-0.5 * ((i * dt) / s) ** 2));
        for (let i = 0; i < n; i++) { let v = 0, w = 0; for (let j = -r; j <= r; j++) { const g = k[Math.abs(j)]; const q = i + j; v += g * (q < 0 ? (on ? 2 * a[0] - a[Math.min(n - 1, -q)] : a[0]) : q >= n ? (on ? 2 * a[n - 1] - a[Math.max(0, 2 * n - 2 - q)] : a[n - 1]) : a[q]); w += g; } o[i] = v / w; }
        return o;
      },
      rate = (a) => a.map((_, i) => (a[Math.min(n - 1, i + 1)] - a[Math.max(0, i - 1)]) / dt / (i && i < n - 1 ? 2 : 1)),
      px = F(), pz = F(), l = F(), f = F();
    for (let i = 0; i < n; i++) { const p = rpAtW(t0 + i * dt, (RP.q1 ||= V())); px[i] = p.x; pz[i] = p.z; if (i % 60 == 59) yield; }
    yield;
    const sx = soft(px, 0.3, 1), sz = (yield, soft(pz, 0.3, 1)), vx = (yield, soft(rate(sx), 0.1, 1)), vz = (yield, soft(rate(sz), 0.1, 1));
    yield;
    for (let i = 0; i < n; i++) { const a = Math.hypot(vx[i], vz[i]) || 1, X = px[i] - sx[i], Z = pz[i] - sz[i]; l[i] = (X * vz[i] - Z * vx[i]) / a; f[i] = (X * vx[i] + Z * vz[i]) / a; } // (beside the way he skates, along it)
    yield;
    const L = soft(l, 0.02, 1), G_ = soft(f, 0.02, 1), al = (yield, soft(rate(soft(rate(L), 0.02)), 0.03)), af = (yield, soft(rate(soft(rate(G_), 0.02)), 0.03)), q0 = L.map((_, i) => (i < 5 ? 0 : Math.tanh(Math.hypot(al[i], af[i] * 1.2) / 28))),
      q = soft(q0.map((_, i) => { let m = 0; for (let j = Math.max(0, i - 5); j <= Math.min(n - 1, i + 5); j++) m = Math.max(m, q0[j]); return m; }), 0.04), Q_ = new Float64Array(n + 1);
    for (let i = 0; i < n; i++) Q_[i + 1] = Q_[i] + (q[i] - 0.42) * (1 + 0.45 * (i / n) ** 2) * dt;
    yield;
    const sz_ = F(), w = Math.round(0.34 / dt);
    for (let i = 0; i < n; i++) { let a = 9, b = -9, c = 9, d = -9; for (let j = Math.max(0, i - w); j <= Math.min(n - 1, i + w); j++) { a = Math.min(a, L[j]); b = Math.max(b, L[j]); c = Math.min(c, G_[j]); d = Math.max(d, G_[j]); } sz_[i] = (1 - smooth(0.40, 0.95, Math.max(b - a, (d - c) * 0.8))) * smooth(0.30, 0.60, q[i]); if (i % 60 == 59) yield; }
    yield;
    const act = { t0, dt, q: soft(q, 0.07), s: (yield, soft(sz_, 0.2)) };
    yield;
    RP.act = act; // (how busy the puck is, moment by moment: the time runs slower there. And how small the work: the camera goes in closer)
    let b = null, bs = 0.03;
    for (let i = 0; i < n; i++) for (let j = i + 30; j <= Math.min(n, i + Math.round(max / dt)); j++) if (Q_[j] - Q_[i] > bs) (bs = Q_[j] - Q_[i]), (b = [i, j - 1]);
    yield;
    if (!b) return null;
    let lo = 9, hi = -9, fl = 9, fh = -9;
    for (let i = b[0]; i <= b[1]; i++) { lo = Math.min(lo, L[i]); hi = Math.max(hi, L[i]); fl = Math.min(fl, G_[i]); fh = Math.max(fh, G_[i]); }
    return [t0 + b[0] * dt, t0 + b[1] * dt, Math.max(hi - lo, (fh - fl) * 0.8)];
  }
  const rpBusy = (t) => { const a = RP.act; if (!a) return 0; const i = clamp(Math.round((t - a.t0) / a.dt), 0, a.q.length - 1); return smooth(0.32, 0.72, a.q[i]); },
    rpSmall = (t) => { const a = RP.act; if (!a) return 0; const k = clamp((t - a.t0) / a.dt, 0, a.s.length - 1.001), i = Math.floor(k); return clamp(mix(a.s[i], a.s[i + 1], k - i) * 1.5, 0, 1); };
  function rpTrail(on) {
    const N = 40;
    if (!RP.tr) {
      const g = new T.BufferGeometry(), ix = [];
      g.setAttribute('position', new T.BufferAttribute(new Float32Array(N * 6), 3));
      g.setAttribute('color', new T.BufferAttribute(new Float32Array(N * 8), 4));
      for (let i = 0; i < N - 1; i++) { const a = i * 2; ix.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
      g.setIndex(ix);
      RP.tr = new T.Mesh(g, new T.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: T.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
      RP.tr.frustumCulled = false;
      RP.tr.renderOrder = 3;
      (puck.parent || scene).add(RP.tr);
      RP.trC = new T.Color('modern' == 'vintage' ? '#a08050' : '#6f9fcc'); // (soft, near the ice's own colour: "the yellow puck trail on the replay is too much")
    }
    RP.tr.visible = on > 0.01;
    if (!(on > 0.01)) return;
    const P = RP.tr.geometry.attributes.position, C = RP.tr.geometry.attributes.color, L = 0.62, e = Math.min(RP.t, RP.off), c = RP.trC;
    const q = [];
    for (let i = 0; i < N; i++) { const p = rpAt(Math.max(RP.seg[0].from - 0.4, e - (L * i) / (N - 1)), (RP.q1 ||= V())); q.push([p.x, p.z]); }
    for (let i = 0; i < N; i++) {
      const a = q[Math.max(0, i - 1)], b = q[Math.min(N - 1, i + 1)], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, u = i / (N - 1), w = (0.026 * (1 - u) + 0.005) * (0.4 + 0.6 * smooth(0, 0.04, u));
      P.setXYZ(i * 2, q[i][0] - (dz / l) * w, 0.014, q[i][1] + (dx / l) * w);
      P.setXYZ(i * 2 + 1, q[i][0] + (dz / l) * w, 0.014, q[i][1] - (dx / l) * w);
      const o = on * 0.62 * (1 - u) * (1 - u * 0.4);
      C.setXYZW(i * 2, c.r, c.g, c.b, o);
      C.setXYZW(i * 2 + 1, c.r, c.g, c.b, o);
    }
    P.needsUpdate = C.needsUpdate = true;
  }
  // The other half of the building. In play you only ever look at the goal, so nothing stands behind the red line; a replay looks back that way. It is this half once more, turned round
  // the middle of the red line: the same points and paints (only the lists of triangles are new), so it costs nothing until a replay looks at it, and little then.
  const FZ = 52.5; // twice the red line: 27 on this side meets 25.5 on that one
  const rpFar = () => RP.far || rpAll((RP.farJob ||= rpFarBy()));
  function* rpFarBy() {
    const F = new T.Group();
    RP.nearG = [];
    const cutG = function* (g, m, far) {
        // which triangles stand on which side; the sky (a dome of 60 m round the goal) goes: past the red line it would hang in front of the stands
        const p = g.attributes.position.array, I = g.index ? g.index.array : null, n = I ? I.length : p.length / 3, out = [], v = V();
        for (let i = 0; i < n; i += 3) {
          if (i % 9000 == 8997) yield;
          let zc = 0, y = 0, zm = -99, zl = 99, r = 0;
          for (let k = 0; k < 3; k++) {
            const a = (I ? I[i + k] : i + k) * 3;
            v.set(p[a], p[a + 1], p[a + 2]).applyMatrix4(m);
            zc += v.z / 3; y += v.y / 3; zm = Math.max(zm, v.z); zl = Math.min(zl, v.z); r = Math.max(r, v.length());
          }
          if (r > 55 || (y > 9 ? zc > FZ / 2 : far ? zm > 25.7 : zl > 26.8)) continue;
          for (let k = 0; k < 3; k++) out.push(I ? I[i + k] : i + k);
        }
        if (!out.length) return null;
        const h = new T.BufferGeometry();
        for (const k in g.attributes) h.setAttribute(k, g.attributes[k]);
        yield;
        h.setIndex(out);
        yield;
        h.computeBoundingSphere();
        yield;
        return h;
      },
      put = (o, g, m) => {
        const q = new T.Mesh(g, o.material);
        q.matrixAutoUpdate = false;
        q.matrix.copy(m);
        q.renderOrder = o.renderOrder;
        F.add(q);
      },
      W = world.matrixWorld.clone().invert(),
      take = function* (o) {
        if (!o.isMesh || o.isInstancedMesh) return;
        const m = W.clone().multiply(o.matrixWorld), a = yield* cutG(o.geometry, m, true), b = yield* cutG(o.geometry, m, false);
        if (a) put(o, a, m);
        if (b) RP.nearG.push([o, o.geometry, b]);
      };
    world.updateMatrixWorld(true);
    for (const o of [...world.children, ...stands.children]) {
      if (o.isPoints && o.parent === stands) {
        const q = new T.Points(o.geometry, o.material);
        q.renderOrder = o.renderOrder;
        q.frustumCulled = false;
        F.add(q);
      } else for (const c of o.isMesh ? [o] : o.isGroup && ![net, G, suit, rig, lower, stands, crowd, sleeves].includes(o) && o.children.length == 1 ? o.children : []) {
        if (!c.isMesh || c.children.length || c.material === lampM) continue;
        yield;
        c.geometry.computeBoundingBox();
        const b = c.geometry.boundingBox;
        if (b.max.z > 30 && b.max.x - b.min.x > 20) yield* take(c); // (the boards, the glass, the ads, the lights along them, the building)
      }
    }
    for (const o of crowd.children)
      if (o.isInstancedMesh) {
        const q = new T.InstancedMesh(o.geometry, o.material, 1);
        q.count = o.instanceMatrix.count; // (all of them: the block here shows only those in view just now)
        q.seats = o.seats && o.seats.map((v, i) => (i % 3 == 0 ? -v : i % 3 == 2 ? FZ - v : v)); // (the same people, turned round to the far end)
        q.instanceMatrix = o.instanceMatrix;
        q.instanceColor = o.instanceColor;
        q.boundingSphere = o.boundingSphere;
        q.renderOrder = o.renderOrder;
        F.add(q);
      }
    net.traverse((o) => { if (o.isMesh && !(o.material.isShaderMaterial) && Math.abs(o.geometry.boundingBox ? 0 : (o.geometry.computeBoundingBox(), 0)) == 0 && o.geometry.boundingBox.max.x - o.geometry.boundingBox.min.x > 1.8) put(o, o.geometry, W.clone().multiply(o.matrixWorld)); });
    {
      const q = new T.Mesh(ice.geometry, ice.material);
      q.position.y = 0.002;
      q.renderOrder = 4;
      F.add(q);
    }
    RP.farIce = F.children[F.children.length - 1];
    F.rotation.y = Math.PI;
    F.position.z = FZ;
    F.visible = false;
    world.add(F);
    crowds.push(F);
    F.updateMatrixWorld(true);
    RP.far = F;
  }
  // The ice and the shadow of a replay. Its cameras come far closer to the ice than your own eyes do: the painted lines are read smoothly between their dots there, and a shadow is sharp where he touches
  // the ice and goes soft and pale the higher the part of him that throws it. Both are changed over under the closed stripe (rpPaints), made and compiled while the puck lies in the net (rpMats): play never sees them.
  // The soft ice and shade are the two heaviest paints of the whole game (29 looks at the shadow's picture for a dot, at places worked out on the way). Plain ones instead, the very ones of play, for a slow device and where
  // the shell asks for gentleness (DANGLEGENTLE: chips known to give up, or the graphics have stopped once). They are not even made there. (#plain: everywhere)
  const rpPlain = () => SLOW.l > 2 || !!window.DANGLEGENTLE || !!window.DANGLESAFE || /\bplain\b/.test(location.hash);
  function rpMats() {
    if (RP.mats || rpPlain()) return;
    const i0 = ice.material, s0 = shade.material, U_ = (RP.uF = { value: V(0, -99, 0) }),
      i1 = new T.MeshBasicMaterial({ map: i0.map }), s1 = new T.ShadowMaterial({ color: s0.color, opacity: 1 });
    i1.onBeforeCompile = (q) => {
      i0.onBeforeCompile(q);
      q.uniforms.uF = U_;
      q.fragmentShader = 'uniform vec3 uF;\n' + q.fragmentShader
        .replace('#include <map_fragment>', `{vec2 z_=vec2(textureSize(map,0)),s_=vMapUv*z_-.5;float m_=max(fwidth(s_.x),fwidth(s_.y));vec4 c_=texture2D(map,vMapUv);
if(m_<.9){vec2 i=floor(s_),f=s_-i,a=f*(f*(3.-f)-3.)+1.,b=f*f*(3.*f-6.)+4.,d=f*f*f,c=6.-a-b-d,g=a+b,h=c+d,u=(i+b/g-.5)/z_,v=(i+d/h+1.5)/z_;
vec4 k=(g.y*(g.x*texture2D(map,u)+h.x*texture2D(map,vec2(v.x,u.y)))+h.y*(g.x*texture2D(map,vec2(u.x,v.y))+h.x*texture2D(map,v)))/36.;k=clamp(k+(k-texture2D(map,vMapUv,3.))*.35,0.,1.);c_=mix(k,c_,smoothstep(.55,.9,m_));}diffuseColor*=c_;}`)
        .replace('keep-.12*uR', 'keep-.19*uR')
        .replace('#include <opaque_fragment>', `{vec2 d=vW-uF.xy;outgoingLight*=mix(vec3(1.),vec3(.56,.66,.84),exp(-dot(d,d)/.30)*.42*uF.z);}\n#include <opaque_fragment>`); // (the ice under him gets less of the light)
    };
    i1.customProgramCacheKey = () => 'ice-replay';
    s1.onBeforeCompile = (q) => {
      s0.onBeforeCompile(q);
      q.fragmentShader = q.fragmentShader.replace('( 1.0 - getShadowMask() )', 'soft_()').replace('#include <shadowmask_pars_fragment>', `
float soft_(){vec4 q=vDirectionalShadowCoord[0];vec3 c=q.xyz/q.w;if(c.x<=0.||c.x>=1.||c.y<=0.||c.y>=1.)return 0.;const vec2 M=vec2(1./6.,1./10.);float b=0.,n=0.,z=c.z-.0012;
for(int i=0;i<11;i++){float a=float(i)*2.39996,r=sqrt(float(i)/11.)*.21,d=unpackRGBAToDepth(texture2D(directionalShadowMap[0],c.xy+vec2(cos(a),sin(a))*r*M));if(d<z){b+=z-d;n+=1.;}}
if(n<.5)return 0.;float h=b/n*15.,w=clamp(h*.095,.012,.150),t=6.2832*fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))),s=0.;
for(int i=0;i<18;i++){float a=float(i)*2.39996+t,r=sqrt((float(i)+.5)/18.)*w,d=unpackRGBAToDepth(texture2D(directionalShadowMap[0],c.xy+vec2(cos(a),sin(a))*r*M));s+=step(d,z);}
vec2 e_=min(c.xy,1.-c.xy);return s/18.*mix(.60,.40,smoothstep(.15,1.6,h))*smoothstep(0.,.09,min(e_.x,e_.y*1.6));}`); // (toward the edge of the box it is drawn in it fades: never a straight cut)
    };
    s1.customProgramCacheKey = () => 'shade-replay';
    RP.mats = [i0, i1, s0, s1];
  }
  const rpPaints = (on) => {
    if (!RP.mats) return;
    const [i0, i1, s0, s1] = RP.mats, m = on && !RP.soft ? i1 : i0; // (a slow device keeps the plain ones)
    for (const o of [ice, ice.children[0], RP.farIce]) if (o) o.material = m;
    shade.material = on && !RP.soft ? s1 : s0;
  };
  // his shadow goes with him: in play the box it is drawn in follows your eyes, and after the shot, when he glides on past the net, it was left behind
  function rpSun() {
    const w = rpWay(RP.t, (RP.w6 ||= {})), hs = S.hand < 0 ? -1 : 1, at = sun.target.position.set(w.x - clamp(w.x, -1.1, 1.1), 0, Math.max(w.z - 2.6, Math.min(1.0, w.z))), M = (sunMs[hs] ??= new T.Matrix4().lookAt(V(-1.6 * hs, 8, 1.8), V(0, 0, 0), sun.up)),
      u = tv(0, 0, 0).setFromMatrixColumn(M, 0), v = tv(0, 0, 0).setFromMatrixColumn(M, 1), a = at.dot(u), b = at.dot(v), tx = 6 / 1024, ty = 10 / 2048;
    shade.position.set(at.x, 0, at.z);
    shade.rotation.y = 0;
    at.addScaledVector(u, Math.round(a / tx) * tx - a).addScaledVector(v, Math.round(b / ty) * ty - b);
    sun.position.copy(at).add(tv(-1.6 * hs, 8, 1.8));
    sun.target.updateMatrixWorld();
    if (RP.uF) RP.uF.value.set(w.x, w.z, RP.hid ? 0 : 1);
  }
  // what is shown: the lead-in ends where the move begins
  const rpArgs = (early) => ({ legs, lower, gTop, gLow, gear, mitts, THIGH, hand: S.hand, rec: RP, puck, net, blade, goalie: G, lead: early ? 0 : rpPlan(), joy: RP.joy, soft: SLOW.l > 2 });
  function rpPlan(ms) {
    const k = RP.n + ':' + RP.hit;
    if (RP.planK === k) return RP.lead;
    if (RP.planJ !== k) (RP.planJ = k), (RP.planning = rpPlanBy(k));
    const t = performance.now();
    while (!RP.planning.next().done) if (ms && performance.now() - t > ms) return null;
    RP.planJ = '';
    return RP.lead;
  }
  function* rpPlanBy(k) {
    RP.act = null;
    // how he is happy this time: read off the rush, but never the same twice running (on either rink)
    if (RP.kind == 'goal' && RP.joyK !== RP.hit) { let j = Math.abs(Math.floor(RP.hit * 997)) % 3; if (j === window.DANGLEJOY) j = (j + 1) % 3; window.DANGLEJOY = RP.joy = j; RP.joyK = RP.hit; } // (chosen once for each goal)
    RP.pk = RP.L.indexOf(puck);
    const t0 = RP.T[Math.max(0, RP.n - RP.K) % RP.K], off = RP.off > 0 ? RP.off : RP.hit - 0.3;
    yield;
    RP.bm = yield* rpBestBy(Math.max(t0 + 0.05, off - 3.6), off);
    RP.lead = RP.bm ? RP.bm[0] : off - 1.55;
    RP.act0 = RP.act;
    RP.planK = k;
  }
  // how much sooner the replay goes over to the picture with the goalie in it, in seconds of the rush (0: the cut as it was up to 0.60). Tried: 0.25, 0.35, 0.45, 0.7
  const RPSEE = 0.35;
  function rpStart() {
    rpFar();
    rpMats();
    for (const e of RP.nearG) e[0].geometry = e[2];
    const N = RP.now;
    rpKeep(N.d, N.b, 0, 0);
    rpKeepX(N.x, 0);
    N.a = RP.A.map((e, i) => { const o = N.a && N.a[i], r = e.a.array; return o && o.length == r.length ? (o.set(r), o) : r.slice(); });
    N.p = cam.position.clone();
    N.q = cam.quaternion.clone();
    N.f = cam.fov;
    N.tr = TR.material.opacity;
    N.h = halo.material.opacity;
    N.l = S.lamp;
    TR.material.opacity = halo.material.opacity = 0;
    RP.on = true;
    // a device that already needs most of the savings (SLOW) shows it softer: down to half as many dots, never under 0.8 (his tablet, 800 dots wide, plays at that). Play gets its own sharpness back at the end, both under the closed stripe
    RP.soft = SLOW.l > 2;
    RP.fr = RP.at = RP.fn = 0;
    if (RP.soft) R.setPixelRatio(Math.min(Q.dpr, Math.max(0.8, Q.dpr * 0.72))), size();
    // cut like on television: the move, the goal from behind the net, and once more from the side (the last two change places every other time)
    const t0 = RP.T[Math.max(0, RP.n - RP.K) % RP.K],
      t1 = RP.T[(RP.n - 1) % RP.K],
      h = RP.hit,
      off = RP.off > 0 ? RP.off : h - 0.3,
      seg = [],
      add = (view, from, to, v, slow) => (to = Math.min(to, view == 10 ? 1e9 : t1)) > (from = Math.max(from, t0)) + 0.08 && seg.push({ view, from, to, v, slow });
    RP.count++;
    // the move from down on the ice, then from the side with him and the goalie both in it, then the shot from out in front, a little above: the whole mouth of the net, and what he did
    RP.pk = RP.L.indexOf(puck);
    RP.off = off;
    // was there a toe drag? Then it is the replay's own moment: from the wide carry that sells it to the push out of it, slowly where the puck is on its way home (body.js has read it from the blade)
    const dg = (RP.dg = window.DANGLEBODY && rpMake().bake(rpArgs()) && RP.body.drag ? RP.body.drag() : null);
    // from well up the ice and nothing left out in between: the way in (4), his moves one after another in one go (7, a drag from close by: 8), the shot until the puck is in the mesh in one take (9), then him (10)
    const s0 = off - 0.60, end = RP.body && RP.body.till ? RP.body.till() : h + 1.3, bm = RP.bm, A = Math.max(t0 + 0.02, off - 3.9), drag = dg && dg.a - 0.55 > t0,
      s9 = (() => { // (where the shot takes over: in the calmest moment before it, never in the middle of a touch)
        if (RPSEE) { // (a beat where one move is over and the next has not begun: never with the puck half way across)
          const P = (RP.body && RP.body.track && RP.body.track.pull) || [], m0 = drag ? Math.max(Math.min(dg.b, off - 0.62), off - 0.47 - RPSEE) : off - 0.47 - RPSEE; let b = 9, r = m0;
          for (let t = Math.max(t0 + 0.3, m0 - (drag ? 0.02 : 0.40)); t <= Math.min(off - 0.36, m0 + 0.16); t += 0.02) { let c = Math.abs(t - m0) * (t > m0 ? 1.4 : 0.7) + 0.25 * rpBusy(t); for (const p of P) c += 0.9 * smooth(p.a - 0.02, p.a + 0.05, t) * (1 - smooth(p.b - 0.05, p.b + 0.02, t)); if (c < b) (b = c), (r = t); }
          return r;
        }
        let b = 9, r = s0;
        for (let t = Math.max(s0 - 0.04, drag ? Math.min(dg.b - 0.04, off - 0.50) : 0); t <= off - (drag ? 0.49 : 0.33); t += 0.02) { const c = rpBusy(t) + 0.6 * ((t - s0) / 0.28); if (c < b) (b = c), (r = t); }
        return r;
      })(),
      e7 = drag ? dg.a - 0.54 : s9, pre = drag ? rpBest(A, dg.a - 0.40, 2.2) : bm;
    if (drag) RP.act = RP.act0; // (how busy he is, over the whole of it again)
    RP.bs = RP.body && RP.body.side ? RP.body.side() : RP.side;
    const a7 = pre && pre[0] < e7 - 0.45 ? (pre[0] - 0.06 - A > 0.5 ? pre[0] - 0.06 : A) : e7;
    if (a7 > A + 0.3) add(4, A, a7, 1.12, 1.12); /* (a little quicker on the way in: the time goes to the finish) */
    if (a7 < e7) add(7, a7, e7, 0.9, 0.9);
    if (drag) add(8, e7 - 0.02, Math.max(dg.b + (RPSEE ? 0 : 0.05), s9), 0.78, 0.78);
    // a fake shot is a moment of its own. When the goalie goes for it, it is seen from behind him with the goalie in the picture, and in one go with the shot if that comes soon; otherwise from low in front, where the load shows best
    RP.fk = null;
    const fks = RP.body && RP.body.fakes ? RP.body.fakes().filter((f) => f.t - 0.5 > t0 && f.t < off - 0.36 && !(drag && f.t > dg.a - 0.45)) : [], fk = fks.filter((f) => f.bite).pop() || fks.pop();
    let s9_ = s9;
    if (fk) {
      const a = fk.t - 0.50, b = fk.t + 0.62, q = seg.splice(0);
      RP.fk = fk;
      if (fk.one && !drag) s9_ = a; // (one take, from the load of the fake to the net)
      else if (!drag) s9_ = clamp(fk.t + 0.42, s9, Math.max(s9, off - 0.34)); // (not before he has stopped and taken it back)
      for (const g of q) {
        if (g.to <= a + 0.05 || g.from >= b || g.view == 8) { seg.push(g); continue; }
        if (a - g.from > 0.45) seg.push({ ...g, to: a });
        if (!(fk.one && !drag) && !seg.some((e) => e.fk)) seg.push({ view: fk.cam ? 11 : 12, from: Math.max(t0, Math.min(a, a - g.from > 0.45 ? a : g.from)), to: Math.min(s9_, Math.max(b, s9_ - b < 0.45 && !drag ? s9_ : b)), v: 0.9, slow: 0.9, fk: 1 });
        if (!(fk.one && !drag) && g.to - b > 0.45) seg.push({ ...g, from: b });
      }
      for (let i = 1; i < seg.length; i++) if (seg[i].from < seg[i - 1].to - 0.03) seg[i].from = seg[i - 1].to;
      for (let i = seg.length - 1; i > 0; i--) if (seg[i].to - seg[i].from < 0.1) seg.splice(i, 1);
    }
    // the shot's picture lasts as long as he and the net fit into it together; then it is his turn
    let e9 = h + (RP.kind == 'goal' ? mix(0.32, 0.46, smooth(3.5, 6, rpWay(off, {}).z)) : 0.30);
    const sc = RP.body && RP.body.shotcam && RP.body.shotcam();
    if (sc) {
      const o = rpWay(off, {}), d = sc.d, th = Math.atan2(o.x, o.z) + sc.fi, half = Math.atan(Math.tan(0.59) * Math.min(1, innerWidth / innerHeight));
      for (let t = h + 0.10; t < e9; t += 0.02) {
        const e = t - off, c = rpWay(off + 0.42 * e + 0.145 * (1 - Math.exp(-e / 0.25)), {}), b = rpWay(t, {}), x = c.x + Math.sin(th) * d, z = c.z + Math.cos(th) * d, g = rpGoal(), a = Math.atan2(b.x - x, z - b.z) - Math.atan2(g.x - x, z - g.z);
        if (Math.abs(Math.atan2(Math.sin(a), Math.cos(a))) + 0.55 / Math.hypot(b.x - x, b.z - z) + 0.35 / Math.hypot(g.x - x, g.z - z) > 2 * half) { e9 = t; break; }
      }
    }
    add(9, s9_, e9, 0.84, 0.34);
    if (RP.kind == 'goal') add(10, clamp(e9 - 0.04, h + 0.18, h + 0.32), end, 0.84, 0.84);
    else add(2, h - 0.24, h + 0.5, 0.5, 0.26);
    RP.seg = seg;
    RP.si = 0;
    RP.segT = 0;
    RP.t = seg[0].from;
    RP.view = seg[0].view;
    RP.ran = 0;
    RP.p0 = RP.p9 = null;
    for (const e of RP.A) e.last = null;
    rpPaints(true);
    root.classList.add('rp');
    window.DANGLE?.rps?.('on', 0, RP.kind);
  }
  function rpStop() {
    RP.wait = 0;
    if (RP.cutT) clearTimeout(RP.cutT), (RP.cutT = 0), rpOpen();
    if (!RP.on) return;
    RP.on = false;
    if (RP.soft) (RP.soft = false), R.setPixelRatio(Q.dpr), size();
    if (RP.tr) RP.tr.visible = false;
    RP.done = true;
    RP.far.visible = false;
    rpPaints(false);
    for (const e of RP.nearG) e[0].geometry = e[1];
    const N = RP.now,
      D = N.d;
    for (let i = 0, k = 0; i < RP.L.length; i++, k += 10) {
      const o = RP.L[i];
      o.position.set(D[k], D[k + 1], D[k + 2]);
      o.quaternion.set(D[k + 3], D[k + 4], D[k + 5], D[k + 6]);
      o.scale.set(D[k + 7], D[k + 8], D[k + 9]);
      o.visible = !!N.b[i];
    }
    RP.X.forEach((o, i) => { o.matrix.fromArray(N.x, i * 16); o.matrixWorldNeedsUpdate = true; });
    rpJoin();
    RP.A.forEach((e, i) => { if (!rpSame(e.a.array, N.a[i])) { e.a.array.set(N.a[i]); e.a.needsUpdate = true; } e.v = e.a.version; });
    cam.position.copy(N.p);
    cam.quaternion.copy(N.q);
    cam.fov = N.f;
    cam.updateProjectionMatrix();
    cam.updateMatrixWorld();
    TR.material.opacity = N.tr;
    halo.material.opacity = N.h;
    S.lamp = N.l;
    rig.visible = lower.visible = sleeves.visible = true;
    LU.uLeg.value = 0.5;
    if (RP.body) RP.body.group.visible = false, RP.body.end();
    root.classList.remove('rp');
    window.DANGLE?.rps?.('off');
  }
  // the stripe that crosses the screen: whatever is under it changes while it covers everything
  // (there: it runs back, right to left, and says so; back again: forward, left to right, the name alone. It waits, closed, until the first new picture is drawn)
  // Whatever happens while it is closed or closing (a tap that starts the next rush, a flip, a page put away), it opens again: rpOpen is the one way out, asked for by the cut itself and by
  // rpStop when it calls a cut off, and a clock of its own (0.9 s) sees to it if neither came.
  const rpOpen = () => {
    const w = $('rpw'),
      n = RP.wn;
    clearTimeout(RP.wT);
    if (!w.className) return;
    const go = () => {
      if (n != RP.wn || !w.className) return;
      w.className = 'in out ' + RP.wk;
      clearTimeout(RP.wT);
      RP.wT = setTimeout(() => n == RP.wn && (w.className = ''), 420);
    };
    RP.wT = setTimeout(() => {
      requestAnimationFrame(() => requestAnimationFrame(go));
      RP.wT = setTimeout(go, 300); // (no pictures are drawn on a page out of sight)
    }, 16);
  };
  const rpWipe = (then) => {
    const w = $('rpw'),
      calm = matchMedia('(prefers-reduced-motion:reduce)').matches,
      n = (RP.wn = (RP.wn || 0) + 1);
    RP.wk = (RP.on ? 'f' : 'r') + (RP.kind == 'goal' ? '' : ' s');
    clearTimeout(RP.wT);
    clearTimeout(RP.cutT);
    w.className = '';
    void w.offsetWidth;
    if (!calm) w.className = 'in ' + RP.wk;
    RP.cutT = setTimeout(() => {
      RP.cutT = 0;
      try {
        if (host.on && S.wait) then();
      } finally {
        rpOpen();
      }
    }, calm ? 0 : 235);
    setTimeout(() => n == RP.wn && w.className && !/out/.test(w.className) && rpOpen(), 900);
    window.DANGLE?.rps?.('wipe', !RP.on, RP.kind);
  };
  // one frame of the wait: is it time, is one running? (true: this frame is taken care of)
  function rpFrame(dt) {
    if (!RP.on) {
      // he is worked out a little at a time while the puck lies in the net, so the replay starts without a hitch
      if (S.wait && !RP.done && RP.hit >= 0 && RP.n > 20 && !still && window.DANGLEBODY && (RP.kind == 'goal' || RP.best) && RP.wait > 0.03) {
        const ms = clamp(dt * 360, 2.5, 10);
        if (performance.now() - RP.thumb < 400) RP.set = false;
        else if (!rpWork(ms)) RP.set = false, RP.wait > 3.2 && (RP.done = true); // (not ready by then: no replay of this one, never the rest in one lump)
        else if (RP.planK !== RP.n + ':' + RP.hit) (RP.set = false), rpPlan(ms);
        else RP.set = !rpMake().bake || RP.body.bake(rpArgs(), ms);
      }
      if (S.wait && !RP.done && RP.hit >= 0 && RP.n > 20 && !RP.cutT && !still && (RP.kind == 'goal' || RP.best) && (RP.wait += dt) > (RP.kind == 'goal' ? 0.88 : 0.76) + (RP.set || !window.DANGLEBODY ? 0 : window.DANGLEGENTLE && !RP.ready ? 99 : 1.6)) { RP.done = true; rpWipe(rpStart); }
      return false;
    }
    RP.ran += dt;
    if (RP.soft) {
      // still under some 11 pictures a second: then it is no pleasure, and this visit has no more of them
      const now = performance.now();
      if (RP.at && RP.ran > 1 && now - RP.at < 1000 && ++RP.fn > 8) RP.fr = RP.fr ? RP.fr * 0.93 + (now - RP.at) * 0.07 : now - RP.at;
      RP.at = now;
      if (RP.fn > 40 && RP.fr > 90 && !RP.cutT) (RP.slowN = (RP.slowN | 0) + 1) > 2 && (RP.no = true), rpWipe(rpStop);
    }
    Q.n = Math.min(Q.n, -20); // (frames of a replay say nothing about how sharp play can be)
    let q = RP.seg[RP.si];
    if (RP.t >= q.to && RP.si < RP.seg.length - 1) {
      q = RP.seg[++RP.si];
      RP.t = q.from;
      RP.view = q.view;
      RP.segT = 0;
      RP.v = q.v;
    }
    const near = RP.t - RP.hit,
      fv = RP.fk ? RP.t - RP.fk.t : 9, slowF = (v) => (fv > -0.5 && fv < 0.7 ? mix(mix(v, 0.50, smooth(-0.40, -0.16, fv) * (1 - smooth(0.42, 0.62, fv))), 0.20, smooth(0.02, 0.09, fv) * (1 - smooth(0.25, 0.33, fv))) : v), // (the load is seen, what he sells and where he stops even more)
      v = slowF(q.view == 7 ? mix(1.06, mix(0.58, 0.42, rpSmall(RP.t)), rpBusy(RP.t)) : q.view == 8 ? mix(mix(q.v, 0.36, smooth(RP.dg.a - 0.20, RP.dg.a + 0.03, RP.t) * (1 - smooth(RP.dg.b - 0.10, RP.dg.b + 0.12, RP.t))), 1, RP.dg.h1 ? smooth(RP.dg.h0 - 0.05, RP.dg.h0 + 0.20, RP.t) * (1 - smooth(RP.dg.h1 - 0.22, RP.dg.h1, RP.t)) : 0) /* (held: the time he waits runs at its own speed) */ : q.view == 9 ? mix(mix(RPSEE && RP.t < RP.off - 0.20 ? mix(1, 0.62, rpBusy(RP.t) * (1 - smooth(RP.off - 0.40, RP.off - 0.24, RP.t))) * q.v : q.v, 0.50, smooth(RP.off + 0.04, RP.off + 0.14, RP.t) * (1 - smooth(RP.off + 0.26, RP.off + 0.40, RP.t))), 0.22, smooth(RP.off - 0.20, RP.off - 0.11, RP.t) * (1 - smooth(RP.off + 0.05, RP.off + 0.14, RP.t))) /* (the load at speed, the release slowly, the finish has a moment to be seen) */ : near > -0.1 && near < 0.14 ? q.slow : q.view == 0 && near > 0.14 ? mix(q.v, 0.72, smooth(0.2, 0.45, near)) : q.v); // (once it is in, on to his stop: a little quicker)
    RP.v = RP.ran == dt ? v : mix(RP.v, v, 1 - Math.exp(-dt * 14));
    RP.segT += dt;
    const t9 = RP.t;
    RP.t = Math.min(q.to, RP.t + dt * RP.v * 1.17);
    rpHear(t9, RP.t, RP.v); // (all of it a touch quicker: "like 5%", and again to make up for the longer way in)
    const l = rpShow(RP.t),
      f = l > 0 ? smooth(0, 0.35, (1 - l) / 0.45) * smooth(0, 0.55, l) : 0;
    rig.visible = lower.visible = true;
    LU.uLeg.value = 0;
    farInk.uniforms.k.value = ink.uniforms.k.value * 0.55; // (the goalie's outline: as fine as the skater's; play sets its own again)
    rpBody(RP.t);
    if (RP.body) RP.body.group.visible = true;
    sleeves.visible = false;
    rpTrail((RP.view == 7 || RP.view == 8 ? 1 : 0) * (1 - smooth(0, 0.10, RP.t - RP.off)));
    {
      // the way the puck went stays in the air for a moment: from the stick to where it is now
      const p = puck.getWorldPosition(RP.p1 ||= V()),
        fly = smooth(RP.off + 0.01, RP.off + 0.05, RP.t) * (1 - smooth(RP.hit - 0.02, RP.hit + 0.05, RP.t));
      (RP.p9 ||= V()).copy(p);
      if (fly > 0) rpAt(Math.max(RP.off, RP.t - 0.040), (RP.p0 ||= V()));
      else (RP.p0 ||= V()).copy(p);
      const d = (RP.pd ||= V()).copy(RP.p9).sub(RP.p0),
        l = d.length();
      if (RP.view == 9) puck.scale.multiplyScalar(1 + 0.95 * smooth(RP.off, RP.off + 0.10, RP.t) * smooth(5, 13, cam.position.distanceTo(p))); // (far away it is drawn a little larger: it has to be followed)
      TR.material.opacity = l > 0.05 ? fly * 0.5 : 0;
      if (l > 0.05) {
        TR.material.color.set('modern' == 'vintage' ? '#c9b48c' : '#a9c8e6');
        TR.position.copy(RP.p0);
        TR.quaternion.setFromUnitVectors(Y, d.divideScalar(l));
        TR.scale.set(0.030, l, 0.030);
        TR.updateMatrix();
      }
    }
    rpEye(clamp((RP.t - q.from) / (q.to - q.from), 0, 1));
    {
      // he never skates into the camera: that close he is left out of the picture, and stays out until the next cut (his feet come and go with every stride: measured to one of them, he flashed)
      const c = cam.position,
        a = legs[0].a.getWorldPosition(RP.p3 ||= V()),
        e = legs[1].a.getWorldPosition(RP.p4 ||= V());
      if (RP.segT < 0.03) RP.hid = false;
      if (RP.view == 2) RP.hid = true; // (the close-up of the save: the goalie's alone. The camera stands in the shooter's way there)
      if (Math.hypot(c.x - (a.x + e.x) / 2, c.z - (a.z + e.z) / 2) < 1.2) RP.hid = true;
      if (RP.hid) {
        rig.visible = lower.visible = false;
        if (RP.body) RP.body.group.visible = false;
      }
    }
    lampM.color.copy(lampOff).lerp(lampOn, f);
    glow.material.opacity = f * 0.6;
    lights(S.t + RP.ran, f * 0.55, l > 0 ? (1 - l) / 0.45 : -1);
    LU.uNear.value = 1 - smooth(5, 19, Math.hypot(cam.position.x, cam.position.z));
    rpSun();
    aimLights();
    if (RP.body) RP.body.view(cam);
    cheer(S.t + RP.ran, RP.kind == 'goal' ? 0.3 : 0.08);
    paintF = f;
    paint();
    if (RP.si == RP.seg.length - 1 && RP.t >= q.to && !RP.cutT) rpWipe(rpStop);
    return true;
  }
  // From the opening screen it starts like a penalty shot: the puck lies alone on the centre line and you skate on to it from your own half, at the speed
  // every rush starts with. Until the blade gets there the rush itself has not begun: nothing in it moves but the clock, and you are simply drawn that far back
  // up the ice, legs going. The frame the blade arrives is the usual first frame of a rush, to the last number (tin.py).
  const PRE = { t: 1.25, v: 4.2, S: {}, gl: {}, vis: {} },
    keep = (from, to) => {
      for (const k in from) if (typeof from[k] == 'number' && k != 't' && k != 'pre' && k != 'n') to[k] = from[k]; // all but the clocks (S.t, the goalie's frame count)
    };
  // The thumb already counts on the way to the puck, sideways only: he drifts to that side as in a rush and the stick goes out to where the puck lies, so
  // it is taken on the fly, to his left or his right. What the rush is handed is what it would have made of that thumb itself: body and its speed, a blade
  // at rest on the puck and behind it for the pull to the thumb, how long it has been held wide. The swing round itself only starts once he has the puck.
  // Untouched (S.pa 0), none of this runs and the pickup is the one it always was.
  const NEAR = { back: 0.5 }, // how far past the puck's line he may get on the side that leaves it on his backhand (m): a backhand reaches less
    LK = ['tx', 'ov', 'hs', 'hw', 'bx', '_bx', 'ox', 'hx', 'sd', 'sv', 'sa', 'face', 'side', 'dd', 'txo', 'txp', 'tx1', 'cx', 'cw', '_cw', 'cg', '_cg', 'yw', '_yw', 'cv', '_cv', 'hd', '_hd', 'busy', '_busy'],
    LV = new Float64Array(LK.length);
  function nearing(dt) {
    const h = S.hand,
      dir = Math.abs(S.tx) > 0.02 ? Math.sign(S.tx) : h,
      w = Math.abs(S.tx),
      side = Math.sign(S.tx) || S.hs || 1,
      n = Math.max(1, Math.ceil(dt * 240 - 0.01));
    sp(S, 'bx', h * Math.max(S.tx * 1.05 * h, -NEAR.back), 7.5, dt);
    // the blade comes down behind the puck, on the side the pull to the thumb will start from
    S.dd = dir;
    S.face = -dir;
    for (let i = 0; i < n; i++) swap(S.face, 44, dt / n);
    S.side = S.sd;
    S.ox = S.hx = -S.bx * smooth(0.5, 0.1, S.pre); // and out to where the puck lies, over the last strides
    // held wide: the clock for the swing is already running, as carve() keeps it
    if (side != S.hs) {
      S.hs = side;
      S.hw = S.ov = 0;
    }
    S.hw = w > HOLD.in ? Math.min(S.hw + dt * (1 + (1.6 * S.ov) / HOLD.past), HOLD.full + 0.1) : Math.max(0, S.hw - dt * 4);
    S.txo = S.txp = S.tx1 = S.tx; // a thumb held there, not one flicked there
  }
  // for the device report (#prof) only: what each flick of the thumb measured and what became of it, so a fake that would not come can be explained
  const FLK = (window.DANGLE && window.DANGLE.prof && window.DANGLE.prof.flick) || null;
  function frame(dt) {
    if (rpFrame(dt)) return;
    S.dt = dt;
    // a fake is a flick that STOPS: the thumb has to be all but still (or silent) when the wait is over; one still on the move gets a little longer to settle, then it was no fake
    if (P && P.jab && performance.now() - P.jab > 290) {
      FLK && FLK(`  no fake: never still within 290 ms (thumb speed at the end ${P.sp.toFixed(2)} px/ms, needs under 0.35)`);
      P.jab = 0;
    }
    // (still at the end of the wait, and still again a moment later: a dangle only passes through stillness as it turns round)
    if (P && P.jab && performance.now() - P.jab > 55 && !(P.sp < 0.35 || performance.now() - P.t > 25)) P.calm = 0;
    else if (P && P.jab && performance.now() - P.jab > 55 && !P.calm) P.calm = performance.now();
    else if (P && P.jab && P.calm && performance.now() - P.calm > 26) {
      FLK && FLK(`  FAKE, ${(performance.now() - P.jab).toFixed(0)} ms after the flick`);
      P.jab = P.up = P.calm = 0;
      const was = S.fk;
      fake(P.lean);
      // it began: the sideways part of that flick was the aim, so the puck goes back to where it was being held instead of sliding off to that side as a dangle
      if (S.fk > was) ((S.tx = P.sx), (S.ov = 0));
    }
    if (S.pre > 0) {
      const bz = S.bz,
        pz = S.pz,
        back = (S.pre = Math.max(0, S.pre - dt)) * PRE.v;
      S.t += dt;
      if (S.pa) nearing(dt);
      S.bz += back;
      if (!S.pa) S.pz += back; // (off his line the puck is drawn and felt where it really lies: still ahead)
      poseGear(dt);
      poseCam();
      S.bz = bz;
      S.pz = pz;
      puck.position.z = pz; // the puck stays where it lies
      draw();
      if (!S.pre) {
        // on it: whatever settled while skating up (a spring here and there) goes back to how a rush begins
        const pa = S.pa;
        if (pa) for (let i = 0; i < LK.length; i++) LV[i] = S[LK[i]];
        keep(PRE.S, S);
        keep(PRE.gl, gl);
        if (gl.vis) keep(PRE.vis, gl.vis);
        if (pa) {
          // all but where the thumb has taken him
          for (let i = 0; i < LK.length; i++) S[LK[i]] = LV[i];
          S.ovx = -S._bx; // the blade is still on the ice beside the puck while he moves across
        }
      }
      return;
    }
    step(dt);
    offBody(dt);
    const bx_ = S.bx,
      bz_ = S.bz;
    S.bx += OFS.x;
    S.bz += OFS.z;
    poseGear(dt);
    poseCam();
    draw();
    rpNote(dt);
    S.bx = bx_;
    S.bz = bz_;
  }
  // Before anyone plays, two rushes are run through out of sight: one saved, one scored, each with its stop. The engine compiles as it goes and the graphics
  // chip prepares each kind of drawing the first time it meets it. Done here, the first real rush is as smooth as the tenth. It stops for breath after each frame.
  function* rehearsal() {
    const show = R.render,
      { t, goals, shots, cheer: ch, lamp } = S,
      { mem, spots, lean, high } = gl,
      hands = [gl.hL.clone(), gl.hR.clone()],
      run = (seen) => {
        if (!seen) R.render = () => {};
        frame(1 / 40);
        R.render = show;
      };
    trying = true;
    const most = IRON.most;
    try {
      IRON.most = 0; // the save is a save and the goal a goal: left to chance, one load in ten rang the second off the post instead and the goal's own show went unrehearsed
      for (const goal of [false, true]) {
        gl.mem = [];
        gl.spots = [];
        S.user = true;
        reset();
        S.hold = true;
        S.v = PACE;
        S.bz = 15;
        for (let n = 0; S.phase == 'skate' && n < 60 && S.pz - gl.z > (goal ? 5 : 3.5); n++) {
          S.tx = (goal ? 0.65 : 0.55) * Math.sin(n * (goal ? 0.12 : 0.33));
          S.ty = goal && n > 20 ? -0.5 : 0;
          run(!goal && n == 30);
          yield;
        }
        shoot(goal ? 0.75 : 0.4, goal ? 0.84 : 0);
        for (let n = 0; n < 62; n++) {
          if (goal && n < 16) gl.x = -0.88;
          run(n == 18);
          yield;
        }
      }
      // and a third, shorter one for what the other two never meet: a fake shot held and let go, then a shot off the crossbar that knocks his bottle off
      // (the ring off the iron, the net, the bottle in the air and its squirt of water). The first fake or post in play then runs code that has run before.
      {
        gl.mem = [];
        gl.spots = [];
        S.user = true;
        reset();
        S.hold = true;
        S.v = PACE;
        S.bz = 15;
        for (let n = 0; S.phase == 'skate' && n < 44 && S.pz - gl.z > 4.5; n++) {
          S.tx = 0.5 * Math.sin(n * 0.2);
          if (n == 8) fake();
          run(false);
          yield;
        }
        IRON.force = 'bar';
        shoot(0.85, -0.84 * S.hand);
        IRON.force = '';
        for (let n = 0; n < 40; n++) {
          if (n < 14) gl.x = 0.88 * S.hand; // (he is kept out of its way)
          run(false);
          yield;
        }
      }
    } finally {
      IRON.force = '';
      IRON.most = most;
      // everything back as it was, also when it is cut short
      R.render = show;
      trying = false;
      Object.assign(S, { t, goals, shots, cheer: ch, lamp, bul: 0, user: false, hold: false });
      Object.assign(gl, { mem, spots, lean, high });
      gl.hL.copy(hands[0]);
      gl.hR.copy(hands[1]);
      crowdU.uA.value = ch;
      bulge(0, 0, 0);
      stride = roll = yaw = 0;
      reset();
      score();
      $('call').textContent = '';
    }
  }
  function size() {
    // (a wide desktop window: the game keeps to 1000 across, in the middle, with dark either side; the page says how wide)
    const w = window.DANGLEW ? window.DANGLEW() : innerWidth,
      h = window.DANGLEH ? window.DANGLEH() : innerHeight; // (the page knows its true height: see DANGLEH in the shell)
    {
      const p = R.getPixelRatio(),
        c = R.domElement;
      if (c.width != Math.floor(w * p) || c.height != Math.floor(h * p)) R.setSize(w, h, false); // the same size again would only wipe the picture
      snowM.material.uniforms.uH.value = h * p;
      MIR.setSize(Math.max(2, Math.round(w * p * 0.5)), Math.max(2, Math.round(h * p * 0.5)));
      iceU.uS.value.set(1 / Math.floor(w * p), 1 / Math.floor(h * p));
    }
    cam.aspect = w / h;
  }
  await breathe();
  addEventListener('resize', size);
  await breathe();
  size();

  // ---------- input ----------
  let P = null;
  await breathe();
  const cv = $('c');
  await breathe();
  const lead = () => window.DANGLE?.tips?.lead(S.shots) || 0; // the page may have a tip for this rush: 1, and he starts from further back so that there is time to read it
  function takeOver() {
    if (RP.on) rpStop();
    if (!S.user) {
      cut.z = gl.z;
      cut.t0 = S.t;
      S.user = true;
      reset();
      if (S.t != cut.t0) cut.t0 = S.t;
      if (still) cv.animate?.([{ opacity: 0 }, { opacity: 1 }], { duration: 420, easing: 'ease-out' }); // from the arena to centre ice
      else {
        cut.k = 0; // the camera comes back up the ice and down into your eyes while the opening screen clears
        cut.d = 0.9; // in your eyes with a good 0.35 s left to watch the blade reach the puck
        cut.w = 0;
        cut.t = 0;
        cut.live = true;
        S.pre = PRE.t; // and you skate on to the puck
        keep(S, PRE.S);
        keep(gl, PRE.gl);
        if (gl.vis) keep(gl.vis, PRE.vis);
        lead();
        S.cheer = Math.max(S.cheer, 0.2); // and the building stirs
      }
    } else if (S.wait) {
      const whip = !still && S.mode == 'play';
      if (whip) {
        cut.p.copy(cam.position);
        cut.q.copy(cam.quaternion);
        cut.f = cam.fov;
      }
      reset();
      if (whip) {
        // the next rush is already under way; the camera whips back up the ice to it from beside the goalie
        cut.v.set(0, 0, 0);
        cut.t = 0;
        cut.k = 0;
        cut.d = 0.42;
        cut.w = 9;
        cut.live = false;
        // and here too the puck lies at centre and you skate on to it, only shorter. With a tip to read he starts from further back, at the same pace as ever: time to read it with
        // nothing slowed down (he used to skate the short way at a third of the pace, and then had to leap up to speed at the puck: "It feels a bit weird")
        S.pre = lead() ? 1.6 : 0.72;
        keep(S, PRE.S);
        keep(gl, PRE.gl);
        if (gl.vis) keep(gl.vis, PRE.vis);
      } else cv.animate?.([{ opacity: 0.2 }, { opacity: 1 }], { duration: 300, easing: 'ease-out' }); // a soft cut to the next rush
    }
    SND && SND('go');
  }
  await breathe();
  addEventListener('pointerdown', () => ((Q.tap = performance.now()), Q.met || ((Q.met = true), (Q.n = Math.min(Q.n, -90)))), true); // (the first touch: the phone lets the pace go from 30 to 60 over the next moments, a grace of a second and a half)
  cv.addEventListener('pointerdown', (e) => {
    if (P) return;
    try {
      cv.setPointerCapture(e.pointerId);
    } catch {}
    P = { id: e.pointerId, x: e.clientX, y: e.clientY, vy: 0, vx: 0, t: e.timeStamp, far: 0, up: 0, jab: 0, sx: 0, lean: 0, sp: 0, calm: 0, cold: 0, bs: 0, bu: 0, ne: 0 };
    if (S.mode == 'play') {
      // The very first tap of a visit also wakes the phone's sound, which only a lifted thumb may do, and waking it stalls the page for a moment (90 ms measured
      // on an iPhone, in the middle of the title's flight to the corner). So that one start waits for the thumb to lift and the sound to be awake: the stall
      // comes before anything moves. A thumb held down starts it anyway after a quarter second.
      const a = window.DANGLE && window.DANGLE.audio;
      if (!S.user && a && a.state != 'running' && !window.DANGLE.soundOff)
        P.cold = setTimeout(() => {
          if (P && P.cold) {
            P.cold = 0;
            takeOver();
            S.hold = true;
          }
        }, 260);
      else {
        takeOver();
        S.hold = true;
      }
    }
  });
  await breathe();
  cv.addEventListener('pointermove', (e) => {
    if (!P || e.pointerId != P.id) return;
    const dx = e.clientX - P.x,
      dy = e.clientY - P.y,
      d = Math.max(1, e.timeStamp - P.t);
    P.far += Math.abs(dx) + Math.abs(dy);
    P.vy = mix(P.vy, -dy / d, 0.5);
    P.vx = mix(P.vx, dx / d, 0.5);
    P.x = e.clientX;
    P.y = e.clientY;
    P.t = e.timeStamp;
    if (S.mode != 'play') {
      S.orb[0] -= dx * 0.008;
      S.orb[1] = clamp(S.orb[1] + dy * 0.006, 0.03, 1.35);
      return;
    }
    // Thumb travel is measured against a phone's width on every screen (400 px at most): a tablet asks for the same sweep of the thumb as a phone, not a wider
    // one. (It was up to 560, so on a tablet a fake needed 40% more travel than on a phone, and a dangle more reach.)
    const w = Math.min(innerWidth, 400);
    if (dy < 0 && !P.up) P.sx = S.tx; // a run upward begins: where the puck was being held (a fake that leans to one side is aimed there, it is not stickhandling: see frame)
    const to = S.tx + (dx / w) * 2.7;
    S.tx = clamp(to, -0.66, 0.66);
    // the puck is out as far as it goes: any further leans you harder. Coming back lets go of that twice as fast, and the puck comes with the thumb at once
    S.ov = to != S.tx ? Math.min(HOLD.past, S.ov + Math.abs(to - S.tx)) : dx * S.tx < 0 ? Math.max(0, S.ov - (Math.abs(dx) / w) * 5.4) : S.ov;
    // a sharp flick straight up: a shot if the thumb lifts, a fake if it stays (see frame)
    P.up = dy < 0 ? P.up + Math.hypot(dx, dy) : 0; // (how far the thumb has gone on this run upward, along its own line: a flick at a corner goes as far as one straight up)
    // (a big one: fast, a good stretch of the screen, and well up rather than across, so stickhandling never sets it off)
    // (up to about 29 degrees off straight up: a thumb reaching from one side of the phone flicks on a slant, more so on its own side: Neil's fakes on the right kept turning into dangles)
    // A flick to a corner leans well over (a shot aims with it: see `up`), and a fake at that corner must be the same flick held: so the lean may be as much as the shot's,
    // while still more up than across. (Neil, a left shot: fakes to the right side of the net kept turning into dangles.)
    // (so: fast along its own line, a good stretch of the screen, and upward within about 40 degrees of straight up (flatter than that and held is a swing wide). What tells it from a dangle is that it STOPS: see frame)
    // The more it leans, the more it looks like a dangle pushed out and held ("I still fake shot a bit too often when trying to dangle"): so a leaning one has to be faster and longer
    // than a straight one (half as fast again and a third longer at 40 degrees), and past about 40 degrees it is never a fake.
    // (Neil: "make it a bit easier to do a fake shot": the flick may be a seventh slower (1.2 px/ms, was 1.4) and a sixth shorter (a fifth of the width, was 0.24), and the thumb
    // has longer to stop and need not be quite as still: see frame. What a leaning or backhand-side flick needs on top of that is as it was.)
    // (then: "now its slightly too easy to do a fake shot, reduce it just a bit": half way back: 1.3 px/ms, 0.22 of the width, 290 ms to stop, still under 0.35)
    const k_ = Math.abs(P.vx) / Math.max(0.01, P.vy);
    // With the puck on the backhand side a fake is rarely what was meant and a dangle usually is, so there it takes a bigger flick still: a third faster and a good deal longer.
    const bk_ = (S.px - S.bx) * S.hand > 0.3 || P.sx * S.hand > 0.3 ? 1 : 0;
    if (FLK) {
      P.ne++;
      if (P.vy > 0) ((P.bs = Math.max(P.bs, Math.hypot(P.vx, P.vy))), (P.bu = Math.max(P.bu, P.up)));
    }
    if (P.vy > 0 && k_ < 0.84 && Math.hypot(P.vx, P.vy) > 1.3 * (1 + 0.5 * k_) * (1 + 0.35 * bk_) && P.up > w * (0.22 + 0.1 * k_ + 0.09 * bk_)) {
      FLK && !P.jab && FLK(`flick counted: speed ${Math.hypot(P.vx, P.vy).toFixed(2)} px/ms, travel ${P.up.toFixed(0)} px, lean ${k_.toFixed(2)}${bk_ ? ', backhand side' : ''}`);
      ((P.jab = e.timeStamp), (P.lean = clamp(P.vx / Math.max(0.01, P.vy), -1, 1)));
    } else if (P.jab && ((Math.abs(dx) / d > 0.35 && Math.abs(dx) > 1.7 * Math.abs(dy)) || dy / d > 0.3)) {
      FLK && FLK(`  no fake: the thumb went on ${dy / d > 0.3 ? 'back down' : 'sideways'} (${(dx / d).toFixed(2)} across, ${(dy / d).toFixed(2)} down px/ms) ${(e.timeStamp - P.jab).toFixed(0)} ms after the flick`);
      P.jab = P.calm = 0;
    } // it didn't stop: it went on sideways (not just the tail of a slanted flick) or came straight back down. That is a dangle
    P.sp = Math.hypot(dx, dy) / d; // how fast the thumb is going now
    if (S.pre > 0) return void (S.pa = 1); // not on the puck yet: sideways already counts, pulling and pushing waits for the puck
    S.ty = clamp(S.ty - (dy / w) * (dy > 0 ? 2.5 : 1.5), -0.7, 0.42);
  });
  await breathe();
  const up = (e) => {
    if (!P || e.pointerId != P.id) return;
    const live = e.timeStamp - P.t < 90,
      side = Math.abs(P.vx),
      lift = P.vy / Math.max(0.01, side), // how steep the flick is
      // from further out a flick along the ice, mostly sideways, is a low shot to that corner. In tight it's the end of a deke
      flat = live && S.pz - gl.z > 5.2 && side > 0.4 && lift > -0.35 && lift < 0.85,
      f = live ? clamp(P.vy * 0.75, 0, 1) * (flat ? smooth(0.5, 0.85, lift) : 1) : 0,
      // up and to one side picks that corner. A sweep across with hardly any lift is still a deke, and straight up goes where the puck is
      k = side / Math.max(0.01, P.vy),
      aim = flat ? Math.sign(P.vx) * 0.8 : live && P.vy > 0.25 && k > 0.3 && k < 2.6 ? Math.sign(P.vx) * mix(0.6, 0.84, smooth(0.3, 0.75, k)) : 0,
      far = P.far,
      cold = P.cold;
    FLK && S.user && S.mode == 'play' && FLK(`thumb up (${e.type == 'pointerup' ? 'lifted' : 'CANCELLED BY THE DEVICE'}): held ${(e.timeStamp - P.t).toFixed(0)} ms since its last move, ${P.ne} moves, moved ${far.toFixed(0)} px in all; best upward speed ${P.bs.toFixed(2)} (a fake needs 1.3), longest upward run ${P.bu.toFixed(0)} px (needs ${(Math.min(innerWidth, 400) * 0.22).toFixed(0)}); ${S.mode == 'play' && e.type == 'pointerup' && far > 24 ? 'shot with power ' + f.toFixed(2) : 'no shot'}`);
    P = null;
    S.hold = false;
    if (cold) {
      clearTimeout(cold);
      if (S.mode == 'play' && e.type == 'pointerup') {
        const a = window.DANGLE.audio;
        let did = 0;
        const go = () => did++ || requestAnimationFrame(takeOver);
        if (a.state == 'running') go();
        else {
          a.addEventListener('statechange', go, { once: true });
          setTimeout(go, 350);
        }
      }
    }
    if (S.mode == 'play' && e.type == 'pointerup' && far > 24) shoot(f, aim);
  };
  await breathe();
  cv.addEventListener('pointerup', up);
  await breathe();
  cv.addEventListener('pointercancel', up);
  await breathe();
  const keys = { ArrowLeft: [-0.66, 0], ArrowRight: [0.66, 0], ArrowUp: [null, 0.4], ArrowDown: [null, -0.7] };
  await breathe();
  addEventListener('keydown', (e) => {
    if (e.target.tagName == 'BUTTON' && e.key == ' ') return;
    if (S.mode != 'play') return;
    const k = keys[e.key];
    if (k) {
      e.preventDefault();
      takeOver();
      S.hold = true;
      if (k[0] != null) ((S.tx = k[0]), (S.ov = e.repeat ? HOLD.past : 0), S.pre > 0 && (S.pa = 1));
      else if (!(S.pre > 0)) S.ty = k[1]; // not on the puck yet
    } else if (e.key == ' ' && S.user) {
      e.preventDefault();
      shoot(0.6);
    }
  });
  function view(m) {
    S.mode = m;
    P = null;
    S.hold = false;
    reset();
    S.orb = m == 'gear' ? [2.55, 0.5] : [0.45, 0.14];
    if (m == 'gear') {
      S.bz = 9;
      S.pz = 7.18;
    }
    if (m == 'goalie') {
      S.bz = 12;
      S.pz = 10.4;
    }
    S.swing = 0;
  } // goalie and gear are model views, used when working on the art
  function screen(n) {
    if (screen.now != n && !trying) {
      // the words fade out as a rush starts: until they're gone they stay what they were, no jump back to the opening screen
      $('ui').classList.toggle('again', n == 'wait' || (n == 'play' && screen.now == 'wait'));
      if (n == 'title' && screen.now) {
        // home again: the pieces of the opening screen come back in the way they left
        $('ui').classList.add('back');
        setTimeout(() => $('ui').classList.remove('back'), 480);
      }
      if (n != 'play') $('go').textContent = (matchMedia('(hover:hover) and (pointer:fine)').matches ? 'Click' : 'Tap') + (n == 'wait' ? ' for next shot' : ' to start'); // a mouse clicks
      screen.now = n;
      root.className = 'look ' + n;
    }
  }
  function setHand(h) {
    S.hand = h;
    if (!bottle.live) seatBottle();
    stickH = h; // nothing to repaint: the other hand's stick is the same picture with its two rows changed over (poseStick picks the row)
    $('hL').setAttribute('aria-pressed', h > 0);
    $('hR').setAttribute('aria-pressed', h < 0);
    try {
      localStorage.setItem('dangle-hand', h);
    } catch {}
  }
  // between shots, picking a side also starts the next rush: no second tap
  // a tap anywhere on the toggle flips it; between shots it also starts the next rush, no second tap
  $('hL').onclick = $('hR').onclick = () => (setHand(-S.hand), S.wait && takeOver());
  // Back to the opening screen is a fresh start: the count of goals and shots goes back to nothing and the goalie forgets what he has seen of you (in both rinks: each hears of it)
  addEventListener('dangle-home', () => {
    S.goals = S.shots = S.dry = 0;
    ledTo.copy(ledWarm);
    ledNew = true;
    tally.length = form.length = 0;
    gl.mem = [];
    gl.spots = [];
    gl.lean = gl.high = 0;
    score();
    dots();
  });
  await breathe();
  $('home').onclick = () => {
    dispatchEvent(new Event('dangle-home'));
    const v = S.phase == 'skate' && S.user ? S.v : 0,
      { s: vs, c: vc } = arc;
    S.user = false;
    P = null;
    S.hold = false;
    reset();
    if (!still && S.mode == 'play') {
      // the way home: from where you stood out to the drifting view, quicker than the way in
      cut.p.copy(cam.position);
      cut.q.copy(cam.quaternion);
      cut.f = cam.fov;
      cut.v.set(-vs * v, 0, -vc * v);
      cut.t = 0;
      cut.k = 0;
      cut.d = 0.55;
      cut.w = 0;
      cut.live = false;
    }
  };
  try {
    if (localStorage.getItem('dangle-hand') == '-1') setHand(-1);
  } catch {}

  const boot = (d) => {
    if (d?.n) {
      S.goals = d.g;
      S.shots = d.n;
      score();
    }
    if (d?.h == -1) setHand(-1);
  };
  await breathe();
  boot(state);
  // solid things draw near to far, so pixels hidden behind your arms or the goalie are never shaded
  {
    const ord = (g, n) =>
      g.traverse((o) => {
        if (o.isMesh && !o.material.transparent) o.renderOrder = n;
      });
    ord(stands, 6);
    ord(crowd, 5);
    ord(net, -1);
    ord(G, -2);
    ord(suit, -2);
    ord(rig, -3);
    ord(lower, -3);
  }
  await breathe();
  scene.traverse((o) => {
    if (o.material) o.material.forceSinglePass = true;
  }); // glass and netting in one pass: the default draws them twice and rebuilds the material each time
  {
    const hid = [],
      cull = []; // whatever is behind the camera or off to the side gets drawn once too: its picture and its points are handed over now, not the first time you look that way
    scene.traverse((o) => {
      if (!o.visible) {
        hid.push(o);
        o.visible = true;
      }
      if (o.frustumCulled && (o.isMesh || o.isPoints)) {
        cull.push(o);
        o.frustumCulled = false;
      }
    });
    snowM.geometry.setDrawRange(0, 1);
    cam.layers.enable(1);
    cam.position.set(0, 1.6, 9);
    cam.updateMatrixWorld();
    for (const t of [iceTex, skidM.material.map, board.t]) R.initTexture(t);
    R.shadowMap.needsUpdate = true;
    {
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
    R.render(scene, cam);
    hid.forEach((o) => (o.visible = false));
    cull.forEach((o) => (o.frustumCulled = true));
  }
  // Less to clear away. three.js remembers the last value it sent to the graphics side for every number a shader takes (so as not to send it twice) in ordinary
  // lists, and Chrome's engine turns every fraction written into such a list into a small throw-away object: about 30 KB of them a frame, half of everything the
  // game leaves behind, and the engine stops now and then to clear them away. The three kinds that make nearly all of it (4x4 and 3x3 matrices, triples) get a list
  // of plain numbers and a setter of their own here, which does exactly what three.js's does: compare with what was sent, send only what differs. A further 8 KB a
  // frame came from every shape saying "draw all of me" as infinity, which that engine also keeps as an object: they say a thousand million instead, and three.js
  // cuts both down to the shape's real size all the same. (Safari keeps fractions as they are: nothing changes there.) Should three.js ever be laid out
  // differently, nothing is found and nothing is touched. Run once everything has been drawn once, and again after the run-through.
  const lean = (() => {
    let M4, M3, V3;
    const m4 = new Float32Array(16),
      m3 = new Float32Array(9),
      each = (seq, f) => {
        for (const u of seq) u.seq ? each(u.seq, f) : f(u);
      },
      mine = (u, n, f) => {
        if (u.cache.length && u.cache.length != n) return; // (not the kind it was taken for: left alone)
        const c = new Float64Array(n).fill(NaN); // (nothing sent yet: whatever comes first differs)
        if (u.cache.length == n) c.set(u.cache);
        u.cache = c;
        u.setValue = f;
      };
    function set4(g, v) {
      const c = this.cache,
        e = v.elements;
      if (e === undefined) return M4.call(this, g, v);
      if (c[0] === e[0] && c[1] === e[1] && c[2] === e[2] && c[3] === e[3] && c[4] === e[4] && c[5] === e[5] && c[6] === e[6] && c[7] === e[7] && c[8] === e[8] && c[9] === e[9] && c[10] === e[10] && c[11] === e[11] && c[12] === e[12] && c[13] === e[13] && c[14] === e[14] && c[15] === e[15]) return;
      for (let i = 0; i < 16; i++) c[i] = m4[i] = e[i];
      g.uniformMatrix4fv(this.addr, false, m4);
    }
    function set3(g, v) {
      const c = this.cache,
        e = v.elements;
      if (e === undefined) return M3.call(this, g, v);
      if (c[0] === e[0] && c[1] === e[1] && c[2] === e[2] && c[3] === e[3] && c[4] === e[4] && c[5] === e[5] && c[6] === e[6] && c[7] === e[7] && c[8] === e[8]) return;
      for (let i = 0; i < 9; i++) c[i] = m3[i] = e[i];
      g.uniformMatrix3fv(this.addr, false, m3);
    }
    function setV(g, v) {
      const c = this.cache;
      if (v.x !== undefined) {
        if (c[0] !== v.x || c[1] !== v.y || c[2] !== v.z) {
          g.uniform3f(this.addr, v.x, v.y, v.z);
          c[0] = v.x;
          c[1] = v.y;
          c[2] = v.z;
        }
      } else if (v.r !== undefined) {
        if (c[0] !== v.r || c[1] !== v.g || c[2] !== v.b) {
          g.uniform3f(this.addr, v.r, v.g, v.b);
          c[0] = v.r;
          c[1] = v.g;
          c[2] = v.b;
        }
      } else V3.call(this, g, v);
    }
    return () => {
      const P = R.info.programs;
      if (!Array.isArray(P) || !P.every((p) => typeof p.getUniforms == 'function' && Array.isArray(p.getUniforms().seq))) return;
      const all = (f) => P.forEach((p) => each(p.getUniforms().seq, (u) => typeof u.setValue == 'function' && Array.isArray(u.cache) && f(u)));
      all((u) => {
        if (u.id == 'modelViewMatrix') M4 ??= u.setValue;
        if (u.id == 'normalMatrix') M3 ??= u.setValue;
        if (u.id == 'diffuse') V3 ??= u.setValue;
      });
      all((u) => (u.setValue === M4 ? mine(u, 16, set4) : u.setValue === M3 ? mine(u, 9, set3) : u.setValue === V3 && mine(u, 3, setV)));
      scene.traverse((o) => {
        const d = o.geometry?.drawRange;
        if (d && d.count === Infinity) d.count = 1e9;
      });
    };
  })();
  await breathe();
  const slimmed = LITE[1] || SLOW.light ? slim().catch(() => {}) : null; // (in its own time: the picture is the same either way)
  lean();
  await breathe();
  if (!calm && $('home').animate) glints();
  await breathe();
  $('msg').remove();
  await breathe();
  await breathe();
  reset();
  await breathe();
  if (/#still/.test(location.hash)) {
    // prettier-ignore
    window.G={S,gl,IRON,LEAN,SHARP,fake,step,frame,view,reset,shoot,R,rehearsal,arc};
  } else {
    document.fonts?.load('40px Bowl').catch(() => {}); // the big letters are ready before the first save
    const first = host.quick();
    host.warm = true; // everything is built; what is left is the run-through, which can be cut short
    for (const _ of rehearsal()) {
      if (!first && host.quick()) break; // someone has flipped to this rink and is waiting
      await breathe();
    }
    frame(1e-5); // one whole frame now, mirror and shadows included: the first one you see is like all the others
    lean();
    let last = 0,
      owe = 0,
      sm = 0.0167;
    requestAnimationFrame(function loop(t) {
      if (Q.half && t - last < Q.half * 1.5) return void requestAnimationFrame(loop);
      // the same burst while playing: the extra frames are passed over, so the picture keeps its even 60. If they keep coming for most of a second the screen really has changed
      if (Q.q > 15 && t - last < 11) {
        if (++Q.fast < 34) return void requestAnimationFrame(loop);
        Q.q = Q.fast = Q.gaps.length = 0;
      } else if (Q.fast > 0) Q.fast -= 0.25;
      const gap = t - last;
      last = t;
      pace(gap);
      slowly(gap);
      sm = beat(gap);
      let dt = sm;
      if ((LITE[5] || SLOW.l >= 1) && Q.q) {
        // a late frame moves the picture on by little more than a usual one, and what is owed is made up over the next few: the stick slides through a hitch, it does not jump
        owe = owe + dt > 0.1 ? 0 : owe + dt;
        if (owe) owe -= dt = Math.min(owe, Math.max((Q.q / 1000) * 1.25, owe * 0.6));
      }
      if (!(still && !S.user && S.mode == 'play' && t > 400)) frame(dt);
      requestAnimationFrame(loop);
    });
  }
  // what the switch needs: where things stand, carry on from there, stop, and give memory back
  host.state = () => ({ g: S.goals, n: S.shots, h: S.hand, e: S.dry || 0, y: [...tally], t: S.t, x: gl.x, q: Q.dpr, r: Q.refl, k: [Q.held, Q.cut, Q.was, Q.full, Q.back], w: !!S.wait });
  await breathe();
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
  await breathe();
  host.ahead = () => !!RP.going && !RP.ready && !RP.no;
  if (!still && !LITE[1]) rpAll(rpStore());
  rpAhead();
  host.rest = () => {
    if (RP.on) rpStop();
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
  await breathe();
  host.eye = () => [cam.position.x, cam.position.y, cam.position.z, cam.rotation.x, cam.rotation.y, cam.fov, S.bz, S.px, S.pz, S.pre]; // for the checks: where the camera is
  DANGLE.prof?.rink(host, { Q, R, S });
  await breathe();
  host.kill = () => {
    host.on = false;
    R.dispose();
    R.forceContextLoss();
  };
}
};
