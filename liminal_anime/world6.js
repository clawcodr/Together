// World 6: an endless tiled pool hall. Uses the helpers in core.js.
LEVELS[5] = { name: 'The deep end', jp: '第五話 プール', sub: 'No running. No diving. No one.',
  say: ['The water is warm. It should not be, by now.', 'Every slide ends here. I never hear anyone land.', 'The sign says the pool closes at six. The clock says six.', 'Somebody counted these tiles. They stopped near the middle.', 'It echoes one step more than I take.'],
  sky: ['#2f86dc', '#7cc8f2', '#e4f8fb'], fog: ['#c9eef2', 170, 1100], hemi: ['#f4ffff', '#b4cdf0', 2.05], sun: ['#fff3d6', 1.7, [.55, .72, .42]], grass: ['#4f9d58', '#93cf62'], cl: .75, cs: 0, notes: [261.6, 311.1, 392, 466.2, 587.3],
  build(r) {
    if (!P.col) { P.col = new T3.CylinderGeometry(.5, .5, 1, 28); P.ring = new T3.TorusGeometry(1, .3, 8, 22); P.ring.rotateX(Math.PI / 2);
      M.aqua = toon('tile', { p: { side: 2, color: 0x8fe3e2 }, frag: `vec2 q=abs(vWN.y)>.5?vW.xz:vec2(abs(vWN.x)>.5?vW.z:vW.x,vW.y);diffuseColor.rgb*=1.-.13*max(ln(q.x/3.,.012),ln(q.y/3.,.012));` }); }
    const W = 0xfdfcf6, A = 0xa9e6e4, PK = 0xff9fbe, YL = 0xffd75e, FL = -.24;
    const isl = [[14, 12, 9], [0, -78, 15], [-57, -215, 17], [57, -290, 18], [0, -335, 15]];
    L.ground = (x, z) => { let h = FL; for (const [a, b, R] of isl) h = Math.max(h, 2.9 * (1 - sstep(R * .4, R * 1.1, Math.hypot(x - a, z - b))) - .4); return h; };
    L.grassy = (x, z) => L.ground(x, z) > .35;
    L.spawn = [0, 44]; L.yaw = 0; L.bounds = [-126, 126, -424, 56]; L.water = 0;
    for (const [x, z, R] of isl) ground(R * 2.6, 30, x, z);
    add('box', 'aqua', 0, FL - .5, -185, 1500, 1, 1500);
    const w = new T3.Mesh(new T3.PlaneGeometry(9000, 9000), waterMat); w.rotation.x = -Math.PI / 2; w.renderOrder = 2; L.root.add(w);
    // walls pierced by giant arches
    const wall = (len, list) => { const s = new T3.Shape(); s.moveTo(0, -4); s.lineTo(len, -4); s.lineTo(len, 94); s.lineTo(0, 94); s.lineTo(0, -4);
      for (const [u, R, h] of list) { const p = new T3.Path(); p.moveTo(u - R, 3); p.lineTo(u - R, h); p.absarc(u, h, R, Math.PI, 0, true); p.lineTo(u + R, 3); p.lineTo(u - R, 3); s.holes.push(p); const o = new T3.Path(); o.absarc(u, 78, 5, 0, 6.2832, false); s.holes.push(o); }
      return new T3.ExtrudeGeometry(s, { depth: 5, bevelEnabled: false, curveSegments: 18 }); };
    const side = []; for (let i = 0; i < 9; i++) side.push([55 + i * 50, 16, 48]);
    for (const x of [-133, 128]) { const g = wall(490, side); g.rotateY(Math.PI / 2); g.translate(x, 0, 60); mesh(g, M.tile); }
    for (const z of [58, -431]) { const g = wall(270, [[28, 13, 46], [78, 16, 50], [135, 20, 48], [192, 16, 50], [242, 13, 46]]); g.translate(-135, 0, z); mesh(g, M.tile); }
    // columns, ceiling beams, skylights
    const cx = [-85, -30, 30, 85], cz = []; for (let z = 30; z > -425; z -= 50) cz.push(z);
    for (const x of cx) for (const z of cz) { add('col', 'tile', x, 44, z, 9, 92, 9, W); add('col', 'tile', x, 1.6, z, 11, 2.6, 11, A); add('col', 'tile', x, 86, z, 13, 4, 13, W); solid(x, -1, z, 8, 92, 8); }
    for (const x of cx) add('box', 'tile', x, 91, -185, 15, 6, 490, W);
    for (const x of [-124, 124]) add('box', 'tile', x, 91, -185, 14, 6, 490, W);
    for (const z of [...cz, -424, 54]) add('box', 'tile', 0, 91.3, z, 262, 5.6, 9, W);
    for (let z = 5; z > -425; z -= 50) add('box', 'paint', 0, 92, z, 262, 1, .8, W);
    for (const x of [-57, 0, 57]) add('box', 'paint', x, 92.4, -185, .8, 1, 490, W);
    // low decks along the columns, lane lines under the water
    for (const x of cx) block('box', 'tile', x, -1.5, -195, 17, 1.85, 440, W);
    for (const x of cx) for (const s of [-1, 1]) add('box', 'paint', x + s * 8.7, .18, -195, .5, .5, 440, 0x57bfc6);
    for (const x of [-68, -57, -46, -14, 14, 46, 57, 68]) add('box', 'paint', x, FL + .02, -185, .9, .12, 460, 0x3f9fc0);
    for (const z of [-145, -245]) block('box', 'tile', 0, -1.5, z, 200, 1.9, 9, W);
    // stacked mezzanines with stairs
    const mz = [20, -40, -100];
    for (const s of [-1, 1]) for (let k = 0; k < 3; k++) { const y = 14 * (k + 1), z1 = mz[k], len = z1 + 422, m = z1 - len / 2, x = s * 114;
      block('box', 'tile', x, y - 1.4, m, 28, 1.4, len, k % 2 ? 0xe2f7f4 : W); add('box', 'paint', s * 99.8, y - .7, m, .6, 1.9, len, [PK, YL, 0x74cfd6][k]);
      add('plane', 'rail', s * 100.4, y + .65, m, len, 1.3, 1, 0xffffff, Math.PI / 2);
      for (let i = 0; i < 28; i++) block('box', 'tile', s * (k ? 121 : 112), k ? y - 14 : -1, z1 + 28 - i, k ? 9 : 14, (k ? 0 : 1) + (i + 1) * .5 - .02, 1, i % 2 ? W : A);
      for (let z = z1 - 8; z > -420; z -= 25) { add('col', 'tile', s * 103, y - 7.7, z, 2, 12.6, 2, W); solid(s * 103, y - 14, z, 1.6, 12.6, 1.6); } }
    // slides: open half pipes you can walk on
    const slide = (pts, R, col, n) => { const c = new T3.CatmullRomCurve3(pts.map(p => new V3(...p))), pos = [], idx = [], K = 10, up = new V3(0, 1, 0);
      for (let i = 0; i <= n; i++) { const p = c.getPointAt(i / n), t = c.getTangentAt(i / n), sd = t.clone().cross(up).normalize(), nn = sd.clone().cross(t);
        for (let j = 0; j <= K; j++) { const a = Math.PI * (1 + j / K), u = Math.cos(a) * R, v = (Math.sin(a) + 1) * R * .75; pos.push(p.x + sd.x * u + nn.x * v, p.y + nn.y * v, p.z + sd.z * u + nn.z * v); if (i < n && j < K) { const q = i * (K + 1) + j; idx.push(q, q + 1, q + K + 1, q + 1, q + K + 2, q + K + 1); } } }
      const g = new T3.BufferGeometry(); g.setAttribute('position', new T3.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T3.Float32BufferAttribute(new Array(pos.length / 3 * 2).fill(0), 2)); g.setIndex(idx); g.computeVertexNormals(); mesh(g, toon('paint', { p: { side: 2, color: col, emissive: col, emissiveIntensity: .28 } }));
      const N = Math.ceil(c.getLength() / 1.3); for (let i = 0; i <= N; i++) { const p = c.getPointAt(i / N); solid(p.x, p.y - .5, p.z, R * 1.5, .6, R * 1.5); } };
    const helix = (x, z, H, R, col, trim) => { const pts = [], turns = H / 11; for (let i = 0; i <= turns * 12; i++) { const a = i / 12 * 6.2832; pts.push([x + Math.cos(a) * R, .1 + i / (turns * 12) * H, z + Math.sin(a) * R]); }
      slide(pts, 2.8, col, Math.round(turns * 44)); add('col', 'tile', x, H / 2, z, 7, H, 7, W); solid(x, -1, z, 6, H + 1, 6);
      const a = turns * 6.2832; block('box', 'tile', x, H - .9, z, 12, 1, 12, W); add('col', 'paint', x, H + .15, z, 5, .3, 5, trim);
      const ex = x + Math.cos(a) * R, ez = z + Math.sin(a) * R; block('box', 'tile', (x + ex) / 2, H - .85, (z + ez) / 2, Math.abs(ex - x) + 4, .9, Math.abs(ez - z) + 4, W);
      for (let i = 0; i < pts.length; i += 6) { const [px, py, pz] = pts[i]; if (py > 3) add('box', 'paint', (px + x) / 2, py - .5, (pz + z) / 2, R, .5, .5, W, -Math.atan2(pz - z, px - x)); } };
    helix(-57, -95, 44, 13, PK, YL); helix(57, -195, 55, 13, YL, PK); helix(-57, -320, 66, 13, 0xffb6a0, YL);
    slide([[100, 14, -60], [92, 12, -60], [72, 6, -60], [58, 1.6, -60], [46, .1, -60]], 2.4, PK, 40);
    slide([[-100, 28, -150], [-90, 26, -150], [-70, 16, -150], [-52, 6, -150], [-38, .2, -150]], 2.4, YL, 50);
    slide([[100, 42, -345], [90, 40, -345], [70, 27, -345], [44, 10, -345], [18, .3, -345]], 2.6, PK, 60);
    slide([[100, 28, -45], [90, 26, -45], [57, 19.5, -48], [0, 10.5, -45], [-30, 5.5, -43], [-46, 1.8, -45], [-58, .1, -48]], 3, YL, 80);
    // diving towers
    const tower = (x, z, H, col) => { block('box', 'tile', x, -1, z, 6, H + 1, 6, W); for (let y = 10; y <= H; y += 10) { const l = 12 + (y / 10 % 2) * 6; block('box', 'tile', x, y - 1, z + l / 2 - 1, 7.5, 1, l + 4, y === H ? W : A); add('box', 'paint', x, y + .06, z + l - .4, 7, .2, 1.6, col); for (const s of [-1, 1]) add('plane', 'rail', x + s * 3.7, y + .65, z + l / 2 - 1, l + 4, 1.3, 1, 0xffffff, Math.PI / 2); } };
    tower(0, -200, 60, PK); tower(0, -385, 70, YL);
    // pool rings, small and absurd
    const RC = [PK, YL, 0xffffff, 0x6fd0e6, 0xff7f8f];
    for (let i = 0; i < 46; i++) { const s = 1 + r() * 1.3, x = [-57, 0, 57][i % 3] + (r() - .5) * 32, z = 35 - r() * 440; if (L.ground(x, z) > -.2) continue; add('ring', 'paint', x, .12, z, s, s, s, RC[r() * 5 | 0], 0, (r() - .5) * .1); }
    add('ring', 'paint', 57, 1.4, -110, 11, 9, 11, PK); add('ring', 'paint', -57, 1.2, -25, 8, 8, 8, YL); add('ring', 'paint', 57, 1.2, 10, 6, 6, 6, 0xffffff);
    for (const [x, z, R] of isl) { for (let i = 0; i < 5; i++) { const a = r() * 6.28; bush(x + Math.cos(a) * R * .55, z + Math.sin(a) * R * .55, .8 + r(), r, 0x4f9a55); }
      if (R > 10) { const tx = x + 4, tz = z - 3, y = L.ground(tx, tz); add('cyl', 'paint', tx, y + 3.5, tz, .8, 8, .8, 0x8a6a58); solid(tx, y, tz, .8, 7, .8); for (let i = 0; i < 16; i++) { const a = r() * 6.28, d = r() * 3.6; add('puff', 'leaf', tx + Math.cos(a) * d, y + 7 + r() * 3.4, tz + Math.sin(a) * d, 1.7 + r(), 1.4 + r(), 1.7 + r(), i % 3 ? 0x5fae5c : 0x7cc466); } } }
    wind(0, -150, 76, 6, 0); wind(-57, -262, 80, 6, 0); wind(57, -245, 70, 6, 0);
    L.cranes = [[-3, L.ground(-3, -75), -75], [-57, 44.3, -95], [0, 60, -191], [114, 42, -300], [-57, 66.3, -320]];
    L.door = [14, 12]; L.fig = [[30, .35, -90], [-112, 28, -230], [0, 70, -370]];
    for (let i = 0; i < 16; i++) { const a = r() * 6.28, d = 420 + r() * 500; cloud(Math.cos(a) * d, 60 + r() * 170, -185 + Math.sin(a) * d, 40 + r() * 50, r); }
  } };
