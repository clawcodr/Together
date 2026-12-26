// Final running order: the sea is always the last stop.
LEVELS.forEach((d, i) => { d.id = i + 1; });
{ const all = LEVELS.filter(Boolean), sea = all.find(d => d.id === 5); const ridge = all.filter(d => d.id === 9), list = [...ridge, ...all.filter(d => d !== sea && d.id !== 9), sea]; LEVELS.length = 0; LEVELS.push(...list); }
M.dark = new T3.MeshBasicMaterial({ color: 0xffffff, side: 2 }); NOSHADOW.dark = 1;
const shaftMat = new T3.ShaderMaterial({ transparent: true, depthWrite: false, side: 2, blending: T3.AdditiveBlending, vertexShader: 'varying vec2 v;varying float f;void main(){v=uv;vec4 p=modelViewMatrix*vec4(position,1.);vec3 n=normalize(normalMatrix*normal);f=abs(dot(n,normalize(p.xyz)));gl_Position=projectionMatrix*p;}', fragmentShader: 'varying vec2 v;varying float f;void main(){gl_FragColor=vec4(vec3(1.,.93,.7),.13*f*smoothstep(0.,.7,v.y));}' });

const blob = new T3.Mesh(new T3.CircleGeometry(.5, 20), new T3.MeshBasicMaterial({ color: 0x14203a, transparent: true, opacity: .4, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4 })); blob.rotation.x = -Math.PI / 2; blob.renderOrder = 1;
const figure = new T3.Group(); { const m = new T3.MeshBasicMaterial({ color: 0x15131d, fog: true }); const b = new T3.Mesh(new T3.CapsuleGeometry(.3, 2.1, 4, 10), m); b.position.y = 1.4; b.scale.z = .7; const h = new T3.Mesh(new T3.SphereGeometry(.26, 12, 10), m); h.position.y = 3.15; const hat = new T3.Mesh(new T3.CylinderGeometry(.42, .42, .05, 14), m); hat.position.y = 3.32; const h2 = new T3.Mesh(new T3.CylinderGeometry(.24, .26, .3, 14), m); h2.position.y = 3.45; figure.add(b, h, hat, h2); }

/* ---------- cranes, door, train, plants ---------- */
const craneGeo = (() => { const p = [], t = (a, b, c) => p.push(...a, ...b, ...c); const n = [0, .1, .62], tl = [0, .55, -.75], b = [0, -.2, 0], u = [0, .16, 0]; for (const s of [-1, 1]) { const w = [s * 1, .62, -.05]; t([0, .02, .22], w, [0, .02, -.25]); t([0, .02, .22], [s * .16, -.02, 0], b); t(b, [s * .16, -.02, 0], [0, .02, -.25]); t([s * .05, 0, .1], n, [0, .6, .72]); t([s * .06, 0, -.1], [0, .12, -.2], tl); } t([0, .6, .72], [0, .55, .6], [0, .48, .95]); return geo(p); })();
const craneMat = toon('paint', { p: { color: 0xffffff, emissive: 0x997766, side: 2 } });
const beamMat = new T3.ShaderMaterial({ transparent: true, depthWrite: false, side: 2, blending: T3.AdditiveBlending, uniforms: { c: { value: new Color(0xffb0a0) } }, vertexShader: 'varying vec2 v;varying float f;void main(){v=uv;vec4 p=modelViewMatrix*vec4(position,1.);f=abs(normalize(normalMatrix*normal).z);gl_Position=projectionMatrix*p;}', fragmentShader: 'varying vec2 v;varying float f;uniform vec3 c;void main(){gl_FragColor=vec4(c,.5*f*f*pow(1.-v.y,1.5));}' });
const beamGeo = new T3.CylinderGeometry(.45, .45, 60, 12, 1, true); beamGeo.translate(0, 30, 0);
function makeDoor() { const g = new T3.Group(), fr = toon('paint', { p: { color: 0xfffaf0 } }), dm = toon('paint', { p: { color: 0xe8354a } }); const b = (w, h, d, x, y, z, m) => { const o = new T3.Mesh(P.box, m); o.scale.set(w, h, d); o.position.set(x, y, z); g.add(o); return o; }; b(.25, 3.3, .4, -1, 1.65, 0, fr); b(.25, 3.3, .4, 1, 1.65, 0, fr); b(2.25, .25, .4, 0, 3.4, 0, fr); b(3, .15, 1.6, 0, .05, 0, fr); const h = new T3.Group(); h.position.x = -.87; g.add(h); const l = new T3.Mesh(P.box, dm); l.scale.set(1.74, 3.15, .12); l.position.set(.87, 1.68, 0); h.add(l); for (const [y, s] of [[2.4, 1], [1, 1.1]]) { const q = new T3.Mesh(P.box, fr); q.scale.set(1.2, .06, .16); q.position.set(.87, y, 0); h.add(q); } const k = new T3.Mesh(new T3.SphereGeometry(.09, 10, 8), toon('paint', { p: { color: 0xffd34d } })); k.position.set(1.55, 1.6, .1); h.add(k); const gl = new T3.Mesh(P.plane, new T3.MeshBasicMaterial({ color: 0xffffff, side: 2 })); gl.material.color.setRGB(1.6, 1.5, 1.3); gl.scale.set(1.75, 3.15, 1); gl.position.set(0, 1.68, 0); gl.visible = false; g.add(gl); const bm = new T3.Mesh(beamGeo, beamMat); bm.scale.set(3, 2.2, 3); bm.visible = false; g.add(bm); return { g, h, gl, bm }; }
const NB = touch ? 6500 : 11000, BS = 56; let blades, bladeBase, bi = 0;
{ const p = [], u = []; for (let i = 0; i < 4; i++) { const a = i * 1.7, x = Math.cos(a) * .18, z = Math.sin(a) * .18, w = .055, h = .7 + (i % 3) * .25, ca = Math.cos(a + 1) * w, sa = Math.sin(a + 1) * w; p.push(x - ca, -.06, z - sa, x + ca, -.06, z + sa, x * 1.9, h, z * 1.9); u.push(0, 0, 1, 0, .5, 1); } const g = geo(p, u), n = g.attributes.normal; for (let i = 0; i < n.count; i++) n.setXYZ(i, 0, 1, 0); blades = new T3.InstancedMesh(g, M.blade, NB); blades.frustumCulled = false; blades.receiveShadow = true; const r = rng(5); bladeBase = new Float32Array(NB * 6); for (let i = 0; i < NB; i++) { bladeBase[i * 6] = r() * BS; bladeBase[i * 6 + 1] = r() * BS; bladeBase[i * 6 + 2] = .28 + r() * .34; bladeBase[i * 6 + 3] = r() * 6; bladeBase[i * 6 + 4] = 1e9; } }
const onGrass = (x, z) => L.grassy ? L.grassy(x, z) : true;
function groundOr(x, z, y) { return L.ground(x, z); }
function updateBlades(n) { const a = blades.instanceMatrix.array; let ch = false; for (let c = 0; c < n; c++) { const i = bi; bi = (bi + 1) % NB; const k = i * 6, bx = bladeBase[k], bz = bladeBase[k + 1], gx = Math.round((pl.p.x - bx) / BS), gz = Math.round((pl.p.z - bz) / BS), key = gx * 4096 + gz; if (key === bladeBase[k + 4]) continue; bladeBase[k + 4] = key; ch = true; const x = bx + gx * BS, z = bz + gz * BS, s = onGrass(x, z) ? bladeBase[k + 2] : 0, y = L.ground(x, z), co = Math.cos(bladeBase[k + 3]) * s, si = Math.sin(bladeBase[k + 3]) * s, m = i * 16; a[m] = co; a[m + 1] = 0; a[m + 2] = -si; a[m + 3] = 0; a[m + 4] = 0; a[m + 5] = s * 1.15; a[m + 6] = 0; a[m + 7] = 0; a[m + 8] = si; a[m + 9] = 0; a[m + 10] = co; a[m + 11] = 0; a[m + 12] = x; a[m + 13] = y; a[m + 14] = z; a[m + 15] = 1; } if (ch) blades.instanceMatrix.needsUpdate = true; }
const NF = 700, flowers = (() => { const p = [], u = []; for (let i = 0; i < 6; i++) { const a = i / 6 * 6.283, b = a + .42, c = a - .42; p.push(0, 1.1, 0, Math.cos(c) * .2, 1.15, Math.sin(c) * .2, Math.cos(a) * .28, 1.17, Math.sin(a) * .28, 0, 1.1, 0, Math.cos(a) * .28, 1.17, Math.sin(a) * .28, Math.cos(b) * .2, 1.15, Math.sin(b) * .2); u.push(.5, .5, .8, .5, 1, .5, .5, .5, 1, .5, .8, .5); } const g = geo(p, u), n = g.attributes.normal; for (let i = 0; i < n.count; i++) n.setXYZ(i, 0, 1, 0); const m = new T3.InstancedMesh(g, M.flower, NF); m.instanceColor = new T3.InstancedBufferAttribute(new Float32Array(NF * 3).fill(1), 3); m.frustumCulled = false; return m; })();
let fi = 0; const fl = []; function plant(x, z) { const y = L.ground(x, z); if (!onGrass(x, z)) return; const c = colOf([0xffffff, 0xffb3c9, 0xffe07a, 0xc3b2ff, 0xff8fa8][Math.random() * 5 | 0]); fl[fi] = { x, y, z, t: 0, s: .34 + Math.random() * .3, r: Math.random() * 6 }; flowers.instanceColor.setXYZ(fi, c.r, c.g, c.b); flowers.instanceColor.needsUpdate = true; fi = (fi + 1) % NF; }
const NP = 260, pet = new T3.Points(new T3.BufferGeometry(), new T3.PointsMaterial({ size: .16, color: 0xffffff, transparent: true, opacity: .9, depthWrite: false, map: tex(32, 32, g => { g.fillStyle = '#fff'; g.beginPath(); g.ellipse(16, 16, 14, 8, .7, 0, 7); g.fill(); }) })); const pp = new Float32Array(NP * 3).map(() => Math.random() * 40); pet.geometry.setAttribute('position', new T3.BufferAttribute(pp, 3)); pet.frustumCulled = false;

/* ---------- post: ink lines from depth, bloom, grade ---------- */
const tri = new T3.Mesh(geo([-1, -1, 0, 3, -1, 0, -1, 3, 0], [0, 0, 2, 0, 0, 2])), fsScene = new T3.Scene(), fsCam = new T3.OrthographicCamera(-1, 1, 1, -1, 0, 1); tri.frustumCulled = false; fsScene.add(tri);
const FV = 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}'; const fs = (u, f) => new T3.ShaderMaterial({ uniforms: u, vertexShader: FV, fragmentShader: 'varying vec2 v;' + f, depthTest: false, depthWrite: false });
let rt, ba, bb;
const bright = fs({ t: { value: null }, px: { value: new T3.Vector2() } }, 'uniform sampler2D t;uniform vec2 px;void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++){vec2 o=vec2(i<2?-1.:1.,(i==0||i==2)?-1.:1.)*px;c+=min(texture2D(t,v+o).rgb,vec3(2.));}c*=.25;float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(.72,1.15,l),1.);}');
const blur = fs({ t: { value: null }, d: { value: new T3.Vector2() } }, 'uniform sampler2D t;uniform vec2 d;void main(){vec3 c=texture2D(t,v).rgb*.2;c+=(texture2D(t,v+d*1.4).rgb+texture2D(t,v-d*1.4).rgb)*.22;c+=(texture2D(t,v+d*3.3).rgb+texture2D(t,v-d*3.3).rgb)*.13;c+=(texture2D(t,v+d*5.3).rgb+texture2D(t,v-d*5.3).rgb)*.05;gl_FragColor=vec4(c,1.);}');
const comp = fs({ t: { value: null }, z: { value: null }, b: { value: null }, px: { value: new T3.Vector2() }, pa: { value: .001 }, ink: { value: new Color(0x5a4038) }, fd: { value: 300 }, sp: { value: 0 }, T: { value: 0 } }, `uniform sampler2D t;uniform sampler2D z;uniform sampler2D b;uniform vec2 px;uniform float pa;uniform vec3 ink;uniform float fd;uniform float sp;uniform float T;
float h2(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float nz(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float hh(float n){return fract(sin(n*91.7+T*7.3)*43758.5);}
float iz(vec2 u){return ${(1 / NEAR).toFixed(5)}-texture2D(z,u).r*${(1 / NEAR - 1 / FAR).toFixed(7)};}
void main(){vec2 pc=v/px;vec2 wb=vec2(nz(pc*.11),nz(pc*.11+40.))-.5;vec2 bv=v+wb*px*3.2;vec4 c=texture2D(t,v);{vec2 dr=normalize(wb+.001)*px*1.6;vec3 a1=texture2D(t,bv).rgb,a2=texture2D(t,bv+dr).rgb,a3=texture2D(t,bv-dr).rgb;vec3 lo=min(a1,min(a2,a3)),hi=max(a1,max(a2,a3));c.rgb=mix(c.rgb,a1+a2+a3-lo-hi,.75);}vec2 rd=v-.5;float rr=length(rd);if(sp>.02){float bl=sp*.026*smoothstep(.22,.7,rr);vec3 ac=c.rgb;for(int i=1;i<5;i++)ac+=texture2D(t,v-rd*bl*float(i)*.6).rgb;c.rgb=ac/5.;}float m=iz(v);vec2 q=px;float l=iz(v-vec2(q.x,0.)),r=iz(v+vec2(q.x,0.)),u=iz(v+vec2(0.,q.y)),d=iz(v-vec2(0.,q.y));float e=(abs(l+r-2.*m)+abs(u+d-2.*m))/max(m,.0002)/pa;float D=1./max(m,.0001);
float k=smoothstep(1.1,3.2,e)*exp(-D/fd)*smoothstep(.05,.7,c.a);vec3 o=mix(c.rgb,c.rgb*ink*1.3,k*.72);o+=texture2D(b,v).rgb*.42;float g=dot(o,vec3(.3,.59,.11));o=max(mix(vec3(g),o,1.06),0.);float pg=nz(pc*vec2(.05,.16))*.6+nz(pc*.45)*.4;o*=.94+.12*pg;o=mix(o*vec3(.93,1.,1.1)+vec3(.004,.008,.02),o*vec3(1.05,1.005,.93),smoothstep(.05,.6,g));o=o/(1.+max(vec3(0.),o-.8)*.45);if(sp>.02){float an=atan(rd.y,rd.x)*22.;float id=floor(an);float ln=step(.72,hh(id))*smoothstep(.5,.1,abs(fract(an)-.5));o=mix(o,vec3(1.),ln*sp*.55*smoothstep(.34+.2*hh(id+9.),.75,rr));}vec2 w=v-.5;o*=1.-dot(w,w)*.28;gl_FragColor=vec4(o,1.);\n#include <colorspace_fragment>\n}`);
function resize() {
  const w = innerWidth, h = innerHeight, pr = Math.min(devicePixelRatio || 1, touch ? 2 : 1.75) * scale; renderer.setPixelRatio(pr); renderer.setSize(w, h); camera.aspect = w / h; camera.fov = w < h ? 76 : 64; camera.updateProjectionMatrix();
  for (const x of [rt, ba, bb]) x?.dispose(); rt?.depthTexture?.dispose(); const W = Math.floor(w * pr), H = Math.floor(h * pr), op = { type: T3.HalfFloatType, depthBuffer: false };
  rt = new T3.WebGLRenderTarget(W, H, { type: T3.HalfFloatType, samples: 4 }); rt.depthTexture = new T3.DepthTexture(W, H, T3.UnsignedIntType); ba = new T3.WebGLRenderTarget(W >> 2, H >> 2, op); bb = new T3.WebGLRenderTarget(W >> 2, H >> 2, op);
  comp.uniforms.px.value.set(1 / W, 1 / H).multiplyScalar(Math.max(1, pr * .75)); comp.uniforms.pa.value = 2 * Math.tan(camera.fov * Math.PI / 360) / H * Math.max(1, pr * .75); bright.uniforms.px.value.set(1 / W, 1 / H);
}
addEventListener('resize', resize);
function pass(m, target) { tri.material = m; renderer.setRenderTarget(target); renderer.render(fsScene, fsCam); }
renderer.info.autoReset = false;
function draw() {
  renderer.info.reset();
  if (!quality) { renderer.setRenderTarget(null); renderer.render(L.scene, camera); return; }
  renderer.setRenderTarget(rt); renderer.render(L.scene, camera);
  bright.uniforms.t.value = rt.texture; pass(bright, ba); for (let i = 1; i < 3; i++) { blur.uniforms.t.value = ba.texture; blur.uniforms.d.value.set(i / ba.width, 0); pass(blur, bb); blur.uniforms.t.value = bb.texture; blur.uniforms.d.value.set(0, i / ba.height); pass(blur, ba); }
  comp.uniforms.t.value = rt.texture; comp.uniforms.z.value = rt.depthTexture; comp.uniforms.b.value = ba.texture; pass(comp, null);
}

/* ---------- level loading ---------- */
const pl = { p: new V3(), v: new V3(), yaw: 0, ground: false, glide: false, steps: 0, tilt: 0 }, camS = { yaw: 0, pitch: .06, dist: 6, p: new V3() };
let idx = 0, mode = 'title', got = [];
const sunL = new T3.DirectionalLight(0xffffff, 1); sunL.castShadow = true; sunL.shadow.mapSize.set(2048, 2048); sunL.shadow.bias = -.0006; sunL.shadow.normalBias = .25; { const c = sunL.shadow.camera; c.left = c.bottom = -150; c.right = c.top = 150; c.near = 1; c.far = 900; }
const hemi = new T3.HemisphereLight(0xffffff, 0x888888, 1);
function load(i) {
  if (L) { L.root.traverse(o => { if (o.isInstancedMesh) o.dispose(); else if (o.isMesh && o.geometry !== beamGeo && o.geometry !== craneGeo && !Object.values(P).includes(o.geometry)) o.geometry.dispose(); }); }
  idx = i; const D = LEVELS[i], sc = new T3.Scene(); L = { ...D, scene: sc, root: new T3.Group(), batch: {}, grid: {}, winds: [] }; sc.add(L.root); sc.background = null;
  D.build.call(D, rng(77 + (D.id - 1) * 13)); ramps(D); flush(L.root);
  sc.add(sky, hemi, sunL, sunL.target, hero, blob, blades, flowers, pet, figure);
  sc.fog = new T3.Fog(D.fog[0], D.fog[1], D.fog[2]); skyU.top.value.set(D.sky[0]); skyU.mid.value.set(D.sky[1]); skyU.low.value.set(D.sky[2]); skyU.cl.value = D.cl; skyU.cA.value.set(D.cA || '#ffffff'); skyU.cB.value.set(D.cB || '#bcd3ee'); skyU.sz.value = D.sz || .0012;
  L.sun3 = new V3(...D.sun[2]).normalize(); skyU.sun.value.copy(L.sun3); skyU.sunC.value.set(D.sun[0]); hemi.color.set(D.hemi[0]); hemi.groundColor.set(D.hemi[1]); hemi.intensity = D.hemi[2]; sunL.color.set(D.sun[0]); sunL.intensity = D.sun[1]; G.a.value.set(D.grass[0]); G.b.value.set(D.grass[1]); G.cs.value = D.cs;
  pet.material.color.set(D.pet || ['#ffffff', '#fff6c8', '#ffffff', '#ffffff', '#ffd3e0', '#ffc4d4'][D.id] || '#ffffff');
  if (L.mirror) { const m = new T3.Group(); for (const o of L.root.children) if (o.isInstancedMesh && o.material !== M.cloud) { const c = new T3.InstancedMesh(o.geometry, o.material, o.count); c.instanceMatrix = o.instanceMatrix; c.instanceColor = o.instanceColor; c.frustumCulled = false; m.add(c); } m.scale.y = -1; m.position.y = -.1; L.root.add(m); }
  got = L.cranes.map(() => false); L.cr = L.cranes.map(c => { const g = new T3.Group(), b = new T3.Mesh(craneGeo, craneMat), l = new T3.Mesh(beamGeo, beamMat); b.scale.setScalar(.8); g.add(b, l); l.renderOrder = 7; g.position.set(c[0], c[1] + 1.3, c[2]); L.root.add(g); g.b = b; return g; });
  L.dr = makeDoor(); L.dr.g.position.set(L.door[0], L.ground(L.door[0], L.door[1]), L.door[1]); L.root.add(L.dr.g); L.open = false; L.figI = -1; moveFigure();
  if (L.train) { const t = L.tr = new T3.Group(), c1 = toon('paint', { p: { color: 0xfff2df } }), c2 = toon('paint', { p: { color: 0xe8354a } }), gw = new T3.MeshBasicMaterial({ color: 0xffe9a8 }); for (let k = 0; k < 4; k++) { const b = (w, h, d, y, m) => { for (const s of [1, -1]) { const o = new T3.Mesh(P.box, m); o.scale.set(w, h, d); o.position.set(0, s * y, k * 17); t.add(o); } }; b(2.9, 3, 16, 2.2, c1); b(2.95, .6, 16.05, 1.2, c2); b(2.7, .3, 15.6, 3.85, c2); for (let q = -3; q <= 3; q++) { const o = new T3.Mesh(P.box, gw); o.scale.set(2.98, 1.1, 1.5); o.position.set(0, 2.7, k * 17 + q * 2.1); t.add(o); } } t.position.set(L.trainX, 0, -900); L.root.add(t); }
  fl.length = 0; fi = 0; for (let k = 0; k < NF; k++) { _m.makeScale(0, 0, 0); flowers.setMatrixAt(k, _m); } flowers.instanceMatrix.needsUpdate = true; for (let k = 0; k < NB; k++) bladeBase[k * 6 + 4] = 1e9;
  respawn(); for (let k = 0; k < 260; k++) { const a = Math.random() * 6.28, d = 3 + Math.random() * 38; plant(pl.p.x + Math.cos(a) * d, pl.p.z + Math.sin(a) * d); } updateBlades(NB); L.shc = null; hud();
}
// Scatter kickers on open, fairly flat ground, pointing away from the spawn.
function ramps(D) {
  if (D.id === 9) return; const r = rng(900 + D.id), f = Math.round(-Math.cos(L.yaw)) || 1, b = L.bounds, sp = L.spawn; let n = 0;
  const clear = (x, z) => { for (let i = -6; i <= 6; i += 3) for (let j = -16; j <= 34; j += 3) { const zz = z + j * f, g = L.ground(x + i, zz); if (Math.abs(g - L.ground(x, z)) > 5.5 || L.ground(x, z) < -.6 && !L.grassy) return false; for (const s of near(x + i, zz)) if (x + i > s.x0 - 1 && x + i < s.x1 + 1 && zz > s.z0 - 1 && zz < s.z1 + 1 && s.y0 < g + 6) return false; } return Math.hypot(x - L.door[0], z - L.door[1]) > 14 && x > b[0] + 5 && x < b[1] - 5 && z > b[2] + 20 && z < b[3] - 5; };
  for (let k = 0; k < 400 && n < 9; k++) { const x = sp[0] + (r() - .5) * (k < 60 ? 24 : 180), z = sp[1] + f * (k < 60 ? 20 + r() * 26 : 20 + r() * 420); if (n === 0 || k >= 60) if (clear(x, z)) { kicker(x, z, [0, f], 5 + r() * 2, 8 + r() * 3, 2.2 + r() * 1.4); n++; } }
}
function respawn() { const [x, z] = L.spawn; pl.p.set(x, L.ground(x, z) + .1, z); pl.v.set(0, 0, 0); pl.slope = pl.vg = 0; pl.face = L.yaw + Math.PI; pl.yaw = camS.yaw = L.yaw; camS.pitch = -.1; camS.p.set(0, 0, 0); }
function moveFigure() { L.figI = (L.figI + 1) % L.fig.length; const f = L.fig[L.figI]; figure.position.set(f[0], f[1] || Math.max(L.ground(f[0], f[2]), 0), f[2]); }

/* ---------- physics ---------- */
const RAD = .38, TALL = 1.7, STEP = .75;
function floorAt(x, y, z) { let f = L.ground(x, z), s0 = null; if (f > y + 1.2) f = -1e4; for (const s of near(x, z)) if (x > s.x0 - .2 && x < s.x1 + .2 && z > s.z0 - .2 && z < s.z1 + .2) { const t = topOf(s, x, z); if (t <= y + STEP && t > f) { f = t; s0 = s; } } return [f, s0]; }
function blocked(x, y, z) { if (L.ground(x, z) > y + 1.2) return true; for (const s of near(x, z)) if (x > s.x0 - RAD && x < s.x1 + RAD && z > s.z0 - RAD && z < s.z1 + RAD && y + TALL > s.y0 && y + STEP < topOf(s, clamp(x, s.x0, s.x1), clamp(z, s.z0, s.z1))) return true; return false; }
// Skateboard: keep momentum, carve toward the stick, slopes speed you up, no input means coasting.
function skateMove(dt, ix, iy, il, run) {
  let h = Math.hypot(pl.v.x, pl.v.z), a = h > .2 ? Math.atan2(pl.v.x, pl.v.z) : pl.face; const sy = Math.sin(camS.yaw), cy = Math.cos(camS.yaw);
  if (il > .12) {
    const w = Math.atan2(ix * cy - iy * sy, -ix * sy - iy * cy); let d = Math.atan2(Math.sin(w - a), Math.cos(w - a));
    if (Math.abs(d) > 2.1 && h > 3) h = Math.max(0, h - 26 * dt);
    else { if (h < 3) a = w; else { const r = (pl.ground ? 3.4 : 1.5) / (1 + h * .025) * dt; a += clamp(d, -r, r); if (pl.ground) h -= Math.min(Math.abs(d), 1) * h * .16 * dt; } const top = pl.glide ? 21 : run ? 21 : 15; if (h < top) h = Math.min(top, h + (pl.ground ? 13 : pl.glide ? 9 : 4) * il * dt); }
  }
  if (pl.ground) {
    const e = .8, s = Math.sin(a), c = Math.cos(a), g0 = floorAt(pl.p.x + s * e, pl.p.y, pl.p.z + c * e)[0], g1 = floorAt(pl.p.x - s * e, pl.p.y, pl.p.z - c * e)[0]; let gr = (g0 - g1) / (2 * e); if (Math.abs(gr) > 1.6) gr = 0; pl.slope = lerp(pl.slope, gr, Math.min(1, 10 * dt));
    h += -pl.slope * (pl.slope < 0 ? 31 : 17) * dt; h -= (.05 * h + .0024 * h * h + (il < .12 ? .5 : 0)) * dt;
    if (h < 0) { h = 0; }
  } else pl.slope = lerp(pl.slope, 0, Math.min(1, 3 * dt));
  h = Math.min(h, 44); pl.v.x = Math.sin(a) * h; pl.v.z = Math.cos(a) * h;
}
const keys = {}, inp = { x: 0, y: 0, jump: false, jumped: false };
function step(dt) {
  let ix = inp.x + (keys.KeyD || keys.ArrowRight ? 1 : 0) - (keys.KeyA || keys.ArrowLeft ? 1 : 0), iy = inp.y + (keys.KeyW || keys.ArrowUp ? 1 : 0) - (keys.KeyS || keys.ArrowDown ? 1 : 0);
  if (mode !== 'play') ix = iy = 0; let il = Math.hypot(ix, iy); if (il > 1) { ix /= il; iy /= il; il = 1; }
  const jump = mode === 'play' && (keys.Space || inp.jump), run = keys.ShiftLeft || keys.ShiftRight || (touch && il > .85), sp = pl.glide ? 19 : run ? 13.5 : 7.5;
  if (pl.skate) { skateMove(dt, ix, iy, il, run); } else {
  const sy = Math.sin(camS.yaw), cy = Math.cos(camS.yaw), wx = (ix * cy - iy * sy) * sp, wz = (-ix * sy - iy * cy) * sp, ac = pl.ground ? 12 : 3.2; pl.v.x += (wx - pl.v.x) * Math.min(1, ac * dt); pl.v.z += (wz - pl.v.z) * Math.min(1, ac * dt); }
  if (jump && !pl.jh) pl.buf = .15; pl.buf -= dt; pl.coy = pl.ground ? .12 : pl.coy - dt;
  if (pl.buf > 0 && pl.coy > 0) { pl.v.y = 11.5 + (pl.skate ? Math.max(0, pl.vg) * .7 : 0); pl.flip = 1; pl.ground = false; pl.coy = pl.buf = 0; sfx('jump'); }
  pl.jh = jump; const was = pl.glide; pl.glide = !pl.ground && jump && pl.v.y < 3; if (pl.glide && !was) sfx('open');
  pl.v.y -= 27 * dt; if (pl.glide) pl.v.y = Math.max(pl.v.y, lerp(pl.v.y, -2.7, Math.min(1, 9 * dt)));
  pl.wind = false; for (const w of L.winds) if (Math.hypot(pl.p.x - w.x, pl.p.z - w.z) < w.r && pl.p.y < w.top) { pl.wind = true; if (jump) { pl.ground = false; pl.v.y += (Math.min(24, (w.top - pl.p.y) * 2 + 3) - pl.v.y) * Math.min(1, 4 * dt); pl.glide = true; } }
  pl.v.y = Math.max(pl.v.y, -48); const y0 = pl.p.y, nx = pl.p.x + pl.v.x * dt, nz = pl.p.z + pl.v.z * dt;
  if (!blocked(nx, pl.p.y, pl.p.z)) pl.p.x = nx; else pl.v.x = 0; if (!blocked(pl.p.x, pl.p.y, nz)) pl.p.z = nz; else pl.v.z = 0;
  const b = L.bounds; pl.p.x = clamp(pl.p.x, b[0], b[1]); pl.p.z = clamp(pl.p.z, b[2], b[3]);
  let ny = pl.p.y + pl.v.y * dt; if (pl.v.y > 0) for (const s of near(pl.p.x, pl.p.z)) if (pl.p.x > s.x0 && pl.p.x < s.x1 && pl.p.z > s.z0 && pl.p.z < s.z1 && y0 + TALL <= s.y0 + .05 && ny + TALL > s.y0) { ny = s.y0 - TALL; pl.v.y = 0; }
  const [f, s] = floorAt(pl.p.x, Math.max(y0, ny), pl.p.z), wg = pl.ground; let snap = wg && pl.v.y <= 0 && ny - f < (pl.skate ? 1.1 : .5);
  if (pl.skate && snap) { const vg = clamp((f - y0) / dt, -30, 22); pl.vg = lerp(pl.vg, vg, Math.min(1, 14 * dt)); const hv = Math.hypot(pl.v.x, pl.v.z); if (hv > 11) { const T = .3, [fa] = floorAt(pl.p.x + pl.v.x * T, pl.p.y + 1, pl.p.z + pl.v.z * T); if (pl.p.y + pl.vg * T - 13.5 * T * T - fa > .45) { snap = false; pl.v.y = Math.max(pl.vg, .5); ny = Math.max(f, y0) + pl.v.y * dt; pl.coy = .2; } } }
  if (pl.v.y <= 0 && (ny <= f || snap)) { if (s?.bounce) { ny = f + .05; pl.v.y = 24; pl.ground = false; sfx('bounce'); } else { if (!wg && pl.v.y < (pl.skate ? -5 : -9)) sfx('land'); if (!wg && pl.skate && pl.air > 1.3 && mode === 'play') say(pl.air.toFixed(1) + ' seconds of air', 1500); ny = f; pl.v.y = 0; pl.ground = true; pl.glide = false; } } else pl.ground = false;
  pl.p.y = ny; pl.air = pl.ground ? 0 : pl.air + dt; const hs = Math.hypot(pl.v.x, pl.v.z); if (hs > .6) { let d = Math.atan2(pl.v.x, pl.v.z) - pl.face; d = Math.atan2(Math.sin(d), Math.cos(d)); pl.face += d * Math.min(1, 10 * dt); pl.turn = d; } else pl.turn = 0; pl.hs = hs;
  if (pl.ground && hs > 1) { pl.st = (pl.st || 0) + hs * dt; if (pl.st > (pl.skate ? 3 : 1.9)) { pl.st = 0; if (!pl.skate) sfx('step'); if (Math.abs(pl.p.y - L.ground(pl.p.x, pl.p.z)) < .3) for (let k = 0; k < (L.bloom || 1); k++) plant(pl.p.x + (Math.random() - .5) * 2.6, pl.p.z + (Math.random() - .5) * 2.6); } }
}
pl.skate = store.get('skate', true); pl.slope = pl.vg = pl.air = pl.flip = 0; pl.face = Math.PI; pl.buf = 0; pl.coy = 0; pl.hs = 0;
let lookT = 9;
function cam(dt, t) {
  lookT += dt; const fast = clamp((pl.hs - 12) / 26, 0, 1), base = innerWidth < innerHeight ? 76 : 64, fv = base + (mode === 'play' ? fast * 20 : 0);
  if (Math.abs(fv - camera.fov) > .05) { camera.fov += (fv - camera.fov) * Math.min(1, 4 * dt); camera.updateProjectionMatrix(); } comp.uniforms.sp.value = mode === 'play' ? fast : 0; comp.uniforms.T.value = Math.floor(t * 14);
  if (mode === 'play' && pl.skate && lookT > .7 && pl.hs > 3) { let d = Math.atan2(pl.v.x, pl.v.z) + Math.PI - camS.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); if (Math.abs(d) < 2.3) camS.yaw += d * Math.min(1, dt * 2.6 * Math.min(1, pl.hs / 10)); camS.pitch += (clamp(.1 - pl.slope * .45, -.15, .5) - camS.pitch) * Math.min(1, dt * 1.5); }
  const tgt = new V3(pl.p.x, pl.p.y + 1.55, pl.p.z);
  if (mode === 'title') { const a = .75 + Math.sin(t * .06) * .22; const wide = innerWidth > innerHeight, k = wide ? 2.7 : 3.4; camera.position.set(pl.p.x + Math.sin(a) * k, pl.p.y + 1.25, pl.p.z + Math.cos(a) * k); const off = wide ? 1.35 : 0; camera.lookAt(pl.p.x - off * Math.cos(a), pl.p.y + (wide ? 1.3 : 1.1), pl.p.z + off * Math.sin(a)); return; }
  const cp = Math.cos(camS.pitch), dir = new V3(Math.sin(camS.yaw) * cp, Math.sin(camS.pitch), Math.cos(camS.yaw) * cp); let d = pl.glide ? 8 : 5.6; camS.dist += (d - camS.dist) * Math.min(1, 3 * dt); d = camS.dist;
  for (let q = .5; q < d; q += .3) { const x = tgt.x + dir.x * q, y = tgt.y + dir.y * q + .35, z = tgt.z + dir.z * q; let hit = false; const gy = L.ground(x, z); if (y < gy + .3 && y > gy - 40) hit = true; if (!hit) for (const s of near(x, z)) if (x > s.x0 - .25 && x < s.x1 + .25 && z > s.z0 - .25 && z < s.z1 + .25 && y > s.y0 - .2 && y < topOf(s, x, z) + .2) { hit = true; break; } if (hit) { d = Math.max(.7, q - .4); camS.dist = Math.min(camS.dist, d + 1); break; } }
  camera.position.copy(tgt).addScaledVector(dir, d); camera.position.y += .35; const gy = L.ground(camera.position.x, camera.position.z); if (camera.position.y < gy + .35 && gy - camera.position.y < 8) camera.position.y = gy + .35;
  camera.lookAt(tgt.x - dir.x * 6, tgt.y - dir.y * 6 + .7, tgt.z - dir.z * 6); hero.visible = d > 1.2;
}

/* ---------- interface ---------- */
const craneSvg = '<svg viewBox="0 0 24 24"><path d="M1 5l9 8-2 5 5-3 4 1 1-7 5-4-6 1-4 5z" fill="#fff" stroke="#17304f" stroke-width="1.2" stroke-linejoin="round"/></svg>';
function hud() { $('count').innerHTML = got.map(() => craneSvg).join(''); [...$('count').children].forEach((e, i) => e.classList.toggle('got', i < got.filter(Boolean).length)); }
let sayT; function say(s, ms = 4600) { $('say').textContent = s; $('say').classList.add('on'); clearTimeout(sayT); sayT = setTimeout(() => $('say').classList.remove('on'), ms); }
function go(i, first) { mode = 'card'; document.exitPointerLock?.(); const D = LEVELS[i]; $('cardn').textContent = D.jp; $('cardt').textContent = D.name; $('cards').textContent = D.sub; $('card').classList.add('on'); $('title').classList.add('hide'); store.set('lvl', i);
  setTimeout(() => { load(i); pl.skate = store.get('skate', true); $('board').textContent = pl.skate ? 'Walk' : 'Skate'; setTimeout(() => { $('card').classList.remove('on'); $('hud').classList.add('on'); mode = 'play'; say(first ? (touch ? 'Left thumb pushes and carves. Tap the red button to ollie, hold it to glide.' : 'W to push, A and D to carve, S to brake, Space to ollie, hold Space to glide.') : 'Find five paper cranes. Ride the wind to reach the high ones.', 6500); if (first) setTimeout(() => mode === 'play' && say('Find five paper cranes. Ride the wind to reach the high ones.', 5500), 7000); }, 1700); }, 500); }
function toTitle() { mode = 'title'; $('pause').classList.remove('on'); $('hud').classList.remove('on'); $('title').classList.remove('hide'); load(Math.max(0, LEVELS.findIndex(d => d.id === 9))); setTitlePose(); label(); }
function setTitlePose() { const [x, z] = L.spawn; pl.skate = false; camS.pitch = 0; pl.p.set(x, L.ground(x, z), z); pl.v.set(0, 0, 0); pl.ground = true; pl.face = .45; updateBlades(NB); for (let k = 0; k < 160; k++) plant(x + (Math.random() - .5) * 16, z - Math.random() * 14 + 3); }
function label() { const l = store.get('lvl', 0); $('play').textContent = l ? 'Continue: ' + LEVELS[l].name : 'Go in'; }
function ending() { mode = 'end'; document.exitPointerLock?.(); $('hud').classList.remove('on'); $('cardn').textContent = '終'; $('cardt').textContent = 'You got home'; $('cards').textContent = 'It is smaller than you remember. Every place is still open if you want to go back.'; $('card').classList.add('on'); store.set('lvl', 0); setTimeout(() => { $('card').classList.remove('on'); toTitle(); }, 8000); }
$('levels').innerHTML = LEVELS.map((l, i) => `<button data-i="${i}">${l.name}</button>`).join('');
$('levels').onclick = e => { const i = e.target.dataset.i; if (i != null && mode === 'title') { audio(); go(+i, true); } };
$('play').onclick = () => { if (mode !== 'title') return; audio(); go(store.get('lvl', 0), true); };
$('keys').textContent = touch ? 'Best held sideways, with sound.' : 'WASD to skate, Shift to push harder, Space to ollie and glide, E to get off the board';
function pause(v) { if (v && mode !== 'play') return; $('say').classList.remove('on'); $('hud').classList.toggle('on', !v); inp.x = inp.y = 0; inp.jump = false; st = lk = null; $('knob').style.transform = ''; $('stick').style.cssText = ''; mode = v ? 'pause' : 'play'; $('pause').classList.toggle('on', v); if (v) document.exitPointerLock?.(); else lock(); }
$('menu').onclick = () => pause(true); $('resume').onclick = () => pause(false); $('quit').onclick = toTitle; $('restart').onclick = () => { respawn(); L.shc = null; pause(false); };
$('photo').onclick = () => { pause(false); $('hud').classList.remove('on'); setTimeout(() => ['pointerdown', 'keydown'].forEach(n => addEventListener(n, () => mode === 'play' && $('hud').classList.add('on'), { once: true })), 5000); };
const gl = () => { $('gfx').textContent = 'Graphics: ' + (quality ? 'full' : 'simple'); $('snd').textContent = 'Sound: ' + (soundOn ? 'on' : 'off'); }; gl();
$('gfx').onclick = () => { quality = quality ? 0 : 1; store.set('gfx', quality); gl(); }; $('snd').onclick = () => { soundOn = !soundOn; store.set('snd', soundOn); if (master) master.gain.value = soundOn ? .55 : 0; gl(); };
function toggleBoard() { pl.skate = !pl.skate; store.set('skate', pl.skate); $('board').textContent = pl.skate ? 'Walk' : 'Skate'; } $('board').textContent = pl.skate ? 'Walk' : 'Skate'; $('board').onclick = toggleBoard;
function lock() { if (!touch) try { cv.requestPointerLock?.()?.catch?.(() => {}); } catch {} }
addEventListener('keydown', e => { if (e.code === 'Escape' || e.code === 'KeyP') { if (mode === 'play') pause(true); else if (mode === 'pause') pause(false); } if (e.code === 'KeyE' && !e.repeat && mode === 'play') toggleBoard(); if (mode === 'play') { keys[e.code] = true; if (/Arrow|Space/.test(e.code)) e.preventDefault(); } }); addEventListener('keyup', e => { keys[e.code] = false; }); addEventListener('blur', () => { for (const k in keys) keys[k] = false; inp.jump = false; });
let locked = false; document.addEventListener('pointerlockchange', () => { const n = document.pointerLockElement === cv; if (locked && !n && mode === 'play') pause(true); locked = n; });
const look = (dx, dy, k) => { if (Math.abs(dx) + Math.abs(dy) > .5) lookT = 0; camS.yaw -= dx * k; camS.pitch = clamp(camS.pitch + dy * k, -1.25, 1.35); };
let st = null, lk = null;
cv.addEventListener('pointerdown', e => { if (mode !== 'play') return; if (e.pointerType === 'mouse') { lock(); lk = { id: e.pointerId, x: e.clientX, y: e.clientY }; return; } if (e.clientX < innerWidth * .45 && !st) { st = { id: e.pointerId, x: e.clientX, y: e.clientY }; $('stick').style.cssText = `left:${e.clientX - 59}px;top:${e.clientY - 59}px;bottom:auto`; } else if (!lk) lk = { id: e.pointerId, x: e.clientX, y: e.clientY }; });
addEventListener('pointermove', e => { if (mode !== 'play') return; if (locked) { look(e.movementX, e.movementY, .0023); return; } if (st?.id === e.pointerId) { let x = (e.clientX - st.x) / 50, y = (e.clientY - st.y) / 50; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } inp.x = x; inp.y = -y; $('knob').style.transform = `translate(${x * 40}px,${y * 40}px)`; } else if (lk?.id === e.pointerId) { look(e.clientX - lk.x, e.clientY - lk.y, .0052); lk.x = e.clientX; lk.y = e.clientY; } });
const up = e => { if (st?.id === e.pointerId) { st = null; inp.x = inp.y = 0; $('knob').style.transform = ''; $('stick').style.cssText = ''; } if (lk?.id === e.pointerId) lk = null; }; addEventListener('pointerup', up); addEventListener('pointercancel', up);
const J = $('jump'); J.addEventListener('pointerdown', e => { e.preventDefault(); inp.jump = true; J.setPointerCapture?.(e.pointerId); }); for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) J.addEventListener(n, () => { inp.jump = false; }); addEventListener('contextmenu', e => e.preventDefault()); document.addEventListener('touchmove', e => e.preventDefault(), { passive: false }); document.addEventListener('visibilitychange', () => { if (document.hidden) { pause(true); ac?.suspend(); } else ac?.resume(); });

/* ---------- main loop ---------- */
function rules(dt, t) {
  let best = null, bd = 1e9; L.cr.forEach((c, i) => { if (got[i]) return; c.b.rotation.y = t * .9 + i; c.b.position.y = Math.sin(t * 1.7 + i) * .25; const d = c.position.distanceTo(_p.set(pl.p.x, pl.p.y + 1, pl.p.z)); if (mode === 'play' && d < 2.8 + (pl.skate ? Math.min(4, pl.hs * .16) : 0)) { got[i] = true; c.visible = false; sfx('crane'); hud(); const n = got.filter(Boolean).length; say(L.say[n - 1]); if (n === got.length) { L.open = true; L.dr.gl.visible = L.dr.bm.visible = true; setTimeout(() => { if (mode === 'play') { sfx('door'); say('A door opened somewhere. Follow the arrow.'); } }, 4200); } return; } if (d < bd) { bd = d; best = c.position; } });
  if (L.open) { best = L.dr.g.position; bd = best.distanceTo(pl.p); L.dr.h.rotation.y += (-1.9 - L.dr.h.rotation.y) * Math.min(1, dt * 1.5); if (bd < 1.7 && mode === 'play') { if (idx + 1 < LEVELS.length) go(idx + 1); else ending(); } }
  if (best) { const a = Math.atan2(best.x - pl.p.x, best.z - pl.p.z) - camS.yaw - Math.PI; $('arrow').style.transform = `rotate(${-a}rad)`; const dy = best.y - pl.p.y; $('dist').textContent = Math.round(bd) + ' m' + (dy > 8 ? ', above you' : dy < -8 ? ', below you' : ''); }
  const fd = figure.position.distanceTo(pl.p); figure.rotation.y = Math.atan2(pl.p.x - figure.position.x, pl.p.z - figure.position.z); if (fd < 24) moveFigure();
  if (L.tr) { const T = 60, u = (t + 20) % T; L.tr.position.z = lerp(-1000, 400, u / T * 1.5); if (mode === 'play' && pl.p.y < 4 && Math.abs(pl.p.x - L.trainX) < 1.9 && pl.p.z > L.tr.position.z - 9 && pl.p.z < L.tr.position.z + 60) { pl.p.x = L.trainX - 3; pl.v.set(-14, 9, 6); pl.ground = false; } }
}
// If the ink-line pass comes out black on this GPU, fall back to plain toon rendering.
let probe = 6; function checkGpu() { const g = renderer.getContext(), b = new Uint8Array(4); let s = 0; for (const [x, y] of [[.5, .5], [.2, .8], [.8, .8], [.3, .3], [.7, .2]]) { g.readPixels(g.drawingBufferWidth * x | 0, g.drawingBufferHeight * y | 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, b); s += b[0] + b[1] + b[2]; } if (s < 8) { quality = 0; gl(); } }
let last = 0, slow = 0, frames = 0, tG = 0;
function frame(ms) {
  requestAnimationFrame(frame); let raw = (ms - last) / 1000; last = ms; const dt = Math.min(raw, .05); if (mode === 'pause') { draw(); return; } tG += dt; uT.value = tG; uP.value.copy(pl.p);
  if (raw < .3 && raw > 0) { slow = lerp(slow, raw, .03); if (++frames > 150) { frames = 0; if (slow > .027 && scale > .5) { scale = Math.max(.5, scale - .15); resize(); } } }
  tick(dt); draw(); if (quality && probe && --probe === 0) checkGpu(); music(tG);
}
function tick(dt) {
  const n = Math.ceil(dt / .017); for (let i = 0; i < n; i++) step(dt / n); animate(dt, tG); rules(dt, tG); cam(dt, tG); updateBlades(NB >> 3); sky.position.copy(camera.position);
  let ch = false; for (let i = 0; i < NF; i++) { const f = fl[i]; if (!f || f.t >= 1) continue; f.t = Math.min(1, f.t + dt * 1.6); const e = f.t, s = f.s * (1 + 2.7 * Math.pow(e - 1, 3) + 1.7 * Math.pow(e - 1, 2)); _m.compose(_p.set(f.x, f.y, f.z), _q.setFromEuler(_e.set(.15, f.r, .1)), _s.setScalar(s)); flowers.setMatrixAt(i, _m); ch = true; } if (ch) flowers.instanceMatrix.needsUpdate = true;
  const c = camera.position; for (let i = 0; i < NP; i++) { const k = i * 3; pp[k] += dt * (.6 + (i % 5) * .15); pp[k + 1] -= dt * (.25 + (i % 7) * .05); pp[k + 2] += dt * Math.sin(tG + i) * .4; for (const [a, q] of [[0, c.x], [1, c.y], [2, c.z]]) { const d = pp[k + a] - q; if (d > 20) pp[k + a] -= 40 * Math.ceil((d - 20) / 40); else if (d < -20) pp[k + a] += 40 * Math.ceil((-20 - d) / 40); } } pet.geometry.attributes.position.needsUpdate = true;
  const f = L.shc; if (!f || f.distanceToSquared(pl.p) > 500) { L.shc = (f || new V3()).copy(pl.p); const q = _p.set(-Math.sin(camS.yaw) * 60 + pl.p.x, pl.p.y, -Math.cos(camS.yaw) * 60 + pl.p.z); sunL.target.position.copy(q); sunL.position.copy(q).addScaledVector(L.sun3, 450); sunL.target.updateMatrixWorld(); renderer.shadowMap.needsUpdate = true; }
}
resize(); $('err').remove(); toTitle(); requestAnimationFrame(frame);
window.__g = { pl, camS, load, tick, draw, LEVELS, get L() { return L; }, get got() { return got; }, set mode(m) { mode = m; }, get mode() { return mode; }, info: renderer.info, keys, blocked, floorAt, setTitlePose };
