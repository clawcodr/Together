// World 7. A school with no last bell. Uses the helpers in core.js.
LEVELS[6] = { id: 7, name: 'After school, forever', jp: '第六話 放課後', sub: 'The last bell rang at 4:44. It is still 4:44.',
  say: ['Every clock agrees. That is the worrying part.', 'Forty floors of classrooms. One pair of shoes.', 'Somebody stacked the desks. Somebody very tall.', 'I am on the cleaning rota. So is nobody.', 'The bell is about to ring. It has been for years.'],
  sky: ['#5b84c9', '#f3b98a', '#ffe3a6'], fog: ['#fbd3a0', 190, 1150], hemi: ['#ffe6cc', '#a08696', 1.6], sun: ['#ffcf86', 2.5, [.5, .5, .72]], grass: ['#6f9a40', '#b4c256'], cl: .55, cs: .25, notes: [220, 261.6, 329.6, 392, 493.9], pet: '#ffc4d6',
  build(r) {
    L.ground = () => 0;
    L.spawn = [6, 100]; L.yaw = 0; L.bounds = [-205, 205, -575, 122];
    L.grassy = (x, z) => Math.abs(x) < 58 && z > -400;
    ground(1500, 30, 0, -220);
    const FH = 3.8, CO = 4.4, cream = [0xfbeed2, 0xf6e4c2, 0xfff4de, 0xf2dcb8], W = 0xffffff;
    // one classroom slab: base y0, faces = list of sides with windows ('e' +x, 'w' -x, 's' +z, 'n' -z)
    const slab = (cx, cz, w, d, y0, fl, faces, o = {}) => {
      const h = fl * FH, col = o.col ?? cream[r() * 4 | 0]; block('box', 'panel', cx, y0, cz, w, h, d, col);
      for (const f of faces) { const side = f === 'e' || f === 'w', s = f === 'e' || f === 's' ? 1 : -1, len = side ? d : w, n = Math.floor((len - 3) / CO), ry = side ? s * Math.PI / 2 : s > 0 ? 0 : Math.PI, off = (side ? w : d) / 2;
        const at = (u, out) => side ? [cx + s * (off + out), cz + u] : [cx + u, cz + s * (off + out)];
        for (let k = 0; k < fl; k++) { const y = y0 + k * FH;
          for (let i = 0; i < n; i++) { const q = at((i + .5 - n / 2) * CO, .12); if (r() < .012) add('plane', 'light', q[0], y + 2.2, q[1], 3.5, 2.3, 1, 0xffe2a0, ry); else add('plane', 'win', q[0], y + 2.2, q[1], 3.7, 2.5, 1, r() < .25 ? 0xffdf9e : 0xfff3da, ry); }
          const e = at(0, .45); add('box', 'paint', e[0], y + .35, e[1], side ? 1 : len, .4, side ? len : 1, 0xfffaf0); }
        for (let u = -len / 2 + 1; u <= len / 2; u += CO * 5) { const q = at(u, .4); add('box', 'paint', q[0], y0 + h / 2, q[1], .9, h, .9, 0xe9cfa6); } }
      return y0 + h; };
    const roofTop = (cx, cz, w, d, y) => { // chain fence, stair shed, water tank
      block('box', 'paint', cx, y - .15, cz, w + 1.6, .5, d + 1.6, 0xe7d3b0); 
      for (const s of [-1, 1]) { add('plane', 'rail', cx, y + 1.7, cz + s * (d / 2 - .4), w, 2.8, 1, 0xa9d0b4); add('plane', 'rail', cx + s * (w / 2 - .4), y + 1.7, cz, d, 2.8, 1, 0xa9d0b4, Math.PI / 2); }
      const u = (r() - .5) * d * .4; block('box', 'panel', cx + w * .2, y, cz + u, 8, 4.4, 9, 0xf4e2c0); add('box', 'paint', cx + w * .2, y + 4.6, cz + u, 9, .4, 10, 0xc98d6c);
      const v = u > 0 ? u - 18 : u + 18; for (const a of [-1, 1]) for (const b of [-1, 1]) add('box', 'paint', cx + a * 2, y + 1.5, cz + v + b * 2, .4, 3, .4, 0x7d8795); add('cyl', 'paint', cx, y + 5.6, cz + v, 6.5, 5.6, 6.5, 0xa8d0d8); add('cyl', 'paint', cx, y + 8.6, cz + v, 7, .5, 7, 0x7faab8); solid(cx, y, cz + v, 6, 8.8, 6); };
    const clock = (x, y, z, R, ry) => { // 4:44
      const g = new T3.CylinderGeometry(R, R, 1.2, 48); g.rotateX(Math.PI / 2); const c = mesh(g, M.paint, false); c.position.set(x, y, z); c.rotation.y = ry;
      const p = (a, l, out) => [x + Math.cos(ry) * Math.sin(a) * l + Math.sin(ry) * out, y + Math.cos(a) * l, z - Math.sin(ry) * Math.sin(a) * l + Math.cos(ry) * out];
      const bar = (a, l, len, th, out, col) => add('box', 'paint', ...p(a, l, out), th, len, .3, col, ry, 0, -a);
      for (let i = 0; i < 12; i++) bar(i * Math.PI / 6, R * .84, i % 3 ? R * .1 : R * .18, R * .05, .8, 0x4a3b52);
      for (let i = 0; i < 40; i++) bar(i * Math.PI / 20, R * 1.0, R * .1, R * .17, .55, 0xb5654a);
      bar(142 * Math.PI / 180, R * .24, R * .56, R * .08, 1, 0x3a2f45); bar(264 * Math.PI / 180, R * .34, R * .82, R * .05, 1.4, 0x3a2f45); };
    const tower = (cx, cz, w, y0, h, R, ry) => { block('box', 'panel', cx, y0, cz, w, h, w, 0xfff0d2); add('box', 'paint', cx, y0 + h, cz, w + 3, 1.6, w + 3, 0xfffaf0); add('box', 'paint', cx, y0 + h - R * 2.6, cz, w + 2, 1, w + 2, 0xfffaf0);
      const g = new T3.ConeGeometry(w * .78, w * .7, 4); g.rotateY(Math.PI / 4); mesh(g, M.paint).position.set(cx, y0 + h + .8 + w * .35, cz); add('box', 'paint', cx, y0 + h + w * .7 + 3, cz, .5, 8, .5, 0x8a6a5a);
      add('box', 'paint', cx, y0 + h + .9, cz, w + 1, .4, w + 1, 0xb5654a);
      clock(cx + Math.sin(ry) * (w / 2 + .3), y0 + h - R * 1.25, cz + Math.cos(ry) * (w / 2 + .3), R, ry); };
    // both long sides: stepped rows of blocks, the back row forty storeys up
    const tops = {}, FL = { '-1': [16, 11, 19, 13, 17], 1: [9, 13, 10, 15, 12] };
    for (const s of [-1, 1]) for (let i = 0; i < 5; i++) { const cz = 70 - i * 118, f = FL[s][i], y = slab(s * 135, cz, 40, 94, 0, f, [s < 0 ? 'e' : 'w', 's', 'n']); tops[s + ',' + i] = [s * 135, y, cz]; roofTop(s * 135, cz, 40, 94, y);
      if (i < 4) { const lz = cz - 59; slab(s * 139, lz, 26, 24, 0, 3, [s < 0 ? 'e' : 'w']); for (const k of [6, 9]) { block('box', 'paint', s * 135, k * FH, lz, 7, .7, 24, 0xfff4de); block('box', 'paint', s * 135, k * FH + 4, lz, 8, .5, 24, 0xc98d6c); for (const e of [-1, 1]) add('plane', 'rail', s * 135 + e * 3.3, k * FH + 1.4, lz, 24, 1.4, 1, W, Math.PI / 2); } }
      const bf = s < 0 ? 34 + (i * 7) % 9 : 26 + (i * 5) % 11, by = slab(s * 180, cz - 12, 46, 116, 0, bf, [s < 0 ? 'e' : 'w']); add('box', 'paint', s * 180, by + .3, cz - 12, 48, .8, 117, 0xc98d6c); add('plane', 'rail', s * 157.5, by + 2, cz - 12, 116, 3, 1, 0xa9d0b4, Math.PI / 2);
      if (i % 2) tower(s * 178, cz - 12, 22, by, 34, 8, -s * Math.PI / 2); }
    // far end and the block behind you
    const fy = slab(0, -520, 226, 44, 0, 30, ['s']); roofTop(-70, -520, 60, 40, fy + .05); roofTop(70, -520, 60, 40, fy + .05);
    slab(0, -585, 420, 60, 0, 42, ['s']); tower(0, -512, 44, 0, 206, 19, 0);
    slab(0, 148, 220, 40, 0, 12, ['n']); 
    for (let k = 0; k < 3; k++) block('box', 'stone', 0, 0, -486 + k * 3.4, 60 - k * 5, .6 + k * .6, 8, 0xd9c4a4);
    // running track and pitch lines
    for (const s of [-1, 1]) { add('box', 'paint', s * 74, .03, -180, 26, .1, 590, 0xd6935f); for (let i = 0; i < 6; i++) add('box', 'paint', s * (62 + i * 4.8), .07, -180, .3, .12, 590, 0xfff6e2); add('box', 'paint', s * 48, .05, -170, .5, .14, 420, 0xfff6e2); }
    for (const z of [40, -170, -380]) add('box', 'paint', 0, .05, z, 96, .14, .5, 0xfff6e2);
    // goals the size of buildings
    const goal = (z, d) => { const w = 76, h = 36; for (const s of [-1, 1]) { block('box', 'paint', s * w / 2, 0, z, 2.6, h, 2.6, W); add('box', 'paint', s * w / 2, h / 2, z + d * 11, .7, Math.hypot(h, 20), .7, 0xf0e4d8, 0, -d * Math.atan2(20, h)); }
      block('box', 'paint', 0, h, z, w + 2.6, 2.6, 2.6, W); add('box', 'paint', 0, .5, z + d * 21, w, .8, .8, 0xf0e4d8); };
    goal(40, 1); goal(-380, -1);
    // the desk mountain
    const mx = -22, mz = -110, N = 8, dw = 6.4, dd = 5.4, dh = 4.2, wood = [0xe0a868, 0xd49858, 0xecba7c], steel = 0x7f8c9c;
    const desk = (x, y, z) => { add('box', 'paint', x, y + dh - .2, z, dw - .3, .4, dd - .3, wood[r() * 3 | 0]); add('box', 'paint', x, y + dh - .95, z, dw - 1.2, 1, dd - 1.2, 0x9aa7b4); for (const a of [-1, 1]) for (const b of [-1, 1]) add('box', 'paint', x + a * (dw / 2 - .5), y + dh / 2 - .15, z + b * (dd / 2 - .5), .3, dh - .3, .3, steel); };
    const chair = (x, y, z, sx, sz) => { block('box', 'paint', x, y + 1.85, z, 2.6, .35, 2.6, 0xe0a868); for (const a of [-1, 1]) for (const b of [-1, 1]) add('box', 'paint', x + a * 1.1, y + .93, z + b * 1.1, .2, 1.86, .2, steel); add('box', 'paint', x + sx * 1.2, y + 3.6, z + sz * 1.2, sx ? .25 : 2.6, 1.2, sx ? 2.6 : .25, 0xd49858); for (const e of [-1, 1]) add('box', 'paint', x + (sx ? sx * 1.2 : e * 1.1), y + 2.6, z + (sz ? sz * 1.2 : e * 1.1), .2, 2, .2, steel); };
    for (let k = 0; k < N; k++) { const n = N - k, w = n * dw, d = n * dd, y = k * dh; solid(mx, y, mz, w, dh, d); add('box', 'paint', mx, y + dh / 2 - .3, mz, w - dw * .8, dh - .7, d - dd * .8, 0x6b4a4a);
      for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) if (!i || !j || i === n - 1 || j === n - 1) desk(mx + (i - (n - 1) / 2) * dw, y, mz + (j - (n - 1) / 2) * dd);
      const o = (k % 2 ? 1 : -1) * Math.min(6, w / 4); chair(mx + o, y, mz + d / 2 + 1.35, 1, 0); chair(mx + w / 2 + 1.4, y, mz - o * .5, 0, 1); chair(mx - w / 2 - 1.4, y, mz + o * .5, 0, -1); }
    // stray giant desks
    for (const [x, z] of [[34, -60], [28, -250], [-36, -290], [40, -330]]) { desk(x, 0, z); solid(x, 0, z, dw - .3, dh, dd - .3); chair(x, 0, z + 4.6, 0, 1); }
    // covered sky-walkways over the field
    const walk = (y, z) => { bridge(-158, 158, y, z, 9); block('box', 'paint', 0, y + 5, z, 316, .5, 10.5, 0xc98d6c); for (let x = -154; x <= 154; x += 11) for (const s of [-1, 1]) add('box', 'paint', x, y + 2.5, z + s * 4.3, .5, 5, .5, 0xfff4de); };
    walk(7 * FH + 60, -215); walk(100, -400);
    // cherry trees
    for (const s of [-1, 1]) for (let i = 0; i < 17; i++) { const x = s * (99 + r() * 4), z = 92 - i * 33 + r() * 8, h = 9 + r() * 5; add('cyl', 'paint', x, h / 2, z, 1.5, h, 1.5, 0x6b4a4a); solid(x, 0, z, 1.4, h, 1.4);
      for (let k = 0; k < 9; k++) { const a = k * 1.05, q = k > 2 ? 4 : k * 1.8; add('puff', 'leaf', x + Math.cos(a) * q, h + (k > 2 ? r() * 2.6 : 3.6 + r()), z + Math.sin(a) * q, 3.6 + r(), 2.7 + r(), 3.6 + r(), [0xffb7cf, 0xffc9da, 0xf79fc0][r() * 3 | 0]); } }
    wind(20, 15, 62, 5); wind(-62, -60, 95, 6); wind(30, -190, 125, 6); wind(-60, -455, 150, 6); wind(80, -300, 90, 6);
    const A = tops['-1,2'], B = tops['1,3'];
    L.cranes = [[mx, N * dh, mz], [-14, 38.6, 40], [A[0] + 12, A[1] + .35, A[2] + 36], [40, 7 * FH + 65.5, -215], [-70, fy + .4, -505]];
    L.door = [0, -440]; L.fig = [[30, 0, -150], [B[0] - 14, B[1] + .35, B[2]], [0, 0, -350]];
    for (let i = 0; i < 6; i++) cloud((r() - .5) * 260, 235 + r() * 60, -100 - r() * 380, 20 + r() * 14, r, { col: 0xfff6ee });
  } };
