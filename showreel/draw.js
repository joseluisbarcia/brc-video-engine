// Dibujo en canvas para el showreel. Todo depende SOLO de t (segundos del timeline): determinista.
(function () {
  var C = __CFG__;
  function hex(h) { return [parseInt(h.substr(1, 2), 16) / 255, parseInt(h.substr(3, 2), 16) / 255, parseInt(h.substr(5, 2), 16) / 255]; }
  function mix(a, b, k) { return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k]; }
  function css(c, a) { return "rgba(" + Math.round(c[0] * 255) + "," + Math.round(c[1] * 255) + "," + Math.round(c[2] * 255) + "," + (a == null ? 1 : a) + ")"; }
  var PU = hex(C.PU), LI = hex(C.LI), LT = hex(C.LT), DP = hex(C.DP), BK = hex(C.BK);
  function kickEnv(t) { var e = 0; for (var i = 0; i < C.kicks.length; i++) { var d = t - C.kicks[i]; if (d >= 0 && d < 0.4) e = Math.max(e, Math.exp(-d * 12)); } return e; }
  function ease(x) { x = Math.max(0, Math.min(1, x)); return x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; }

  // ------------------------------------------------------------ 3. glifos
  var gc = document.getElementById("cv-glyph"), g = gc.getContext("2d");
  var BRC = ["111 111 111", "101 101 100", "110 110 100", "101 101 100", "111 101 111"];
  function inBRC(c, r) { // letras de 3x5 con 1 de hueco, centradas en una rejilla de 12 columnas
    var x = c - 1, y = r - 8; if (y < 0 || y > 4 || x < 0 || x > 10) return false;
    var row = BRC[y].replace(/ /g, "0"); // "11101110111"
    return row[x] === "1";
  }
  function drawGlyph(t) {
    g.clearRect(0, 0, 1080, 1920);
    if (t < C.g0 || t > C.g1) return;
    var tt = t - C.g0, k = Math.min(3, Math.floor(tt / C.B)), sub = tt - k * C.B;
    var pop = 1 + 0.35 * Math.exp(-sub * 14), cell = 90, cols = 12, rows = 22;
    for (var r = 0; r < rows; r++) for (var c = 0; c < cols; c++) {
      var x = c * cell + cell / 2, y = r * cell + cell / 2 - 30;
      var d = Math.hypot(x - 540, y - 960);
      var w = 0.5 + 0.5 * Math.sin(d * 0.013 - tt * 10);
      var s = (0.28 + 0.42 * w) * cell * pop;
      var col = mix(PU, LI, w * 0.8), a = 0.55 + 0.45 * w;
      if (k === 3) { var on = inBRC(c, r); var q = ease(sub / (C.B * 0.6)); col = on ? mix(col, LI, q) : mix(col, DP, q); a = on ? 1 : a * (1 - 0.7 * q); s = on ? cell * (0.5 + 0.38 * q) : s * (1 - 0.5 * q); }
      g.fillStyle = css(col, a); g.save(); g.translate(x, y);
      if (k === 3) { var rr = s * 0.18; g.beginPath(); g.roundRect(-s / 2, -s / 2, s, s, rr); g.fill(); }
      else { var sym = ["{}", "</>", ";"][k]; g.rotate(k === 2 ? 0 : 0.12 * Math.sin(tt * 6 + c)); g.font = "400 " + Math.round(s * (k === 1 ? 0.62 : 0.95)) + "px JB, monospace"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(sym, 0, 0); }
      g.restore();
    }
  }

  // ------------------------------------------------------------ 4. fluido (WebGL metaballs con luz)
  var fc = document.getElementById("cv-fluid");
  var gl = fc.getContext("webgl", { preserveDrawingBuffer: true, premultipliedAlpha: true, alpha: true, antialias: true });
  var NB = 7, prog, uB, uRes, uPu, uLi, uLt, uDp, uGlow;
  if (gl) {
    gl.getExtension("OES_standard_derivatives");
    var vs = "attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}";
    var fs = ["#extension GL_OES_standard_derivatives : enable", "precision highp float;",
      "uniform vec3 b[" + NB + "];uniform vec2 res;uniform vec3 pu,li,lt,dp;uniform float glow;",
      "void main(){vec2 p=vec2(gl_FragCoord.x,res.y-gl_FragCoord.y);float f=0.;vec2 g=vec2(0.);",
      "for(int i=0;i<" + NB + ";i++){vec2 d=p-b[i].xy;float dd=dot(d,d)+1.;float v=b[i].z*b[i].z/dd;f+=v;g+=-2.*v*d/dd;}",
      "float w=fwidth(f);float m=smoothstep(1.-w,1.+w,f);",
      "vec3 n=normalize(vec3(-g*165./max(f*f,.6),1.));",
      "vec3 L=normalize(vec3(-.45,-.65,.62));vec3 V=vec3(0.,0.,1.);",
      "float dif=clamp(dot(n,L),0.,1.);float spe=pow(clamp(dot(reflect(-L,n),V),0.,1.),48.)*1.4+pow(clamp(dot(reflect(-L,n),V),0.,1.),6.)*.18;",
      "float fr=pow(1.-n.z,2.2);float h=clamp((f-1.)*.6,0.,1.);",
      "vec3 col=mix(dp,pu,.25+.75*dif);col=mix(col,lt,fr*.55);col+=li*spe*.9;col+=pu*h*.15;",
      "float sss=smoothstep(1.,3.,f)*.12;col+=lt*sss;",
      "float o=smoothstep(.35,1.,f)*(1.-m)*glow;",
      "vec3 c=col*m+pu*o;float a=max(m,o);gl_FragColor=vec4(c,a);}"].join("\n");
    function sh(t, s) { var o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) console.log(gl.getShaderInfoLog(o)); return o; }
    prog = gl.createProgram(); gl.attachShader(prog, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, fs)); gl.linkProgram(prog); gl.useProgram(prog);
    var buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    var loc = gl.getAttribLocation(prog, "p"); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    uB = gl.getUniformLocation(prog, "b"); uRes = gl.getUniformLocation(prog, "res"); uGlow = gl.getUniformLocation(prog, "glow");
    gl.uniform3fv(gl.getUniformLocation(prog, "pu"), PU); gl.uniform3fv(gl.getUniformLocation(prog, "li"), LI);
    gl.uniform3fv(gl.getUniformLocation(prog, "lt"), LT); gl.uniform3fv(gl.getUniformLocation(prog, "dp"), DP);
    gl.uniform2f(uRes, 1080, 1920);
  }
  var nEl = document.getElementById("fl-n");
  function balls(t) {
    var tt = t - C.f0, B = C.B, k = kickEnv(t);
    var split = ease((tt - 0.6 * B) / (1.6 * B)) * (1 - ease((tt - 5.6 * B) / (1.6 * B)));
    var cx = 540 + 40 * Math.sin(tt * 1.3), cy = 1010 + 30 * Math.sin(tt * 1.9);
    var R0 = (245 - 75 * split) * (1 + 0.07 * k), out = [cx, cy, R0];
    for (var i = 0; i < NB - 1; i++) {
      var a = i * 2 * Math.PI / (NB - 1) + tt * 1.5 + 0.5 * Math.sin(tt * 2 + i);
      var orb = split * (410 + 60 * Math.sin(tt * 3.1 + i * 1.3));
      var r = (70 + 30 * split + 14 * Math.sin(tt * 4 + i * 1.7)) * (i % 2 ? 1 : 1.2) * (1 + 0.05 * k);
      out.push(cx + Math.cos(a) * orb * 0.95, cy + Math.sin(a) * orb * 1.25, r * Math.min(1, split * 1.6));
    }
    if (nEl) nEl.textContent = split > 0.55 ? String(NB) : split > 0.25 ? "4" : "1";
    return out;
  }
  var lc = document.getElementById("cv-flab"), lx = lc.getContext("2d");
  function drawLabels(t, bb) {
    lx.clearRect(0, 0, 1080, 1920); if (!bb) return;
    lx.font = "400 22px JB, monospace"; lx.textBaseline = "middle";
    for (var i = 0; i < NB; i++) {
      var X = bb[i * 3], Y = bb[i * 3 + 1], r = bb[i * 3 + 2]; if (r < 20) continue;
      var a = Math.min(1, r / 60), ox = X + r * 0.75 + 24, oy = Y - r * 0.75 - 14;
      lx.strokeStyle = css(LT, 0.55 * a); lx.lineWidth = 2; lx.beginPath(); lx.moveTo(X + r * 0.7, Y - r * 0.7); lx.lineTo(ox, oy); lx.lineTo(ox + 150, oy); lx.stroke();
      lx.fillStyle = css(LI, 0.85 * a); lx.fillText("g" + i + " " + Math.round(X) + "," + Math.round(Y), ox + 6, oy - 16);
      lx.fillStyle = css(LT, 0.7 * a); lx.fillText("r=" + Math.round(r), ox + 6, oy + 14);
      lx.strokeStyle = css(PU, 0.5 * a); lx.setLineDash([6, 8]); lx.beginPath(); lx.arc(X, Y, r + 18, 0, 7); lx.stroke(); lx.setLineDash([]);
    }
  }
  function drawFluid(t) {
    if (!gl) { return; }
    gl.viewport(0, 0, 1080, 1920); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    if (t < C.f0 || t > C.f1) { drawLabels(t, null); return; }
    var intro = ease((t - C.f0) / 0.35), bb = balls(t);
    for (var i = 0; i < NB; i++) bb[i * 3 + 2] *= intro;
    drawLabels(t, bb);
    gl.uniform3fv(uB, new Float32Array(bb)); gl.uniform1f(uGlow, 0.35);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  }

  // ------------------------------------------------------------ 5. mapa isométrico con onda
  var ic = document.getElementById("cv-iso"), x = ic.getContext("2d");
  function drawIso(t) {
    x.clearRect(0, 0, 1080, 1920);
    if (t < C.i0 || t > C.i1) return;
    var tt = t - C.i0, N = 13, s = 58, cx = 540, cy = 640, mid = (N - 1) / 2;
    var hit = 0.32;
    var zoom = 1 + 0.06 * tt; x.save(); x.translate(540, 960); x.scale(zoom, zoom); x.translate(-540, -960);
    for (var sum = 0; sum <= 2 * (N - 1); sum++) for (var i = 0; i < N; i++) {
      var j = sum - i; if (j < 0 || j >= N) continue;
      var r = Math.hypot(i - mid, j - mid);
      var seed = Math.abs(Math.sin(i * 12.9898 + j * 78.233) * 43758.5453) % 1;
      var base = (i % 4 === 0 || j % 4 === 0) ? 8 : 30 + seed * seed * 190;      // calles bajas, edificios altos
      var front = Math.max(0, (tt - hit) * 8.5), lit = Math.max(0, Math.min(1, (front - r) / 1.2));
      var bump = Math.exp(-Math.pow(front - r, 2) * 1.5) * 26 * (tt > hit ? 1 : 0);
      var hgt = (base + bump) * (0.6 + 0.4 * ease(tt / 0.5));
      var px = cx + (i - j) * s * 0.866, py = cy + (i + j) * s * 0.5;
      var road = base < 10;
      var top = road ? mix(DP, BK, 0.3) : mix(mix(DP, PU, 0.4), LI, lit * (0.55 + 0.45 * seed)), lf = road ? mix(DP, BK, 0.5) : mix(mix(DP, BK, 0.2), PU, lit * 0.8), rt = road ? BK : mix(mix(DP, BK, 0.55), DP, lit);
      x.fillStyle = css(top); x.beginPath(); x.moveTo(px, py - hgt); x.lineTo(px + s * 0.866, py + s * 0.5 - hgt); x.lineTo(px, py + s - hgt); x.lineTo(px - s * 0.866, py + s * 0.5 - hgt); x.closePath(); x.fill();
      x.fillStyle = css(lf); x.beginPath(); x.moveTo(px - s * 0.866, py + s * 0.5 - hgt); x.lineTo(px, py + s - hgt); x.lineTo(px, py + s); x.lineTo(px - s * 0.866, py + s * 0.5); x.closePath(); x.fill();
      x.fillStyle = css(rt); x.beginPath(); x.moveTo(px + s * 0.866, py + s * 0.5 - hgt); x.lineTo(px, py + s - hgt); x.lineTo(px, py + s); x.lineTo(px + s * 0.866, py + s * 0.5); x.closePath(); x.fill();
      x.strokeStyle = css(BK, 0.35); x.lineWidth = 1.5; x.stroke();
    }
    // chincheta que cae en el centro y dispara la onda
    var py0 = cy + mid * s - 120, fall = ease(tt / hit), by = -200 + (py0 + 160) * fall;
    var bounce = tt > hit ? -40 * Math.exp(-(tt - hit) * 6) * Math.abs(Math.sin((tt - hit) * 14)) : 0;
    x.save(); x.translate(cx, by + bounce);
    x.fillStyle = css(PU); x.beginPath(); x.arc(0, -70, 56, Math.PI, 0); x.bezierCurveTo(56, -20, 10, 10, 0, 40); x.bezierCurveTo(-10, 10, -56, -20, -56, -70); x.fill();
    x.fillStyle = css(LI); x.beginPath(); x.arc(0, -72, 22, 0, 7); x.fill(); x.restore();
    if (tt > hit) { var q = (tt - hit) / 0.5; if (q < 1) { x.strokeStyle = css(LI, 1 - q); x.lineWidth = 8 * (1 - q); x.beginPath(); x.ellipse(cx, py0 + 160, 60 + 380 * q, (60 + 380 * q) * 0.5, 0, 0, 7); x.stroke(); } }
    x.restore();
  }

  function renderAt(t) { drawGlyph(t); drawFluid(t); drawIso(t); }
  window.addEventListener("hf-seek", function (e) { renderAt(e.detail.time); });
  if (window.__timelines && window.__timelines.main) window.__timelines.main.eventCallback("onUpdate", function () { renderAt(window.__timelines.main.time()); });
  renderAt(0);
})();
