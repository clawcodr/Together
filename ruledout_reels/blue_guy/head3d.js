// The blue guy in 3D: an original head sculpted from distance fields (no photo, no real person), rendered by Chromium.
// node head3d.js <params.json> <outDir>   params: [{o:mouth open 0..1, w:mouth wide -1..1, b:blink 0..1, r:brow raise 0..1, y:yaw, p:pitch, t:tilt}, ...]
const fs=require('fs');const {chromium}=require('playwright');
const [,,PJ,OUT,WW='600',HH='920']=process.argv;const W=+WW,H=+HH;
const FS=`#version 300 es
precision highp float;out vec4 O;uniform vec2 R;uniform float uo,uw,ub,ur,uy,up,ut;
float smin(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
float smax(float a,float b,float k){return -smin(-a,-b,k);}
float sp(vec3 p,float r){return length(p)-r;}
float el(vec3 p,vec3 r){float k0=length(p/r),k1=length(p/(r*r));return k0*(k0-1.)/k1;}
float cap(vec3 p,vec3 a,vec3 b,float r){vec3 q=p-a,d=b-a;return length(q-d*clamp(dot(q,d)/dot(d,d),0.,1.))-r;}
float rb(vec3 p,vec3 b,float r){vec3 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r;}
float h1(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
// Head space from world space: the neck bends, so the head turns and the base stays.
vec3 hs(vec3 p){float k=smoothstep(-2.6,-.7,p.y);p.x-=ut*.55*k;p.y+=.1;p.xz=rot(uy*k)*p.xz;vec3 q=p-vec3(0,-.6,0);q.yz=rot(up*k)*q.yz;q.xy=rot(ut*k)*q.xy;return q+vec3(0,.6,0);}
vec3 jaw(vec3 p){vec3 q=p-vec3(0,-.08,-.1);q.yz=rot(-uo*.2)*q.yz;q.y+=uo*.05;return q+vec3(0,-.08,-.1);}
// x: distance, y: material (0 skin, 1 hair, 2 eye white, 3 brow, 4 mouth, 5 teeth, 6 lip, 7 tongue)
vec2 U(vec2 a,vec2 b){return a.x<b.x?a:b;}
vec2 map(vec3 w){
 vec3 p=hs(w);vec3 a=vec3(abs(p.x),p.yz);vec3 j=jaw(p);vec3 ja=vec3(abs(j.x),j.yz);
 float d=rb(p-vec3(0,.33,-.08),vec3(.57,.52,.6),.4);
 d=smin(d,el(p-vec3(0,-.12,.12),vec3(.53,.6,.52)),.25);
 float jw=rb(j-vec3(0,-.62,.12),vec3(.5-.12*smoothstep(-.6,-1.,j.y),.33,.44),.17);
 jw=smin(jw,rb(ja-vec3(.4,-.5,-.12),vec3(.13,.17,.24),.11),.16);
 jw=smin(jw,rb(ja-vec3(.12,-.86,.5),vec3(.17,.12,.13),.1),.14);
 jw=smax(jw,-(cap(j,vec3(0,-.8,.7),vec3(0,-.95,.68),.028)),.06);
 d=smin(d,jw,.2);
 d=smin(d,el(a-vec3(.38,-.03,.42),vec3(.19,.12,.17)),.16);
 d=smax(d,-el(a-vec3(.6,-.42,.42),vec3(.17,.3,.24)),.24);
 float br=ur*.05;
 d=smin(d,cap(a,vec3(.07,.27+br,.6),vec3(.42,.31+br,.46),.085),.12);
 d=smax(d,-el(a-vec3(.245,.12,.68),vec3(.17,.12,.17)),.12);
 float nb=cap(p,vec3(0,.24,.58),vec3(0,-.17,.82),.062);nb=smin(nb,sp(p-vec3(0,-.19,.83),.088),.08);nb=smin(nb,el(a-vec3(.1,-.21,.7),vec3(.06,.055,.09)),.07);
 nb=smax(nb,-sp(a-vec3(.05,-.275,.79),.028),.03);
 d=smin(d,nb,.1);
 d=smax(d,-cap(p,vec3(0,-.3,.76),vec3(0,-.38,.74),.022),.05);
 d=smin(d,el(p-vec3(0,-.48-.05*uo,.42),vec3(.3,.23,.27)),.12);
 // Ears.
 vec3 e=a-vec3(.6,.02,-.1);e.xz=rot(.45)*e.xz;float ea=el(e,vec3(.055,.2,.13));ea=smax(ea,-el(e-vec3(.05,.01,.03),vec3(.045,.13,.075)),.04);d=smin(d,ea,.05);
 // The neck, far too long, with its cords.
 float n=length((w.xz-vec2(ut*.5*smoothstep(-2.6,-.7,w.y),-.12))*vec2(1.,1.08))-(.4+.035*smoothstep(-1.6,-3.2,w.y));n=max(n,w.y+.5);
 vec3 wa=vec3(abs(w.x-ut*.5*smoothstep(-2.6,-.7,w.y)),w.yz);
 n=smin(n,cap(wa,vec3(.33,-.8,.02),vec3(.1,-3.6,.3),.075),.13);n=smin(n,el(w-vec3(ut*.3,-1.72,.27),vec3(.09,.14,.1)),.12);
 d=smin(d,n,.13);
 vec2 r=vec2(d,0.);
 // Mouth: hole, teeth, tongue, lips.
 float mw=.2+.045*uw-.03*uo;float my=-.455-.085*uo;float mh=.012+.125*uo;
 float hole=el(p-vec3(0,my,.66),vec3(mw,mh,.26));
 if(-hole>r.x-.0)r=vec2(max(r.x,-hole),4.);else r.x=smax(r.x,-hole,.015);
 if(uo>.05){float tu=max(rb(p-vec3(0,my+mh*.78,.6-.5*p.x*p.x),vec3(mw*.9,.045+.02*uo,.05),.02),el(p-vec3(0,my,.62),vec3(mw*.99,mh*1.02,.3)));r=U(r,vec2(tu,5.));
  float tg=max(el(p-vec3(0,my-mh*.85,.5),vec3(mw*.62,.05,.17)),el(p-vec3(0,my,.6),vec3(mw*.95,mh*.96,.3)));r=U(r,vec2(tg,7.));}
 float cx=clamp(p.x/mw,-1.,1.),q=1.-cx*cx;
 float zl=.685-.075*cx*cx;
 float ul=length(vec2(p.y-(my+mh*sqrt(q)+.018),(p.z-zl)*.8))-(.03*sqrt(q)-.002);ul=max(ul,abs(p.x)-mw-.02);
 float ll=length(vec2(p.y-(my-mh*sqrt(q)-.026),(p.z-zl+.005)*.75))-(.042*sqrt(q)-.002);ll=max(ll,abs(p.x)-mw-.02);
 float lp=min(ul,ll);if(lp<r.x+.012)r.y=6.;r.x=smin(r.x,lp,.035);
 // Eyes and their heavy lids.
 vec3 ec=a-vec3(.245,.115,.475);float ey=sp(ec,.128);r=U(r,vec2(ey,2.));
 float lid=abs(sp(ec,.142))-.008;float cut=.035-ub*.13+ur*.03;lid=max(lid,-(ec.y-cut+ec.x*.12));float l2=max(abs(sp(ec,.14))-.008,ec.y+.062-ub*.03);
 float L=min(lid,l2);r=vec2(smin(r.x,L,.02),L<r.x?0.:r.y);
 // Eyebrows.
 float eb=cap(a,vec3(.09,.35+br*1.6,.665),vec3(.3,.34+br,.6),.036);eb=smin(eb,cap(a,vec3(.3,.34+br,.6),vec3(.44,.265+br*.6,.46),.022),.03);eb+=.0035*sin(a.x*260.+a.y*190.);r=U(r,vec2(eb,3.));
 // Flat-top hair: a slab of spikes.
 vec3 hp=p-vec3(0,1.02,-.08);float gx=.17;vec2 id=floor(hp.xz/gx+.5);vec2 f=(hp.xz/gx-id);float hh=.3+.12*h1(id+3.);
 float lean=.25;float sl=rb(hp-vec3(0,-.12,0),vec3(.56,.3,.57),.14);
 float sk=1e3;for(int ix=-1;ix<=1;ix++)for(int iz=-1;iz<=1;iz++){vec2 c=id+vec2(ix,iz);if(abs(c.x)>3.||abs(c.y)>3.)continue;float hx=.3+.13*h1(c+3.);vec3 b0=vec3(c*gx,0.).xzy;vec3 tp=b0+vec3((h1(c+9.)-.5)*.1+c.x*.018,hx,(h1(c+5.)-.5)*.1+.05);
  vec3 dq=tp-b0;float hv=clamp(dot(hp-b0,dq)/dot(dq,dq),0.,1.);sk=min(sk,(length(hp-b0-dq*hv)-mix(.125,.012,hv))*.8);}
 float hr=smin(sl,sk,.05);hr+=.006*sin(p.x*95.+sin(p.y*9.)*2.)*smoothstep(.55,.8,p.y);hr=max(hr,-(p.y-.6-.1*smoothstep(.35,.0,a.x)*step(0.,p.z)+.28*smoothstep(.35,-.1,p.z)+.02*sin(p.x*60.)));
 r=U(r,vec2(hr,1.));
 r.x*=.82;return r;}
vec3 nrm(vec3 p){vec2 e=vec2(.0014,0);return normalize(vec3(map(p+e.xyy).x-map(p-e.xyy).x,map(p+e.yxy).x-map(p-e.yxy).x,map(p+e.yyx).x-map(p-e.yyx).x));}
float sh(vec3 p,vec3 l){float r=1.,t=.03;for(int i=0;i<22;i++){float h=map(p+l*t).x;r=min(r,9.*h/t);t+=clamp(h,.025,.16);if(r<.01||t>2.2)break;}return clamp(r,0.,1.);}
float ao(vec3 p,vec3 n){float o=0.,s=1.;for(int i=1;i<5;i++){float h=.045*float(i);o+=(h-map(p+n*h).x)*s;s*=.72;}return clamp(1.-2.4*o,0.,1.);}
void main(){vec4 acc=vec4(0);for(int s=0;s<2;s++){vec2 of=s==0?vec2(.25,.25):vec2(.75,.75);
 vec2 u=(gl_FragCoord.xy-.5+of-vec2(.5*R.x,R.y-.1*R.x))/R.x*1.72;vec3 ro=vec3(0,.05,6.2),rd=normalize(vec3(u.x,u.y,-4.6));rd.xy*=1.;
 float t=4.4;vec2 h=vec2(1);bool hit=false;for(int i=0;i<110;i++){h=map(ro+rd*t);if(h.x<.0009*t){hit=true;break;}t+=h.x;if(t>8.4)break;}
 if(!hit)continue;vec3 p=ro+rd*t,n=nrm(p),q=hs(p),v=-rd;float m=h.y;
 vec3 l1=normalize(vec3(.75,.75,.85)),l2=normalize(vec3(-.9,.15,.35)),l3=normalize(vec3(.2,.5,-1.));
 vec3 c=vec3(.012,.055,.8);float gl=42.,ks=.55;
 float pores=ns(q.xy*70.)*.5+ns(q.xy*150.)*.5;
 if(m<.5){c=mix(c,vec3(.008,.035,.5),.4*pores);float jy=jaw(q).y;float bd=smoothstep(-.28,-.5,jy)*smoothstep(-1.15,-.95,jy)*smoothstep(-.15,.2,q.z);bd=max(bd,smoothstep(.1,.02,abs(q.y+.335))*smoothstep(.27,.17,abs(q.x))*step(.4,q.z)*.8);bd*=smoothstep(.02,.12,length(vec2(q.x*.5,q.y+.46))-.03);
  c=mix(c,vec3(.003,.006,.07),bd*(.62+.38*ns(q.xy*110.)));c=mix(c,vec3(.05,.1,.95),.35*smoothstep(.2,.0,length(vec2(abs(q.x)-.38,q.y+.03))));ks*=1.-.6*bd;}
 else if(m<1.5){float st=.5+.5*sin(q.x*120.+q.z*40.);c=mix(vec3(.008,.015,.2),vec3(.03,.07,.5),st*smoothstep(.8,1.4,q.y));gl=24.;ks=.5;}
 else if(m<2.5){vec3 e=vec3(abs(q.x)-.245,q.y-.115,q.z-.475);vec2 g=vec2((q.x>0.?e.x:-e.x)-.012+uy*.12,e.y+.008+up*.1);float r=length(g);c=vec3(.86,.9,1.);c=mix(c,vec3(.05,.25,.75),smoothstep(.058,.052,r));c=mix(c,vec3(.0),smoothstep(.03,.025,r));c*=mix(.45,1.,smoothstep(.06,-.03,e.y));gl=220.;ks=1.6;}
 else if(m<3.5){c=vec3(.008,.015,.16);ks=.15;}
 else if(m<4.5){c=vec3(.03,.0,.05);ks=.05;}
 else if(m<5.5){c=vec3(.85,.88,.95);ks=.7;}
 else if(m<6.5){c=vec3(.03,.05,.55);ks=.8;gl=60.;}
 else{c=vec3(.42,.05,.28);ks=.6;}
 float A=ao(p,n),s1=sh(p+n*.01,l1);float d1=max(dot(n,l1),0.)*s1,d2=max(dot(n,l2),0.),d3=max(dot(n,l3),0.);
 float fr=pow(1.-max(dot(n,v),0.),3.2);
 vec3 col=c*(d1*2.1+d2*vec3(.35,.4,.75)+.26*A*(.6+.4*n.y)+.05);
 if(m<.5||m>5.9&&m<6.5)col+=vec3(.0,.04,.36)*pow(1.-abs(dot(n,l1)),2.)*.35*A;
 vec3 hf=normalize(l1+v);col+=ks*pow(max(dot(n,hf),0.),gl)*s1*vec3(.75,.85,1.);hf=normalize(l2+v);col+=ks*.35*pow(max(dot(n,hf),0.),gl*.5)*vec3(.4,.6,1.);
 if(m<2.)col+=fr*vec3(.04,.26,1.)*(.25+.75*max(n.x*.6+.4,0.))*.8*A;
 col*=mix(.45,1.,A);if(m>3.5&&m<7.5&&(m<5.9||m>6.5))col*=smoothstep(.36,.6,q.z)*.9+.06;
 col=col*(2.51*col+.03)/(col*(2.43*col+.59)+.14);acc+=vec4(pow(clamp(col,0.,1.),vec3(1./2.1)),1.);}
 O=acc.a>0.?vec4(acc.rgb/2.,acc.a/2.):vec4(0);}`;
(async()=>{const P=JSON.parse(fs.readFileSync(PJ));fs.mkdirSync(OUT,{recursive:true});
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const pg=await b.newPage();pg.setDefaultTimeout(600000);
await pg.setContent('<canvas id=c></canvas>');const err=await pg.evaluate(([FS,W,H])=>{const c=document.getElementById('c');c.width=W;c.height=H;const g=window.g=c.getContext('webgl2',{premultipliedAlpha:true,preserveDrawingBuffer:true,alpha:true});
 const sh=(t,s)=>{const x=g.createShader(t);g.shaderSource(x,s);g.compileShader(x);return x;};const pr=window.pr=g.createProgram();const f=sh(g.FRAGMENT_SHADER,FS);g.attachShader(pr,sh(g.VERTEX_SHADER,'#version 300 es\nvoid main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);gl_Position=vec4(p,0,1);}'));g.attachShader(pr,f);g.linkProgram(pr);if(!g.getProgramParameter(pr,g.LINK_STATUS))return g.getShaderInfoLog(f)||g.getProgramInfoLog(pr);g.useProgram(pr);g.viewport(0,0,W,H);g.uniform2f(g.getUniformLocation(pr,'R'),W,H);return '';},[FS,W,H]);
if(err){console.error(err);process.exit(1);}const T=Date.now();
const every=+(process.env.STEP||1),off=+(process.env.OFF||0);
for(let i=off;i<P.length;i+=every){const f=`${OUT}/${String(i).padStart(4,'0')}.png`;if(fs.existsSync(f))continue;const d=await pg.evaluate(s=>{const u=(n,v)=>g.uniform1f(g.getUniformLocation(pr,n),v||0);u('uo',s.o);u('uw',s.w);u('ub',s.b);u('ur',s.r);u('uy',s.y);u('up',s.p);u('ut',s.t);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT);g.drawArrays(g.TRIANGLES,0,3);return document.getElementById('c').toDataURL('image/png');},P[i]);
 fs.writeFileSync(f,Buffer.from(d.split(',')[1],'base64'));if(i%30===off)console.log(i,((Date.now()-T)/1000).toFixed(0)+'s');}
console.log('done',((Date.now()-T)/1000).toFixed(1)+'s');await b.close();})();
