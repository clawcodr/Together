// World 4. Uses the helpers in core.js: add, block, solid, house, bridge, bush, cloud, wind, ground, mesh.
LEVELS[3] = { name: 'Blooming', jp: '第四話 開花', sub: 'It was a lobby once. Then it was let go.',
  say: ['Flowers come up where I walk. I hope that is good.', 'No echo. The grass eats it.', 'The windows only ever show noon.', 'Someone polished this handrail for years.', 'The arches get smaller, or I get bigger.'],
  sky: ['#4f9be8', '#9fd2f6', '#eefaff'], fog: ['#f1efe6', 70, 560], hemi: ['#fffcf2', '#ddd6c6', 2.75], sun: ['#fff0cc', 1.5, [-.42, 1, .12]], grass: ['#3f7a26', '#76a834'], cl: .8, cs: 0, notes: [293.7, 349.2, 440, 523.3, 587.3],
  build(r) {
    const cx = z => 16 * Math.sin(z * .016); L.ground = (x, z) => 36 * sstep(40, -300, z) + 17 * sstep(0, 33, x - cx(z)) + .7 * Math.sin(x * .13) * Math.sin(z * .11);
    L.spawn = [-6, 60]; L.yaw = 0; L.bounds = [-52, 52, -400, 84]; ground(560, 130, 0, -160);
    const W = 0xfbf8f0, H = 104, ribbon = (off, y0, y1, thick, mat = M.tile) => { const p = [], u = []; for (let z = 100; z > -420; z -= 6) { const z1 = z - 6, a = [off(z), z], b = [off(z1), z1], c = [off(z1) + thick, z1], d = [off(z) + thick, z]; quad(p, u, [a[0], y0, a[1]], [b[0], y0, b[1]], [b[0], y1, b[1]], [a[0], y1, a[1]]); if (thick) { quad(p, u, [a[0], y1, a[1]], [b[0], y1, b[1]], [c[0], y1, c[1]], [d[0], y1, d[1]]); quad(p, u, [d[0], y0, d[1]], [c[0], y0, c[1]], [b[0], y0, b[1]], [a[0], y0, a[1]]); } } const g = geo(p, u); return mesh(g, mat); };
    const wmat = toon('plaster', { p: { side: 2 } }), gm = M.grass, V = [0x4f9a35, 0x3f8230, 0x6fb143], F = [0xf59cc0, 0xffffff, 0xffd75e, 0xc9a2f0];
    ribbon(z => -66 + 5 * Math.sin(z * .03), -4, H, 0, wmat); ribbon(z => 56 + 6 * Math.sin(z * .025 + 1), -4, H, 0, wmat);
    // stacked galleries with curving white fascias, grassy ledges, columns and dark doorways
    const ledge = (y, off, am, w, ph, sd, up) => { const f = z => off + am * Math.sin(z * w + ph);
      ribbon(f, y - 1.5, y + 1.2, sd * 30, gm); ribbon(z => f(z) + sd * .7, y - 6, y - 1.4, sd * 30, wmat); ribbon(z => f(z) - sd * 1.8, y + 12, y + up, sd * 34, wmat);
      for (let z = 90; z > -400; z -= 14) { const x = f(z), xm = f(z - 7); solid(x + sd * 14, y - 5, z, 28, 6.2, 14); add('cyl', 'paint', x + sd * 3, y + 6.5, z, 2.2, 12, 2.2, W);
        block('box', 'paint', x + sd * 13, y + 1, z, 3, 12, 14.3, 0xf4f0e6); add('hole', 'dark', x + sd * 11.42, y + 1.1, z, 1.7, 2.3, 1, 0x3a3a44, -sd * Math.PI / 2);
        for (let k = 0; k < 4; k++) { const vz = z - k * 3.5 - r() * 2, vx = f(vz) - sd * .25, h = 2 + r() * r() * 11; add('prism', 'leaf', vx, y + .6, vz, .5 + r() * .9, h, .35, V[r() * 3 | 0], Math.PI / 2, 0, Math.PI); }
        const c = r() < .5 ? V[r() * 3 | 0] : F[r() * 4 | 0]; add('puff', 'leaf', xm, y + .9, z - 7, .8, .9, 1.3 + r() * 1.4, V[r() * 3 | 0]); add('puff', 'leaf', xm - sd * .3, y + 1.4, z - 6 - r() * 2, .55, .5, .65, c); } return f; };
    // left galleries, then the right-hand ones
    const f1 = ledge(26, -40, 5, .035, 26, -1, 20), f2 = ledge(54, -34, 8, .035, 54, -1, 19), f3 = ledge(80, -28, 10, .035, 80, -1, 20), g1 = ledge(62, 38, 8, .04, 62, 1, 17), g2 = ledge(88, 30, 8, .04, 88, 1, 16);
    for (let z = 80; z > -390; z -= 12) { const x = -44 + 3 * Math.sin(z * .03); block('box', 'paint', x, -4, z, 7, 27, 4.4, W); }
    for (let k = 0; k < 5; k++) { const z = 10 - k * 80, x = 53; for (let i = 0; i < 4; i++) add('arch', 'paint', x + 2 - i * 0 - 3 + i * .9, L.ground(48, z) + 17 - i * 1.5, z, 17 - i * 3.4, 17 - i * 3.4, 2, [0xfffdf7, 0xf6f1e6, 0xeee8da, 0xfffdf7][i], -Math.PI / 2); }
    for (let i = 0; i < 6; i++) add('arch', 'paint', 0, 36 + 34 - i * 4, -404 + (5 - i) * 2.2, 40 - i * 5.5, 38 - i * 5, 3, i % 2 ? 0xefebe2 : 0xfffdf7); add('box', 'paint', 0, H / 2, -412, 130, H, 4, 0xf6f2e8); add('box', 'paint', 0, H / 2, 100, 130, H, 4, 0xf6f2e8);
    { const s = new T3.Shape(); s.moveTo(-70, -110); s.lineTo(70, -110); s.lineTo(70, 420); s.lineTo(-70, 420); for (let i = 0; i < 9; i++) { const h = new T3.Path(); h.absellipse(8 * Math.sin(i * 2.1), -60 + i * 56, 13 + (i % 3) * 5, 19, 0, 6.2832, true); s.holes.push(h); } const g = new T3.ShapeGeometry(s, 24); g.rotateX(-Math.PI / 2); const m = mesh(g, M.tile); m.position.y = H; }
    for (let i = 0; i < 9; i++) { const w = 13 + (i % 3) * 5, m = new T3.Mesh(new T3.CylinderGeometry(w * .92, w * 1.05, 92, 24, 1, true), shaftMat); m.position.set(8 * Math.sin(i * 2.1) + 17, H - 44, 60 - i * 56 - 5); m.rotation.z = -.38; m.renderOrder = 6; L.root.add(m); }
    const rail = (f, y) => { for (let z = 70; z > -380; z -= 6) { const a = new V3(f(z), 0, z), b = new V3(f(z - 6), 0, z - 6); a.y = L.ground(a.x, a.z) + y; b.y = L.ground(b.x, b.z) + y; const d = b.clone().sub(a), l = d.length(); add('cyl', 'paint', (a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2, .26, l + .1, .26, 0x8a5f2c, Math.atan2(d.x, d.z), Math.acos(d.y / l), 0); if (z % 12 === 10 || z % 12 === -2) add('cyl', 'paint', a.x, a.y - y / 2, a.z, .2, y, .2, 0x7a5226); } }; rail(z => cx(z) - 7, 1.1); rail(z => cx(z) + 6, 1.2); rail(z => cx(z) + 22, 1.2);
    for (let i = 0; i < 50; i++) { const z = 40 - r() * 405, x = cx(z) + (r() < .5 ? -1 : 1) * (11 + r() * 17), q = .5 + r() * .55, c = F[r() * 4 | 0]; bush(x, z, q, r, V[r() * 3 | 0]); for (let k = 0; k < 9; k++) { const a = r() * 6.28, d = q * (.5 + r() * .8), px = x + Math.cos(a) * d, pz = z + Math.sin(a) * d; add('puff', 'leaf', px, L.ground(px, pz) + q * (.7 + r() * .5), pz, q * .22, q * .18, q * .22, c); } }
    // tulip drifts
    for (let i = 0; i < 30; i++) { const z0 = i < 3 ? 46 - i * 9 : 40 - r() * 400, x0 = i < 3 ? [-15, 5, -9][i] : cx(z0) + (r() - .4) * 50, c = F[i % 4]; for (let k = 0; k < 34; k++) { const a = r() * 6.28, d = Math.sqrt(r()) * 4.5, x = x0 + Math.cos(a) * d, z = z0 + Math.sin(a) * d * 1.5, y = L.ground(x, z), h = .75 + r() * .4, q = .26 + r() * .14; if (Math.abs(x) > 44) continue; add('prism', 'leaf', x, y + h + .3, z, q, .45, q, c, a, 0, Math.PI); add('prism', 'leaf', x, y + h + .32, z, q, .47, q, c, a + 1.57, 0, Math.PI); add('box', 'leaf', x, y + h / 2, z, .05, h, .05, 0x3f8230); } }
    wind(-22, 0, 40, 5); wind(-18, -140, 69, 5); wind(17, -230, 100, 5); wind(-8, -305, 97, 5);
    const on = (f, y, z, sd) => [f(z) + sd * 5.5, y + 1.2, z];
    L.cranes = [[cx(-60), L.ground(cx(-60), -60), -60], on(f1, 26, -43, -1), on(f2, 54, -155, -1), on(g2, 88, -239, 1), on(f3, 80, -323, -1)]; L.door = [0, -372]; L.bloom = 3;
    L.fig = [on(f1, 26, -113, -1), [0, L.ground(0, -330), -330], on(g1, 62, -99, 1)];
  } };
