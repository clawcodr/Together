// Nobody's home: an anime liminal-space exploration game. Everything (models, textures, music) is generated here.
const $ = id => document.getElementById(id);
const T3 = window.THREE;
if (!T3) { $('err').textContent = "The 3D library didn't load. Check your connection and reload."; throw new Error('three missing'); }
const { Vector3: V3, Color, Matrix4, Quaternion, Euler } = T3;
const touch = matchMedia('(pointer:coarse)').matches || 'ontouchstart' in window;
if (touch) document.body.classList.add('touch');
const store = { get(k, d) { try { return JSON.parse(localStorage.getItem('nh_' + k)) ?? d; } catch { return d; } }, set(k, v) { try { localStorage.setItem('nh_' + k, JSON.stringify(v)); } catch {} } };
const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t;
const sstep = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };

/* ---------- renderer ---------- */
const renderer = new T3.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
document.body.prepend(renderer.domElement);
const cv = renderer.domElement;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = T3.PCFShadowMap;
renderer.shadowMap.autoUpdate = false;
renderer.toneMapping = T3.NoToneMapping;
const NEAR = .4, FAR = 6000;
const camera = new T3.PerspectiveCamera(68, 1, NEAR, FAR);
let quality = store.get('gfx', 1), scale = 1;
const uT = { value: 0 }, uP = { value: new V3() };

/* ---------- toon materials ---------- */
const grad = new T3.DataTexture(new Uint8Array([70, 70, 175, 255, 255, 255].flatMap(v => [v, v, v, 255])), 6, 1);
grad.minFilter = grad.magFilter = T3.NearestFilter; grad.needsUpdate = true;
const NOISE = `
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){return vn(p)*.5+vn(p*2.03+7.)*.27+vn(p*4.1+3.)*.15+vn(p*8.3)*.08;}
float ln(float v,float w){float f=fwidth(v);float d=abs(fract(v-.5)-.5);return (1.-smoothstep(w,w+f*1.5,d))*(1.-smoothstep(.25,.7,f));}
`;
const G = { a: { value: new Color() }, b: { value: new Color() }, cs: { value: 0 } };
function toon(key, o = {}) {
  const m = new T3.MeshToonMaterial({ gradientMap: grad, color: 0xffffff, ...(o.p || {}) });
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uT, uP, uGA: G.a, uGB: G.b, uCS: G.cs });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;varying vec3 vWN;varying vec2 vU;uniform float uT;uniform vec3 uP;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvU=uv;' + (o.vert || ''))
      .replace('#include <project_vertex>', `#include <project_vertex>
        vec4 wq=vec4(transformed,1.);
        #ifdef USE_INSTANCING
        wq=instanceMatrix*wq;
        #endif
        vW=(modelMatrix*wq).xyz;vWN=normalize(inverseTransformDirection(transformedNormal,viewMatrix));`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;varying vec3 vWN;varying vec2 vU;uniform float uT;uniform vec3 uP;uniform vec3 uGA;uniform vec3 uGB;uniform float uCS;' + NOISE)
      .replace('#include <color_fragment>', '#include <color_fragment>\n' + (o.frag || ''))
      .replace('#include <dithering_fragment>', '#include <dithering_fragment>\n' + (o.out || ''));
  };
  m.customProgramCacheKey = () => key;
  return m;
}
const GRASSC = `
 float g1=fbm(vW.xz*.035),g2=vn(vW.xz*vec2(1.3,.5));
 vec3 gc=mix(uGA,uGB,smoothstep(.42,.5,g1)*.65+smoothstep(.55,.62,g2)*.25);
 float cl=smoothstep(.53,.57,fbm(vW.xz*.0045+uT*vec2(.006,.003)));
 gc*=mix(vec3(1.),vec3(.5,.62,.78),cl*uCS);`;
const M = {
  paint: toon('paint'),
  siding: toon('siding', { frag: `if(abs(vWN.y)<.5)diffuseColor.rgb*=1.-.17*ln(vW.y/.32,.09);` }),
  panel: toon('panel', { frag: `float pa=abs(vWN.x)>.5?vW.z:vW.x;if(abs(vWN.y)<.5){diffuseColor.rgb*=1.-.16*max(ln(vW.y/3.2,.012),ln(pa/4.,.01));diffuseColor.rgb*=1.-.1*smoothstep(.5,.75,vn(vec2(pa*.9,vW.y*.05)));}` }),
  tile: toon('tile', { p: { side: 2 }, frag: `vec2 q=abs(vWN.y)>.5?vW.xz:vec2(abs(vWN.x)>.5?vW.z:vW.x,vW.y);diffuseColor.rgb*=1.-.13*max(ln(q.x/3.,.012),ln(q.y/3.,.012));` }),
  stone: toon('stone', { frag: `vec2 q=vec2(vW.x+vW.z,vW.y)*1.7;vec2 ip=floor(q);float d=9.,d2=9.;float id=0.;for(int i=-1;i<2;i++)for(int j=-1;j<2;j++){vec2 g=vec2(i,j);float h=h21(ip+g);vec2 r=g+vec2(h,fract(h*7.7))*.8-fract(q);float l=dot(r,r);if(l<d){d2=d;d=l;id=h;}else if(l<d2)d2=l;}diffuseColor.rgb*=(.78+.3*id)*mix(.55,1.,smoothstep(.02,.1,d2-d));` }),
  roof: toon('roof', { p: { side: 2 }, frag: `diffuseColor.rgb*=1.-.16*ln(vW.y/.3,.08);` }),
  grass: toon('grass', { p: { side: 2 }, frag: GRASSC + `if(abs(vWN.y)<.6){float s=vn(vec2((vW.x+vW.z)*1.6,vW.y*.09));float s2=vn(vec2((vW.x+vW.z)*.25,vW.y*.02));gc=mix(uGA*.72,uGB*.86,smoothstep(.4,.6,s)*.6+smoothstep(.4,.6,s2)*.4);}diffuseColor.rgb=gc;`, out: 'gl_FragColor.a=.35;' }),
  blade: toon('blade', { p: { side: 2 }, vert: `vec3 ip=(instanceMatrix*vec4(0,0,0,1)).xyz;float ww=sin(uT*1.8+ip.x*.22+ip.z*.17)+.5*sin(uT*3.1+ip.x*.7);transformed.x+=ww*.13*position.y;transformed.z+=ww*.07*position.y;transformed*=smoothstep(1.,3.6,distance(ip,cameraPosition));vec2 aw=ip.xz-uP.xz;float ad=length(aw);if(abs(ip.y-uP.y)<1.5)transformed.xz+=normalize(aw+.001)*position.y*.7*smoothstep(1.3,.2,ad);`, frag: GRASSC + `diffuseColor.rgb=gc*mix(.93,1.32,vU.y);`, out: 'gl_FragColor.a=0.;' }),
  leaf: toon('leaf', { frag: `float cd=length(vW-cameraPosition);if(cd<8.&&fract(52.98*fract(dot(floor(gl_FragCoord.xy),vec2(.0671,.00584))))>smoothstep(3.5,8.,cd))discard;float q=vn(vW.xz*2.3+vW.y*1.7);diffuseColor.rgb*=.93+.14*smoothstep(.5,.55,q);`, out: 'gl_FragColor.a=.4;' }),
  cloud: toon('cloud', { p: { fog: true }, out: 'gl_FragColor.rgb=min(gl_FragColor.rgb*.93+vec3(.03,.04,.06),vec3(.97));gl_FragColor.a=0.;' }),
  rail: toon('rail', { p: { side: 2, alphaToCoverage: true }, frag: `float ra=vU.x>=2.?(vU.x-2.)*14.:(abs(vWN.x)>.5?vW.z:vW.x)/.28;float rf=fwidth(ra);float rb=1.-smoothstep(.13,.13+rf,abs(fract(ra)-.5));diffuseColor.a=mix(rb,.42,smoothstep(.35,.9,rf));if(vU.y>.88||vU.y<.07)diffuseColor.a=1.;if(diffuseColor.a<.2)discard;` }),
  flower: toon('flower', { p: { side: 2 }, frag: `diffuseColor.rgb*=mix(1.12,.8,smoothstep(.16,.1,length(vU-.5)));`, out: 'gl_FragColor.a=0.;' }),
};
M.rail.transparent = false;
const glow = (c, o = 1) => new T3.MeshBasicMaterial({ color: c, transparent: o < 1, opacity: o, depthWrite: o === 1, fog: o === 1, side: 2 });
M.light = glow(0xffffff); M.light.color.setRGB(1.5, 1.5, 1.38);
function tex(w, h, f) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new T3.CanvasTexture(c); t.colorSpace = T3.SRGBColorSpace; t.anisotropy = 4; return t; }
const winTex = tex(128, 192, (g, w, h) => {
  g.fillStyle = '#fffdf6'; g.fillRect(0, 0, w, h);
  const s = g.createLinearGradient(0, 0, 0, h); s.addColorStop(0, '#3f6fa8'); s.addColorStop(.55, '#7fb4d8'); s.addColorStop(1, '#2d4a74'); g.fillStyle = s; g.fillRect(12, 12, w - 24, h - 24);
  g.save(); g.beginPath(); g.rect(12, 12, w - 24, h - 24); g.clip(); g.fillStyle = '#ffffff70'; g.beginPath(); g.moveTo(30, h); g.lineTo(100, 0); g.lineTo(126, 0); g.lineTo(56, h); g.fill(); g.fillStyle = '#ffffff40'; g.beginPath(); g.moveTo(68, h); g.lineTo(138, 0); g.lineTo(146, 0); g.lineTo(76, h); g.fill(); g.restore();
  g.fillStyle = '#fffdf6'; g.fillRect(w / 2 - 4, 0, 8, h); g.fillRect(0, h / 2 - 5, w, 10); g.fillRect(0, h / 4, w, 4); g.fillRect(0, h * .74, w, 4);
  g.strokeStyle = '#8c8a94'; g.lineWidth = 5; g.strokeRect(2, 2, w - 4, h - 4);
});
M.win = toon('win', { p: { map: winTex } });

/* ---------- primitives, instanced by (shape, material) ---------- */
function geo(pos, uv) { const g = new T3.BufferGeometry(); g.setAttribute('position', new T3.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T3.Float32BufferAttribute(uv || new Array(pos.length / 3 * 2).fill(0), 2)); g.computeVertexNormals(); return g; }
const quad = (p, u, a, b, c, d, ua = [0, 0], ub = [1, 0], uc = [1, 1], ud = [0, 1]) => { p.push(...a, ...b, ...c, ...a, ...c, ...d); u.push(...ua, ...ub, ...uc, ...ua, ...uc, ...ud); };
const P = {};
P.box = new T3.BoxGeometry(1, 1, 1);
{ const p = [], u = []; const A = [-.5, 0, .5], B = [.5, 0, .5], C = [0, 1, .5], a = [-.5, 0, -.5], b = [.5, 0, -.5], c = [0, 1, -.5];
  p.push(...A, ...B, ...C, ...b, ...a, ...c); for (let i = 0; i < 6; i++) u.push(0, 0); quad(p, u, B, b, c, C); quad(p, u, a, A, C, c); quad(p, u, a, b, B, A); P.prism = geo(p, u); }
P.plane = new T3.PlaneGeometry(1, 1);
P.cyl = new T3.CylinderGeometry(.5, .5, 1, 10);
P.puff = new T3.IcosahedronGeometry(1, 2);
{ // half-round balcony slab and railing, bulging toward +z
  const n = 6, p = [], u = [], r = [], ru = [], pt = i => { const a = Math.PI * i / n; return [Math.cos(a) * .5, Math.sin(a)]; };
  for (let i = 0; i < n; i++) { const [x0, z0] = pt(i), [x1, z1] = pt(i + 1); p.push(0, 1, 0, x1, 1, z1, x0, 1, z0, 0, 0, 0, x0, 0, z0, x1, 0, z1); u.push(...new Array(12).fill(0)); quad(p, u, [x1, 0, z1], [x0, 0, z0], [x0, 1, z0], [x1, 1, z1]); quad(r, ru, [x1, 0, z1], [x0, 0, z0], [x0, 1, z0], [x1, 1, z1], [2 + (i + 1) / n, 0], [2 + i / n, 0], [2 + i / n, 1], [2 + (i + 1) / n, 1]); }
  P.half = geo(p, u); P.hrail = geo(r, ru); }
{ // arch reveal: half ring, 1 deep, unit radius
  const s = new T3.Shape(); s.moveTo(-1, -1.4); s.lineTo(-1, 0); s.absarc(0, 0, 1, Math.PI, 0, true); s.lineTo(1, -1.4); s.lineTo(.84, -1.4); s.lineTo(.84, 0); s.absarc(0, 0, .84, 0, Math.PI, false); s.lineTo(-.84, -1.4);
  P.arch = new T3.ExtrudeGeometry(s, { depth: 1, bevelEnabled: false, curveSegments: 20 });
  const d = new T3.Shape(); d.moveTo(-1, 0); d.lineTo(-1, 1.6); d.absarc(0, 1.6, 1, Math.PI, 0, true); d.lineTo(1, 0); P.hole = new T3.ShapeGeometry(d, 14); }

let L = null; // current level
const _m = new Matrix4(), _q = new Quaternion(), _e = new Euler(), _p = new V3(), _s = new V3();
const hex = {}; const colOf = c => hex[c] || (hex[c] = new Color(c));
function add(prim, mat, x, y, z, sx, sy, sz, col = 0xffffff, ry = 0, rx = 0, rz = 0) {
  const k = prim + '|' + mat, b = L.batch[k] || (L.batch[k] = { prim, mat, m: [], c: [] });
  _e.set(rx, ry, rz, 'YXZ'); _m.compose(_p.set(x, y, z), _q.setFromEuler(_e), _s.set(sx, sy, sz));
  b.m.push(..._m.elements); const c = colOf(col); b.c.push(c.r, c.g, c.b);
}
const NOSHADOW = { light: 1, win: 1, cloud: 1, rail: 1 };
function flush(root) {
  for (const k in L.batch) { const b = L.batch[k], n = b.m.length / 16, im = new T3.InstancedMesh(P[b.prim], M[b.mat], n);
    im.instanceMatrix.array.set(b.m); im.instanceColor = new T3.InstancedBufferAttribute(new Float32Array(b.c), 3);
    im.castShadow = !NOSHADOW[b.mat]; im.receiveShadow = b.mat !== 'cloud' && b.mat !== 'light'; im.frustumCulled = false; root.add(im); }
  L.batch = {};
}
function mesh(g, m, sh = true) { const o = new T3.Mesh(g, m); o.castShadow = sh; o.receiveShadow = true; L.root.add(o); return o; }
/* solids: axis-aligned boxes in a hash grid; optional gable roof on top */
const CELL = 16;
function solid(cx, y0, cz, w, h, d, o = {}) {
  const s = { x0: cx - w / 2, x1: cx + w / 2, y0, y1: y0 + h, z0: cz - d / 2, z1: cz + d / 2, ...o };
  for (let i = Math.floor((s.x0 - 1) / CELL); i <= Math.floor((s.x1 + 1) / CELL); i++) for (let j = Math.floor((s.z0 - 1) / CELL); j <= Math.floor((s.z1 + 1) / CELL); j++) { const k = i + ',' + j; (L.grid[k] || (L.grid[k] = [])).push(s); }
  return s;
}
const near = (x, z) => L.grid[Math.floor(x / CELL) + ',' + Math.floor(z / CELL)] || [];
const topOf = (s, x, z) => { if (s.ramp) { const q = s.ramp; return s.y0 + (s.y1 - s.y0) * clamp(q[0] ? (q[0] > 0 ? x - s.x0 : s.x1 - x) / (s.x1 - s.x0) : (q[1] > 0 ? z - s.z0 : s.z1 - z) / (s.z1 - s.z0), 0, 1); } if (!s.rise) return s.y1; const t = s.axis ? (z - (s.z0 + s.z1) / 2) / (s.z1 - s.z0) : (x - (s.x0 + s.x1) / 2) / (s.x1 - s.x0); return s.y1 + s.rise * (1 - Math.min(1, Math.abs(t) * 2)); };
function block(prim, mat, cx, y0, cz, w, h, d, col, o) { add(prim, mat, cx, y0 + h / 2, cz, w, h, d, col); return solid(cx, y0, cz, w, h, d, o); }

/* skate kicker rising along dir [dx,dz]; low edge at x,z */
{ const p = [], u = [], a = [-.5, 0, .5], b = [.5, 0, .5], c = [.5, 0, -.5], d = [-.5, 0, -.5], e = [.5, 1, -.5], f = [-.5, 1, -.5]; quad(p, u, a, b, e, f); quad(p, u, c, d, f, e); p.push(...b, ...c, ...e, ...a, ...f, ...d); u.push(...new Array(12).fill(0)); P.wedge = geo(p, u); }
function kicker(x, z, dir, w = 5, len = 9, h = 2.6) { const cx = x + dir[0] * len / 2, cz = z + dir[1] * len / 2, y = Math.min(L.ground(x, z), L.ground(x + dir[0] * len, z + dir[1] * len)) - .12, ry = Math.atan2(-dir[0], -dir[1]); add('wedge', 'paint', cx, y, cz, w, h, len, 0xf7e3c4, ry); add('wedge', 'paint', cx, y + .05, cz, w * .3, h, len * .995, 0xe8354a, ry); solid(cx, y, cz, dir[0] ? len : w, h, dir[0] ? w : len, { ramp: dir }); }
/* ---------- shared set pieces ---------- */
function ground(size, seg, cx = 0, cz = 0, mat = M.grass) {
  const g = new T3.PlaneGeometry(size, size, seg, seg); g.rotateX(-Math.PI / 2); g.translate(cx, 0, cz); const a = g.attributes.position;
  for (let i = 0; i < a.count; i++) a.setY(i, L.ground(a.getX(i), a.getZ(i)));
  g.computeVertexNormals(); return mesh(g, mat, false);
}
function house(x, y, z, w, h, d, face, r, o = {}) {
  const ry = face * Math.PI / 2, c = Math.round(Math.cos(ry)), s = Math.round(Math.sin(ry)), odd = face & 1;
  const pt = (lx, ly, lz) => [x + lx * c + lz * s, y + ly, z - lx * s + lz * c];
  const put = (pr, m, lx, ly, lz, sx, sy, sz, col, e = 0) => add(pr, m, ...pt(lx, ly, lz), sx, sy, sz, col, ry + e);
  const wall = o.wall ?? [0xf6ead2, 0xefe0c0, 0xfaf3e4, 0xe6d6b4, 0xf3e3cf][r() * 5 | 0], roof = o.roof ?? [0x8d7f84, 0x7c7480, 0x9a8a82][r() * 3 | 0], white = 0xfffdf8;
  put('box', 'siding', 0, h / 2, 0, w, h, d, wall);
  const rise = o.rise ?? w * .28; put('prism', 'roof', 0, h, 0, w + 1.2, rise, d + 1.2, roof); put('prism', 'siding', 0, h - .02, 0, w * .99, rise * .93, d + 1.24, wall);
  solid(x, y, z, odd ? d : w, h, odd ? w : d, { rise, axis: odd });
  if (o.base !== false) put('box', 'stone', 0, .6, 0, w + .3, 1.8, d + .3, 0xb9aca0);
  const fl = Math.max(1, Math.round(h / 3.6)), nw = Math.max(2, Math.round(w / 4));
  for (let f = 0; f < fl; f++) for (let i = 0; i < nw; i++) put('plane', 'win', (i + .5) / nw * w - w / 2, f * h / fl + h / fl * .58, d / 2 + .1, 1.7, 2.1, 1, white);
  if (!o.lite) for (let f = 0; f < fl; f++) for (const sd of [-1, 1]) put('plane', 'win', sd * (w / 2 + .1), f * h / fl + h / fl * .58, d * .1, 1.6, 2, 1, white, sd * Math.PI / 2);
  if (h > 5) put('plane', 'win', 0, h + rise * .36, d / 2 + .72, 1.5, 1.5, 1, white);
  if (o.porch) { const pw = w * (o.pw ?? .9), pd = 3.2, ph = h / fl, n = 4;
    for (let k = 0; k < Math.min(2, fl); k++) { const fy = k * ph; const q = pt(0, fy, d / 2 + pd / 2);
      put('box', 'paint', 0, fy + .1, d / 2 + pd / 2, pw, .35, pd, 0xfff8ea); solid(q[0], q[1] - .1, q[2], odd ? pd : pw, .38, odd ? pw : pd);
      put('plane', 'rail', 0, fy + .8, d / 2 + pd - .1, pw, 1.1, 1, white); for (const sd of [-1, 1]) put('plane', 'rail', sd * (pw / 2 - .1), fy + .8, d / 2 + pd / 2, pd, 1.1, 1, white, Math.PI / 2);
      for (let i = 0; i < n; i++) put('cyl', 'paint', (i / (n - 1) - .5) * (pw - .5), fy + ph / 2, d / 2 + pd - .3, .42, ph, .42, white); }
    const q = pt(0, Math.min(2, fl) * ph, d / 2 + pd / 2); put('box', 'paint', 0, Math.min(2, fl) * ph, d / 2 + pd / 2, pw + .5, .4, pd + .4, white); solid(q[0], q[1] - .2, q[2], odd ? pd : pw, .4, odd ? pw : pd); }
  return { top: pt(0, h + rise, 0), deck: pt(0, (o.porch ? Math.min(2, fl) * h / fl : h + rise) + .2, o.porch ? d / 2 + 1.6 : 0) };
}
function bridge(x0, x1, y, z, wd, alongZ) { // arched viaduct between x0 and x1 (or z0..z1 when alongZ)
  const len = x1 - x0, mid = (x0 + x1) / 2, c = 0xf1eefc, n = 14, R = len * .3;
  const A = (pr, m, u, yy, v, su, sy, sv, col, rz = 0) => alongZ ? add(pr, m, z + v, yy, u, su, sy, sv, col, -Math.PI / 2, 0, rz) : add(pr, m, u, yy, z + v, su, sy, sv, col, 0, 0, rz);
  A('box', 'paint', mid, y - .5, 0, len, 1, wd, c); if (alongZ) solid(z, y - 1, mid, wd, 1, len); else solid(mid, y - 1, z, len, 1, wd);
  for (const s of [-1, 1]) { A('plane', 'rail', mid, y + .65, s * wd / 2, len, 1.3, 1, 0xffffff);
    for (let i = 0; i < n; i++) { const t0 = i / n, t1 = (i + 1) / n, f = t => y - 2 - R * Math.pow(2 * t - 1, 2), u0 = lerp(x0, x1, t0), u1 = lerp(x0, x1, t1), a = Math.atan2(f(t1) - f(t0), u1 - u0); A('box', 'paint', (u0 + u1) / 2, (f(t0) + f(t1)) / 2, s * wd * .42, Math.hypot(u1 - u0, f(t1) - f(t0)) + .3, 1.5, 1, 0xdcd8f2, a); if (i) { const hh = y - 1 - f(t0); A('box', 'paint', u0, y - 1 - hh / 2, s * wd * .42, .45, hh, .45, c); } } }
}
function bush(x, z, s, r, col = 0x3d6b3a) { const y = L.ground(x, z); for (let i = 0; i < 5; i++) add('puff', 'leaf', x + (r() - .5) * s * 1.8, y + s * (.25 + r() * .5), z + (r() - .5) * s * 1.8, s * (.5 + r() * .45), s * (.45 + r() * .4), s * (.5 + r() * .45), col); }
function cloud(x, y, z, s, r, o = {}) { const n = o.n || 9; for (let i = 0; i < n; i++) { const a = r() * 6.28, d = Math.sqrt(r()) * s, q = 1 - d / s; add('puff', 'cloud', x + Math.cos(a) * d, y + q * s * .35 * r(), z + Math.sin(a) * d * .6, s * (.24 + .34 * q), s * (.2 + .4 * q), s * (.24 + .3 * q), o.col ?? 0xffffff); } if (o.bounce) solid(x, y - s * .2, z, s * 1.5, s * .62, s, { bounce: 1 }); }
function wind(x, z, top, r = 6, y0) { y0 = y0 ?? L.ground(x, z); L.winds.push({ x, z, r, y0, top });
  const g = new T3.CylinderGeometry(r, r, top - y0, 28, 1, true), m = new T3.Mesh(g, windMat); m.position.set(x, (top + y0) / 2, z); m.renderOrder = 5; L.root.add(m); }
const windMat = new T3.ShaderMaterial({ transparent: true, depthWrite: false, side: 0, uniforms: { uT }, vertexShader: 'varying vec2 v;varying float h;void main(){v=uv;h=position.y;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec2 v;varying float h;uniform float uT;${NOISE}void main(){float a=v.x*11.+h*.045+sin(h*.09+uT*.7)*.25;float id=floor(a);float s=fract(h*.02-uT*(.35+.2*h21(vec2(id,2.)))+h21(vec2(id,1.)));float k=smoothstep(.07,.02,abs(fract(a)-.5))*smoothstep(0.,.35,s)*smoothstep(.5,.45,s);gl_FragColor=vec4(vec3(1.),k*.8*smoothstep(1.,.85,v.y));}` });

/* ---------- sky ---------- */
const skyU = { uT, top: { value: new Color() }, mid: { value: new Color() }, low: { value: new Color() }, sun: { value: new V3(0, 1, 0) }, sunC: { value: new Color() }, cl: { value: 1 }, cA: { value: new Color() }, cB: { value: new Color() }, sz: { value: .02 } };
const SKYF = `uniform float uT;uniform vec3 top;uniform vec3 mid;uniform vec3 low;uniform vec3 sun;uniform vec3 sunC;uniform vec3 cA;uniform vec3 cB;uniform float cl;uniform float sz;${NOISE}
vec3 skyc(vec3 d){float y=max(d.y,0.);vec3 c=mix(low,mid,smoothstep(0.,.18,y));c=mix(c,top,smoothstep(.1,.75,y));
float sd=1.-dot(d,sun);c+=sunC*.35*exp(-sd*9.);c=mix(c,sunC*1.25,smoothstep(sz,sz*.94,sd));
float az=atan(d.x*-.59-d.z*.81,d.x*.81-d.z*.59);vec2 p=vec2(az*3.,y*5.);float ba=.62+.38*vn(vec2(p.x*.9,3.));float n=fbm(p*vec2(1.2,1.5)+vec2(uT*.004,0.));float k=n+cl*.16-abs(y-.13)*1.1*ba-smoothstep(2.75,3.14,abs(az))*.6;float e=smoothstep(.5,.525,k);float n2=fbm(p*vec2(1.2,1.5)+vec2(uT*.004-.06,.14));vec3 cc=mix(cB,cA,smoothstep(-.03,.03,n-n2+.02));c=mix(c,cc,e*step(.01,cl)*smoothstep(0.,.03,d.y));
float tb=0.;{float bx=az*1.6;float hgt=.05+.3*pow(vn(vec2(bx*1.1,9.)),2.)*(.6+.4*vn(vec2(bx*3.,2.)));float puff=0.;vec2 q=vec2(az*9.,y*22.);puff=vn(q)*.6+vn(q*2.1+5.)*.3+vn(q*4.3)*.1;float edge=hgt+(puff-.5)*.09;tb=smoothstep(edge+.004,edge-.004,y)*step(.01,cl)*smoothstep(3.1,2.85,abs(az));float pl2=vn(q+vec2(-.35,.5))*.6+vn(q*2.1+vec2(4.5,5.8))*.3+vn(q*4.3)*.1;float sh=puff-pl2+ (y/max(hgt,.01)-.45)*.22;vec3 tc=mix(cB,mix(cA,cB,.45),smoothstep(-.12,-.08,sh));tc=mix(tc,cA,smoothstep(.0,.03,sh));c=mix(c,mix(tc,low,.5*smoothstep(.09,0.,y)),tb*.96);}
float w=fbm(vec2(d.x/(y+.15)*1.2+uT*.01,d.z/(y+.15)*3.));c=mix(c,cA,smoothstep(.55,.72,w)*.4*cl*smoothstep(.25,.5,y));return c;}`;
const sky = new T3.Mesh(new T3.SphereGeometry(5000, 32, 20), new T3.ShaderMaterial({ side: 1, depthWrite: false, uniforms: skyU, vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec3 d;${SKYF}void main(){gl_FragColor=vec4(skyc(normalize(d)),0.);\n#include <colorspace_fragment>\n}` }));
sky.renderOrder = -10; sky.frustumCulled = false;
const waterMat = new T3.ShaderMaterial({ transparent: true, uniforms: skyU, vertexShader: 'varying vec3 w;void main(){vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}', fragmentShader: `varying vec3 w;${SKYF}void main(){vec3 v=normalize(w-cameraPosition);float ds=length(w-cameraPosition);float f=1./(1.+ds*.02);float a=vn(w.xz*.5+uT*.3),b=vn(w.xz*vec2(.35,.9)-uT*.25);vec3 n=normalize(vec3((a-.5)*.12*f,1.,(b-.5)*.2*f));vec3 r=reflect(v,n);r.y=abs(r.y);vec3 c=skyc(normalize(r))*vec3(.86,.92,1.);float rp=smoothstep(.66,.69,vn(w.xz*vec2(.25,1.1)+vec2(uT*.2,uT*.4)))*f;c+=rp*.35;float fr=pow(1.-max(dot(-v,n),0.),2.);gl_FragColor=vec4(c,mix(.38,.8,fr));\n#include <colorspace_fragment>\n}` });

/* ---------- levels ---------- */
const LEVELS = [];
