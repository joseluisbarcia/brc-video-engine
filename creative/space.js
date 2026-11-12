// BRC Creative · espacio en blanco y negro. Todo depende SOLO de t (determinista).
// 60k partículas con estela real (cada partícula es una línea entre su posición en t y en t - trail),
// teseracto 4D + anillos de giroscopio en alambre, polvo de estrellas, bloom, grano y viñeta.
(function () {
  var C = __CFG__;
  var W = 1080, H = 1920;
  var cv = document.getElementById("cv"), gl = cv.getContext("webgl", { preserveDrawingBuffer: true, antialias: true, alpha: false });
  if (!gl) return;

  // ------------------------------------------------------------ utilidades
  function sm(x) { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); }
  function eio(x) { x = Math.max(0, Math.min(1, x)); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; }
  function kickEnv(t) { var e = 0; for (var i = 0; i < C.kicks.length; i++) { var d = t - C.kicks[i]; if (d >= 0 && d < 0.5) e = Math.max(e, Math.exp(-d * 9)); } return e; }
  function sh(type, src) { var o = gl.createShader(type); gl.shaderSource(o, src); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) console.log(gl.getShaderInfoLog(o)); return o; }
  function prog(vs, fs) { var p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) console.log(gl.getProgramInfoLog(p)); return p; }
  function rng(seed) { var s = seed >>> 0; return function () { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }
  // matrices (column-major)
  function persp(f, a, n, fa) { var t = 1 / Math.tan(f / 2); return [t / a, 0, 0, 0, 0, t, 0, 0, 0, 0, (fa + n) / (n - fa), -1, 0, 0, 2 * fa * n / (n - fa), 0]; }
  function mul(a, b) { var o = new Array(16); for (var c = 0; c < 4; c++) for (var r = 0; r < 4; r++) { var s = 0; for (var k = 0; k < 4; k++) s += a[k * 4 + r] * b[c * 4 + k]; o[c * 4 + r] = s; } return o; }
  function lookAt(e, c, u) {
    var z = [e[0] - c[0], e[1] - c[1], e[2] - c[2]], l = Math.hypot(z[0], z[1], z[2]); z = [z[0] / l, z[1] / l, z[2] / l];
    var x = [u[1] * z[2] - u[2] * z[1], u[2] * z[0] - u[0] * z[2], u[0] * z[1] - u[1] * z[0]]; l = Math.hypot(x[0], x[1], x[2]); x = [x[0] / l, x[1] / l, x[2] / l];
    var y = [z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0]];
    return [x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -(x[0] * e[0] + x[1] * e[1] + x[2] * e[2]), -(y[0] * e[0] + y[1] * e[1] + y[2] * e[2]), -(z[0] * e[0] + z[1] * e[1] + z[2] * e[2]), 1];
  }

  // ------------------------------------------------------------ partículas con estela
  var NP = C.particles;
  var PVS = [
    "attribute vec4 s; attribute float e;",
    "uniform mat4 M; uniform float t, trail, kick, scl, nz; uniform vec4 w;",
    "const float PI=3.14159265;",
    "vec3 P(float T){",
    " float z=2.*s.y-1., q=sqrt(max(0.,1.-z*z)), a=2.*PI*s.x;",
    " vec3 d=vec3(cos(a)*q, z, sin(a)*q);",
    " float core=step(s.w,.2); vec3 sph=d*mix(1.+.10*sin(T*1.6+s.z*31.)+kick*.32*s.w, .22+.12*s.z+kick*.08, core);",
    " float fr=fract(s.w+T*(.12+.38*s.z)); float rr=.25+pow(fr,1.6)*4.2; vec3 ray=d*rr;",
    " float r=.35+pow(s.y,.6)*4.8, ad=a+T*.55/(r*.45+.25); vec3 dsc=vec3(cos(ad)*r,(s.z-.5)*.10*r+.05*sin(r*3.-T),sin(ad)*r);",
    " float zz=fract(s.w-T*.42)*26.-20., tr=2.3+.35*sin(zz*.7+s.z*6.); vec3 tun=vec3(cos(a)*tr, sin(a)*tr, zz);",
    " vec3 p=sph*w.x+ray*w.y+dsc*w.z+tun*w.w;",
    " p+=nz*.18*vec3(sin(p.y*1.3+T+s.x*6.),sin(p.z*1.1-T*.8+s.y*6.),sin(p.x*1.2+T*.7+s.z*6.));",
    " return p*scl;}",
    "varying float va;",
    "void main(){ vec3 h=P(t), tl=P(t-trail*(.5+s.z)); if(length(h-tl)>5.5*scl) tl=h;",
    " vec4 c=M*vec4(mix(h,tl,e),1.); gl_Position=c;",
    " float dist=max(c.w,.1); float fr0=fract(s.w+t*(.12+.38*s.z)); float fade=mix(1.,(1.-fr0)*1.7,w.y)*mix(1.,1.+step(s.w,.2)*1.5,w.x); va=fade*(1.-e*.95)*(.028+.05*s.z)*(s.z>.985?9.:1.)*clamp(3.2/dist,0.,1.6)*(1.+kick*1.2);",
    " gl_PointSize=1.;}"].join("\n");
  var PFS = "precision mediump float; varying float va; uniform float gain; void main(){ gl_FragColor=vec4(vec3(va*gain),1.); }";
  var pp = prog(PVS, PFS);
  var R = rng(7), sd = new Float32Array(NP * 2 * 4), ee = new Float32Array(NP * 2);
  for (var i = 0; i < NP; i++) { var a = R(), b = R(), c = R(), d = R(); for (var k = 0; k < 2; k++) { sd.set([a, b, c, d], (i * 2 + k) * 4); ee[i * 2 + k] = k; } }
  var bS = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, bS); gl.bufferData(gl.ARRAY_BUFFER, sd, gl.STATIC_DRAW);
  var bE = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, bE); gl.bufferData(gl.ARRAY_BUFFER, ee, gl.STATIC_DRAW);
  var pL = { s: gl.getAttribLocation(pp, "s"), e: gl.getAttribLocation(pp, "e") };
  var pU = {}; ["M", "t", "trail", "kick", "scl", "nz", "w", "gain"].forEach(function (n) { pU[n] = gl.getUniformLocation(pp, n); });

  // ------------------------------------------------------------ polvo (puntos) y alambre (líneas)
  var LVS = "attribute vec3 p; uniform mat4 M; uniform float ps; varying float vd; void main(){ vec4 c=M*vec4(p,1.); gl_Position=c; vd=c.w; gl_PointSize=max(1.,ps*3.5/max(c.w,.5)); }";
  var LFS = "precision mediump float; uniform float al; varying float vd; void main(){ gl_FragColor=vec4(vec3(al*clamp(6./vd,.15,1.)),1.); }";
  var lp = prog(LVS, LFS);
  var lU = { M: gl.getUniformLocation(lp, "M"), al: gl.getUniformLocation(lp, "al"), ps: gl.getUniformLocation(lp, "ps") }, lA = gl.getAttribLocation(lp, "p");
  var bL = gl.createBuffer();
  var R2 = rng(99), dust = new Float32Array(C.dust * 3);
  for (var i = 0; i < C.dust; i++) { var u = R2() * 2 - 1, th = R2() * 6.283, rr = 9 + R2() * 30, q = Math.sqrt(1 - u * u); dust.set([Math.cos(th) * q * rr, u * rr, Math.sin(th) * q * rr], i * 3); }
  var bD = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, bD); gl.bufferData(gl.ARRAY_BUFFER, dust, gl.STATIC_DRAW);
  // teseracto: 16 vértices (±1)^4, aristas entre vértices que difieren en 1 coordenada
  var TV = [], TE = [];
  for (var i = 0; i < 16; i++) TV.push([i & 1 ? 1 : -1, i & 2 ? 1 : -1, i & 4 ? 1 : -1, i & 8 ? 1 : -1]);
  for (var i = 0; i < 16; i++) for (var j = i + 1; j < 16; j++) { var x = i ^ j; if ((x & (x - 1)) === 0) TE.push([i, j]); }
  function wire(t, P) {
    var out = [], a = t * P.tspin, b = t * P.tspin * 0.63, ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b);
    var pr = TV.map(function (v) {
      var x = v[0] * ca - v[3] * sa, w = v[0] * sa + v[3] * ca;     // giro XW
      var y = v[1] * cb - v[2] * sb, z = v[1] * sb + v[2] * cb;      // giro YZ
      var f = 2.2 / (3 - w); return [x * f * P.tsize, y * f * P.tsize, z * f * P.tsize];
    });
    if (P.tess > 0.01) TE.forEach(function (e) { out.push.apply(out, pr[e[0]]); out.push.apply(out, pr[e[1]]); });
    var nT = out.length / 3;
    // anillos de giroscopio (3 círculos inclinados que giran)
    for (var k = 0; k < 3; k++) {
      var tilt = k * 1.05 + t * 0.25 * (k + 1) * P.rspin, rad = P.rsize * (1 + k * 0.22), N = 120;
      for (var s = 0; s < N; s++) for (var h = 0; h < 2; h++) {
        var an = (s + h) / N * 6.2832, x = Math.cos(an) * rad, y = Math.sin(an) * rad;
        var yy = y * Math.cos(tilt), zz = y * Math.sin(tilt), xx = x * Math.cos(tilt * 0.5) - zz * Math.sin(tilt * 0.5), z2 = x * Math.sin(tilt * 0.5) + zz * Math.cos(tilt * 0.5);
        out.push(xx, yy, z2);
      }
    }
    return { v: new Float32Array(out), nT: nT, n: out.length / 3 };
  }

  // ------------------------------------------------------------ posproceso: bloom + grano + viñeta
  function fbo(w, h) { var tx = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tx); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
    [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER].forEach(function (p) { gl.texParameteri(gl.TEXTURE_2D, p, gl.LINEAR); });
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    var f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tx, 0); return { f: f, t: tx, w: w, h: h }; }
  var FA = fbo(W, H), FB = fbo(W / 4, H / 4), FC = fbo(W / 4, H / 4);
  var QV = "attribute vec2 p; varying vec2 uv; void main(){ uv=p*.5+.5; gl_Position=vec4(p,0.,1.); }";
  var BLUR = "precision mediump float; varying vec2 uv; uniform sampler2D tx; uniform vec2 d; void main(){ vec3 c=texture2D(tx,uv).rgb*.227;" +
    "c+=(texture2D(tx,uv+d*1.38).rgb+texture2D(tx,uv-d*1.38).rgb)*.316; c+=(texture2D(tx,uv+d*3.23).rgb+texture2D(tx,uv-d*3.23).rgb)*.07; gl_FragColor=vec4(c,1.); }";
  var COMP = "precision mediump float; varying vec2 uv; uniform sampler2D a,b; uniform float t,bloom,flash,expo,vig,inv;" +
    "float hs(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233))+t*7.13)*43758.5453); }" +
    "void main(){ vec3 c=texture2D(a,uv).rgb*expo+texture2D(b,uv).rgb*bloom; c=1.-exp(-c*1.5); c=pow(c,vec3(1.35));" +
    "float l=dot(c,vec3(.333)); vec2 q=uv-.5; q.x*=.5625; l*=1.-vig*smoothstep(.25,.75,length(q));" +
    "l+=(hs(gl_FragCoord.xy)-.5)*.07; l=mix(l,1.,flash); l=mix(l,1.-l,inv); gl_FragColor=vec4(vec3(clamp(l,0.,1.)),1.); }";
  var bp = prog(QV, BLUR), cp = prog(QV, COMP);
  var bQ = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, bQ); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
  function quad(p) { var l = gl.getAttribLocation(p, "p"); gl.bindBuffer(gl.ARRAY_BUFFER, bQ); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, 2, gl.FLOAT, false, 0, 0); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.disableVertexAttribArray(l); }

  // ------------------------------------------------------------ guion visual por compases
  // Cada compás tiene valores de inicio (a) y fin (b): dentro del compás se interpolan; entre compases hay CORTE seco.
  var SEG = C.seg;
  function params(t) {
    var bar = Math.max(0, Math.min(SEG.length - 1, Math.floor(t / C.bar))), u = eio((t - bar * C.bar) / C.bar), S = SEG[bar], o = {};
    for (var k in S.a) o[k] = S.a[k] + (S.b[k] - S.a[k]) * u;
    return o;
  }

  function renderAt(t) {
    var P = params(t), k = kickEnv(t);
    var wsum = P.sph + P.ray + P.disc + P.tun + 1e-4, w = [P.sph / wsum, P.ray / wsum, P.disc / wsum, P.tun / wsum];
    var dist = P.dist * (1 - 0.05 * k), eye = [Math.sin(P.yaw) * Math.cos(P.pitch) * dist, Math.sin(P.pitch) * dist, Math.cos(P.yaw) * Math.cos(P.pitch) * dist + P.dz];
    var up = [Math.sin(P.roll), Math.cos(P.roll), 0];
    var M = mul(persp(P.fov, W / H, 0.05, 120), lookAt(eye, [0, 0, P.dz - (P.look || 0)], up));
    // 1) escena en FA
    gl.bindFramebuffer(gl.FRAMEBUFFER, FA.f); gl.viewport(0, 0, W, H); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT);
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
    gl.useProgram(pp);
    gl.uniformMatrix4fv(pU.M, false, M); gl.uniform1f(pU.t, t * P.speed + P.t0); gl.uniform1f(pU.trail, P.trail); gl.uniform1f(pU.kick, k * P.react);
    gl.uniform1f(pU.scl, P.scl); gl.uniform1f(pU.nz, P.nz); gl.uniform4fv(pU.w, w); gl.uniform1f(pU.gain, P.gain);
    gl.bindBuffer(gl.ARRAY_BUFFER, bS); gl.enableVertexAttribArray(pL.s); gl.vertexAttribPointer(pL.s, 4, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, bE); gl.enableVertexAttribArray(pL.e); gl.vertexAttribPointer(pL.e, 1, gl.FLOAT, false, 0, 0);
    gl.drawArrays(gl.LINES, 0, NP * 2);
    gl.disableVertexAttribArray(pL.s); gl.disableVertexAttribArray(pL.e);
    gl.useProgram(lp); gl.uniformMatrix4fv(lU.M, false, M);
    // polvo
    gl.bindBuffer(gl.ARRAY_BUFFER, bD); gl.enableVertexAttribArray(lA); gl.vertexAttribPointer(lA, 3, gl.FLOAT, false, 0, 0);
    gl.uniform1f(lU.al, 0.55 * P.dustA); gl.uniform1f(lU.ps, 2.2); gl.drawArrays(gl.POINTS, 0, C.dust);
    // alambre
    var wr = wire(t, P); gl.bindBuffer(gl.ARRAY_BUFFER, bL); gl.bufferData(gl.ARRAY_BUFFER, wr.v, gl.DYNAMIC_DRAW); gl.vertexAttribPointer(lA, 3, gl.FLOAT, false, 0, 0);
    gl.uniform1f(lU.ps, 1.0);
    if (wr.nT) { gl.uniform1f(lU.al, 0.9 * P.tess * (1 + k)); gl.drawArrays(gl.LINES, 0, wr.nT); }
    gl.uniform1f(lU.al, 0.6 * P.rings * (1 + 0.6 * k)); gl.drawArrays(gl.LINES, wr.nT, wr.n - wr.nT);
    gl.disableVertexAttribArray(lA); gl.disable(gl.BLEND);
    // 2) bloom: FA -> FB (blur H) -> FC (blur V)
    gl.useProgram(bp); gl.uniform1i(gl.getUniformLocation(bp, "tx"), 0); gl.activeTexture(gl.TEXTURE0);
    gl.bindFramebuffer(gl.FRAMEBUFFER, FB.f); gl.viewport(0, 0, FB.w, FB.h); gl.bindTexture(gl.TEXTURE_2D, FA.t); gl.uniform2f(gl.getUniformLocation(bp, "d"), 2.5 / FB.w, 0); quad(bp);
    gl.bindFramebuffer(gl.FRAMEBUFFER, FC.f); gl.bindTexture(gl.TEXTURE_2D, FB.t); gl.uniform2f(gl.getUniformLocation(bp, "d"), 0, 2.5 / FB.h); quad(bp);
    // 3) composición final
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, W, H); gl.useProgram(cp);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, FA.t); gl.uniform1i(gl.getUniformLocation(cp, "a"), 0);
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, FC.t); gl.uniform1i(gl.getUniformLocation(cp, "b"), 1);
    var fl = 0; C.flashes.forEach(function (f) { var d = t - f; if (d >= 0 && d < 0.4) fl = Math.max(fl, Math.exp(-d * 10)); });
    gl.uniform1f(gl.getUniformLocation(cp, "t"), t); gl.uniform1f(gl.getUniformLocation(cp, "bloom"), P.bloom * (1 + k * 0.8));
    gl.uniform1f(gl.getUniformLocation(cp, "flash"), fl * 0.85); gl.uniform1f(gl.getUniformLocation(cp, "expo"), P.expo * (1 + k * P.react * 0.6));
    gl.uniform1f(gl.getUniformLocation(cp, "vig"), 0.75); gl.uniform1f(gl.getUniformLocation(cp, "inv"), P.inv || 0);
    quad(cp); gl.activeTexture(gl.TEXTURE0);
  }
  window.addEventListener("hf-seek", function (e) { renderAt(e.detail.time); });
  if (window.__timelines && window.__timelines.main) window.__timelines.main.eventCallback("onUpdate", function () { renderAt(window.__timelines.main.time()); });
  renderAt(0);
})();
