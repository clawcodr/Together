// World 8. Night field, glowing shops, vending machines the size of towers.
LEVELS[7] = { name: 'Open all night', jp: '第七話 深夜営業', sub: 'Everything is lit. Everything is stocked. Nobody is on shift.',
  say: ['The doors chimed for me. Then they chimed again.', 'I pressed the button. Something very large fell, far away.', 'The coffee is still warm. The receipt is dated tomorrow.', 'The traffic light changed. We both waited.', 'Welcome, said the shop. Welcome back, said the next one.'],
  sky: ['#0d1450', '#2b338f', '#8a5cc0'], fog: ['#4a3f92', 160, 1700], hemi: ['#a9b4ff', '#4a4a8c', 2.1], sun: ['#ffb3d2', 1.1, [.03, .2, -1]], sz: .02, grass: ['#1d5a68', '#2f8580'], cA: '#8a6cc0', cB: '#4b428f', cl: .4, cs: .25, notes: [220, 261.6, 329.6, 392, 493.9], pet: '#ffd98a',
  build(r) {
    L.ground = (x, z) => sstep(110, 420, Math.abs(x)) * (10 + 9 * Math.sin(x * .011 + z * .006));
    L.spawn = [0, 62]; L.yaw = 0; L.bounds = [-130, 130, -640, 95]; L.hum = 1;
    ground(3600, 120, 0, -900);
    const lots = [], pools = [], blinkY = [], blinkR = [], free = (x, z, w, d) => Math.abs(x) - w / 2 > 14 && !lots.some(l => Math.abs(x - l[0]) < (w + l[2]) / 2 + 5 && Math.abs(z - l[1]) < (d + l[3]) / 2 + 8);
    L.grassy = (x, z) => Math.abs(x) > 6 && Math.abs(z + 60) > 6 && !lots.some(l => Math.abs(x - l[0]) < l[2] / 2 + 1 && Math.abs(z - l[1]) < l[3] / 2 + 1);
    const DR = [0xff5a6e, 0xffb340, 0x5ad8ff, 0x7dffa0, 0xff8ad0, 0xfff2a0, 0xa88cff, 0xffffff];
    // vending machine: faces +z, w wide, h tall, pickup bay at the bottom you can walk into when it is big
    const vend = (x, y, z, w, h, d, col, rows, cols) => {
      const f = z + d / 2, bh = h * .13, bw = w * .56, bd = d * .4, big = h > 20;
      block('box', 'paint', x, y, z - bd / 2, w, h, d - bd, col); block('box', 'paint', x, y + bh, f - bd / 2, w, h - bh, bd, col);
      for (const s of [-1, 1]) block('box', 'paint', x + s * (w + bw) / 4, y, f - bd / 2, (w - bw) / 2, bh, bd, col);
      add('box', 'dark' in M ? 'dark' : 'paint', x, y + bh / 2, f - bd + d * .01, bw, bh, d * .02, 0x2a2760);
      add('box', 'light', x, y + h * .945, f + d * .012, w * .92, h * .07, d * .03, 0xffe6b8);
      add('box', 'paint', x, y + h * .945, f + d * .03, w * .5, h * .03, d * .02, col);
      const x0 = x - w * .46, ww = w * .92, y0 = y + h * .33, hh = h * .56;
      add('box', 'light', x, y0 + hh / 2, f + d * .006, ww, hh, d * .02, 0x5b7fc4);
      const cw = ww / cols, rh = hh / rows;
      for (let j = 0; j < rows; j++) { add('box', 'paint', x, y0 + j * rh, f + d * .06, ww, rh * .07, d * .12, 0xf4f0ff);
        for (let i = 0; i < cols; i++) { const c = DR[(r() * 8) | 0], cx = x0 + (i + .5) * cw, s = Math.min(cw * .5, rh * .36), ch = rh * (.6 + (j % 2) * .1);
          add('cyl', 'light', cx, y0 + j * rh + rh * .05 + ch / 2, f + d * .065, s, ch, Math.min(s, d * .1), c); if (big) add('cyl', 'paint', cx, y0 + j * rh + rh * .05 + ch * 1.06, f + d * .065, s * .55, ch * .14, Math.min(s, d * .1) * .55, 0xffffff);
          add('box', 'light', cx, y0 + j * rh, f + d * .125, cw * .4, rh * .045, d * .01, (i + j) % 5 ? 0x64ffb0 : 0xff5a5a); } }
      add('box', 'paint', x + w * .3, y + h * .23, f + d * .01, w * .24, h * .13, d * .03, 0xe8e4f4); add('box', 'light', x + w * .3, y + h * .26, f + d * .03, w * .16, h * .03, d * .01, 0xff7a5a);
      pools.push([x, y + .3, f + h * .16, w * 1.15, h * .5]);
    };
    const store = (x, y, z, o = {}) => { const w = 18, h = 5, d = 11, f = z + d / 2, a = o.c ?? [0x35c48a, 0x4a9cff, 0xff7a4a][(r() * 3) | 0];
      block('box', 'paint', x, y, z - 1, w, h, d - 2, 0xdcd8f0); solid(x, y, f - 1, w, h, 2);
      add('box', 'paint', x, y + .15, f - 1, w, .3, 2, 0xcfcbe6); add('box', 'light', x, y + 1.9, f - 1.9, w - .6, 3.2, .2, 0xfff0c4);
      add('box', 'paint', x, y + 4.25, f - .8, w + .5, 1.5, 2.2, 0xf8f6ff);
      add('box', 'light', x, y + 4.55, f + .33, w + .4, .5, .1, a); add('box', 'light', x, y + 4.0, f + .33, w + .4, .28, .1, 0xffd070); add('box', 'light', x - 5, y + 4.3, f + .42, 3.4, 1.1, .1, 0xffffff);
      for (let i = 0; i <= 6; i++) add('box', 'paint', x - w / 2 + .15 + i * (w - .3) / 6, y + 1.8, f - .1, .16, 3.4, .16, 0x5a5890);
      if (!o.lite) for (let i = 0; i < 5; i++) if (i !== 2) { const sx = x - 7.2 + i * 3.6; add('box', 'paint', sx, y + .9, f - 1.3, 2.7, 1.3, .5, 0xb9b2d8); for (let k = 0; k < 5; k++) add('box', 'light', sx - 1 + k * .5, y + 1.75, f - 1.3, .34, .45, .3, DR[(r() * 7) | 0]); }
      add('box', 'paint', x + 5, y + h + .5, z - 2, 2.4, 1, 1.8, 0xa9a5cc); if (!o.stack) pools.push([x, y + .3, f + 4, 21, 11]); };
    const lot = (x, z, o) => { const y = L.ground(x, z); lots.push([x, z + 4, 22, 22]); block('box', 'paint', x, y - 1.5, z + 4, 22, 1.7, 22, 0x565a92); for (let i = -2; i <= 2; i++) add('box', 'paint', x + i * 4, y + .22, z + 11, .16, .08, 6, 0xd8d4f4); store(x, y + .2, z, o); };
    const tower = (x, z, w, h, d, c, rows, cols) => { const y = L.ground(x, z); lots.push([x, z, w, d]); vend(x, y - .3, z, w, h, d, c, rows, cols); };
    // the ones you can reach
    tower(-64, -130, 46, 92, 30, 0xd8405a, 5, 6); tower(-78, -450, 58, 150, 36, 0x3f62d8, 7, 6); tower(84, -160, 40, 74, 28, 0xe8e6ff, 5, 5); tower(102, -520, 50, 118, 34, 0x2fa08c, 6, 6);
    lots.push([60, -330, 24, 24]); block('box', 'paint', 60, -1.5, -328, 26, 1.7, 22, 0x565a92);
    for (let k = 0; k < 20; k++) store(60 + (k ? (r() - .5) * 3 : 0), .2 + k * 5.02, -330 + (k ? (r() - .5) * 2 : 0), { stack: 1 });
    add('cyl', 'light', 60, 104.5, -333, .3, 8, .3, 0xff5a6e);
    lot(27, 18, { c: 0x35c48a }); lot(-30, -18, { c: 0xff7a4a }); lot(30, -95, { c: 0x4a9cff }); lot(-32, -290); lot(28, -420); lot(-34, -560);
    vend(39.5, .2, 21, 1.3, 2.1, .9, 0xd8405a, 3, 5); vend(41.2, 0, 21, 1.3, 2.1, .9, 0x3f62d8, 3, 5); vend(-43, 0, -14, 1.3, 2.1, .9, 0xe8e6ff, 3, 5);
    const keep = [[13, 34, 6, 6], [-28, -112, 14, 14], [-16, -204, 12, 12], [33, -318, 14, 14], [-36, -425, 16, 16], [102, -490, 30, 30], [0, -600, 30, 30]]; lots.push(...keep);
    // the ones you cannot
    for (const [x, z, w, h] of [[-210, -330, 70, 190], [230, -420, 80, 230], [-330, -760, 110, 330], [170, -820, 80, 210], [390, -1000, 130, 400], [-160, -1050, 80, 240], [-520, -480, 90, 260], [520, -560, 90, 250]]) tower(x, z, w, h, w * .6, [0xd8405a, 0x3f62d8, 0xe8e6ff, 0x2fa08c, 0xe89a3a][(r() * 5) | 0], 6, 5);
    for (let i = 0; i < 70; i++) { const x = (r() - .5) * 760, z = 20 - r() * 1100; if (free(x, z, 22, 22) && Math.abs(z + 60) > 22 && Math.abs(z + 230) > 24) lot(x, z, { lite: 1 }); }
    for (const k of keep) lots.splice(lots.indexOf(k), 1);
    // roads
    block('box', 'paint', 0, -1.85, -1250, 9, 2, 2800, 0x4b4d86); add('box', 'paint', 0, .02, -60, 220, .2, 9, 0x4b4d86);
    for (let z = 90; z > -900; z -= 9) if (Math.abs(z + 60) > 9) add('box', 'paint', 0, .19, z, .22, .1, 4, 0xf0e6ff);
    for (const q of [-49, -71]) for (let i = -3; i <= 3; i++) add('box', 'paint', i * 1.2, .19, q, .65, .1, 3.4, 0xf0e6ff);
    // lamps and poles, on and on
    const lamp = (x, z, s) => { const y = L.ground(x, z); add('cyl', 'paint', x, y + 4, z, .2, 8, .2, 0x7a78b4); add('box', 'paint', x + s * 1.2, y + 8, z, 2.6, .14, .14, 0x7a78b4); add('box', 'light', x + s * 2.3, y + 7.85, z, 1.1, .18, .5, 0xfff0b8); if (z > -700) pools.push([x + s * 2.3, y + .27, z, 8, 8]); };
    for (let i = 0; i < 75; i++) { const z = 74 - i * 34; if (Math.abs(z + 60) < 6) continue; lamp(i % 2 ? 6 : -6, z, i % 2 ? -1 : 1); if (z > -700) solid(i % 2 ? 6 : -6, 0, z, .3, 8, .3); }
    for (const x of [-420, -270, 280, 440]) for (let i = 0; i < 34; i++) lamp(x, 40 - i * 48, x > 0 ? -1 : 1);
    for (let i = 0; i < 64; i++) { const z = 88 - i * 42, x = 10; add('cyl', 'paint', x, 5.5, z, .34, 11, .34, 0x4a4680); for (const h of [9.2, 10.3]) { add('box', 'paint', x, h, z, 2.6, .16, .16, 0x5a5690); for (const s of [-1.1, 1.1]) for (const k of [0, 1]) add('box', 'paint', x + s, h - .15 - .45, z - 10.5 - k * 21, .05, .05, 21.05, 0x2c2a62, 0, k ? -.043 : .043); } if (z > -700) solid(x, 0, z, .4, 11, .4); if (i % 3 === 0) add('cyl', 'paint', x + .6, 8, z, .8, 1.3, .8, 0x8a88b8); }
    // overpass that nobody takes
    block('box', 'panel', 0, 20, -230, 1700, 2, 15, 0x8f8cc4); for (const s of [-1, 1]) { block('box', 'paint', 0, 22, -230 + s * 7.2, 1700, 1, .5, 0xb4b0e0); }
    for (let x = -840; x <= 840; x += 48) { const X = x + 24; block('box', 'panel', X, -2, -230, 4, 20, 5, 0x7d7ab6); add('box', 'panel', X, 18.6, -230, 6, 2.8, 13, 0x7d7ab6); add('cyl', 'paint', X, 26, -236.6, .2, 7, .2, 0x7a78b4); add('box', 'light', X, 29.5, -235.6, .5, .18, 2, 0xffd890); add('box', 'paint', X, 22.06, -230, 5, .08, .2, 0xf0e6ff); }
    block('box', 'paint', 0, 22.6, -222.4, 13, 3.2, .3, 0x2f9a78); add('box', 'light', -2, 24.5, -222.2, 7, .35, .1, 0xffffff); add('box', 'light', -1, 23.5, -222.2, 5, .35, .1, 0xffffff); 
    // traffic lights
    const signal = (x, z, s, red) => { add('cyl', 'paint', x, 3.4, z, .24, 6.8, .24, 0x8a88b8); solid(x, 0, z, .3, 6.8, .3); add('box', 'paint', x + s * 2.2, 6.4, z, 4.4, .16, .16, 0x8a88b8); add('box', 'paint', x + s * 3.8, 6.4, z + .1, 2.5, .95, .4, 0x3a3870); [0x2c6a68, 0x7a6a40, 0x70304c].forEach((c, i) => add('cyl', 'paint', x + s * 3.8 + (i - 1) * .75, 6.4, z + .32, .6, .1, .6, c, 0, Math.PI / 2)); (red ? blinkR : blinkY).push([x + s * 3.8 + (red ? .75 : 0), 6.4, z + .4]); };
    signal(-6.4, -52, 1, 0); signal(6.4, -67, -1, 1); signal(-6.4, -200, 1, 0); signal(6.4, -385, -1, 1); signal(-6.4, -520, 1, 0);
    const blink = (list, c, ph) => { const m = glow(c), im = new T3.InstancedMesh(P.cyl, m, list.length), on = new Color(c).multiplyScalar(1.6), off = new Color(c).multiplyScalar(.25); list.forEach((p, i) => { _e.set(Math.PI / 2, 0, 0); im.setMatrixAt(i, _m.compose(_p.set(...p), _q.setFromEuler(_e), _s.set(.62, .1, .62))); }); im.frustumCulled = false; im.onBeforeRender = () => m.color.copy((uT.value * .8 + ph) % 1 < .55 ? on : off); L.root.add(im); };
    blink(blinkY, 0xffc23a, 0); blink(blinkR, 0xff3b52, .5);
    { const m = glow(0xffe2a0, .13); m.blending = T3.AdditiveBlending; const im = new T3.InstancedMesh(new T3.CircleGeometry(.5, 24), m, pools.length); pools.forEach((p, i) => { _e.set(-Math.PI / 2, 0, 0); im.setMatrixAt(i, _m.compose(_p.set(p[0], p[1], p[2]), _q.setFromEuler(_e), _s.set(p[3], p[4], 1))); }); im.frustumCulled = false; im.renderOrder = 3; L.root.add(im); }
    // what fell when she pressed the button
    add('cyl', 'paint', 108, 3.1, -511, 6, 13, 6, 0xff6a7e, 0, 0, Math.PI / 2); add('cyl', 'paint', 108, 3.1, -511, 5.2, 13.6, 5.2, 0xf0ecff, 0, 0, Math.PI / 2); add('cyl', 'paint', 108, 3.1, -511, 6.08, 5, 6.08, 0xfff0d8, 0, 0, Math.PI / 2); solid(108, 0, -511, 13.6, 6, 5);
    // roof clutter on the tall ones
    for (const [x, y, z] of [[-78, 91.7, -138], [-52, 91.7, -139], [-92, 149.7, -458], [86, 73.7, -168], [112, 117.7, -528]]) { block('box', 'paint', x, y, z, 7, 3.5, 5, 0xa9a5cc); add('cyl', 'paint', x, y + 3.9, z, 3.4, .8, 3.4, 0x6a68a4); add('cyl', 'paint', x + 5.5, y + 5, z, .2, 10, .2, 0x7a78b4); add('box', 'light', x + 5.5, y + 10, z, .6, .6, .6, 0xff4a5e); }
    { const v = []; while (v.length < 1500) { const a = r() * 6.283, e = .1 + r() * 1.3, c = Math.cos(e), dx = Math.sin(a) * c, dy = Math.sin(e), dz = Math.cos(a) * c; if (dy * .2 - dz < .93) v.push(dx * 4000, dy * 4000, dz * 4000); }
      const g = new T3.BufferGeometry(); g.setAttribute('position', new T3.Float32BufferAttribute(v, 3)); const s = new T3.Points(g, new T3.PointsMaterial({ color: 0xe8e4ff, size: 2, sizeAttenuation: false, fog: false, transparent: true, opacity: .8, depthWrite: false })); s.frustumCulled = false; s.renderOrder = -9; L.root.add(s); }
    wind(13, 34, 17, 3); wind(-28, -112, 112, 6); wind(-16, -204, 44, 5); wind(33, -318, 124, 6); wind(-36, -425, 172, 7);
    L.cranes = [[27, 5.2, 17], [-64, 91.7, -130], [-34, 22, -230], [60, 100.6, -329], [96, 0, -508]]; L.door = [0, -600];
    L.fig = [[4, 0, -62], [-10, 22, -230], [3, 0, -470]];
  } };
