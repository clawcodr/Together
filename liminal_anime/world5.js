// World 5. Uses the helpers in core.js: add, block, solid, house, bridge, bush, cloud, wind, ground, mesh.
LEVELS[4] = { name: 'Last stop, the sea', jp: '最終話 終点', sub: 'The train still runs. Nobody told it.',
  say: ['The water is ankle deep all the way to the sun.', 'The timetable has one time on it. It is now.', 'I can see all the other places from here, small as toys.', 'Someone left the umbrella for me, I think.', 'All right. I am ready to go home.'],
  sky: ['#3a3f94', '#e8799a', '#ffd3a1'], fog: ['#f4a9a0', 160, 1700], hemi: ['#ffd8d6', '#8a6ea6', 1.75], sun: ['#ffb678', 1.9, [-.02, .27, -.96]], grass: ['#4f7f5c', '#7fa860'], cl: .5, cs: 0, cA: '#ffd9c2', cB: '#c9739b', sz: .05, notes: [220, 277.2, 329.6, 415.3, 493.9],
  build(r) {
    const isl = [[0, 40, 16, 0], [-7, -34, 16, 5], [-90, -120, 22, 1], [110, -210, 26, 2], [-150, -330, 30, 3], [70, -430, 24, 4]];
    L.ground = (x, z) => { let h = -.22; for (const [a, b, R] of isl) { const d = Math.hypot(x - a, z - b); h = Math.max(h, 3.2 * (1 - sstep(R * .45, R * 1.25, d)) - .3); } return h; }; const land = L.ground, plat = (x, z) => x > 11.6 && x < 17.6 && z > -34 && z < 46; L.grassy = (x, z) => !plat(x, z) && land(x, z) > .35;
    L.spawn = [14.6, 4]; L.yaw = 0; L.bounds = [-420, 420, -720, 200]; L.water = 0;
    for (const [x, z, R] of isl) ground(R * 3.2, 40, x, z); L.ground = (x, z) => plat(x, z) ? 1.4 : land(x, z); // platform top counts as ground, so she spawns on it
    const w = new T3.Mesh(new T3.PlaneGeometry(9000, 9000), waterMat); w.rotation.x = -Math.PI / 2; w.position.y = 0; w.renderOrder = 2; L.root.add(w);
    const X = 20; for (let z = 190; z > -900; z -= 1.7) add('box', 'paint', X, .02, z, 3, .16, .5, 0x7d5a55); for (const s of [-.75, .75]) add('box', 'paint', X + s, .18, -355, .12, .18, 1090, 0xc9b7c4);
    for (let z = 180; z > -900; z -= 36) { add('cyl', 'paint', X + 5, 5, z, .4, 10, .4, 0x5c4660); add('box', 'paint', X + 5, 9, z, 4, .25, .25, 0x5c4660); add('box', 'paint', X + 5, 8, z, 3, .22, .22, 0x5c4660); for (const s of [-1.7, 1.7]) add('box', 'paint', X + 5 + s, 9.2, z - 18, .06, .06, 36, 0x4a3a55); }
    // platform: open at the front for the view, roofed at the back
    block('box', 'tile', X - 5.4, -.3, 6, 6, 1.7, 80, 0xf7ead8); add('box', 'paint', X - 2.75, 1.42, 6, .5, .08, 80, 0xffd34d);
    for (let i = 0; i < 4; i++) block('cyl', 'paint', X - 6.5, 1.4, 16 + i * 9, .4, 5, .4, 0x4c7c86); block('box', 'roof', X - 5.6, 6.4, 29.5, 7.5, .4, 33, 0x4f8f97);
    const lamp = (x, y, z) => { block('box', 'paint', x, y, z, .16, 3.2, .16, 0x4a3a55); add('box', 'paint', x, y + 3.95, z, .8, .12, .8, 0x4a3a55); add('box', 'light', x, y + 3.55, z, .5, .68, .5, 0xffb866); };
    for (const z of [-32, -20, -8, 10]) lamp(X - 7.9, 1.4, z);
    for (const z of [-26, -14, 22, 36]) { block('box', 'paint', X - 7.6, 1.8, z, .8, .14, 3.4, 0xe8354a); add('box', 'paint', X - 8.05, 2.35, z, .12, .7, 3.4, 0xe8354a); for (const q of [-1.3, 1.3]) add('box', 'paint', X - 7.6, 1.6, z + q, .6, .4, .14, 0x4a3a55); }
    for (const q of [-1.8, 1.8]) block('box', 'paint', X - 7.9, 1.4, -4 + q, .16, 2.6, .16, 0x4a3a55); add('box', 'paint', X - 7.9, 3.4, -4, .2, 1.3, 4.2, 0xffffff); add('box', 'paint', X - 7.9, 3.05, -4, .26, .24, 4.2, 0xe8354a); add('box', 'paint', X - 7.9, 3.7, -4, .26, .3, 1.8, 0x4a3a55);
    block('box', 'paint', X - 7.7, 1.4, 29, 1.2, 2.3, 1.5, 0xe8354a); add('box', 'light', X - 7.06, 2.9, 29, .06, 1, 1.2, 0xffe9c0);
    // stairs to nowhere, giant gates and drowned towers
    for (let i = 0; i < 104; i++) block('box', 'tile', -90, -1, -120 - i * 1.5, 14, 3.4 + i * .7, 1.52, 0xffeedd);
    for (const q of [-1, 1]) block('cyl', 'paint', -90 + q * 5, 74.5, -274.5, .8, 9, .8, 0xe34a4a); add('box', 'paint', -90, 83.6, -274.5, 15, .9, 1.3, 0x5a2b44); add('box', 'paint', -90, 81, -274.5, 11.5, .6, .7, 0xe34a4a);
    // ferris wheel, boats, floating lanterns
    { const x = 215, y = 88, z = -470, R = 76, c = 0x6d3f78; for (let i = 0; i < 32; i++) { const a = i / 32 * 6.2832, m = a + .0982; for (const q of [1, .88]) add('box', 'paint', x + Math.cos(m) * R * q, y + Math.sin(m) * R * q, z, 1.4, R * q * .2, 1.4, c, 0, 0, m); if (i % 2) continue; add('box', 'paint', x + Math.cos(a) * R / 2, y + Math.sin(a) * R / 2, z, R, .7, .7, c, 0, 0, a); add('box', 'paint', x + Math.cos(a) * R, y + Math.sin(a) * R - 5, z, 6, 6.5, 5, [0xf28a9a, 0xffc98a, 0x8f7fc8][i / 2 % 3]); add('box', 'light', x + Math.cos(a) * R, y + Math.sin(a) * R - 4.2, z + 2.6, 4.6, 2.4, .1, 0xffc070); }
      for (const q of [-1, 1]) add('box', 'paint', x + q * 19, y / 2, z - 5, 3, 98, 3, c, 0, 0, q * .42); add('cyl', 'paint', x, y, z - 2, 9, 9, 9, c, 0, Math.PI / 2); }
    for (const [x, z, c] of [[4, -62, 0x5f8fa8], [40, -30, 0xd9705f], [-34, -20, 0xe0b070], [56, -120, 0x5f8fa8], [-30, -130, 0xd9705f], [44, -400, 0xe0b070]]) { block('box', 'paint', x, -.1, z, 1.7, .6, 4, c); for (const q of [-2, 2]) add('box', 'paint', x, .19, z + q, 1.2, .58, 1.2, c, Math.PI / 4); add('box', 'paint', x, .52, z, 1.3, .06, 3.6, 0x6b4a4a); lamp(x, .5, z - 1.6); }
    for (let i = 0; i < 90; i++) { const x = X + (r() < .5 ? -1 : 1) * (4 + r() * 34), z = -45 - r() * 330; if (land(x, z) > -.15) continue; add('box', 'light', x, .4, z, .6, .7, .6, [0xffb060, 0xff9a70, 0xffd08a][i % 3], r()); add('box', 'paint', x, .04, z, .9, .1, .9, 0x6b4a4a); }
    for (let k = 0; k < 7; k++) { const z = -60 - k * 95, x = X, s = 1 + k * .28, c = 0xe34a4a; for (const q of [-1, 1]) { block('cyl', 'paint', x + q * 13 * s, -1, z, 2.2 * s, 26 * s, 2.2 * s, c); } block('box', 'paint', x, 25 * s, z, 40 * s, 2.2 * s, 3 * s, 0x5a2b44); add('box', 'paint', x, 23.8 * s, z, 37 * s, 1.4 * s, 2.2 * s, c); add('box', 'paint', x, 18.5 * s, z, 30 * s, 1.5 * s, 1.6 * s, c); L.gate = k === 2 ? [x, 27.4 * s, z] : L.gate; }
    for (let i = 0; i < 26; i++) { const a = -Math.PI * (.08 + .84 * i / 25), R = 330 + r() * 420, x = X + Math.cos(a) * R + Math.sign(Math.cos(a)) * 90, z = -150 + Math.sin(a) * R, w2 = 18 + r() * 22, h = 50 + r() * 190; if (Math.hypot(x - 215, z + 470) < 125) continue; block('box', 'panel', x, -2, z, w2, h, w2, [0xd99ab0, 0xc98bb0, 0xe8b0a8][i % 3]); for (let f = 1; f < h / 5; f += 1) for (let q = -1; q <= 1; q++) add('plane', 'win', x + q * w2 * .3, f * 5, z + w2 / 2 + .15, 2.4, 2.8, 1, r() < .18 ? 0xffe9a0 : 0xb9a8d0); }
    const hp = house(110, 2.6, -210, 12, 7, 10, 0, r, { roof: 0xf08a9a, wall: 0xfff0e4, base: false, porch: 1 }); house(-150, 2.6, -330, 12, 11, 10, 1, r, { base: false, porch: 1 });
    for (const [x, z, R] of isl) for (let i = 0; i < 6; i++) { const a = r() * 6.28; bush(x + Math.cos(a) * R * .7, z + Math.sin(a) * R * .7, 1 + r() * 1.5, r, r() < .4 ? 0xf5a3bd : 0x4d7d55); }
    for (const [x, z, k] of [[-7, -36, 1.7], [-9, 36, 1]]) { const y = L.ground(x, z); add('cyl', 'paint', x, y + 3 * k, z, .9 * k, 7.4 * k, .9 * k, 0x6b4a4a, 0, 0, -.12); solid(x, y, z, .9 * k, 6 * k, .9 * k); for (const q of [-1, 1]) add('cyl', 'paint', x + (q * 1.6 + .5) * k, y + 6.6 * k, z, .45 * k, 4 * k, .45 * k, 0x6b4a4a, 0, 0, -q * .8); for (let i = 0; i < 34; i++) { const a = r() * 6.28, d = Math.sqrt(r()) * 5; add('puff', 'leaf', x + (Math.cos(a) * d + .8) * k, y + (7 + r() * 3 - d * .15) * k, z + Math.sin(a) * d * k, (1.1 + r() * .8) * k, (.8 + r() * .6) * k, (1.1 + r() * .8) * k, [0xffb7cc, 0xffd0dc, 0xffc2d2][i % 3]); } }
    block('box', 'stone', 70, 2.4, -430, 3, 1.1, 3, 0xd8c8cc); for (const q of [-3, 3]) lamp(70 + q, 2.8, -430);
    wind(-6, 6, 32, 5, 0);
    wind(-60, -60, 60, 7, 0); wind(20, -200, 85, 7, 0); wind(70, -330, 90, 7, 0); wind(-68, -240, 104, 7, 0);
    L.cranes = [[X - 5.6, 6.8, 29], [-90, 74.5, -274.5], hp.top, [L.gate[0], L.gate[1] - .31, L.gate[2]], [70, 3.5, -430]]; L.door = [1, 45]; L.mirror = 1; L.train = 1; L.trainX = X;
    L.fig = [[-60, 0, -200], [X - 5, 1.4, 18], [90, 0, -380]];
    for (let i = 0; i < 14; i++) cloud((r() - .5) * 1600, 110 + r() * 160, -300 - r() * 900, 30 + r() * 40, r, { col: 0xffd2cc });
  } };
