// BRC Creative 02 · base de 7 s. Denso, espacial, claroscuro. Todo depende SOLO de t (determinista).
// Capas: nube (toro + cúpula + polvo interior) en puntos, fibras de luz largas con pulsos que viajan,
// geometría sagrada en 3D (cubo + merkaba + círculos en vértices + órbitas), esquirlas con numeración,
// polvo bokeh cercano. Posproceso: bloom en 2 escalas, haces volumétricos (rayos radiales desde el núcleo),
// curva de contraste, viñeta y grano. Todo respira con el bombo y con la envolvente del audio.
(function () {
  var C = __CFG__, W = 1080, H = 1920;
  var cv = document.getElementById("cv"), gl = cv.getContext("webgl", { preserveDrawingBuffer: true, antialias: true, alpha: false });
  var lab = document.getElementById("lab"), lx = lab.getContext("2d");
  if (!gl) return;
  function eio(x) { x = Math.max(0, Math.min(1, x)); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; }
  function kickEnv(t) { var e = 0; for (var i = 0; i < C.kicks.length; i++) { var d = t - C.kicks[i]; if (d >= 0 && d < 0.6) e = Math.max(e, Math.exp(-d * 7)); } return e; }
  function hitEnv(t) { var e = 0; for (var i = 0; i < C.hits.length; i++) { var d = t - C.hits[i]; if (d >= 0 && d < 1.2) e = Math.max(e, Math.exp(-d * 4)); } return e; }
  function envAt(t) { var f = Math.max(0, Math.min(C.env.length - 1, Math.round(t * 60))); return C.env[f]; }
  function sh(type, src) { var o = gl.createShader(type); gl.shaderSource(o, src); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) console.log("SHADER", gl.getShaderInfoLog(o)); return o; }
  function prog(vs, fs) { var p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs)); gl.linkProgram(p); return p; }
  function U(p, n) { return gl.getUniformLocation(p, n); }
  function rng(seed) { var s = seed >>> 0; return function () { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }
  function buf(data) { var b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW); return b; }
  function attr(p, name, b, n) { var l = gl.getAttribLocation(p, name); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, n, gl.FLOAT, false, 0, 0); return l; }
  function persp(f, a, n, fa) { var t = 1 / Math.tan(f / 2); return [t / a, 0, 0, 0, 0, t, 0, 0, 0, 0, (fa + n) / (n - fa), -1, 0, 0, 2 * fa * n / (n - fa), 0]; }
  function mul(a, b) { var o = new Array(16); for (var c = 0; c < 4; c++) for (var r = 0; r < 4; r++) { var s = 0; for (var k = 0; k < 4; k++) s += a[k * 4 + r] * b[c * 4 + k]; o[c * 4 + r] = s; } return o; }
  function lookAt(e, c, u) {
    var z = [e[0] - c[0], e[1] - c[1], e[2] - c[2]], l = Math.hypot(z[0], z[1], z[2]); z = [z[0] / l, z[1] / l, z[2] / l];
    var x = [u[1] * z[2] - u[2] * z[1], u[2] * z[0] - u[0] * z[2], u[0] * z[1] - u[1] * z[0]]; l = Math.hypot(x[0], x[1], x[2]); x = [x[0] / l, x[1] / l, x[2] / l];
    var y = [z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0]];
    return [x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -(x[0] * e[0] + x[1] * e[1] + x[2] * e[2]), -(y[0] * e[0] + y[1] * e[1] + y[2] * e[2]), -(z[0] * e[0] + z[1] * e[1] + z[2] * e[2]), 1];
  }
  function xf(M, p) { var x = p[0], y = p[1], z = p[2]; return [M[0] * x + M[4] * y + M[8] * z + M[12], M[1] * x + M[5] * y + M[9] * z + M[13], M[2] * x + M[6] * y + M[10] * z + M[14], M[3] * x + M[7] * y + M[11] * z + M[15]]; }

  var HEAD = "precision highp float; uniform mat4 M; uniform float t, kick, env, beam, hit;\n" +
    "vec3 wob(vec3 p, float s){ return .12*vec3(sin(p.y*1.7+t*.6+s*20.),sin(p.z*1.5-t*.5+s*13.),sin(p.x*1.6+t*.4+s*7.)); }\n";

  // ------------------------------------------------------------ 1) nube de puntos: toro + cúpula + polvo
  var NC = C.cloud, R1 = rng(11), sc = new Float32Array(NC * 4);
  for (var i = 0; i < NC; i++) sc.set([R1(), R1(), R1(), R1()], i * 4);
  var bC = buf(sc);
  var pC = prog(HEAD + "attribute vec4 s; varying float va;\n" +
    "void main(){ float PI=3.14159265; vec3 p;\n" +
    " if(s.w<.58){ float u=2.*PI*s.x+t*(.18+.25*s.z), v=2.*PI*s.y, r=.04+.24*s.z*s.z*s.z+kick*.04; float RR=1.3+hit*.25;\n" +
    "   p=vec3((RR+r*cos(v))*cos(u), r*sin(v)*.75, (RR+r*cos(v))*sin(u)); }\n" +
    " else if(s.w<.84){ float z=s.y, q=sqrt(1.-z*z), a=2.*PI*s.x+t*.1; float rr=.92+.18*s.z+kick*.06; p=vec3(cos(a)*q, z*.85, sin(a)*q)*rr; }\n" +
    " else { float z=2.*s.y-1., q=sqrt(1.-z*z), a=2.*PI*s.x-t*.2; p=vec3(cos(a)*q,z,sin(a)*q)*pow(s.z,.5)*.85; }\n" +
    " p+=wob(p,s.x)*.6; vec4 c=M*vec4(p,1.); gl_Position=c; float d=max(c.w,.2);\n" +
    " gl_PointSize=clamp(9./d,1.,3.5); va=(.9+1.3*s.z)*(s.w<.58?1.:(s.w<.84?.45:.25))*(1.+kick*1.0+hit*1.5)*clamp(5./d,.3,1.8); }",
    "precision mediump float; varying float va; void main(){ vec2 q=gl_PointCoord-.5; float m=1.-smoothstep(.2,.5,length(q)); gl_FragColor=vec4(vec3(va*m),1.); }");

  // ------------------------------------------------------------ 2) fibras largas + pulsos de luz
  var NF = C.fibers, R2 = rng(23), sf = new Float32Array(NF * 2 * 4), ef = new Float32Array(NF * 2);
  for (var i = 0; i < NF; i++) { var a = R2(), b = R2(), c = R2(), d = R2(); for (var k = 0; k < 2; k++) { sf.set([a, b, c, d], (i * 2 + k) * 4); ef[i * 2 + k] = k; } }
  var bF = buf(sf), bFe = buf(ef);
  var pF = prog(HEAD + "attribute vec4 s; attribute float e; uniform float pulse, gain; varying float va;\n" +
    "vec3 F(float k){ float PI=3.14159265; float z=mix(-.35,1.,s.y), q=sqrt(max(0.,1.-z*z)), a=2.*PI*s.x;\n" +
    " vec3 d=vec3(cos(a)*q, z, sin(a)*q); vec3 base=d*(.95+.15*s.z);\n" +
    " vec3 dir=normalize(d+vec3(0.,.55,0.)+vec3(sin(t*.3+s.z*9.),0.,cos(t*.27+s.w*9.))*.12);\n" +
    " float bm=step(s.w,.3)*beam; dir=normalize(mix(dir,vec3(0.,1.,0.)+d*.08,bm));\n" +
    " float len=(1.2+pow(s.z,2.2)*8.)*(1.+bm*.8)*(1.+hit*.3); vec3 p=base+dir*len*k;\n" +
    " p+=wob(p,s.y)*k*k*(1.+len*.15); return p; }\n" +
    "void main(){ float k=e; if(pulse>.5){ float ph=fract(s.w*7.+t*(.25+.45*s.z)); k=clamp(ph+e*.06,0.,1.); }\n" +
    " vec4 c=M*vec4(F(k),1.); gl_Position=c; float d=max(c.w,.2);\n" +
    " float hero=s.x*97.-floor(s.x*97.)>.985?4.:1.;\n" +
    " va=gain*(pulse>.5?.11:(.010*(1.-e*.7)))*hero*(1.+kick*1.1+hit*1.6+step(s.w,.3)*beam*.35)*clamp(6./d,.2,1.6); }",
    "precision mediump float; varying float va; void main(){ gl_FragColor=vec4(vec3(va),1.); }");

  // ------------------------------------------------------------ 3) geometría sagrada (CPU, líneas)
  // cubo con la diagonal en vertical (visto desde arriba = hexágono), merkaba (2 tetraedros), círculos en vértices, órbitas.
  function rotDiag(p) { // gira (1,1,1) hacia (0,1,0)
    var ax = [1 / Math.SQRT2, 0, -1 / Math.SQRT2], an = Math.acos(1 / Math.sqrt(3)), c = Math.cos(an), s = Math.sin(an), d = ax[0] * p[0] + ax[1] * p[1] + ax[2] * p[2];
    var cr = [ax[1] * p[2] - ax[2] * p[1], ax[2] * p[0] - ax[0] * p[2], ax[0] * p[1] - ax[1] * p[0]];
    return [p[0] * c + cr[0] * s + ax[0] * d * (1 - c), p[1] * c + cr[1] * s + ax[1] * d * (1 - c), p[2] * c + cr[2] * s + ax[2] * d * (1 - c)];
  }
  var CV = []; for (var i = 0; i < 8; i++) CV.push(rotDiag([i & 1 ? 1 : -1, i & 2 ? 1 : -1, i & 4 ? 1 : -1]));
  var CE = []; for (var i = 0; i < 8; i++) for (var j = i + 1; j < 8; j++) { var x = i ^ j; if ((x & (x - 1)) === 0) CE.push([i, j]); }
  var par = function (i) { return ((i & 1) + ((i >> 1) & 1) + ((i >> 2) & 1)) % 2; }, TA = [], TB = [];
  for (var i = 0; i < 8; i++) (par(i) ? TA : TB).push(i);
  var ME = []; [TA, TB].forEach(function (T) { for (var a = 0; a < 4; a++) for (var b = a + 1; b < 4; b++) ME.push([T[a], T[b]]); });
  var R3 = rng(5), VC = CV.map(function () { return [R3() * 6.28, R3() * 6.28, 0.22 + R3() * 0.2]; });
  function circle(out, cen, rad, ax, ay, n) {
    for (var s = 0; s < n; s++) for (var h = 0; h < 2; h++) {
      var an = (s + h) / n * 6.2832, x = Math.cos(an) * rad, y = Math.sin(an) * rad, z = 0;
      var y2 = y * Math.cos(ax) - z * Math.sin(ax), z2 = y * Math.sin(ax) + z * Math.cos(ax);
      var x3 = x * Math.cos(ay) + z2 * Math.sin(ay), z3 = -x * Math.sin(ay) + z2 * Math.cos(ay);
      out.push(cen[0] + x3, cen[1] + y2, cen[2] + z3);
    }
  }
  function geo(t, P) {
    var ry = t * P.gspin, rx = 0.15 * Math.sin(t * 0.4), S = P.gsize * (1 + 0.04 * kickEnv(t));
    function T(p) { var x = p[0] * Math.cos(ry) + p[2] * Math.sin(ry), z = -p[0] * Math.sin(ry) + p[2] * Math.cos(ry), y = p[1];
      var y2 = y * Math.cos(rx) - z * Math.sin(rx), z2 = y * Math.sin(rx) + z * Math.cos(rx); return [x * S, y2 * S, z2 * S]; }
    var V = CV.map(T), out = [];
    CE.forEach(function (e) { out.push.apply(out, V[e[0]]); out.push.apply(out, V[e[1]]); });
    ME.forEach(function (e) { out.push.apply(out, V[e[0]]); out.push.apply(out, V[e[1]]); });
    // líneas del centro a los vértices superiores e inferiores (radios del hexágono)
    out.push(0, S * 1.732, 0, 0, -S * 1.732, 0);
    V.forEach(function (v, i) { circle(out, v, VC[i][2] * S, VC[i][0] + t * .3, VC[i][1], 40); });
    circle(out, [0, 0, 0], S * 1.732, Math.PI / 2, 0, 160);                   // gran círculo horizontal
    circle(out, [0, 0, 0], S * 1.732, 0, ry, 160);                            // meridiano que gira con la figura
    circle(out, [0, 0, 0], S * 2.45, Math.PI / 2 + 0.25, t * 0.05, 200);       // órbita exterior
    circle(out, [0, S * 0.9, 0], S * 0.6, Math.PI / 2, 0, 80);                 // anillos interiores
    circle(out, [0, -S * 0.9, 0], S * 0.6, Math.PI / 2, 0, 80);
    for (var k = 0; k < 4; k++) circle(out, [Math.cos(k * 1.57 + ry) * S * 1.9, (k % 2 ? .6 : -.4) * S, Math.sin(k * 1.57 + ry) * S * 1.9], S * (.35 + .1 * k), 1.2 + k, k, 48);
    return { v: new Float32Array(out), V: V };
  }
  var pL = prog(HEAD + "attribute vec3 p; uniform float ps; varying float vd; void main(){ vec4 c=M*vec4(p,1.); gl_Position=c; vd=c.w; gl_PointSize=ps; }",
    "precision mediump float; uniform float al; varying float vd; void main(){ gl_FragColor=vec4(vec3(al*clamp(7./vd,.25,1.3)),1.); }");
  var bG = gl.createBuffer();

  // ------------------------------------------------------------ 4) esquirlas (tetraedros) con número
  var NS = C.shards, R4 = rng(77), SH = [];
  for (var i = 0; i < NS; i++) var sa_ = R4() * 6.283, sr_ = 3.2 + R4() * 8; SH.push({ p: [Math.cos(sa_) * sr_, 0.6 + R4() * 7, Math.sin(sa_) * sr_], s: 0.03 + Math.pow(R4(), 3) * 0.13, a: R4() * 6, b: R4() * 6, v: 0.1 + R4() * 0.3, id: 114980 + Math.floor(R4() * 260), lab: R4() < .45 });
  var TET = [[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]], TF = [[0, 1, 2], [0, 3, 1], [0, 2, 3], [1, 3, 2]];
  var pS = prog(HEAD + "attribute vec3 p; attribute float l; varying float vl; void main(){ gl_Position=M*vec4(p,1.); vl=l; }",
    "precision mediump float; uniform float al; varying float vl; void main(){ gl_FragColor=vec4(vec3(al*vl),1.); }");
  var bSp = gl.createBuffer(), bSl = gl.createBuffer();
  function shards(t) {
    var P = [], Lm = [];
    SH.forEach(function (o) {
      var y = o.p[1] + ((t * o.v) % 9), yy = 0.8 + ((y - 0.8) % 8.5), ca = Math.cos(o.a + t * o.v * 2), sa = Math.sin(o.a + t * o.v * 2), cb = Math.cos(o.b + t), sb = Math.sin(o.b + t);
      var V = TET.map(function (v) { var x = v[0] * ca - v[2] * sa, z = v[0] * sa + v[2] * ca, y2 = v[1] * cb - z * sb, z2 = v[1] * sb + z * cb; return [o.p[0] + x * o.s, yy + y2 * o.s, o.p[2] + z2 * o.s]; });
      o.cur = [o.p[0], yy, o.p[2]];
      TF.forEach(function (f, k) { var lum = 0.35 + 0.65 * ((k * 37 % 4) / 3); f.forEach(function (ix) { P.push.apply(P, V[ix]); Lm.push(lum); }); });
    });
    return { p: new Float32Array(P), l: new Float32Array(Lm) };
  }

  // ------------------------------------------------------------ 5) bokeh: polvo cercano desenfocado
  var NB = C.bokeh, R5 = rng(31), bk = new Float32Array(NB * 3);
  for (var i = 0; i < NB; i++) { var u = R5() * 2 - 1, th = R5() * 6.283, rr = 2.5 + R5() * 22, q = Math.sqrt(1 - u * u); bk.set([Math.cos(th) * q * rr, u * rr * .8 + 2, Math.sin(th) * q * rr], i * 3); }
  var bB = buf(bk);
  var pB = prog(HEAD + "attribute vec3 p; varying float va; void main(){ vec3 q=p+vec3(0.,mod(t*.25+p.x*.1,3.)-1.5,0.)*.3; vec4 c=M*vec4(q,1.); gl_Position=c; float d=max(c.w,.3);\n" +
    " gl_PointSize=clamp(2.+90./(d*d),2.,46.); va=clamp(.9/(gl_PointSize*.35),.015,.5)*(1.+kick*.8); }",
    "precision mediump float; varying float va; void main(){ float r=length(gl_PointCoord-.5); float m=smoothstep(.5,.38,r)*(.6+.4*smoothstep(.2,.45,r)); gl_FragColor=vec4(vec3(va*m),1.); }");

  // ------------------------------------------------------------ posproceso
  function fbo(w, h) { var tx = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tx); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
    [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER].forEach(function (p) { gl.texParameteri(gl.TEXTURE_2D, p, gl.LINEAR); });
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    var f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tx, 0); return { f: f, t: tx, w: w, h: h }; }
  var FA = fbo(W, H), F4a = fbo(W / 4, H / 4), F4b = fbo(W / 4, H / 4), F8a = fbo(W / 8, H / 8), F8b = fbo(W / 8, H / 8), FR = fbo(W / 2, H / 2);
  var QV = "attribute vec2 p; varying vec2 uv; void main(){ uv=p*.5+.5; gl_Position=vec4(p,0.,1.); }";
  var pBl = prog(QV, "precision mediump float; varying vec2 uv; uniform sampler2D tx; uniform vec2 d; void main(){ vec3 c=texture2D(tx,uv).rgb*.227;" +
    "c+=(texture2D(tx,uv+d*1.38).rgb+texture2D(tx,uv-d*1.38).rgb)*.316; c+=(texture2D(tx,uv+d*3.23).rgb+texture2D(tx,uv-d*3.23).rgb)*.07; gl_FragColor=vec4(c,1.); }");
  var pRay = prog(QV, "precision mediump float; varying vec2 uv; uniform sampler2D tx; uniform vec2 lp; uniform float dens;" +
    "void main(){ vec2 dt=(uv-lp)*dens/48.; vec2 q=uv; float il=1.; vec3 c=vec3(0.); for(int i=0;i<48;i++){ q-=dt; vec3 s=texture2D(tx,q).rgb; s=max(s-.06,0.); c+=s*il; il*=.955; } gl_FragColor=vec4(c/14.,1.); }");
  var pCo = prog(QV, "precision mediump float; varying vec2 uv; uniform sampler2D a,b,c,r; uniform float t,b1,b2,ray,expo,flash,fade;" +
    "float hs(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233))+t*7.13)*43758.5453); }" +
    "void main(){ vec3 x=texture2D(a,uv).rgb*expo+texture2D(b,uv).rgb*b1+texture2D(c,uv).rgb*b2+texture2D(r,uv).rgb*ray;" +
    "x=1.-exp(-x*1.45); float l=dot(x,vec3(.333)); l=pow(l,1.25); vec2 q=uv-.5; q.x*=.5625; l*=1.-.8*smoothstep(.22,.78,length(q));" +
    "l+=(hs(gl_FragCoord.xy)-.5)*.06; l=mix(l,1.,flash); l*=fade; gl_FragColor=vec4(vec3(clamp(l,0.,1.)),1.); }");
  var bQ = buf(new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]));
  function quad(p) { var l = attr(p, "p", bQ, 2); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.disableVertexAttribArray(l); }
  function blur(p, src, dst, dx, dy) { gl.bindFramebuffer(gl.FRAMEBUFFER, dst.f); gl.viewport(0, 0, dst.w, dst.h); gl.bindTexture(gl.TEXTURE_2D, src.t); gl.uniform2f(U(p, "d"), dx, dy); quad(p); }

  // ------------------------------------------------------------ guion por compases (a -> b dentro del compás, corte entre compases)
  function params(t) {
    var n = C.seg.length, bar = Math.max(0, Math.min(n - 1, Math.floor(t / C.bar))), u = eio((t - bar * C.bar) / C.bar), S = C.seg[bar], o = {};
    for (var k in S.a) o[k] = S.a[k] + (S.b[k] - S.a[k]) * u; return o;
  }
  function common(p, M, t, P, k, h, e) { gl.uniformMatrix4fv(U(p, "M"), false, M); gl.uniform1f(U(p, "t"), t); gl.uniform1f(U(p, "kick"), k); gl.uniform1f(U(p, "hit"), h); gl.uniform1f(U(p, "env"), e); gl.uniform1f(U(p, "beam"), P.beam); }

  function renderAt(t) {
    var P = params(t); P.fade *= 1 - Math.max(0, Math.min(1, (t - (C.dur - 0.55)) / 0.55)); var k = kickEnv(t), h = hitEnv(t), e = envAt(t);
    var dist = P.dist * (1 - 0.035 * k), eye = [Math.sin(P.yaw) * Math.cos(P.pitch) * dist, Math.sin(P.pitch) * dist + P.ty, Math.cos(P.yaw) * Math.cos(P.pitch) * dist];
    var up = P.pitch > 1.2 ? [-Math.sin(P.yaw), 0, -Math.cos(P.yaw)] : [Math.sin(P.roll), Math.cos(P.roll), 0];
    var M = mul(persp(P.fov, W / H, 0.05, 150), lookAt(eye, [0, P.ty, 0], up));
    gl.bindFramebuffer(gl.FRAMEBUFFER, FA.f); gl.viewport(0, 0, W, H); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT);
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
    // bokeh lejano y cercano
    gl.useProgram(pB); common(pB, M, t, P, k, h, e); var lb = attr(pB, "p", bB, 3); gl.drawArrays(gl.POINTS, 0, NB); gl.disableVertexAttribArray(lb);
    // fibras + pulsos
    gl.useProgram(pF); common(pF, M, t, P, k, h, e); gl.uniform1f(U(pF, "gain"), P.fgain);
    var l1 = attr(pF, "s", bF, 4), l2 = attr(pF, "e", bFe, 1);
    gl.uniform1f(U(pF, "pulse"), 0); gl.drawArrays(gl.LINES, 0, NF * 2);
    gl.uniform1f(U(pF, "pulse"), 1); gl.drawArrays(gl.LINES, 0, Math.floor(NF * 0.35) * 2);
    gl.disableVertexAttribArray(l1); gl.disableVertexAttribArray(l2);
    // nube
    gl.useProgram(pC); common(pC, M, t, P, k, h, e); var l3 = attr(pC, "s", bC, 4); gl.drawArrays(gl.POINTS, 0, NC); gl.disableVertexAttribArray(l3);
    // geometría
    var G = geo(t, P); gl.useProgram(pL); common(pL, M, t, P, k, h, e);
    gl.bindBuffer(gl.ARRAY_BUFFER, bG); gl.bufferData(gl.ARRAY_BUFFER, G.v, gl.DYNAMIC_DRAW); var l4 = gl.getAttribLocation(pL, "p"); gl.enableVertexAttribArray(l4); gl.vertexAttribPointer(l4, 3, gl.FLOAT, false, 0, 0);
    gl.uniform1f(U(pL, "al"), P.geo * (0.9 + 0.6 * k + 0.8 * h)); gl.uniform1f(U(pL, "ps"), 1); gl.drawArrays(gl.LINES, 0, G.v.length / 3);
    var vp = new Float32Array([].concat.apply([], G.V)); gl.bufferData(gl.ARRAY_BUFFER, vp, gl.DYNAMIC_DRAW); gl.vertexAttribPointer(l4, 3, gl.FLOAT, false, 0, 0);
    gl.uniform1f(U(pL, "al"), P.geo * 1.2); gl.uniform1f(U(pL, "ps"), 7); gl.drawArrays(gl.POINTS, 0, 8); gl.disableVertexAttribArray(l4);
    // esquirlas
    var S = shards(t); gl.useProgram(pS); common(pS, M, t, P, k, h, e);
    gl.bindBuffer(gl.ARRAY_BUFFER, bSp); gl.bufferData(gl.ARRAY_BUFFER, S.p, gl.DYNAMIC_DRAW); var l5 = gl.getAttribLocation(pS, "p"); gl.enableVertexAttribArray(l5); gl.vertexAttribPointer(l5, 3, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, bSl); gl.bufferData(gl.ARRAY_BUFFER, S.l, gl.DYNAMIC_DRAW); var l6 = gl.getAttribLocation(pS, "l"); gl.enableVertexAttribArray(l6); gl.vertexAttribPointer(l6, 1, gl.FLOAT, false, 0, 0);
    gl.uniform1f(U(pS, "al"), P.shard * (0.9 + 0.6 * k)); gl.drawArrays(gl.TRIANGLES, 0, S.p.length / 3); gl.disableVertexAttribArray(l5); gl.disableVertexAttribArray(l6);
    gl.disable(gl.BLEND);
    // bloom 1/4 y 1/8
    gl.useProgram(pBl); gl.activeTexture(gl.TEXTURE0); gl.uniform1i(U(pBl, "tx"), 0);
    blur(pBl, FA, F4a, 2.2 / F4a.w, 0); blur(pBl, F4a, F4b, 0, 2.2 / F4a.h);
    blur(pBl, F4b, F8a, 3.0 / F8a.w, 0); blur(pBl, F8a, F8b, 0, 3.0 / F8a.h);
    // haces volumétricos desde el núcleo proyectado
    var cc = xf(M, [0, 0.15, 0]), lpx = cc[3] > 0 ? (cc[0] / cc[3]) * .5 + .5 : .5, lpy = cc[3] > 0 ? (cc[1] / cc[3]) * .5 + .5 : .5;
    gl.useProgram(pRay); gl.uniform1i(U(pRay, "tx"), 0); gl.bindFramebuffer(gl.FRAMEBUFFER, FR.f); gl.viewport(0, 0, FR.w, FR.h); gl.bindTexture(gl.TEXTURE_2D, F4b.t);
    gl.uniform2f(U(pRay, "lp"), lpx, lpy); gl.uniform1f(U(pRay, "dens"), 0.85); quad(pRay);
    // composición
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, W, H); gl.useProgram(pCo);
    [[FA, "a"], [F4b, "b"], [F8b, "c"], [FR, "r"]].forEach(function (x, i) { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, x[0].t); gl.uniform1i(U(pCo, x[1]), i); });
    var fl = 0; C.hits.forEach(function (f) { var d = t - f; if (d >= 0 && d < 0.3) fl = Math.max(fl, Math.exp(-d * 14)); });
    gl.uniform1f(U(pCo, "t"), t); gl.uniform1f(U(pCo, "expo"), P.expo * (0.5 + 0.5 * k + 0.35 * e));
    gl.uniform1f(U(pCo, "b1"), P.bloom * (0.35 + 0.45 * k)); gl.uniform1f(U(pCo, "b2"), P.bloom * (0.3 + 0.5 * k + 0.6 * h));
    gl.uniform1f(U(pCo, "ray"), P.rays * (0.25 + 0.55 * k + 0.8 * h)); gl.uniform1f(U(pCo, "flash"), fl * 0.6); gl.uniform1f(U(pCo, "fade"), P.fade);
    quad(pCo); gl.activeTexture(gl.TEXTURE0);
    // números de las esquirlas
    lx.clearRect(0, 0, W, H); lx.font = "400 19px JB, monospace"; lx.fillStyle = "rgba(255,255,255," + (0.55 * P.shard * P.fade) + ")";
    SH.forEach(function (o) { if (!o.lab || !o.cur) return; var c = xf(M, o.cur); if (c[3] < 0.3) return; var X = (c[0] / c[3] * .5 + .5) * W, Y = (1 - (c[1] / c[3] * .5 + .5)) * H;
      if (X < -50 || X > W + 50 || Y < -50 || Y > H + 50) return; lx.fillText(String(o.id + Math.floor(t * 3)), X + 14, Y + 22); });
  }
  window.addEventListener("hf-seek", function (ev) { renderAt(ev.detail.time); });
  if (window.__timelines && window.__timelines.main) window.__timelines.main.eventCallback("onUpdate", function () { renderAt(window.__timelines.main.time()); });
  renderAt(0);
})();
