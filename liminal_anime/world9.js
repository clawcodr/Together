// World 9: a 1.5 km downhill skate run under a city that hangs from the sky. Uses the helpers in core.js.
P.cone = P.cone || new T3.ConeGeometry(.5, 1, 6, 1, true);
P.crown = P.crown || new T3.IcosahedronGeometry(1, 1);
const RIDGE = {
  kicks: [-190, -450, -800, -1050, -1270], fork: [-520, -780],
  u: z => clamp((40 - z) / 1500, 0, 1),
  cx: z => 66 * Math.sin((40 - z) * .0072) + 22 * Math.sin((40 - z) * .0157 + .4) - 8.6,
  off: z => { const t = clamp((RIDGE.fork[0] - z) / 260, 0, 1); return 36 * Math.pow(Math.sin(t * Math.PI), 2); },
};
const RIDGE_GLSL = `float rz=40.-vW.z;float rc=66.*sin(rz*.0072)+22.*sin(rz*.0157+.4)-8.6;float ft=clamp((-520.-vW.z)/260.,0.,1.);float fo=36.*pow(sin(ft*3.14159),2.);`;
M.ridge = toon('ridge', { frag: GRASSC + RIDGE_GLSL + `
  float cr=vn(vec2((vW.x+vW.z)*.22,vW.y*.035)),cr2=vn(vec2((vW.x-vW.z)*.75,vW.y*.11));
  vec3 rock=mix(vec3(.62,.58,.56),vec3(.98,.95,.88),smoothstep(.36,.42,cr));rock*=mix(.66,1.,smoothstep(.27,.34,cr2));rock*=1.-.12*ln(vW.y/7.+cr*2.,.03);
  float rk=smoothstep(.0,.03,.67+.2*(fbm(vW.xz*.05)-.5)-abs(vWN.y));
  vec3 col=mix(gc,rock,rk);
  float w1=min(abs(vW.x-rc),abs(vW.x-rc-fo));float ed=1.75+.7*(vn(vW.xz*.9)-.5);
  vec3 dirt=mix(vec3(.60,.30,.15),vec3(.78,.45,.25),smoothstep(.45,.55,vn(vW.xz*vec2(2.2,.35))));dirt*=1.-.18*smoothstep(.5,.2,abs(w1-.75));
  float on=step(vW.z,60.)*step(-1462.,vW.z);
  col=mix(col,dirt,on*(1.-smoothstep(ed,ed+.12,w1)));col=mix(col,gc*.72,on*smoothstep(ed+.5,ed+.1,w1)*smoothstep(ed+.05,ed+.12,w1));
  diffuseColor.rgb=col;`, out: 'gl_FragColor.a=.45;' });
M.fields = toon('fields', { frag: `
  vec2 fp=mat2(.94,.34,-.34,.94)*vW.xz;fp+=24.*vec2(vn(fp*.004),vn(fp*.004+9.));vec2 fc=vec2(fp.x/150.,0.);float row=floor(fc.x);fc.y=fp.y/(70.+90.*h21(vec2(row,3.)));vec2 id=vec2(row,floor(fc.y));vec2 fr=fract(fc);
  float k=h21(id+.5);vec3 c=k<.3?vec3(.19,.42,.24):k<.55?vec3(.33,.55,.25):k<.72?vec3(.52,.63,.30):k<.84?vec3(.72,.66,.36):k<.93?vec3(.14,.34,.27):vec3(.47,.42,.30);
  float st=h21(id+7.)>.5?fp.x:fp.y;c*=1.-.12*ln(st/7.,.12);
  float hd=min(min(fr.x,1.-fr.x)*150.,min(fr.y,1.-fr.y)*100.);c=mix(vec3(.10,.27,.19),c,smoothstep(2.5,4.,hd));
  float wd=fbm(vW.xz*.0032+4.);c=mix(c,vec3(.09,.26,.20),smoothstep(.57,.585,wd));
  float rv=abs(vW.x+420.+150.*sin(vW.z*.0021)+40.*sin(vW.z*.009));c=mix(vec3(.45,.72,.88),c,smoothstep(15.,17.,rv));
  float cl=smoothstep(.53,.57,fbm(vW.xz*.0022+uT*vec2(.004,.002)));c*=mix(vec3(1.),vec3(.55,.66,.82),cl*uCS);
  diffuseColor.rgb=c;`, out: 'gl_FragColor.a=0.;' });
M.town = toon('town', { frag: `
  if(abs(vWN.y)<.35){float pa=abs(vWN.x)>.5?vW.z:vW.x;vec2 g=vec2(pa/2.7,vW.y/3.6);vec2 f=fract(g);float aw=max(fwidth(g.x),fwidth(g.y));
  float w=step(.3,f.x)*step(f.x,.72)*step(.28,f.y)*step(f.y,.78);float lit=step(.86,h21(floor(g)+.3));
  vec3 wc=mix(diffuseColor.rgb*vec3(.3,.36,.5),vec3(1.25,.98,.55),lit);
  diffuseColor.rgb=mix(diffuseColor.rgb,wc,w*(1.-smoothstep(.35,.8,aw)));diffuseColor.rgb*=1.-.16*smoothstep(.3,.8,aw);diffuseColor.rgb*=1.-.14*ln(vW.y/14.4,.012);
  diffuseColor.rgb*=.86+.24*step(.5,h21(floor(vec2(pa/11.,vW.y/21.))));}` });
M.mass = toon('mass', { frag: `
  float pa=abs(vWN.x)>.5?vW.z:vW.x;vec2 q=abs(vWN.y)>.5?vW.xz/vec2(13.,11.):vec2(pa/10.,vW.y/16.);float rr=h21(vec2(floor(q.x),1.));q.y+=rr*3.;vec2 id=floor(q);float h=h21(id);
  vec3 c=h<.3?vec3(.80,.74,.70):h<.5?vec3(.56,.54,.62):h<.68?vec3(.74,.50,.42):h<.85?vec3(.42,.42,.54):vec3(.90,.84,.80);
  vec2 g=vec2(pa/2.5,vW.y/3.4);vec2 f=fract(g);float aw=max(fwidth(g.x),fwidth(g.y));
  if(abs(vWN.y)<.5){float w=step(.3,f.x)*step(f.x,.72)*step(.28,f.y)*step(f.y,.8);c=mix(c,mix(c*vec3(.32,.38,.52),vec3(1.2,.95,.55),step(.9,h21(floor(g)))),w*(1.-smoothstep(.35,.8,aw)));}
  c*=1.-.4*max(ln(q.x,.035),ln(q.y,.03));diffuseColor.rgb*=c;` });
NOSHADOW.town = NOSHADOW.mass = NOSHADOW.fields = 1;
LEVELS[8] = { name: 'The town above the town', jp: '第零話 稜線', sub: 'Keep your weight low. Do not look up. Look up.',
  say: ['Somebody up there is hanging out washing. It falls upward.', 'The trail was worn in by one pair of wheels.', 'From the beam I could hear both towns arguing about which one is the roof.', 'I waved at a window. The window waved first.', 'The bottom of the hill is further down than it was.'],
  sky: ['#1c5fc6', '#4f9be6', '#bfe2f6'], fog: ['#86b6df', 170, 2900], hemi: ['#d9ebff', '#6476a6', 1.75], sun: ['#fff1d0', 2.35, [.55, .72, .42]], grass: ['#3a7d33', '#74b244'], cl: .5, cs: .7, notes: [246.9, 293.7, 370, 440, 493.9], pet: '#ffffff', skate: 1,
  build(r) {
    const { cx, off, u, kicks } = RIDGE, V = -1;
    const crest = z => { const t = u(z); return 330 + 11 * (1 - sstep(-25, 65, 40 - z)) - 290 * (.72 * t + .28 * sstep(0, 1, t)) + 2.4 * Math.sin((40 - z) * .05) * sstep(20, -60, z) * sstep(-1470, -1380, z); };
    const kick = z => { let k = 0; for (const q of kicks) { const s = q + 30 - z; if (s > 0 && s < 42) k += s < 30 ? 5.5 * s * s / 900 : 5.5 * (1 - sstep(30, 42, s)); } return k; };
    const cliff = z => sstep(-250, -300, z) * sstep(-470, -400, z) + sstep(-830, -880, z) * sstep(-1080, -1010, z) + .8 * sstep(-20, -60, z) * sstep(-170, -120, z);
    L.ground = (x, z) => {
      const h = crest(z), d = x - cx(z), fo = off(z), wl = 19, wr = 21 + fo, e = d < 0 ? -d - wl : d - wr, dz = Math.max(z - 72, -1474 - z, 0), D = Math.hypot(Math.max(e, 0), dz);
      const k = d < 0 ? 1.3 - .78 * cliff(z) : 1.45, fall = 1 - sstep(0, 1, D / (h * k + 40)); if (fall <= 0) return V;
      const nx = d < 0 ? d / wl : d / wr, bank = (d < 0 ? .9 : 3.2) * Math.pow(Math.min(1, Math.abs(nx)), 2.4), ri = kick(z) * (1 - sstep(6, 12, Math.abs(d)));
      const rough = sstep(0, 40, D) * (5 * Math.sin(x * .06 + z * .021) * Math.cos(z * .05) + 2 * Math.sin(x * .15 - z * .11));
      return V + (h + bank + ri + rough - V) * fall;
    };
    const trail = (x, z) => z < 60 && z > -1462 && Math.min(Math.abs(x - cx(z)), Math.abs(x - cx(z) - off(z))) < 2.1;
    L.grassy = (x, z) => !trail(x, z) && (L.ground(x + .7, z) - L.ground(x - .7, z)) ** 2 + (L.ground(x, z + .7) - L.ground(x, z - .7)) ** 2 < 2.4;
    L.spawn = [cx(30), 30]; L.yaw = -.42; L.bounds = [-640, 640, -1900, 330];
    // ridge terrain: grid that follows the trail, dense on the crown
    { const cols = []; for (let a = -24; a <= 60; a += 3) cols.push(a); for (let a = 24, s = 5; a < 560; s *= 1.17) { a += s; cols.unshift(-a); } for (let a = 60, s = 5; a < 600; s *= 1.17) { a += s; cols.push(a); }
      const rows = []; for (let z = 440; z > 80; z -= 24) rows.push(z); for (let z = 80; z > -1480; z -= 4) rows.push(z); for (let z = -1480; z > -1640; z -= 12) rows.push(z);
      const p = [], uv = [], ix = [], n = cols.length; rows.forEach((z, j) => cols.forEach((a, i) => { const x = cx(z) + a, y = L.ground(x, z); p.push(x, y <= V + .02 ? V - 4 : y, z); uv.push(0, 0); if (j && i) { const q = j * n + i; ix.push(q, q - 1, q - n, q - 1, q - n - 1, q - n); } }));
      const g = new T3.BufferGeometry(); g.setAttribute('position', new T3.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new T3.Float32BufferAttribute(uv, 2)); g.setIndex(ix); g.computeVertexNormals(); M.ridge.side = 2; mesh(g, M.ridge); }
    { const g = new T3.PlaneGeometry(12000, 12000); g.rotateX(-Math.PI / 2); g.translate(0, V, -1500); mesh(g, M.fields, false); }
    // forests
    const pine = (x, z, s) => { const y = L.ground(x, z) - .4, c = [0x1f4a35, 0x27573a, 0x1b4238, 0x32663c][r() * 4 | 0]; add('box', 'paint', x, y + s * .12, z, s * .06, s * .3, s * .06, 0x5a4334); for (let k = 0; k < 3; k++) add('cone', 'leaf', x, y + s * (.36 + k * .24), z, s * (.5 - k * .12), s * .42, s * (.5 - k * .12), c, k); };
    const oak = (x, z, s) => { const y = L.ground(x, z), c = [0x2f6b32, 0x3d7d36, 0x28603a][r() * 3 | 0]; add('cyl', 'paint', x, y + s * .3, z, s * .13, s * .8, s * .13, 0x5a4334); for (let k = 0; k < 4; k++) add('crown', 'leaf', x + (r() - .5) * s * .7, y + s * (.75 + r() * .4), z + (r() - .5) * s * .7, s * (.34 + r() * .16), s * (.3 + r() * .14), s * (.34 + r() * .16), c); };
    for (let i = 0; i < 330; i++) { const z = 60 - r() * 1520, d = 23 + off(z) + r() * r() * 34; if (z > -40 && r() < .7) continue; oak(cx(z) + d, z, 6 + r() * 5); }
    for (let i = 0; i < 1150; i++) { const z = 110 - r() * 1640, s = r() < .55 ? 1 : -1, d = s > 0 ? 50 + off(z) + r() * 330 : -(40 + r() * 330), x = cx(z) + d; if (s < 0 && cliff(z) > .25 && d > -170) continue; pine(x, z, 9 + r() * 11); }
    for (let i = 0; i < 26; i++) { const z = 30 - r() * 1450, x = cx(z) - 16.5 - r() * 3, s = .8 + r() * 2; add('crown', 'stone', x, L.ground(x, z) + s * .2, z, s * 1.3, s, s, 0xf4efe6, r() * 6); }
    // fence posts and signs beside the trail
    for (let z = 20; z > -1450; z -= 26) { const x = cx(z) - 13.5; add('box', 'paint', x, L.ground(x, z) + .6, z, .16, 1.5, .16, 0xf7efe0); }
    kicks.forEach(k => { for (const s of [-1, 1]) { const x = cx(k + 32) + s * 5, z = k + 32, y = L.ground(x, z); add('cyl', 'paint', x, y + 1.6, z, .1, 3.4, .1, 0xffffff); add('box', 'paint', x + s * .5, y + 2.9, z, 1, .7, .05, 0xe8354a); } });

    // ---- the towns ----
    const WALLS = [0xe9dccb, 0xd9c4b0, 0xf4ebe0, 0xc9b3b8, 0xb9a6b4, 0xd8a58c, 0xa9a6bd, 0xefd9c4], ROOFS = [0xc4583f, 0xa8453a, 0xd87555, 0x5d6685, 0x7a6d92, 0x8d4a45, 0x4d5877];
    const pick = a => a[r() * a.length | 0];
    const bld = (x, y, z, w, h, d, dir, spire) => { // dir 1 stands up, -1 hangs down
      const rx = dir > 0 ? 0 : Math.PI, ry = r() < .5 ? 0 : Math.PI / 2, a = ry ? d : w, b = ry ? w : d, rc = pick(ROOFS);
      add('box', 'town', x, y + dir * h / 2, z, w, h, d, pick(WALLS));
      if (spire) { add('cone', 'roof', x, y + dir * (h + w * 1.6), z, w * 1.35, w * 3.2, d * 1.35, spire === 2 ? 0x5f9c94 : rc, 0, rx); add('box', 'light', x, y + dir * (h + w * 3.3), z, .5, w * .5, .5, 0xffe2a0); }
      else add('prism', 'roof', x, y + dir * h, z, a * 1.08, Math.min(w, d) * .55, b * 1.08, rc, ry, rx);
    };
    // hanging city: one slab, thousands of roofs pointing at you
    const SKYY = 640, sz0 = 260, sz1 = -2150; add('box', 'mass', 0, SKYY + 30, (sz0 + sz1) / 2, 2500, 60, sz0 - sz1, 0x9b9cb6);
    for (let z = sz0 - 14; z > sz1; z -= touch ? 35 : 27) for (let x = -1230; x < 1230; x += touch ? 35 : 27) { if (r() < .05) continue; const far = Math.abs(x) > 700 || z < -1500; if (far && r() < .38) continue; const dn = .5 + .5 * Math.sin(x * .009 + 1) * Math.cos(z * .008), tall = r() < .06; const w = 13 + r() * 13, d = 13 + r() * 13, h = tall ? 70 + r() * 60 : 14 + dn * 46 + r() * 22; bld(x + (r() - .5) * 9, SKYY, z + (r() - .5) * 9, tall ? w * .7 : w, h, tall ? d * .7 : d, -1, tall ? 1 + (r() * 2 | 0) : 0); }
    for (const [x, z, s] of [[-150, -260, 1], [190, -430, 1.3], [-60, -760, 1.5], [130, -980, 1.2], [-250, -640, 1.4], [330, -800, 1.6], [-110, -1240, 1.5], [60, -1560, 1.8]]) { add('box', 'town', x, SKYY - 60 * s, z, 30 * s, 120 * s, 30 * s, 0xe6d6c4); add('box', 'town', x, SKYY - 128 * s, z, 20 * s, 22 * s, 20 * s, 0xf4ebe0); add('cone', 'roof', x, SKYY - 172 * s, z, 28 * s, 70 * s, 28 * s, 0x5f9c94, 0, Math.PI); for (const q of [-1, 1]) for (const t of [-1, 1]) add('cone', 'roof', x + q * 13 * s, SKYY - 134 * s, z + t * 13 * s, 7 * s, 30 * s, 7 * s, 0xc4583f, 0, Math.PI); }
    // beams of town crossing the valley, crusted top and bottom
    const beam = (alongZ, at, y, a0, a1, w, h, gap) => { const len = a1 - a0, mid = (a0 + a1) / 2, B = (a, v) => alongZ ? [at + v, a] : [a, at + v];
      const [bx, bz] = B(mid, 0); add('box', 'mass', bx, y - h / 2, bz, alongZ ? w : len, h, alongZ ? len : w, 0xb4b2cc); solid(bx, y - h, bz, alongZ ? w : len, h, alongZ ? len : w);
      for (let a = a0 + 8; a < a1; a += 15) for (let v = -w / 2 + 6; v < w / 2; v += 14) { const [x, z] = B(a + (r() - .5) * 4, v + (r() - .5) * 3), t = r() < .035; if (!(gap && Math.abs(a - gap) < 22)) bld(x, y, z, 7 + r() * 5, t ? 24 + r() * 16 : 6 + r() * 11, 7 + r() * 5, 1, t ? 1 : 0); if (r() < .7) bld(x, y - h, z, 8 + r() * 5, 8 + r() * 18, 8 + r() * 5, -1, r() < .05 ? 2 : 0); } };
    const by = 292, bz = -640, bx = Math.round(cx(-640)) + 14;
    beam(0, bz, by, -900, 900, 40, 26, bx); beam(0, -1330, 215, -1000, 1000, 46, 30); beam(0, -1900, 330, -1200, 1200, 60, 44); beam(1, -560, 400, -1900, 100, 44, 30); beam(1, 560, 250, -1900, 0, 44, 30); beam(0, -1900, 130, -1200, 1200, 50, 34);
    add('box', 'tile', bx, by + .1, bz, 40, .3, 38, 0xf3e6d6);
    // pillars holding one town off the other
    const pillar = (x, z, w) => { block('box', 'mass', x, V, z, w, SKYY - V, w, 0xaeb0cc); for (let y = 20; y < SKYY - 20; y += 26) for (const [q, t] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (r() < .72) { const s = 9 + r() * 10, o = (r() - .5) * (w - s); add('box', 'town', x + q * (w / 2 + 3) + (t ? o : 0), y + r() * 12, z + t * (w / 2 + 3) + (q ? o : 0), q ? 8 : s, 11 + r() * 12, t ? 8 : s, pick(WALLS)); } };
    for (const [x, z, w] of [[232, -560, 58], [-560, -640, 60], [560, -640, 56], [-560, -1330, 64], [560, -1330, 64], [-250, -1900, 70], [330, -1900, 80], [-900, -1900, 80], [900, -1900, 80], [-560, -60, 56], [250, -1210, 54]]) pillar(x, z, w);
    // villages down on the farmland
    for (let i = 0; i < 260; i++) { const a = r() < .5 ? -1 : 1, x = a * (470 + r() * 800), z = 100 - (i % 13) * 140 + (r() - .5) * 70; bld(x, V, z, 9 + r() * 5, 6 + r() * 6, 9 + r() * 5, 1, r() < .03 ? 1 : 0); }
    for (let i = 0; i < 9; i++) cloud((r() < .5 ? -1 : 1) * (190 + r() * 500), 130 + r() * 330, -150 - r() * 1700, 26 + r() * 30, r);

    wind(cx(-592) + 13, -596, 345, 8); wind(cx(-1440) + 14, -1440, 130, 7);
    for (const z of [-150, -520, -900, -1250]) for (const s of [-1, 1]) wind(cx(z) + s * 330, z, crest(z) + 60, 14);
    const on = (z, d = 0) => { const x = cx(z) + d; return [x, L.ground(x, z), z]; };
    L.cranes = [on(kicks[0] - .5), on(-650, off(-650)), [bx, by + .25, bz], on(kicks[3] - .5), on(-1375, 0)]; L.door = [cx(-1455), -1455];
    L.fig = [on(-330, -14), on(-960, 15), on(-1330, -14)].map(p => [p[0], p[1], p[2]]);
  } };
