// World 1. Uses the helpers in core.js: add, block, solid, house, bridge, bush, cloud, wind, ground, mesh.
LEVELS[0] = { name: 'The indoor estate', jp: '第一話 団地', sub: 'Someone built a neighbourhood and put a lid on it.',
  say: ['The lights hum the same note my fridge does.', 'All the balconies are swept. By who?', 'I counted sixty floors. Then I counted again and got more.', 'The grass has never been rained on.', 'Every doormat says welcome. None of them mean me.'],
  sky: ['#c9bf7c', '#d8cf90', '#e6dda6'], fog: ['#cbc692', 110, 760], hemi: ['#fffaf0', '#a8a596', 1.6], sun: ['#fff3dc', 1.4, [-.45, .8, .85]], grass: ['#1f5230', '#35733a'], cl: 0, cs: 0, notes: [220, 261.6, 329.6, 392, 493.9], hum: 1, pet: '#fff6d0',
  build(r) {
    // a flat valley floor under the towers, tall lawn hills rolling up behind the houses
    L.ground = (x, z) => { const k = sstep(-24, 70, z), e = sstep(35, 150, Math.abs(x + 10)); return k * (15 * e + 1.6 * Math.sin(x * .045) * Math.cos(z * .05)); };
    L.grassy = (x, z) => z > -28 && Math.hypot(x + 118, z - 60) > 13 && L.ground(x, z) > -5; L.spawn = [-118, 60]; L.yaw = -.62; L.bounds = [-320, 400, -420, 170];
    const X0 = -334, X1 = 416, Z0 = -436, Z1 = 182, H = 288, W = X1 - X0, D = Z1 - Z0, CX = (X0 + X1) / 2, CZ = (Z0 + Z1) / 2;
    ground(790, 120, CX, CZ);
    // the lid: its own meshes, so the room does not put everything in shadow
    const wallM = toon('w1tile', { p: { side: 2, color: 0xdcd29a }, frag: `vec2 q=abs(vWN.y)>.5?vW.xz:vec2(abs(vWN.x)>.5?vW.z:vW.x,vW.y);diffuseColor.rgb*=1.-.11*max(ln(q.x/6.,.012),ln(q.y/6.,.012));` });
    for (const [x, y, z, w, h, d] of [[CX, H / 2, Z1 + 2, W, H + 8, 4], [CX, H / 2, Z0 - 2, W, H + 8, 4], [X0 - 2, H / 2, CZ, 4, H + 8, D], [X1 + 2, H / 2, CZ, 4, H + 8, D], [CX, H + 1, CZ, W, 2, D]]) { const g = new T3.BoxGeometry(w, h, d); g.translate(x, y, z); mesh(g, wallM, false); }
    for (let x = X0 + 28; x < X1; x += 41) for (let z = Z0 + 22; z < Z1; z += 34) { add('box', 'light', x, H - 1.2, z, 17, 1.2, 7); add('box', 'light', x, H - 1.2, z + 11, 17, 1.2, 7); }
    const cols = [0xfbe7ac, 0xf7dfa0, 0xfdecbe], LAV = 0xd6cdf6, B = [62, 126, 190], S = 82, ZS = 100, w = 36, d = 30;
    const has = (i, j) => i >= 0 && i < 6 && j >= 0 && j < 3 && (j < 2 || i > 1);
    const tw = {};
    for (let j = 0; j < 3; j++) for (let i = 0; i < 6; i++) { if (!has(i, j)) continue;
      const x = i * S - 164, z = -100 - j * ZS, nf = 65 + (r() * 8 | 0), h = nf * 3.4, c = cols[(i + j) % 3];
      block('box', 'panel', x, -1, z, w, h, d, c); tw[i + ',' + j] = [x, h - 1, z];
      for (const sx of [-1, 1]) for (const sz of [-1, 1]) block('box', 'panel', x + sx * (w / 2 - 1), -1, z + sz * (d / 2 - .5), 5, h + 6, 5, 0xfdf0c4);
      add('box', 'panel', x + 4.5, h / 2, z + d / 2 + 1.4, 5, h + 9, 4, 0xfff2ca);
      for (let f = 1; f < nf; f++) { const y = f * 3.4 - 1;
        for (const bx of [-12, -6.4, 11.4]) { add('half', 'paint', x + bx, y, z + d / 2, 4.9, .4, 3.4, 0xfdeec0); add('hrail', 'rail', x + bx, y + .4, z + d / 2, 4.9, 1.15, 3.4, 0xffffff); add('plane', 'win', x + bx, y + 1.7, z + d / 2 + .1, 2, 2.3, 1, 0xe4dcb4); }
        for (const s of j < 1 ? [-1, 1] : [-1]) for (const bz of j < 1 ? [-8, 0, 8] : [0]) { add('half', 'paint', x + s * w / 2, y, z + bz, 5.6, .4, 2.7, 0xfbf0cc, s * Math.PI / 2); add('hrail', 'rail', x + s * w / 2, y + .4, z + bz, 5.6, 1.15, 2.7, 0xffffff, s * Math.PI / 2); }
        add('box', 'paint', x - 1.2 + (f % 2 ? -.2 : .2), y + 1.7, z + d / 2 + 2.2, 5.6, .35, 1.6, 0xfffae2, 0, 0, f % 2 ? .62 : -.62);
      }
      for (const cy of B) { block('box', 'paint', x, cy - 1.4, z, w + 7, 1.4, d + 7, LAV); for (const s of [-1, 1]) add('plane', 'rail', x, cy + .6, z + s * (d / 2 + 3.4), w + 7, 1.2, 1); }
      for (let k = 0; k < 6; k++) add('half', 'paint', x + (k - 2.5) * 6, h - 1, z + d / 2, 5, 5, 3, 0xfffae2);
      if (has(i + 1, j)) for (const cy of B) bridge(x + w / 2 + 3.5, x + S - w / 2 - 3.5, cy, z + (cy === 126 ? -6 : 5), 7);
      if (has(i, j + 1)) for (const cy of [62, 126]) bridge(z - ZS + d / 2 + 3.5, z - d / 2 - 3.5, cy, x + 6, 7, 1);
    }
    // small pinkish-white homes: a gabled garage block with a set-back wing and a chimney
    const hs = [], PK = 0xfff0f6, RF = 0x8a7482;
    for (let i = 0; i < 8; i++) { const x = -150 + i * 44, z = -38 - (i % 2) * 3;
      hs.push(house(x, 0, z, 13, 7, 13, 0, r, { wall: PK, roof: RF, base: false, rise: 3.6 }));
      house(x + 11.4, 0, z - 1.5, 10, 6.4, 9.6, 0, r, { wall: 0xfdeaf3, roof: RF, base: false, rise: 2.8, porch: 1 });
      add('box', 'paint', x, 1.6, z + 6.6, 11.4, 3.2, .5, 0xffffff); add('box', 'paint', x, 1.6, z + 6.75, .5, 3.3, .5, 0xe6dbe8);
      block('box', 'siding', x - 7.1, 0, z - 1, 1.4, 12.5, 2, PK); add('box', 'paint', x - 7.1, 12.7, z - 1, 1.9, .4, 2.5, RF);
      bush(x + 24, z + 1, 2, r, 0x2f5534); }
    const GR = [0x24452b, 0x2f5534, 0x3b6238];
    for (let i = 0; i < 40; i++) bush(-300 + i * 17 + r() * 6, -56 - r() * 9, 3.5 + r() * 4, r, GR[r() * 3 | 0]);
    for (let i = 0; i < 26; i++) bush(-182 - r() * 110, -34 + r() * 120, 5 + r() * 5, r, GR[r() * 2 | 0]);
    for (let i = 0; i < 16; i++) bush(215 + r() * 150, -20 + r() * 150, 4 + r() * 5, r, GR[r() * 3 | 0]);
    for (let i = 0; i < 7; i++) bush(-134 + i * 3.4, 10 - i * 5, 5.5 - i * .3, r, GR[i % 2]);
    const top = tw['2,1'];
    wind(-41, -72, 74, 7); wind(41, -72, 138, 7); wind(41, -150, top[1] + 22, 8); wind(-41, -150, 76, 7);
    L.cranes = [hs[2].top, [-41, 62, -95], [41, 126, -106], top, [-76, 62, -150]]; L.door = [-62, 8];
    L.fig = [[-123, 62, -95], [20, 0, 150], [-215, 0, 60]];
  } };
