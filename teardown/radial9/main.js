// Radial de 9 cilindros (4 tiempos) para BRC: motor girando, orden de encendido 1-3-5-7-9-2-4-6-8,
// corte de cilindros y despiece. Estética BRC: blanco roto, acero, latón (#B8862B) y rojo (#D7263D) para lo que trabaja.
// Una sola entrada: el ángulo del cigüeñal. Todo es función pura de t.
import {runSim} from 'teardown-kit/runtime.js';
import {createStage} from 'teardown-kit/stage3d.js';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';

const DURATION = 31;
const DEFAULTS = {duration: DURATION, fps: 30, theme: 'light', hud: {enabled: false}, director: {enabled: false}, watermark: ''};
const BG = '#F7F6F3', RED = '#D7263D', BRASS = '#B8862B';
const N = 9, ORDER = [1, 3, 5, 7, 9, 2, 4, 6, 8];
const K = {r: 40, L: 200, barrel0: 112, barrel1: 282, head1: 334};
const mm = (v) => v * 0.001;
const sm = (x) => { const u = Math.min(1, Math.max(0, x)); return u * u * u * (u * (u * 6 - 15) + 10); };
const ss = (a, b, t) => sm((t - a) / (b - a));
const mod = (a, m) => ((a % m) + m) % m;
// crank angle (deg): speeds up a little after the opening, constant otherwise; closed form so render(t) stays pure
const W0 = 150, W1 = 230; // deg/s on screen
const theta = (t) => (t < 3 ? W0 * t : W0 * 3 + W0 * (t - 3) + (W1 - W0) * (t - 3 - Math.min(2, t - 3) + (Math.min(2, t - 3) ** 2) / 4)) ;
const PHASE = {}; ORDER.forEach((c, j) => { PHASE[c] = j * 80; });
const cylAngle = (c) => (c - 1) * 40; // cylinder 1 at the top, clockwise seen from the front
const psi = (c, th) => mod(th - PHASE[c], 720);
const fireK = (c, th) => { const p = psi(c, th); return p < 70 ? Math.exp(-p / 22) : 0; };

// ------------------------------------------------------------------ the film's beats
// each segment is cut into its own clip for the edit (hard cuts on the voice), so no camera blending between them
const SEG = {open: [0, 6], front: [6, 12], cut: [12, 18], explode: [18, 24], hero: [24, 31]};
const cutK = (t) => ss(12.2, 13.0, t) * (1 - ss(17.95, 18, t));
const expK = (t) => ss(18.25, 19.3, t) * (1 - ss(20.7, 21.9, t));
const VIEW = {
  open: (u) => ({az: 30 + 22 * sm(u / 6), el: 14 + 4 * sm(u / 6), d: 2.7 - 0.3 * sm(u / 6)}),
  front: (u) => ({az: 8 - 8 * sm(u / 6), el: 5, d: 2.25 - 0.15 * sm(u / 6)}),
  cut: (u) => ({az: 28 + 10 * u / 6, el: 20, d: 1.95 - 0.1 * u / 6}),
  explode: (u) => ({az: 38 + 14 * u / 6, el: 18, d: 3.3}),
  hero: (u) => ({az: 50 + 14 * u / 7, el: 12, d: 2.55 - 0.2 * u / 7}),
};
const NAMES = Object.keys(SEG);
function cam(t) {
  let i = NAMES.findIndex((n) => t >= SEG[n][0] && t < SEG[n][1]); if (i < 0) i = NAMES.length - 1;
  const n = NAMES[i], cur = VIEW[n](t - SEG[n][0]);
  return cur;
  const p = NAMES[i - 1], prev = VIEW[p](t - SEG[p][0]);
  const k = ss(SEG[n][0], SEG[n][0] + 1.1, t);
  const o = {}; for (const key in cur) o[key] = prev[key] + (cur[key] - prev[key]) * k;
  return o;
}

runSim(DEFAULTS, async ({canvas, hud, capture}) => {
  const st = createStage(canvas, hud, {bg: BG, fov: 30, capture, exposure: 0.92, bloom: {strength: 0.35, radius: 0.4, threshold: 1.05}});
  const {renderer, scene, camera} = st;
  renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.0;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  const pm = new THREE.PMREMGenerator(renderer);
  scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;

  const steel = new THREE.MeshStandardMaterial({color: '#a3a9b0', metalness: 0.8, roughness: 0.42, envMapIntensity: 0.45});
  const darkSteel = new THREE.MeshStandardMaterial({color: '#6c7178', metalness: 0.8, roughness: 0.5, envMapIntensity: 0.5});
  const brass = new THREE.MeshStandardMaterial({color: BRASS, metalness: 0.9, roughness: 0.38, envMapIntensity: 0.6});
  const ink = new THREE.MeshStandardMaterial({color: '#1C1D21', metalness: 0.3, roughness: 0.55});
  const wood = new THREE.MeshStandardMaterial({color: '#1C1D21', metalness: 0.2, roughness: 0.5, transparent: true});
  const redTip = new THREE.MeshStandardMaterial({color: RED, metalness: 0.1, roughness: 0.45, transparent: true});
  const redGlow = new THREE.MeshBasicMaterial({color: new THREE.Color(RED).multiplyScalar(2.2), transparent: true, opacity: 0, depthWrite: false, toneMapped: false});

  scene.add(new THREE.HemisphereLight('#ffffff', '#d9d4cb', 0.9));
  const key = new THREE.DirectionalLight('#ffffff', 2.2); key.position.set(0.9, 1.6, 1.4); key.castShadow = true;
  key.shadow.mapSize.set(1024, 1024); Object.assign(key.shadow.camera, {left: -0.8, right: 0.8, top: 0.8, bottom: -0.8, near: 0.1, far: 5});
  scene.add(key);
  const fill = new THREE.DirectionalLight('#fff4e6', 0.6); fill.position.set(-1.2, 0.4, 0.8); scene.add(fill);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(6, 6), new THREE.ShadowMaterial({opacity: 0.12}));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -0.46; floor.receiveShadow = true;
  floor.material.polygonOffset = true; floor.material.polygonOffsetFactor = -1; scene.add(floor);

  const eng = new THREE.Group(); scene.add(eng);
  const shadowed = (m) => { m.castShadow = true; m.receiveShadow = true; return m; };
  const lathe = (pts, mat, seg = 40) => shadowed(new THREE.Mesh(new THREE.LatheGeometry(pts.map(([r, y]) => new THREE.Vector2(mm(r), mm(y))), seg), mat));

  // crankcase (axis along z), front cover, nose and propeller hub
  const caseG = new THREE.Group(); eng.add(caseG);
  const body = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(mm(122), mm(122), mm(130), 54), steel)); body.rotation.x = Math.PI / 2; caseG.add(body);
  for (let i = 0; i < 18; i++) { // bolts round the face
    const a = (i / 18) * Math.PI * 2, b = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(mm(6), mm(6), mm(8), 6), darkSteel));
    b.rotation.x = Math.PI / 2; b.position.set(mm(104) * Math.sin(a), mm(104) * Math.cos(a), mm(68)); caseG.add(b);
  }
  const cover = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(mm(92), mm(100), mm(40), 48), steel)); cover.rotation.x = Math.PI / 2; eng.add(cover);
  const nose = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(mm(42), mm(70), mm(70), 40), darkSteel)); nose.rotation.x = Math.PI / 2; eng.add(nose);
  const prop = new THREE.Group(); eng.add(prop);
  const hub = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(mm(46), mm(46), mm(60), 32), brass)); hub.rotation.x = Math.PI / 2; prop.add(hub);
  for (const s of [1, -1]) {
    const blade = shadowed(new THREE.Mesh(new THREE.BoxGeometry(mm(50), mm(470), mm(12)), wood));
    blade.position.y = s * mm(260); blade.rotation.y = s * 0.25; prop.add(blade);
    const tip = shadowed(new THREE.Mesh(new THREE.BoxGeometry(mm(52), mm(60), mm(14)), redTip)); tip.position.y = s * mm(480); prop.add(tip);
  }

  // nine cylinders: finned barrel, head, spark plug, two pushrods with brass ends, piston and rod inside
  const fins = []; for (let y = K.barrel0; y <= K.barrel1; y += 6) { fins.push([50, y], [72, y + 1], [72, y + 3], [50, y + 4]); }
  const cyls = [];
  for (let c = 1; c <= N; c++) {
    const g = new THREE.Group(); g.rotation.z = -THREE.MathUtils.degToRad(cylAngle(c)); eng.add(g);
    const barrelMat = steel.clone(); barrelMat.transparent = true;
    const barrelG = new THREE.Group(); g.add(barrelG);
    barrelG.add(lathe([[0.1, K.barrel0], ...fins, [0.1, K.barrel1]], barrelMat));
    const headG = new THREE.Group(); g.add(headG);
    const headMat = darkSteel.clone(); headMat.transparent = true;
    headG.add(lathe([[0.1, K.barrel1], [62, K.barrel1], [66, K.barrel1 + 16], [64, K.head1 - 20], [40, K.head1], [0.1, K.head1 + 4]], headMat));
    const plug = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(mm(9), mm(9), mm(36), 12), brass));
    plug.rotation.x = Math.PI / 2; plug.position.set(0, mm(K.barrel1 + 26), mm(70)); headG.add(plug);
    const glow = new THREE.Mesh(new THREE.SphereGeometry(mm(54), 20, 14), redGlow.clone()); glow.position.y = mm(K.barrel1 + 22); headG.add(glow);
    const rods = new THREE.Group(); g.add(rods);
    for (const sx of [-1, 1]) {
      const len = 200, rod = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(mm(5), mm(5), mm(len), 10), steel));
      rod.position.set(mm(sx * 24), mm(120 + len / 2), mm(84)); rod.rotation.x = -0.12; rods.add(rod);
      for (const e of [0, 1]) { const cap = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(mm(9), mm(9), mm(18), 12), brass)); cap.position.set(mm(sx * 24), mm(120 + e * len), mm(84 - e * 24)); rods.add(cap); }
    }
    const piston = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(mm(47), mm(47), mm(46), 28), ink)); g.add(piston);
    const crown = new THREE.Mesh(new THREE.CylinderGeometry(mm(47.5), mm(47.5), mm(4), 28), redGlow.clone()); piston.add(crown); crown.position.y = mm(24);
    const conrod = shadowed(new THREE.Mesh(new THREE.BoxGeometry(mm(14), 1, mm(10)), darkSteel)); g.add(conrod);
    cyls.push({c, g, barrelG, barrelMat, headG, headMat, glow, rods, piston, crown, conrod});
  }
  const crankPin = shadowed(new THREE.Mesh(new THREE.CylinderGeometry(mm(22), mm(22), mm(60), 20), brass)); crankPin.rotation.x = Math.PI / 2; eng.add(crankPin);
  eng.position.y = 0.0;

  const resize = () => st.resize();
  return {
    resize,
    render(t) {
      const th = theta(t), thr = THREE.MathUtils.degToRad(th);
      const ck = cutK(t), ek = expK(t);
      prop.rotation.z = -thr; wood.opacity = redTip.opacity = 1 - 0.9 * ck; prop.visible = ck < 0.97; prop.position.z = mm(150 + 380 * ek);
      nose.position.z = mm(102 + 250 * ek); cover.position.z = mm(76 + 150 * ek);
      caseG.position.z = mm(-60 * ek);
      const cp = [mm(K.r) * Math.sin(thr), mm(K.r) * Math.cos(thr)];
      crankPin.position.set(cp[0], cp[1], mm(-40 * ek));
      for (const C of cyls) {
        const a = THREE.MathUtils.degToRad(cylAngle(C.c)), rel = thr - a;
        const s = K.r * Math.cos(rel) + Math.sqrt(K.L * K.L - (K.r * Math.sin(rel)) ** 2);
        const out = 130 * ek;
        C.barrelG.position.y = mm(out); C.headG.position.y = mm(out + 70 * ek); C.rods.position.y = mm(out + 30 * ek); C.rods.position.z = mm(60 * ek);
        C.piston.position.y = mm(s + 18 + 60 * ek);
        // conrod from the crank pin (in this cylinder's frame) to the piston pin
        const px = K.r * Math.sin(rel), py = K.r * Math.cos(rel), ty = s + 60 * ek;
        C.conrod.position.set(mm(px / 2), mm((py + ty) / 2), 0);
        C.conrod.scale.y = mm(Math.hypot(px, ty - py)); C.conrod.rotation.z = Math.atan2(px, ty - py);
        C.conrod.visible = ck > 0.05 || ek > 0.05;
        C.barrelMat.opacity = 1 - 0.82 * ck; C.headMat.opacity = 1 - 0.7 * ck;
        C.barrelMat.depthWrite = ck < 0.2; C.headMat.depthWrite = ck < 0.2;
        const f = fireK(C.c, th) * (1 - ek);
        C.glow.material.opacity = f * (0.35 + 0.65 * ck); C.glow.scale.setScalar(0.7 + 0.5 * f);
        C.crown.material.opacity = f;
        C.headMat.emissive = new THREE.Color(RED); C.headMat.emissiveIntensity = f * 0.55;
      }
      const v = cam(t), az = THREE.MathUtils.degToRad(v.az), el = THREE.MathUtils.degToRad(v.el);
      camera.position.set(v.d * Math.sin(az) * Math.cos(el), v.d * Math.sin(el), v.d * Math.cos(az) * Math.cos(el));
      camera.lookAt(0, 0, mm(30 * ek)); camera.updateMatrixWorld();
      st.render();
      return {};
    },
  };
});
