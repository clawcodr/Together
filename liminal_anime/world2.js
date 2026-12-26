// World 2. Uses the helpers in core.js: add, block, solid, house, bridge, bush, cloud, wind, ground, mesh.
LEVELS[1] = { name: 'Every house at once', jp: '第二話 住宅街', sub: 'They kept building upward because nobody said stop.',
  say: ['Same porch. Same railing. Different sky.', 'I knocked. Four thousand doors knocked back.', 'From up here the lawn looks like a ribbon.', 'There is one light on. It moves when I do.', 'I think my house is in here somewhere.'],
  sky: ['#4a80dc', '#8db4ee', '#dfeefb'], fog: ['#d3e4f8', 90, 820], hemi: ['#f4f3ff', '#d8c8b4', 2.5], sun: ["#fff0d2", 1.65, [-.34, .93, .1]], grass: ['#4f9a3a', '#83c24c'], cl: .25, cs: .3, notes: [261.6, 293.7, 329.6, 392, 440],
  build(r) {
    const px = z => -5 * Math.sin(z * .02), W = 0xfffdf8, drives = [];
    P.cone = P.cone || new T3.ConeGeometry(.5, 1, 10);
    L.ground = (x, z) => { const t = -z; return 26 * sstep(80, 520, t) + 3 * Math.sin(z * .022) + sstep(4, 26, Math.abs(x + 5 * Math.sin(z * .02))) * 3.2; };
    L.spawn = [0, 40]; L.yaw = 0; L.bounds = [-120, 130, -640, 84];
    L.grassy = (x, z) => Math.abs(x) < 24 && Math.abs(x - px(z)) > 1.3 && !drives.some(d => Math.abs(z - d[1]) < 1.7 && x * d[0] > 0);
    ground(900, 110, 0, -300); const decks = [];
    for (const s of [-1, 1]) for (let c = 0; c < 46; c++) { const z = 90 - c * 16.5, g = L.ground(s * 26, z), rows = c < 4 ? 17 : c < 26 ? 21 : 27;
      for (let k = 0; k < rows; k++) { const w = 14 + r() * 5, h = 7.5 + (r() < .3 ? 3.6 : 0), x = s * (27 + k * (s > 0 ? 3.1 : 2.1) + r() * 4 + (c % 3) * 1.5), y = g - 1 + k * 9.6 + r() * 1.5, hz = z + (r() - .5) * 3; const far = c > 16 || k > 9, detail = c < 15 && k < 8, porch = far ? r() < .08 : r() < .5;
        const pale = far && r() < .6 ? [0xfffaf0, 0xfbf3e6, 0xf6efe6][r() * 3 | 0] : undefined;
        const H = house(x, y, hz, w, h, 13, s > 0 ? 3 : 1, r, { lite: far, base: k === 0, porch, wall: pale, pw: .5 + r() * .45, rise: 3 + r() * 2.5 }); H.c = c; H.k = k; H.s = s; H.fx = x - s * 6.5; H.y = y; H.z = hz; decks.push(H);
        if (far && k % 2) add('box', 'paint', x - s * 7.5, y + 4, z, 2.4, .4, 9, W);
        if (!detail || porch) continue;
        const fx = H.fx, ry = -s * Math.PI / 2, t = r(), wall = [0xfaf0dc, 0xf6e6d6, 0xf1e2c4][r() * 3 | 0];
        if (t < .4) { // bay window
          const bz = hz + (r() < .5 ? -1 : 1) * w * .22, bh = h * .94;
          block('box', 'siding', fx - s * .9, y, bz, 1.8, bh, 4.6, wall); add('box', 'stone', fx - s * .95, y + .8, bz, 2.1, 1.9, 4.9, 0xc4b6a8); add('box', 'paint', fx - s, y + bh, bz, 2.6, .35, 5.4, W); add('prism', 'roof', fx - s, y + bh + .17, bz, 5.2, 1.6, 2.4, 0x8d7f84, ry);
          for (let f = 0; f < Math.round(h / 3.6); f++) for (const q of [-1.05, 1.05]) add('plane', 'win', fx - s * 1.88, y + f * 3.7 + 2.7, bz + q, 1.8, 2.5, 1, W, ry);
        } else if (t < .72) { // tall arched window under a white hood
          const az = hz, ay = y + h * .3; add('hole', 'paint', fx - s * .16, ay - .2, az, 1.75, 1.75, 1, W, ry); add('hole', 'paint', fx - s * .24, ay, az, 1.48, 1.55, 1, 0x5f93c4, ry);
          for (const q of [-.5, .5]) add('box', 'paint', fx - s * .28, ay + 1.7, az + q, .08, 3.4, .1, W); for (const q of [.9, 1.8, 2.6]) add('box', 'paint', fx - s * .28, ay + q, az, .08, .1, 2.9, W);
        } else { // corner turret
          const tz = hz + (r() < .5 ? -1 : 1) * w * .4; block('cyl', 'siding', fx - s * .3, y, tz, 4.6, h + 1.4, 4.6, wall); add('cyl', 'paint', fx - s * .3, y + h + 1.4, tz, 5.3, .35, 5.3, W); add('cone', 'roof', fx - s * .3, y + h + 3.7, tz, 5.6, 4.4, 5.6, 0x7c7480);
          for (let f = 0; f < Math.round(h / 3.6); f++) add('plane', 'win', fx - s * 2.68, y + f * 3.7 + 2.5, tz, 1.5, 2.3, 1, W, ry);
        }
      }
      if (c < 40 && (c + (s > 0 ? 1 : 0)) % 2 === 0) { // driveway and mailbox
        drives.push([s, z + 5]); for (let q = 1.6; q < 19; q += 1.5) { const dx = px(z + 5) + s * q, sl = Math.atan2(L.ground(dx + .6, z + 5) - L.ground(dx - .6, z + 5), 1.2); add('box', 'paint', dx, L.ground(dx, z + 5), z + 5, 1.6, .14, 3, 0xe6dccb, 0, 0, sl); }
        const mx = px(z + 5) + s * 3.4, mz = z + 7.4, my = L.ground(mx, mz); add('box', 'paint', mx, my + .6, mz, .14, 1.3, .14, W); add('box', 'paint', mx, my + 1.35, mz, .75, .42, .42, [0xd8564a, 0xf4f1ea, 0x6f93b8][r() * 3 | 0]); add('box', 'paint', mx, my + 1.6, mz + .25, .3, .3, .06, 0xd8413a);
      } }
    for (let i = -5; i <= 5; i++) for (let k = 0; k < 24; k++) house(i * 17 + (r() - .5) * 5, 24 + k * 9, -655 - k * 4, 15, 8, 12, 0, r, { lite: 1, base: false, wall: 0xfffaf0 });
    for (let z = 70; z > -600; z -= 2.5) add('box', 'paint', px(z), L.ground(px(z), z) + .02, z, 1.9, .12, 2.25, 0xf4ead8, -.1 * Math.cos(z * .02));
    for (let i = 0; i < 120; i++) { const z = 80 - r() * 500, s = r() < .5 ? -1 : 1; if (drives.some(d => d[0] === s && Math.abs(d[1] - z) < 4)) continue; bush(s * (15 + r() * 4), z, .8 + r() * 1, r, [0x5fa348, 0x4c8f3e, 0xe58fb0, 0x74b34e][r() * 4 | 0]); }
    wind(-4, -30, 78, 5); wind(5, -130, 130, 5); wind(0, -250, 196, 6); wind(-2, -390, 254, 6);
    // each crane sits on a sun terrace that sticks out past the houses above it
    const pick = (s, c, k) => { const d = decks.find(d => d.s === s && d.c === c && d.k === k), y = d.y + (k ? 3.6 : 3.2), x = d.fx - s * 4.2;
      block('box', 'paint', x, y - .5, d.z, 8.4, .5, 7, 0xfff4e2); add('box', 'paint', x, y - .8, d.z, 7.6, .4, 6.2, 0xd9c7b0);
      add('plane', 'rail', x - s * 4.1, y + .55, d.z, 7, 1.1, 1, W, Math.PI / 2); for (const q of [-1, 1]) add('plane', 'rail', x, y + .55, d.z + q * 3.4, 8.4, 1.1, 1, W);
      for (const q of [-3, 3]) { if (k) add('box', 'paint', x + s * 1.2, y - 2.2, d.z + q, 7, .35, .35, W, 0, 0, -s * .55); else { const ax = x - s * 3.8, gy = L.ground(ax, d.z + q); add('cyl', 'paint', ax, (gy + y) / 2, d.z + q, .5, y - gy, .5, W); } }
      if (!k) for (let i = 0; i < 6; i++) { const yy = y - .5 * (i + 1), sz = d.z + 3.9 + i * .8, gy = Math.min(L.ground(x - s * 2, sz), yy) - .3; block('box', 'paint', x - s * 2, gy, sz, 2.6, yy - gy, .82, 0xf4ead8); }
      return [x - s * 1.6, y, d.z]; };
    L.cranes = [pick(1, 6, 0), pick(-1, 8, 5), pick(1, 14, 9), pick(-1, 22, 15), pick(1, 31, 19)]; L.door = [0, -560];
    L.fig = [[0, 0, -120], [2, 0, -300], [-3, 0, -480]];
    for (let i = 0; i < 6; i++) cloud((r() - .5) * 90, 190 + r() * 90, -80 - r() * 480, 16 + r() * 14, r);
  } };
