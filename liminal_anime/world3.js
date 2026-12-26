// World 3. Uses the helpers in core.js: add, block, solid, house, bridge, bush, cloud, wind, ground, mesh.
LEVELS[2] = { name: 'The edge of the lawn', jp: '第三話 崖', sub: 'Someone chose to live here.',
  say: ['The mailbox is full of wind.', 'Clouds hold you up if you land like you mean it.', 'There is another lawn under this lawn.', 'I dropped a coin. I never heard it land.', 'The kettle was still warm.'],
  sky: ['#3d86dc', '#8cc6ef', '#e6f3f2'], fog: ['#cfe7ea', 260, 2300], hemi: ['#e8f2ff', '#8b9a80', 1.75], sun: ['#fff3d6', 2.2, [-.6, .75, -.35]], grass: ['#4b9440', '#86bf55'], cl: 1, cs: 1, notes: [196, 246.9, 293.7, 329.6, 392],
  build(r) {
    const clamp01 = t => Math.max(0, Math.min(1, t));
    const D = -190, ed = x => 26; L.D = D;
    const PX = -52, PW = 9, rise = z => { const t = clamp01((z - 26) / 40); return 19 * t * t * (3 - 2 * t); }, prom = (x, z) => Math.abs(x - PX) < PW && z >= 26 && z < 76;
    const notch = (x, z) => Math.abs(x) < 5 && z > -14 && z < ed(x);
    L.ground = (x, z) => prom(x, z) ? rise(z) : z > ed(x) || notch(x, z) ? D + 5 * Math.sin(x * .01) * Math.cos(z * .013) : 0;
    L.spawn = [-45.2, 68]; L.yaw = -1.08; L.grassy = (x, z) => !(prom(x, z) && z > 57) && L.ground(x, z) > D + 20; L.bounds = [-420, 420, -420, 620];
    const top = (x0, x1, z0, z1, y = 0) => { const g = new T3.PlaneGeometry(x1 - x0, z1 - z0); g.rotateX(-Math.PI / 2); g.translate((x0 + x1) / 2, y, (z0 + z1) / 2); mesh(g, M.grass, false); };
    top(-3000, -5, -4000, 26); top(5, 3000, -4000, 26); top(-5, 5, -4000, -14);
    const wall = (x0, z0, x1, z1) => { const n = Math.ceil(Math.hypot(x1 - x0, z1 - z0) / 60), p = [], u = []; for (let i = 0; i < n; i++) { const a = [lerp(x0, x1, i / n), 0, lerp(z0, z1, i / n)], b = [lerp(x0, x1, (i + 1) / n), 0, lerp(z0, z1, (i + 1) / n)]; quad(p, u, [a[0], D - 8, a[2]], [b[0], D - 8, b[2]], b, a); } const m = mesh(geo(p, u), M.grass, true); return m; };
    wall(-3000, 26, -5, 26); wall(-5, 26, -5, -14); wall(-5, -14, 5, -14); wall(5, -14, 5, 26); wall(5, 26, 3000, 26);
    { const g = new T3.PlaneGeometry(6000, 4000, 100, 66); g.rotateX(-Math.PI / 2); g.translate(0, 0, 2000); const a = g.attributes.position; for (let i = 0; i < a.count; i++) a.setY(i, D + 5 * Math.sin(a.getX(i) * .01) * Math.cos(a.getZ(i) * .013)); g.computeVertexNormals(); mesh(g, M.grass, false); }
    const h1 = house(13, 0, -22, 10, 6.6, 9, 0, r, { wall: 0xfff6ee, roof: 0xf08a9a, rise: 5, base: false, porch: 1, pw: .6 }); house(20.5, 0, -23, 7, 4, 7, 1, r, { wall: 0xfff6ee, roof: 0xf08a9a, rise: 3.4, base: false });
    for (let i = 0; i < 16; i++) if (Math.abs(i - 8) > 1) add('box', 'paint', 4 + i * 1.4, .55, -8, .22, 1.1, .12, 0xffffff); add('box', 'paint', 14.5, .7, -8, 22, .1, .08, 0xffffff);
    block('box', 'paint', 5, 0, -8, .15, 1.2, .15, 0xffffff); add('box', 'paint', 5, 1.4, -8, .5, .45, .8, 0xe8354a);
    { // back door and back windows, front door
      add('box', 'paint', 13, 1.5, -17.36, 1.9, 3, .16, 0xe8354a); add('puff', 'paint', 13.6, 1.5, -17.22, .12, .12, .12, 0xf6d26a);
      add('box', 'paint', 13, 1.35, -26.55, 1.7, 2.7, .16, 0xe8354a);
      for (const [x, y] of [[10.2, 1.9], [15.3, 1.9], [10.2, 5.2], [12.75, 5.2], [15.3, 5.2]]) add('plane', 'win', x, y, -26.62, 1.7, 2, 1, 0xfffdf8, Math.PI);
      add('box', 'stone', 9.6, 10, -23.5, 1.3, 5, 1.3, 0xd98a86); }
    { // the overlook: a tongue of lawn that rises past the edge
      const p = [], u = [], N = 14, a = PX - PW, b = PX + PW;
      for (let i = 0; i < N; i++) { const z0 = 26 + 50 * i / N, z1 = 26 + 50 * (i + 1) / N, y0 = rise(z0), y1 = rise(z1);
        quad(p, u, [a, y1, z1], [b, y1, z1], [b, y0, z0], [a, y0, z0]); quad(p, u, [b, D - 8, z1], [b, D - 8, z0], [b, y0, z0], [b, y1, z1]); quad(p, u, [a, D - 8, z0], [a, D - 8, z1], [a, y1, z1], [a, y0, z0]); }
      quad(p, u, [a, D - 8, 76], [b, D - 8, 76], [b, rise(76), 76], [a, rise(76), 76]); mesh(geo(p, u), M.grass, true); }
    // folds of grass hanging down the cliff
    for (let i = 0; i < 90; i++) { const x = (r() - .5) * 760, w = 2 + r() * 9; if (Math.abs(x) < 6 + w || Math.abs(x - PX) < PW + w) continue; const t = 1.5 + r() * 34, dp = .8 + r() * 3.2; add('box', 'grass', x, (D - 8 - t) / 2, 26 + dp / 2 - .1, w, -t - D + 8, dp); }
    // mesas: three to visit, the rest go on for ever, each with one small house
    const mesa = (x, y, z, w, d, i) => { const h = y - D + 8; add('box', 'grass', x, D - 8 + h / 2, z, w, h, d); solid(x, D - 8, z, w, h, d);
      for (let k = 0; k < 3; k++) { const q = 6 + r() * w * .2, t = 6 + r() * 40; add('box', 'grass', x + (r() - .5) * (w - q), D - 8 + (h - t) / 2, z - d / 2 - 1, q, h - t, 2.4); }
      house(x, y, z, 9, 6, 8, i % 4, r, { wall: 0xfff6ee, roof: [0xf08a9a, 0x7fb3e0, 0xf2c45c][i % 3], base: false, rise: 4.5, lite: i > 5 }); return [x, y, z]; };
    L.mesa = mesa(-165, 18, 170, 62, 54, 1); L.mesa2 = mesa(165, -12, 120, 58, 62, 2); mesa(70, -50, 270, 54, 54, 3);
    for (let i = 0; i < 40; i++) { const a = -.12 + (i + r() * .7) / 40 * (Math.PI + .24), R = 380 + r() * 1300, k = R / 700; mesa(Math.cos(a) * R * 1.2, -100 + r() * (90 + 130 * k), 110 + Math.max(0, Math.sin(a)) * R, 46 + r() * 90 * (.5 + k), 46 + r() * 90 * (.5 + k), i + 4); }
    // cloud towers
    const tower = (x, y, z, s, n) => { for (let k = 0; k < n; k++) { const q = 1 - k / n * .62; cloud(x + (r() - .5) * s * .5, y + k * s * .42, z + (r() - .5) * s * .3, s * q, r, { n: 9, col: [0xd9dcf0, 0xe6e6f4, 0xf3f0f6, 0xfffaf4][Math.min(3, k)] }); } };
    tower(620, -150, 330, 190, 6); tower(1150, -120, 760, 300, 7); tower(330, -170, 900, 240, 6); tower(-520, -160, 640, 230, 6); tower(-900, 40, -520, 210, 5); tower(-420, 70, -900, 200, 5); tower(700, 60, -800, 220, 5);
    const cs = [[30, -8, 62], [-34, -22, 74], [4, 14, 104], [60, 30, 130], [-60, 2, 140], [10, 46, 170], [-22, 4, 104], [100, 6, 92], [-105, 12, 112]]; for (const c of cs) cloud(...c, 15, r, { bounce: 1, n: 12 });
    for (let i = 0; i < 34; i++) cloud((r() - .5) * 1700, D + 30 + r() * 130, 60 + r() * 1300, 16 + r() * 42, r);
    for (let i = 0; i < 16; i++) cloud((r() - .5) * 1500, 55 + r() * 130, -120 - r() * 1100, 22 + r() * 34, r);
    wind(0, 52, 90, 8, D); wind(-110, 60, 80, 9, D); wind(120, 60, 80, 9, D); wind(36, -4, 34, 6, 0);
    house(-40, L.ground(-40, 150), 150, 10, 6.6, 9, 2, r, { wall: 0xfff6ee, roof: 0x7fb3e0, rise: 5, base: false });
    const on = c => [c[0], c[1] + 15 * .42, c[2]];
    L.cranes = [h1.top, on(cs[0]), on(cs[5]), [-30, L.ground(-30, 138), 138], [L.mesa[0] + 18, L.mesa[1], L.mesa[2] - 14]]; L.door = [-30, -60];
    L.fig = [[-70, 0, 10], [80, 0, -120], [-150, 0, -200]]; L.fall = 1;
  } };
