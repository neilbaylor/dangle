s=open('index.html').read()
def r(a,b,n=1):
  global s
  assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
# ---- the turntable
r("  scene.add(world); // everything that reflects in the ice\n","""  scene.add(world); // everything that reflects in the ice
  // You, the puck and the goalie live on a turntable around the net. Swinging out wide turns the table: to each other you are always head on,
  // while the rink, the net and the ice stay where they are. `low` is the same for what lies on the ice and has no reflection.
  const sim = new T.Group(),
    low = new T.Group(),
    arc = { a: 0, c: 1, s: 0 };
  world.add(sim);
  scene.add(low);
  function turn(a) {
    arc.a = a;
    arc.c = Math.cos(a);
    arc.s = Math.sin(a);
    sim.rotation.y = low.rotation.y = a;
  }
  const outX = (x, z) => x * arc.c + z * arc.s, // from the table to the rink
    outZ = (x, z) => z * arc.c - x * arc.s,
    onTable = (x, y, z) => V(x * arc.c - z * arc.s, y, x * arc.s + z * arc.c); // and back
""")
for k in("rig","puck","lower","G"): r(f"  world.add({k});\n",f"  sim.add({k});\n")
r("    m.layers.set(1); // not in the mirror\n    scene.add(m);","    m.layers.set(1); // not in the mirror\n    low.add(m);")
r("  bank.frustumCulled = false;\n  scene.add(bank);","  bank.frustumCulled = false;\n  low.add(bank);")
r("  scene.add(skidM);","  low.add(skidM);")
i=s.index("  const plumes = [0, 1].map(");j=s.index("    scene.add(m);",i);assert j-i<3500;s=s[:j]+"    low.add(m);"+s[j+len("    scene.add(m);"):]
r("if (![rig, puck, lower, G, glow].includes(o))","if (![sim, glow].includes(o))")
# snow and trail stay on the ice
r("      snowLie[sn] = lie;\n      sn = (sn + 1) % SN;\n      SW[o] = x + (Math.random() - 0.5) * 0.1;","      snowLie[sn] = lie;\n      sn = (sn + 1) % SN;\n      SW[o] = X + (Math.random() - 0.5) * 0.1;")
r("  function spray(x, y, z, vx, vy, vz, n, k = 1, lie = 0) {\n","  function spray(x, y, z, vx, vy, vz, n, k = 1, lie = 0) {\n    const X = outX(x, z),\n      Z = outZ(x, z),\n      VX = outX(vx, vz),\n      VZ = outZ(vx, vz);\n")
r("      SW[o + 2] = z + (Math.random() - 0.5) * 0.1;\n      SW[o + 3] = vx + (Math.random() - 0.5) * 1.1;","      SW[o + 2] = Z + (Math.random() - 0.5) * 0.1;\n      SW[o + 3] = VX + (Math.random() - 0.5) * 1.1;")
r("      SW[o + 5] = vz + (Math.random() - 0.5) * 1.1;","      SW[o + 5] = VZ + (Math.random() - 0.5) * 1.1;")
r("    SW[o] = x;\n    SW[o + 1] = 0.05;\n    SW[o + 2] = z;\n    SW[o + 3] = vx + (Math.random() - 0.5) * 0.7;","    SW[o] = outX(x, z);\n    SW[o + 1] = 0.05;\n    SW[o + 2] = outZ(x, z);\n    SW[o + 3] = outX(vx, vz) + (Math.random() - 0.5) * 0.7;")
r("    SW[o + 5] = vz + (Math.random() - 0.5) * 0.7;","    SW[o + 5] = outZ(vx, vz) + (Math.random() - 0.5) * 0.7;")
r("""        const l = trail[0];
        if (!l || Math.hypot(l[0] - S.px, l[1] - S.pz) > 0.045) {
          trail.unshift([S.px, S.pz]);""","""        const l = trail[0],
          wx = outX(S.px, S.pz),
          wz = outZ(S.px, S.pz);
        if (!l || Math.hypot(l[0] - wx, l[1] - wz) > 0.045) {
          trail.unshift([wx, wz]);""")
r("|| [S.px, S.pz],\n        b = trail","|| [outX(S.px, S.pz), outZ(S.px, S.pz)],\n        b = trail")
r("crumb.material.uniforms.v.value.set(S._bx || 0, -S.v, 0);","{\n      const v = (S._bx || 0) + S.lat,\n        w = -Math.sqrt(Math.max(0, S.v * S.v - S.lat * S.lat));\n      crumb.material.uniforms.v.value.set(outX(v, w), outZ(v, w), 0);\n    }")
# shot trail
r("    TR.position.copy(r.a);\n    TR.quaternion.setFromUnitVectors(Y, d.divideScalar(l));","    TR.position.set(outX(r.a.x, r.a.z), r.a.y, outZ(r.a.x, r.a.z));\n    TR.quaternion.setFromUnitVectors(Y, d.set(outX(d.x, d.z), d.y, outZ(d.x, d.z)).divideScalar(l));")
r("      halo.position.set(S.px, S.py + 0.03, S.pz);","      halo.position.set(outX(S.px, S.pz), S.py + 0.03, outZ(S.px, S.pz));")
# glove pocket
r("applyMatrix4(mitt.matrixWorld);\n      const k = smooth(0.1, 0.24, t);","applyMatrix4(mitt.matrixWorld);\n      sim.worldToLocal(PK);\n      const k = smooth(0.1, 0.24, t);")
r("    mitt.getWorldQuaternion(PQ);","    sim.worldToLocal(PK);\n    mitt.getWorldQuaternion(PQ).premultiply(TILT.setFromAxisAngle(Y, -arc.a));")
# collision
r("    G.updateMatrixWorld(true);\n    const a = V(),","    sim.updateWorldMatrix(true, false);\n    G.updateMatrixWorld(true);\n    const x1 = outX(S.px, S.pz),\n      z1 = outZ(S.px, S.pz),\n      x0 = outX(x, z),\n      z0 = outZ(x, z);\n    const a = V(),")
r("      a.set(x, y, z).applyMatrix4(INV);\n      b.set(S.px, S.py, S.pz).applyMatrix4(INV).sub(a);","      a.set(x0, y, z0).applyMatrix4(INV);\n      b.set(x1, S.py, z1).applyMatrix4(INV).sub(a);")
r("    return hit;\n  }\n  function step(raw)","    return hit && onTable(hit.x, hit.y, hit.z);\n  }\n  function step(raw)")
# ---- state
r("      this.v = -0;\n      this.kick = -0;","      this.lat = -0; // speed sideways, round the net\n      this._lat = -0;\n      this.hs = 1; // which side the puck is being held out on, and for how long\n      this.hw = -0;\n      this.cy = -0;\n      this._cy = -0;\n      this.v = -0;\n      this.kick = -0;")
r("    S.px = 0;\n    S.pz = S.bz - 1.82;\n    trail.length = 0;","    S.px = 0;\n    S.pz = S.bz - 1.82;\n    S.lat = S.hw = S.cy = gl.yl = 0;\n    turn(0);\n    trail.length = 0;")
i=s.index('  const gl = {');s=s[:i]+"  const gl = {\n    yl: -0, // how far he is behind in turning to face you\n    _yl: -0,"+s[i+len('  const gl = {'):]
# ---- steering
r("""      const g = S.bz - gl.z;
      S.v += (9 - S.v) * (1 - Math.exp(-dt * 2.6));
      S.bz -= S.v * dt;
""","""      S.v += (9 - S.v) * (1 - Math.exp(-dt * 2.6));
      if (S.user) carve(dt);
      S.bz -= Math.sqrt(S.v * S.v - S.lat * S.lat) * dt;
""")
r("  function step(raw) {\n","""  // Skate where you hold the puck. A deke passes through the edge of your reach and is gone; holding it out there, or pushing past the edge, leans you that way.
  // Always at full speed: what goes sideways comes off what goes forward. Let the puck come back in and you head for the net from wherever you are.
  function carve(dt) {
    const w = Math.abs(S.tx),
      side = Math.sign(S.tx) || 1;
    if (side != S.hs) {
      S.hs = side;
      S.hw = 0;
    }
    S.hw = w > HOLD.in ? Math.min(S.hw + dt, HOLD.full + 0.1) : Math.max(0, S.hw - dt * 4);
    const x = S.bz * arc.s * side, // how far out over the rink already
      room = (1 - smooth(0.62, 0.92, arc.a * side)) * (1 - smooth(6.5, 9.5, x));
    sp(S, 'lat', side * HOLD.v * smooth(HOLD.wait, HOLD.full, S.hw) * smooth(HOLD.in, HOLD.in + 0.14, w) * room * smooth(3, 8, S.v), 4.2, dt);
    const d = (S.lat * dt) / Math.max(S.bz, 1.6);
    turn(arc.a + d);
    // he doesn't come round with you for free: he has to push across and turn to face you
    gl.x = clamp(gl.x - gl.z * d * HOLD.slip, -0.88, 0.88);
    gl.yl = clamp(gl.yl - d, -0.6, 0.6);
  }
  const HOLD = { in: 0.42, wait: 0.12, full: 0.4, v: 5.4, slip: 1 };
  function step(raw) {
""")
r("    // goalie brain: tracks late, and bites on a hard fake\n","    sp(gl, 'yl', 0, 7, dt);\n    sp(S, 'cy', 0, 7, dt);\n    // goalie brain: tracks late, and bites on a hard fake\n")
r("    G.rotation.y = clamp(VG.look * 0.16, -0.35, 0.35) * (1 - d * 0.6);","    G.rotation.y = clamp(VG.look * 0.16, -0.35, 0.35) * (1 - d * 0.6) + gl.yl;")
# ---- shooting from an angle
r("(S.user && S.pz > 17.6)","(S.user && outZ(S.px, S.pz) > 17.6)")
r("      x = clamp(S.px * 0.72 + S.vx * 0.017 + dg, -0.82, 0.82),\n","      nx = clamp((S.px * 0.72 + S.vx * 0.017 + dg) / Math.max(0.55, arc.c), -0.82, 0.82), // where it crosses the goal line, from post to post\n")
r("      d = Math.hypot(S.px - x, S.pz),\n      sp = 23;\n    S.shot = { a: V(S.px, 0.02, S.pz), b: V(x, y, -0.1), T: d / sp,","      b = onTable(nx, y, -0.1),\n      x = b.x,\n      d = Math.hypot(S.px - x, S.pz - b.z),\n      sp = 23;\n    // from here on the table stands still: what was turning becomes plain sideways speed, and the head eases out of the turn\n    S._bx = (S._bx || 0) + S.lat;\n    S._cy = S.lat / Math.max(S.bz, 1.6);\n    S.cy = 0;\n    S.v = Math.sqrt(S.v * S.v - S.lat * S.lat);\n    S.lat = 0;\n    S.shot = { a: V(S.px, 0.02, S.pz), b, nx, T: d / sp,")
r("    s.T = Math.hypot(S.px - s.b.x, s.a.z) / 23;","    s.T = Math.hypot(S.px - s.b.x, s.a.z - s.b.z) / 23;")
r("      if (S.mode == 'play' && S.pz < 0.02 && Math.abs(S.px) < 0.86) {\n        const x = S.px,\n          z = S.pz;","      const wx = outX(S.px, S.pz);\n      if (S.mode == 'play' && outZ(S.px, S.pz) < 0.02 && Math.abs(wx) < 0.86) {\n        const x = S.px,\n          z = S.pz;")
r("        S.bx2 = x;\n        S.by2 = 0.1;\n        S.shot = { a: V(x, 0.02, z), b: V(x * 0.7, 0.02, -0.8),","        S.bx2 = wx;\n        S.by2 = 0.1;\n        S.shot = { a: V(x, 0.02, z), b: onTable(wx * 0.7, 0.02, -0.8),")
r("        S.bx2 = s.b.x;\n        S.by2 = s.b.y;\n        S.shot = { a: V(s.b.x, s.b.y, -0.1), b: V(s.b.x * 0.8, 0.02, -0.75),","        S.bx2 = s.nx;\n        S.by2 = s.b.y;\n        S.shot = { a: s.b.clone(), b: onTable(s.nx * 0.8, 0.02, -0.75),")
# every way a rush can end hands the sideways speed over
r("  function finish(k, t, c) {\n    S.phase = k;","  function finish(k, t, c) {\n    if (S.lat) {\n      S._bx = (S._bx || 0) + S.lat;\n      S._cy = S.lat / Math.max(S.bz, 1.6);\n      S.lat = 0;\n    }\n    S.phase = k;")
# ---- the stop
r("      S.veer = S.veer || (S.bx >= gl.x ? 1 : -1);","      S.veer = S.veer || (S.bx + (S._bx || 0) * 0.35 >= gl.x ? 1 : -1); // round him on the side he is already heading for")
r("        S.stopX = S.veer * mix(2.2, 1.05, smooth(2.4, 4.3, S.stopZ));","        S.stopX = S.veer * Math.max(mix(2.2, 1.05, smooth(2.4, 4.3, S.stopZ)), S.veer * (S.bx + (S._bx || 0) * 0.3));")
# ---- body and head
r("    const v = S._bx || 0,\n      on = S.phase == 'skate' && S.mode == 'play';","    const v = (S._bx || 0) + S.lat,\n      on = S.phase == 'skate' && S.mode == 'play';")
r("clamp(a * 0.034, -0.38, 0.38) : 0, 11, dt);","clamp(a * 0.034 + S.lat * 0.034, -0.4, 0.4) : 0, 11, dt);")
r("clamp(Math.atan2(-v, S.v), -0.5, 0.5)","clamp(Math.atan2(-v, Math.sqrt(Math.max(1, S.v * S.v - S.lat * S.lat))), -0.7, 0.7)")
r("clamp((gl.x * 0.3 + S.px * 0.4 - S.bx) * -0.16, -0.16, 0.16) - yaw)","clamp((gl.x * 0.3 + S.px * 0.4 - S.bx) * -0.16, -0.16, 0.16) - S.lat * 0.013 - yaw)")
r("    cam.updateProjectionMatrix();\n    const gz = S.mode == 'goalie';","    if (arc.a || S.cy) {\n      // all of the above is on the table; now turn the head with it\n      const { x, z } = cam.position;\n      cam.position.set(outX(x, z), cam.position.y, outZ(x, z));\n      cam.rotation.y += arc.a + S.cy;\n    }\n    cam.updateProjectionMatrix();\n    const gz = S.mode == 'goalie';")
r("    const at = sun.target.position.set(S.bx * 0.5, 0, gz ? gl.z : S.bz - 2),","    const sx = S.bx * 0.5,\n      sz = gz ? gl.z : S.bz - 2;\n    const at = sun.target.position.set(outX(sx, sz), 0, outZ(sx, sz)),")
r("    shade.position.set(at.x, 0, at.z);","    shade.position.set(at.x, 0, at.z);\n    shade.rotation.y = arc.a;")
r("smooth(5, 19, cam.position.z);","smooth(5, 19, Math.hypot(cam.position.x, cam.position.z));")
r("      A.set(A.x, A.z, Math.max(0, A.y - 0.04));\n      E.set(E.x, E.z, Math.max(0, E.y - 0.04));","      A.set(outX(A.x, A.z), outZ(A.x, A.z), Math.max(0, A.y - 0.04));\n      E.set(outX(E.x, E.z), outZ(E.x, E.z), Math.max(0, E.y - 0.04));")
open('index.html','w').write(s)
