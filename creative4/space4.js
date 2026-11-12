// BRC Creative 03 · tormenta solar a cámara lenta. Blanco y negro, denso, claroscuro. Solo depende de t.
// Capas (de fondo a frente): bokeh · fibras curvas · remolino de órbitas · nube-toro · chispas con estela ·
// explosiones de líneas en cada golpe · geometría sagrada nítida con abanicos y grandes arcos · esquirlas numeradas.
// Posproceso: bloom en 2 escalas, haces volumétricos, curva de contraste, viñeta y grano.
(function () {
  var C = __CFG__, W = 1080, H = 1920;
  var cv = document.getElementById("cv"), gl = cv.getContext("webgl", { preserveDrawingBuffer: true, antialias: true, alpha: false });
  var lab = document.getElementById("lab"), lx = lab.getContext("2d");
  if (!gl) return;
  function cl(x, a, b) { return Math.max(a, Math.min(b, x)); }
  function hitEnv(t, k) { var e = 0; C.hits.forEach(function (h) { var d = t - h; if (d >= 0 && d < 3) e = Math.max(e, Math.exp(-d * k)); }); return e; }
  function lastHit(t) { var lh = -99; C.hits.forEach(function (h) { if (t >= h) lh = h; }); return lh; }
  function prevHit(t) { var a = -99, b = -99; C.hits.forEach(function (h) { if (t >= h) { a = b; b = h; } }); return a; }
  function envAt(t) { return C.env[cl(Math.round(t * 60), 0, C.env.length - 1)]; }
  function sh(type, src) { var o = gl.createShader(type); gl.shaderSource(o, src); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) console.log("SHADER", gl.getShaderInfoLog(o)); return o; }
  function prog(vs, fs) { var p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs)); gl.linkProgram(p); return p; }
  function U(p, n) { return gl.getUniformLocation(p, n); }
  function rng(seed) { var s = seed >>> 0; return function () { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }
  function buf(data) { var b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW); return b; }
  function attr(p, name, b, n) { var l = gl.getAttribLocation(p, name); if (l < 0) return -1; gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, n, gl.FLOAT, false, 0, 0); return l; }
  function off() { for (var i = 0; i < 4; i++) gl.disableVertexAttribArray(i); }
  function persp(f, a, n, fa) { var t = 1 / Math.tan(f / 2); return [t / a, 0, 0, 0, 0, t, 0, 0, 0, 0, (fa + n) / (n - fa), -1, 0, 0, 2 * fa * n / (n - fa), 0]; }
  function mul(a, b) { var o = new Array(16); for (var c = 0; c < 4; c++) for (var r = 0; r < 4; r++) { var s = 0; for (var k = 0; k < 4; k++) s += a[k * 4 + r] * b[c * 4 + k]; o[c * 4 + r] = s; } return o; }
  function norm(v) { var l = Math.hypot(v[0], v[1], v[2]); return [v[0] / l, v[1] / l, v[2] / l]; }
  function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
  function lookAt(e, c, u) {
    var z = norm([e[0] - c[0], e[1] - c[1], e[2] - c[2]]), x = norm(cross(u, z)), y = cross(z, x);
    return [x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -(x[0] * e[0] + x[1] * e[1] + x[2] * e[2]), -(y[0] * e[0] + y[1] * e[1] + y[2] * e[2]), -(z[0] * e[0] + z[1] * e[1] + z[2] * e[2]), 1];
  }
  function xf(M, p) { var x = p[0], y = p[1], z = p[2]; return [M[0] * x + M[4] * y + M[8] * z + M[12], M[1] * x + M[5] * y + M[9] * z + M[13], M[2] * x + M[6] * y + M[10] * z + M[14], M[3] * x + M[7] * y + M[11] * z + M[15]]; }

  var HEAD = "precision highp float; uniform mat4 M; uniform float t, hit, env, beam, lh, gain;\n" +
    "const float PI=3.14159265;\n" +
    "vec3 wob(vec3 p, float s){ return vec3(sin(p.y*1.3+t*.35+s*20.),sin(p.z*1.1-t*.3+s*13.),sin(p.x*1.2+t*.25+s*7.)); }\n" +
    "vec3 sdir(float a, float b){ float z=2.*b-1., q=sqrt(max(0.,1.-z*z)); return vec3(cos(6.2832*a)*q, z, sin(6.2832*a)*q); }\n" +
    "float dfade(float w){ return clamp(7./max(w,.2),.15,1.5); }\n";
  var FS = "precision mediump float; varying float va; void main(){ gl_FragColor=vec4(vec3(va),1.); }";
  var FSP = "precision mediump float; varying float va; void main(){ float r=length(gl_PointCoord-.5); gl_FragColor=vec4(vec3(va*(1.-smoothstep(.25,.5,r))),1.); }";

  // segmentos de curva: por cada objeto, NSEG segmentos (2 vértices cada uno) con parámetro e en [0,1]
  function segBuffers(n, nseg, seed) {
    var R = rng(seed), s = new Float32Array(n * nseg * 2 * 4), e = new Float32Array(n * nseg * 2), i, k, h, o = 0;
    for (i = 0; i < n; i++) { var a = R(), b = R(), c = R(), d = R(); for (k = 0; k < nseg; k++) for (h = 0; h < 2; h++) { s.set([a, b, c, d], o * 4); e[o] = (k + h) / nseg; o++; } }
    return { s: buf(s), e: buf(e), n: n * nseg * 2 };
  }

  // ------------------------------------------------------------ 1) fibras curvas (bezier cuadrática, 6 segmentos)
  var FB = segBuffers(C.fibers, 6, 23);
  var pF = prog(HEAD + "attribute vec4 s; attribute float e; varying float va;\n" +
    "void main(){ vec3 d=sdir(s.x, mix(.25,1.,s.y)); vec3 b=d*(.9+.25*s.z);\n" +
    " vec3 up=vec3(0.,1.,0.); vec3 dir=normalize(d+up*(.35+.5*s.w)); float bm=step(s.w,.25)*beam; dir=normalize(mix(dir,up+d*.06,bm));\n" +
    " float len=(1.5+pow(s.z,2.)*9.)*(1.+hit*.35+bm*.6); vec3 side=normalize(cross(dir,vec3(s.w-.5,.3,s.x-.5)));\n" +
    " vec3 c1=b+dir*len*.5+side*len*(.25+.35*s.y)*(1.-bm); vec3 c2=b+dir*len+side*len*.1;\n" +
    " float k=e; vec3 p=mix(mix(b,c1,k),mix(c1,c2,k),k); p+=wob(p,s.y)*.10*k*len*.25;\n" +
    " vec4 cc=M*vec4(p,1.); gl_Position=cc; float hero=fract(s.x*97.)>.985?5.:1.;\n" +
    " va=gain*.012*hero*(1.-k*.75)*(1.+hit*.3+bm*.1+env*.4)*dfade(cc.w); }", FS);

  // ------------------------------------------------------------ 2) remolino de órbitas alrededor del núcleo (16 segmentos)
  var VB = segBuffers(C.vortex, 16, 41);
  var pV = prog(HEAD + "attribute vec4 s; attribute float e; varying float va;\n" +
    "void main(){ float r=.35+pow(s.x,1.6)*2.1, w=.55/(r*.8+.2), ph=s.y*6.2832+t*w*.6, al=.4+s.z*2.4; float a=ph+e*al;\n" +
    " vec3 p=vec3(cos(a)*r, (s.w-.5)*.18*r+.06*sin(a*3.+s.z*9.), sin(a)*r);\n" +
    " float tx=(s.w-.5)*.5, tz=(s.z-.5)*.35; p=vec3(p.x, p.y*cos(tx)-p.z*sin(tx), p.y*sin(tx)+p.z*cos(tx)); p=vec3(p.x*cos(tz)-p.y*sin(tz), p.x*sin(tz)+p.y*cos(tz), p.z);\n" +
    " p*=1.+hit*.18; vec4 cc=M*vec4(p,1.); gl_Position=cc; float tip=sin(e*PI);\n" +
    " va=gain*.032*tip*(.6+.8*s.z)*(1.+hit*.2+env*.3)*dfade(cc.w); }", FS);

  // ------------------------------------------------------------ 3) nube-toro de puntos (anillo brillante + cúpula + polvo)
  var NC = C.cloud, R1 = rng(11), sc = new Float32Array(NC * 4);
  for (var i = 0; i < NC; i++) sc.set([R1(), R1(), R1(), R1()], i * 4);
  var bC = buf(sc);
  var pC = prog(HEAD + "attribute vec4 s; varying float va;\n" +
    "void main(){ vec3 p; float br;\n" +
    " if(s.w<.55){ float u=6.2832*s.x+t*(.12+.2*s.z), v=6.2832*s.y, r=.03+.2*s.z*s.z*s.z; float RR=1.3+hit*.2;\n" +
    "   p=vec3((RR+r*cos(v))*cos(u), r*sin(v)*.7, (RR+r*cos(v))*sin(u)); br=.7; }\n" +
    " else if(s.w<.8){ vec3 d=sdir(s.x,mix(.5,1.,s.y)); p=d*(.95+.15*s.z); p.y*=.8; br=.35; }\n" +
    " else { vec3 d=sdir(s.x,s.y); p=d*(1.2+pow(s.z,.5)*2.6)*(1.+hit*.5); br=.55; }\n" +
    " p+=wob(p,s.x)*.04; vec4 cc=M*vec4(p,1.); gl_Position=cc; gl_PointSize=clamp(9./cc.w,1.,3.5);\n" +
    " va=gain*(.55+.8*s.z)*br*(1.+hit*.25+env*.4)*clamp(5./cc.w,.3,1.6); }", FSP);

  // ------------------------------------------------------------ 4) chispas: tormenta solar lenta (puntos + estela)
  var NS = C.sparks, R2 = rng(5), ss = new Float32Array(NS * 2 * 4), se = new Float32Array(NS * 2);
  for (var i = 0; i < NS; i++) { var a = R2(), b = R2(), c = R2(), d = R2(); for (var k = 0; k < 2; k++) { ss.set([a, b, c, d], (i * 2 + k) * 4); se[i * 2 + k] = k; } }
  var bS = buf(ss), bSe = buf(se);
  var SPK = HEAD + "attribute vec4 s; attribute float e; uniform float mode; varying float va;\n" +
    "vec3 P(float T){ float life=fract(s.w+T*(.035+.06*s.z)); vec3 d=sdir(s.x, mix(.15,1.,pow(s.y,.7)));\n" +
    " vec3 sw=vec3(-d.z,0.,d.x)*.35; float r=.9+pow(life,.75)*(5.+s.z*9.);\n" +
    " vec3 p=(d+sw*life)*r; p+=wob(p*.4,s.y)*.25*life; return p; }\n" +
    "void main(){ float T=t+hit*.35; vec3 h=P(T), tl=P(T-.18-.4*s.z); if(length(h-tl)>2.) tl=h;\n" +
    " float life=fract(s.w+T*(.035+.06*s.z)); vec4 cc=M*vec4(mix(h,tl,e),1.); gl_Position=cc;\n" +
    " float big=pow(fract(s.z*53.),5.); gl_PointSize=clamp((1.+big*11.+step(.9,fract(s.y*31.))*2.)*7./cc.w,1.,13.);\n" +
    " va=gain*(mode>.5?(.4+big*1.6):(.16*(1.-e)))*sin(life*PI)*(1.+hit*.3+env*.4)*dfade(cc.w); }";
  var pSl = prog(SPK, FS), pSp = prog(SPK, FSP);

  // ------------------------------------------------------------ 4b) proyecciones volcánicas en cada golpe (arcos con gravedad)
  var NE = C.erupt, R7 = rng(17), se2 = new Float32Array(NE * 2 * 4), ee2 = new Float32Array(NE * 2);
  for (var i = 0; i < NE; i++) { var a = R7(), b = R7(), c = R7(), d = R7(); for (var k = 0; k < 2; k++) { se2.set([a, b, c, d], (i * 2 + k) * 4); ee2[i * 2 + k] = k; } }
  var bE2 = buf(se2), bEe2 = buf(ee2);
  var ERU = HEAD + "attribute vec4 s; attribute float e; uniform float th, mode; varying float va;\n" +
    "vec3 E(float dt){ vec3 d=sdir(s.x, mix(.45,1.,pow(s.y,.6))); float sp=(.8+2.6*s.z*s.z)*(1.+fract(s.w*7.)*.6);\n" +
    " vec3 v=d*sp+vec3(-d.z,0.,d.x)*.25*(s.w-.5); vec3 p=d*1.05+v*dt+vec3(0.,-.32,0.)*dt*dt; p+=wob(p*.5,s.w)*.08*dt; return p; }\n" +
    "void main(){ float dt=t-th; float ok=step(0.,dt)*step(dt,4.2); dt=max(dt,0.); vec3 h=E(dt), tl=E(max(dt-.10-.25*s.z,0.));\n" +
    " vec4 cc=M*vec4(mix(h,tl,e),1.); gl_Position=cc; float big=pow(fract(s.z*71.),6.);\n" +
    " gl_PointSize=clamp((1.+big*10.)*7./cc.w,1.,12.); float f=exp(-dt*(.55+.5*s.y))*smoothstep(0.,.08,dt);\n" +
    " va=gain*ok*f*(mode>.5?(.35+big*1.6):(.18*(1.-e)))*dfade(cc.w); }";
  var pEl = prog(ERU, FS), pEp = prog(ERU, FSP);
  // polvo estelar fino por todo el espacio
  var NST = C.stars, R8 = rng(57), st = new Float32Array(NST * 4);
  for (var i = 0; i < NST; i++) { var u = R8() * 2 - 1, th = R8() * 6.283, rr = 1.5 + Math.pow(R8(), .6) * 16, q = Math.sqrt(1 - u * u); st.set([Math.cos(th) * q * rr, u * rr * .9 + 1, Math.sin(th) * q * rr, R8()], i * 4); }
  var bST = buf(st);
  var pST = prog(HEAD + "attribute vec4 p; varying float va; void main(){ vec3 q=p.xyz; float a=t*.02*(1.+p.w); q=vec3(q.x*cos(a)-q.z*sin(a), q.y+sin(t*.3+p.w*9.)*.05, q.x*sin(a)+q.z*cos(a));\n" +
    " vec4 c=M*vec4(q,1.); gl_Position=c; float big=pow(p.w,14.); gl_PointSize=clamp((1.+big*5.)*6./c.w,1.,6.); va=gain*(.25+.6*p.w+big*1.5)*(1.+hit*.2)*clamp(6./c.w,.25,1.2); }", FSP);

  // ------------------------------------------------------------ 5) explosiones de líneas en cada golpe
  var NX = C.burst, R3 = rng(9), sx = new Float32Array(NX * 2 * 4), ex = new Float32Array(NX * 2);
  for (var i = 0; i < NX; i++) { var a = R3(), b = R3(), c = R3(), d = R3(); for (var k = 0; k < 2; k++) { sx.set([a, b, c, d], (i * 2 + k) * 4); ex[i * 2 + k] = k; } }
  var bX = buf(sx), bXe = buf(ex);
  var pX = prog(HEAD + "attribute vec4 s; attribute float e; varying float va;\n" +
    "void main(){ float dt=max(0.,t-lh); float R=(1.-exp(-dt*(1.1+s.z)))*(3.+s.w*9.); vec3 d=sdir(s.x,s.y);\n" +
    " d=normalize(d+vec3(0.,.25,0.)); float a0=.5+R*(.25+.5*s.z), a1=.5+R*(.55+.45*s.z);\n" +
    " vec4 cc=M*vec4(d*mix(a0,a1,e),1.); gl_Position=cc; float f=exp(-dt*(.9+s.y*.6));\n" +
    " va=gain*.055*f*(1.-e*.6)*step(.0001,dt)*step(dt,3.5)*dfade(cc.w); }", FS);

  // ------------------------------------------------------------ 6) geometría sagrada (CPU)
  function rotDiag(p) { var ax = [1 / Math.SQRT2, 0, -1 / Math.SQRT2], an = Math.acos(1 / Math.sqrt(3)), c = Math.cos(an), s = Math.sin(an), d = ax[0] * p[0] + ax[2] * p[2];
    var cr = cross(ax, p); return [p[0] * c + cr[0] * s + ax[0] * d * (1 - c), p[1] * c + cr[1] * s, p[2] * c + cr[2] * s + ax[2] * d * (1 - c)]; }
  var CV = []; for (var i = 0; i < 8; i++) CV.push(rotDiag([i & 1 ? 1 : -1, i & 2 ? 1 : -1, i & 4 ? 1 : -1]));
  var ALL = []; for (var i = 0; i < 8; i++) for (var j = i + 1; j < 8; j++) ALL.push([i, j]);      // abanicos: todos con todos
  var R4 = rng(5), VC = CV.map(function () { return [R4() * 6.28, R4() * 6.28, 0.3 + R4() * 0.25]; });
  function circle(out, cen, rad, ax, ay, n, a0, a1) {
    a0 = a0 || 0; a1 = a1 || 6.2832;
    for (var s = 0; s < n; s++) for (var h = 0; h < 2; h++) {
      var an = a0 + (s + h) / n * (a1 - a0), x = Math.cos(an) * rad, y = Math.sin(an) * rad;
      var y2 = y * Math.cos(ax), z2 = y * Math.sin(ax), x3 = x * Math.cos(ay) + z2 * Math.sin(ay), z3 = -x * Math.sin(ay) + z2 * Math.cos(ay);
      out.push(cen[0] + x3, cen[1] + y2, cen[2] + z3);
    }
  }
  function geo(t, P) {
    var ry = t * P.gspin, rx = 0.12 * Math.sin(t * 0.3), S = P.gsize * (1 + 0.05 * hitEnv(t, 3));
    function T(p) { var x = p[0] * Math.cos(ry) + p[2] * Math.sin(ry), z = -p[0] * Math.sin(ry) + p[2] * Math.cos(ry), y = p[1];
      return [x * S, (y * Math.cos(rx) - z * Math.sin(rx)) * S, (y * Math.sin(rx) + z * Math.cos(rx)) * S]; }
    var V = CV.map(T), out = [];
    ALL.forEach(function (e) { out.push.apply(out, V[e[0]]); out.push.apply(out, V[e[1]]); });
    V.forEach(function (v) { out.push(0, 0, 0); out.push.apply(out, v); });                         // radios al centro
    V.forEach(function (v, i) { circle(out, v, VC[i][2] * S, VC[i][0] + t * .2, VC[i][1], 48); });
    circle(out, [0, 0, 0], S * 1.732, Math.PI / 2, 0, 180);
    circle(out, [0, 0, 0], S * 1.732, 0, ry, 180);
    circle(out, [0, 0, 0], S * 1.0, Math.PI / 2, 0, 120);
    circle(out, [0, S * 0.75, 0], S * 0.85, Math.PI / 2, 0, 120);
    // grandes arcos que barren (como parábolas en la referencia)
    for (var k = 0; k < 5; k++) circle(out, [0, -S * (0.4 + k * 0.25), 0], S * (2.4 + k * 0.7), 0.25 + k * 0.32, ry * 0.6 + k * 1.25, 160, 0.2, 2.9);
    for (var k = 0; k < 6; k++) circle(out, [Math.cos(k * 1.05 + ry) * S * 2.3, (k % 2 ? .7 : -.5) * S, Math.sin(k * 1.05 + ry) * S * 2.3], S * (.22 + .07 * k), 1.1 + k, k, 40);
    return { v: new Float32Array(out), V: V };
  }
  var pL = prog(HEAD + "attribute vec3 p; uniform float ps; uniform vec2 sh2; varying float va; uniform float al;\n" +
    "void main(){ vec4 c=M*vec4(p,1.); c.xy+=sh2*c.w; gl_Position=c; gl_PointSize=ps; va=al*clamp(8./c.w,.3,1.4); }", FS);
  var pLp = prog(HEAD + "attribute vec3 p; uniform float ps; varying float va; uniform float al;\n" +
    "void main(){ vec4 c=M*vec4(p,1.); gl_Position=c; gl_PointSize=ps; va=al; }", FSP);
  var bG = gl.createBuffer();

  // ------------------------------------------------------------ 7) esquirlas (tetraedros) con número
  var NSH = C.shards, R5 = rng(77), SH = [];
  for (var i = 0; i < NSH; i++) { var a_ = R5() * 6.283, r_ = 2.2 + R5() * 9; SH.push({ p: [Math.cos(a_) * r_, -1 + R5() * 9, Math.sin(a_) * r_], s: 0.025 + Math.pow(R5(), 4) * 0.16, a: R5() * 6, b: R5() * 6, v: 0.05 + R5() * 0.18, id: 114980 + Math.floor(R5() * 260), lab: R5() < .5 }); }
  var TET = [[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]], TF = [[0, 1, 2], [0, 3, 1], [0, 2, 3], [1, 3, 2]];
  var pT = prog(HEAD + "attribute vec3 p; attribute float l; varying float va; uniform float al; void main(){ vec4 c=M*vec4(p,1.); gl_Position=c; va=al*l*clamp((c.w-3.)/2.,0.,1.); }", FS);
  var bTp = gl.createBuffer(), bTl = gl.createBuffer();
  function shards(t) {
    var P = [], Lm = [];
    SH.forEach(function (o) {
      var yy = -1 + ((o.p[1] + 1 + t * o.v) % 9.5), ca = Math.cos(o.a + t * o.v * 2), sa = Math.sin(o.a + t * o.v * 2), cb = Math.cos(o.b + t * .6), sb = Math.sin(o.b + t * .6);
      var V = TET.map(function (v) { var x = v[0] * ca - v[2] * sa, z = v[0] * sa + v[2] * ca, y2 = v[1] * cb - z * sb, z2 = v[1] * sb + z * cb; return [o.p[0] + x * o.s, yy + y2 * o.s, o.p[2] + z2 * o.s]; });
      o.cur = [o.p[0], yy, o.p[2]];
      TF.forEach(function (f, k) { var lum = [1, .55, .8, .35][k]; f.forEach(function (ix) { P.push.apply(P, V[ix]); Lm.push(lum); }); });
    });
    return { p: new Float32Array(P), l: new Float32Array(Lm) };
  }

  // ------------------------------------------------------------ 8) bokeh
  var NB = C.bokeh, R6 = rng(31), bk = new Float32Array(NB * 3);
  for (var i = 0; i < NB; i++) { var u = R6() * 2 - 1, th = R6() * 6.283, rr = 2 + R6() * 20, q = Math.sqrt(1 - u * u); bk.set([Math.cos(th) * q * rr, u * rr * .8 + 1.5, Math.sin(th) * q * rr], i * 3); }
  var bB = buf(bk);
  var pB = prog(HEAD + "attribute vec3 p; varying float va; void main(){ vec3 q=p+vec3(sin(t*.2+p.z),cos(t*.17+p.x),0.)*.15; vec4 c=M*vec4(q,1.); gl_Position=c; float d=max(c.w,.3);\n" +
    " gl_PointSize=clamp(2.+110./(d*d),2.,60.); va=gain*clamp(1.1/(gl_PointSize*.35),.012,.6)*(1.+hit*.6); }",
    "precision mediump float; varying float va; void main(){ float r=length(gl_PointCoord-.5); float m=smoothstep(.5,.4,r)*(.55+.45*smoothstep(.15,.45,r)); gl_FragColor=vec4(vec3(va*m),1.); }");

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
    "void main(){ vec2 dt=(uv-lp)*dens/48.; vec2 q=uv; float il=1.; vec3 c=vec3(0.); for(int i=0;i<48;i++){ q-=dt; vec3 s=texture2D(tx,q).rgb; s=max(s-.05,0.); c+=s*il; il*=.955; } gl_FragColor=vec4(c/14.,1.); }");
  var pCo = prog(QV, "precision mediump float; varying vec2 uv; uniform sampler2D a,b,c,r; uniform float t,b1,b2,ray,expo,flash,fade;" +
    "float hs(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233))+t*7.13)*43758.5453); }" +
    "void main(){ vec3 x=texture2D(a,uv).rgb*expo+texture2D(b,uv).rgb*b1+texture2D(c,uv).rgb*b2+texture2D(r,uv).rgb*ray;" +
    "x=1.-exp(-x*1.4); float l=dot(x,vec3(.333)); l=pow(l,1.3); vec2 q=uv-.5; q.x*=.5625; l*=1.-.85*smoothstep(.2,.8,length(q));" +
    "l+=(hs(gl_FragCoord.xy)-.5)*.055; l=mix(l,1.,flash); l*=fade; gl_FragColor=vec4(vec3(clamp(l,0.,1.)),1.); }");
  var bQ = buf(new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]));
  function quad(p) { attr(p, "p", bQ, 2); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); off(); }
  function blur(p, src, dst, dx, dy) { gl.bindFramebuffer(gl.FRAMEBUFFER, dst.f); gl.viewport(0, 0, dst.w, dst.h); gl.bindTexture(gl.TEXTURE_2D, src.t); gl.uniform2f(U(p, "d"), dx, dy); quad(p); }

  // ------------------------------------------------------------ cámara: recorrido continuo por claves (Catmull-Rom)
  function cam(t) {
    var S = C.shots, i = 0; while (i < S.length - 1 && t >= S[i + 1][0]) i++;
    var sh = S[i], u = cl((t - sh[0]) / (sh[1] - sh[0]), 0, 1); u = 0.5 - 0.5 * Math.cos(Math.PI * u);
    var o = sh[2].map(function (v, j) { return v + (sh[3][j] - v) * u; });
    return { yaw: o[0], pitch: o[1], dist: o[2], ty: o[3], roll: o[4], fov: o[5] };
  }
  function P_(t) { var o = {}; for (var k in C.look) o[k] = C.look[k]; C.lookKeys.forEach(function (kk) { if (t >= kk[0]) for (var q in kk[1]) o[q] = kk[1][q]; }); return o; }

  function set(p, M, t, P, h, e) { gl.useProgram(p); gl.uniformMatrix4fv(U(p, "M"), false, M); gl.uniform1f(U(p, "t"), t); gl.uniform1f(U(p, "hit"), h); gl.uniform1f(U(p, "env"), e);
    gl.uniform1f(U(p, "beam"), P.beam); gl.uniform1f(U(p, "lh"), lastHit(t)); gl.uniform1f(U(p, "gain"), 1); }

  function renderAt(t) {
    var P = P_(t), Cm = cam(t), h = hitEnv(t, 2.2), e = envAt(t);
    var fade = cl(t / 0.6, 0, 1) * (1 - cl((t - (C.dur - 1.0)) / 1.0, 0, 1));
    var cp = Math.cos(Cm.pitch), eye = [Math.sin(Cm.yaw) * cp * Cm.dist, Math.sin(Cm.pitch) * Cm.dist + Cm.ty, Math.cos(Cm.yaw) * cp * Cm.dist];
    var tgt = [0, Cm.ty * 0.6, 0], fwd = norm([tgt[0] - eye[0], tgt[1] - eye[1], tgt[2] - eye[2]]), right = [Math.cos(Cm.yaw), 0, -Math.sin(Cm.yaw)];
    var up = norm(cross(right, fwd)); up = [up[0] * Math.cos(Cm.roll) + right[0] * Math.sin(Cm.roll), up[1] * Math.cos(Cm.roll), up[2] * Math.cos(Cm.roll) + right[2] * Math.sin(Cm.roll)];
    var M = mul(persp(Cm.fov, W / H, 0.05, 150), lookAt(eye, tgt, up));
    gl.bindFramebuffer(gl.FRAMEBUFFER, FA.f); gl.viewport(0, 0, W, H); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT);
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
    set(pB, M, t, P, h, e); attr(pB, "p", bB, 3); gl.drawArrays(gl.POINTS, 0, NB); off();
    set(pST, M, t, P, h, e); gl.uniform1f(U(pST, "gain"), P.stars); attr(pST, "p", bST, 4); gl.drawArrays(gl.POINTS, 0, NST); off();
    set(pF, M, t, P, h, e); gl.uniform1f(U(pF, "gain"), P.fib); attr(pF, "s", FB.s, 4); attr(pF, "e", FB.e, 1); gl.drawArrays(gl.LINES, 0, FB.n); off();
    set(pV, M, t, P, h, e); gl.uniform1f(U(pV, "gain"), P.vort); attr(pV, "s", VB.s, 4); attr(pV, "e", VB.e, 1); gl.drawArrays(gl.LINES, 0, VB.n); off();
    set(pC, M, t, P, h, e); gl.uniform1f(U(pC, "gain"), P.cloud); attr(pC, "s", bC, 4); gl.drawArrays(gl.POINTS, 0, NC); off();
    [pSl, pSp].forEach(function (pp, i) { set(pp, M, t, P, h, e); gl.uniform1f(U(pp, "gain"), P.spark); gl.uniform1f(U(pp, "mode"), i); attr(pp, "s", bS, 4); attr(pp, "e", bSe, 1);
      if (i) gl.drawArrays(gl.POINTS, 0, NS * 2); else gl.drawArrays(gl.LINES, 0, NS * 2); off(); });
    [lastHit(t), prevHit(t)].forEach(function (th) { if (th < -50) return; [pEl, pEp].forEach(function (pp, i) { set(pp, M, t, P, h, e); gl.uniform1f(U(pp, "gain"), P.erupt); gl.uniform1f(U(pp, "th"), th); gl.uniform1f(U(pp, "mode"), i);
      attr(pp, "s", bE2, 4); attr(pp, "e", bEe2, 1); if (i) gl.drawArrays(gl.POINTS, 0, NE * 2); else gl.drawArrays(gl.LINES, 0, NE * 2); off(); }); });
    set(pX, M, t, P, h, e); gl.uniform1f(U(pX, "gain"), P.burst); attr(pX, "s", bX, 4); attr(pX, "e", bXe, 1); gl.drawArrays(gl.LINES, 0, NX * 2); off();
    // geometría: dos pasadas desplazadas 1 px = trazo más grueso y nítido
    var G = geo(t, P); set(pL, M, t, P, h, e); gl.bindBuffer(gl.ARRAY_BUFFER, bG); gl.bufferData(gl.ARRAY_BUFFER, G.v, gl.DYNAMIC_DRAW);
    var lg = gl.getAttribLocation(pL, "p"); gl.enableVertexAttribArray(lg); gl.vertexAttribPointer(lg, 3, gl.FLOAT, false, 0, 0);
    var ga = P.geo * (0.95 + 0.4 * e + 0.6 * h); gl.uniform1f(U(pL, "ps"), 1);
    [[0, 0, 1], [1.1 / W, 0.7 / H, 0.6]].forEach(function (o) { gl.uniform2f(U(pL, "sh2"), o[0], o[1]); gl.uniform1f(U(pL, "al"), ga * o[2]); gl.drawArrays(gl.LINES, 0, G.v.length / 3); });
    off(); set(pLp, M, t, P, h, e); gl.bindBuffer(gl.ARRAY_BUFFER, bG); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([].concat.apply([], G.V)), gl.DYNAMIC_DRAW);
    var lq = gl.getAttribLocation(pLp, "p"); gl.enableVertexAttribArray(lq); gl.vertexAttribPointer(lq, 3, gl.FLOAT, false, 0, 0);
    gl.uniform1f(U(pLp, "al"), P.geo * 1.6); gl.uniform1f(U(pLp, "ps"), 9); gl.drawArrays(gl.POINTS, 0, 8); off();
    var S = shards(t); set(pT, M, t, P, h, e);
    gl.bindBuffer(gl.ARRAY_BUFFER, bTp); gl.bufferData(gl.ARRAY_BUFFER, S.p, gl.DYNAMIC_DRAW); var a5 = gl.getAttribLocation(pT, "p"); gl.enableVertexAttribArray(a5); gl.vertexAttribPointer(a5, 3, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, bTl); gl.bufferData(gl.ARRAY_BUFFER, S.l, gl.DYNAMIC_DRAW); var a6 = gl.getAttribLocation(pT, "l"); gl.enableVertexAttribArray(a6); gl.vertexAttribPointer(a6, 1, gl.FLOAT, false, 0, 0);
    gl.uniform1f(U(pT, "al"), P.shard * (0.85 + 0.5 * h)); gl.drawArrays(gl.TRIANGLES, 0, S.p.length / 3); off();
    gl.disable(gl.BLEND);
    gl.useProgram(pBl); gl.activeTexture(gl.TEXTURE0); gl.uniform1i(U(pBl, "tx"), 0);
    blur(pBl, FA, F4a, 2.2 / F4a.w, 0); blur(pBl, F4a, F4b, 0, 2.2 / F4a.h); blur(pBl, F4b, F8a, 3 / F8a.w, 0); blur(pBl, F8a, F8b, 0, 3 / F8a.h);
    var cc = xf(M, [0, 0.2, 0]), lpx = cc[3] > 0 ? cc[0] / cc[3] * .5 + .5 : .5, lpy = cc[3] > 0 ? cc[1] / cc[3] * .5 + .5 : .5;
    gl.useProgram(pRay); gl.uniform1i(U(pRay, "tx"), 0); gl.bindFramebuffer(gl.FRAMEBUFFER, FR.f); gl.viewport(0, 0, FR.w, FR.h); gl.bindTexture(gl.TEXTURE_2D, F4b.t);
    gl.uniform2f(U(pRay, "lp"), lpx, lpy); gl.uniform1f(U(pRay, "dens"), 0.8); quad(pRay);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, W, H); gl.useProgram(pCo);
    [[FA, "a"], [F4b, "b"], [F8b, "c"], [FR, "r"]].forEach(function (x, i) { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, x[0].t); gl.uniform1i(U(pCo, x[1]), i); });
    var fl = 0; C.hits.forEach(function (f) { var d = t - f; if (d >= 0 && d < .4) fl = Math.max(fl, Math.exp(-d * 9)); });
    gl.uniform1f(U(pCo, "t"), t); gl.uniform1f(U(pCo, "expo"), P.expo * (0.5 + 0.08 * h + 0.25 * e));
    gl.uniform1f(U(pCo, "b1"), P.bloom * (0.3 + 0.12 * h)); gl.uniform1f(U(pCo, "b2"), P.bloom * (0.22 + 0.15 * h));
    gl.uniform1f(U(pCo, "ray"), P.rays * (0.2 + 0.2 * h + 0.2 * e)); gl.uniform1f(U(pCo, "flash"), fl * 0.10); gl.uniform1f(U(pCo, "fade"), fade);
    quad(pCo); gl.activeTexture(gl.TEXTURE0);
    lx.clearRect(0, 0, W, H); lx.font = "400 18px JB, monospace"; lx.fillStyle = "rgba(255,255,255," + (0.6 * fade) + ")";
    SH.forEach(function (o) { if (!o.lab || !o.cur) return; var c = xf(M, o.cur); if (c[3] < 0.4) return; var X = (c[0] / c[3] * .5 + .5) * W, Y = (1 - (c[1] / c[3] * .5 + .5)) * H;
      if (X < -40 || X > W + 40 || Y < -40 || Y > H + 40) return; lx.fillText(String(o.id + Math.floor(t * 2.5)), X + 12, Y + 20); });
  }
  window.addEventListener("hf-seek", function (ev) { renderAt(ev.detail.time); });
  if (window.__timelines && window.__timelines.main) window.__timelines.main.eventCallback("onUpdate", function () { renderAt(window.__timelines.main.time()); });
  renderAt(0);
})();
