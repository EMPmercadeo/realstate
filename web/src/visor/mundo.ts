/*
  Mundo: lo que rodea a los edificios. Solo la propiedad (01-11-2026, pedido de Ernesto: sin casas vecinas,
  sin barrio ni monte alrededor): terreno de césped con textura, las dos calles del frente del lote (C.A y
  calle de tierra, de sitio.py), los árboles y palmas del lote con follaje de tarjetas, nubes, pájaros y agua.
*/
import * as THREE from 'three';
import { Water } from 'three/examples/jsm/objects/Water.js';
import { texturas, materialCesped, materialCalle, BRUMA, type Texturas } from './realismo';
import { plantar, type Vegetal, type Especie } from './vegetacion';

// ---------- ruido ----------
function hash(x: number, y: number) { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); }
function vnoise(x: number, y: number) {
  const ix = Math.floor(x), iy = Math.floor(y), fx = x - ix, fy = y - iy;
  const u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy);
  const a = hash(ix, iy), b = hash(ix + 1, iy), c = hash(ix, iy + 1), d = hash(ix + 1, iy + 1);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
function fbm(x: number, y: number, oct = 4) { let s = 0, a = 0.5, f = 1; for (let i = 0; i < oct; i++) { s += a * vnoise(x * f, y * f); a *= 0.5; f *= 2; } return s; }
let seed = 7;
const rnd = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };

export interface Mundo { update: (t: number, dt: number, cam: THREE.Camera) => void; agua: Water[]; escenaNubes: THREE.Scene; }

// Zona plana del lote (coordenadas three.js: x = x sitio, z = -y sitio)
let LOTE = { x0: -22, x1: 62, z0: -112, z1: 30 };

export interface ConfigMundo {
  lote: { x0: number; x1: number; z0: number; z1: number };
  calles: { ancho: number; puntos: number[][] }[];
  arboles: number[][]; palmas: number[][];
  vegetacion?: (string | number)[][];
  poligono?: number[][];
  centro: number[];
}
function alturaTerreno(x: number, z: number) {
  // plano en todo el barrio (David es llano), lomas lejos y el Volcán Barú al norte (z negativo)
  const dx = Math.max(0, LOTE.x0 - x, x - LOTE.x1), dz = Math.max(0, LOTE.z0 - z, z - LOTE.z1);
  const d = Math.hypot(dx, dz);
  const k = THREE.MathUtils.smoothstep(d, 380, 720);
  if (k <= 0) return 0;
  // llanura de David: ondulaciones suaves y lomas bajas al norte; el Barú es una silueta lejana aparte
  let h = (fbm(x * 0.008 + 3, z * 0.008 + 9, 4) - 0.45) * 14;
  h += THREE.MathUtils.smoothstep(-z, 600, 1500) * 45 * (0.5 + 0.5 * fbm(x * 0.004, z * 0.004, 3));
  return Math.max(-2, h) * k;
}

type Seg = [number, number, number, number, number];     // x0 z0 x1 z1 ancho
function distSeg(x: number, z: number, x0: number, z0: number, x1: number, z1: number) {
  const dx = x1 - x0, dz = z1 - z0, L2 = dx * dx + dz * dz || 1;
  const t = Math.max(0, Math.min(1, ((x - x0) * dx + (z - z0) * dz) / L2));
  return Math.hypot(x - (x0 + t * dx), z - (z0 + t * dz));
}
// alarga una polilínea por sus dos extremos
function prolongar(p: number[][], L: number) {
  if (p.length < 2) return p;
  const ext = (a: number[], b: number[]) => { const dx = a[0] - b[0], dz = a[1] - b[1], d = Math.hypot(dx, dz) || 1; return [a[0] + (dx / d) * L, a[1] + (dz / d) * L]; };
  return [ext(p[0], p[1]), ...p, ext(p[p.length - 1], p[p.length - 2])];
}
/** cinta de calle: 3 vértices por punto (orilla, eje, orilla), UV en baldosas de `tile` metros */
function cinta(p: number[][], ancho: number, tile: number, y: number) {
  const pos: number[] = [], uv: number[] = [], col: number[] = [], idx: number[] = [];
  let largo = 0;
  for (let i = 0; i < p.length; i++) {
    const a = p[Math.max(0, i - 1)], b = p[Math.min(p.length - 1, i + 1)];
    let dx = b[0] - a[0], dz = b[1] - a[1]; const L = Math.hypot(dx, dz) || 1; dx /= L; dz /= L;
    let k = 1;
    if (i > 0 && i < p.length - 1) {      // inglete limitado
      const d1x = p[i][0] - p[i - 1][0], d1z = p[i][1] - p[i - 1][1], l1 = Math.hypot(d1x, d1z) || 1;
      const cosm = (d1x / l1) * dx + (d1z / l1) * dz; k = 1 / Math.max(0.6, Math.sqrt((1 + cosm) / 2));
    }
    if (i > 0) largo += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]);
    const nx = -dz * k, nz = dx * k;
    for (const s of [-1, 0, 1]) {
      pos.push(p[i][0] + nx * s * ancho / 2, y, p[i][1] + nz * s * ancho / 2);
      uv.push((s * ancho / 2) / tile, largo / tile);
      const c = s === 0 ? 1 : 0.72; col.push(c, c, c);
    }
    if (i > 0) { const o = (i - 1) * 3; idx.push(o, o + 1, o + 3, o + 1, o + 4, o + 3, o + 1, o + 2, o + 4, o + 2, o + 5, o + 4); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx); g.computeVertexNormals();
  return g;
}
export function crearMundo(scene: THREE.Scene, renderer: THREE.WebGLRenderer, movil: boolean, sunDir: THREE.Vector3, evitar: number[][] = [], cfg?: ConfigMundo, base = '/'): Mundo {
  const uTime = { value: 0 };
  const tex: Texturas = texturas(base, renderer);
  if (cfg) LOTE = cfg.lote;
  const C = cfg ? cfg.centro : [16, -40];
  const grupo = new THREE.Group(); grupo.name = 'mundo'; scene.add(grupo);

  // ---------- terreno ----------
  const TS = 3200, SEG = movil ? 160 : 260;
  const tg = new THREE.PlaneGeometry(TS, TS, SEG, SEG); tg.rotateX(-Math.PI / 2);
  const pos = tg.attributes.position as THREE.BufferAttribute;
  const col = new Float32Array(pos.count * 3);
  const cBosque = new THREE.Color(0.62, 0.72, 0.58), cRoca = new THREE.Color(0.62, 0.64, 0.6);
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i) + C[0], z = pos.getZ(i) + C[1];
    const h = alturaTerreno(x, z);
    pos.setX(i, x); pos.setZ(i, z); pos.setY(i, h - 0.05);
    const n = fbm(x * 0.02, z * 0.02, 3);
    const c = new THREE.Color(0.92 + 0.16 * n, 0.95 + 0.1 * n, 0.88 + 0.14 * n);
    if (h > 40) c.lerp(cBosque, THREE.MathUtils.smoothstep(h, 40, 260));
    if (h > 500) c.lerp(cRoca, THREE.MathUtils.smoothstep(h, 500, 1200));
    col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b;
  }
  tg.setAttribute('color', new THREE.BufferAttribute(col, 3));
  tg.computeVertexNormals();
  const terreno = new THREE.Mesh(tg, materialCesped(tex));
  if (cfg) {
    // la propiedad sobre un claro de césped que se funde con la bruma (no un plano verde hasta el horizonte)
    BRUMA.centro.value.set(C[0], C[1]); BRUMA.on.value = 1;
    BRUMA.r.value.set(movil ? 48 : 52, movil ? 150 : 175);
    if (scene.fog) BRUMA.color.value.copy((scene.fog as THREE.Fog).color);
  }
  terreno.receiveShadow = true; terreno.name = 'terreno'; grupo.add(terreno);

  // ---------- calles del frente: C.A (asfalto) y calle de tierra, solo junto al lote ----------
  // (01-11-2026: Ernesto pidió quitar el entorno — casas vecinas, barrio, monte — y dejar solo la propiedad)
  const segs: Seg[] = [];
  const matAsf = materialCalle(tex, 'asfalto'), matTie = materialCalle(tex, 'tierra');
  matAsf.polygonOffset = matTie.polygonOffset = true; matAsf.polygonOffsetFactor = matTie.polygonOffsetFactor = -1;
  const calle = (p: number[][], ancho: number, tipo: 'asfalto' | 'tierra', k: number) => {
    const m = new THREE.Mesh(cinta(p, ancho, tipo === 'asfalto' ? 4 : 3, 0.012 + k * 0.003), tipo === 'asfalto' ? matAsf : matTie);
    m.receiveShadow = true; grupo.add(m);
    for (let i = 0; i < p.length - 1; i++) segs.push([p[i][0], p[i][1], p[i + 1][0], p[i + 1][1], ancho]);
  };
  if (cfg) cfg.calles.forEach((c, k) => calle(prolongar(c.puntos, 10), c.ancho, k === 1 ? 'tierra' : 'asfalto', k));
  const cercaEvitar = (x: number, z: number, r: number) => evitar.some(([ex, ez]) => Math.hypot(ex - x, ez - z) < r);

  // ---------- vegetación: solo la del lote (fotos y exteriores.py) ----------
  const plantas: Vegetal[] = [];
  const add = (especie: Especie, x: number, z: number, alto: number, fija = false) => {
    // la copa de un árbol de 12 m mide ~7 m de radio: el claro alrededor de la cámara crece con la altura
    if (!fija && cercaEvitar(x, z, 4 + alto * 0.6)) return;
    plantas.push({ especie, x, y: 0, z, alto });
  };
  const frondosa = (h: number): Especie => (h < 5.2 ? 'joven' : rnd() < 0.55 ? 'mango' : 'abierto');
  if (cfg) {
    for (const [x, z, h] of cfg.arboles) add(frondosa(h), x, z, h);
    for (const [x, z, h] of cfg.palmas) add('coco', x, z, h * 1.05);
    for (const v of cfg.vegetacion ?? []) add(v[0] as Especie, v[1] as number, v[2] as number, v[3] as number, true);
  }
  plantar(grupo, plantas, tex, uTime, !movil);
  const cuenta: Record<string, number> = {}; for (const p of plantas) cuenta[p.especie] = (cuenta[p.especie] || 0) + 1;
  console.info('[mundo]', segs.length, 'tramos de calle', JSON.stringify(cuenta));

  // ---------- nubes ----------
  // las nubes van en una escena aparte (se dibujan después del post-proceso: el AO las ennegrecía)
  const escenaNubes = new THREE.Scene(); escenaNubes.fog = scene.fog;
  const nubes = new THREE.Group(); escenaNubes.add(nubes);
  const texNube = (() => {
    const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d')!;
    for (let i = 0; i < 14; i++) {
      const x = 60 + Math.random() * 136, y = 100 + Math.random() * 70, r = 30 + Math.random() * 50;
      const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, 'rgba(255,255,255,0.55)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
    }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
  })();
  const nubeDatos: { s: THREE.Sprite; v: number }[] = [];
  for (let i = 0; i < (movil ? 10 : 18); i++) {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: texNube, transparent: true, opacity: 0.85, depthWrite: false, color: '#fff6ee' }));
    const w = 120 + rnd() * 220;
    s.scale.set(w, w * 0.45, 1);
    s.position.set(-700 + rnd() * 1400, 140 + rnd() * 120, -900 + rnd() * 1100);
    nubes.add(s); nubeDatos.push({ s, v: 0.6 + rnd() * 0.9 });
  }

  // ---------- pájaros ----------
  const nP = movil ? 10 : 18;
  const gAve = new THREE.BufferGeometry();
  const av = new Float32Array([-1.2, 0, 0.2, 0, 0, 0, 0, 0, -0.5, 1.2, 0, 0.2, 0, 0, 0, 0, 0, -0.5]);
  gAve.setAttribute('position', new THREE.BufferAttribute(av, 3));
  const mAve = new THREE.MeshBasicMaterial({ color: '#2b2622', side: THREE.DoubleSide });
  const aves = new THREE.InstancedMesh(gAve, mAve, nP); aves.frustumCulled = false; grupo.add(aves);
  const aveDatos = Array.from({ length: nP }, (_, i) => ({ ph: i * 0.7, r: 95 + rnd() * 70, h: 48 + rnd() * 30, off: rnd() * 6.28, s: 0.8 + rnd() * 0.5 }));

  // ---------- agua ----------
  const agua: Water[] = [];
  function crearAgua(mesh: THREE.Mesh) {
    mesh.geometry.computeBoundingBox();
    const bb = mesh.geometry.boundingBox!.clone().applyMatrix4(mesh.matrixWorld);
    const w = bb.max.x - bb.min.x, d = bb.max.z - bb.min.z;
    const geo = (mesh.geometry as any).parameters?.radiusTop !== undefined
      ? new THREE.CircleGeometry(Math.max(w, d) / 2, 48)
      : new THREE.PlaneGeometry(w, d);
    const water = new Water(geo, {
      textureWidth: movil ? 256 : 512, textureHeight: movil ? 256 : 512,
      waterNormals: texturaNormalesAgua(),
      sunDirection: sunDir.clone(), sunColor: 0xfff1d6, waterColor: 0x2a7f9a, distortionScale: 0.5, fog: true,
    });
    water.rotation.x = -Math.PI / 2;
    water.position.set((bb.min.x + bb.max.x) / 2, bb.max.y + 0.02, (bb.min.z + bb.max.z) / 2);
    (water.material as THREE.ShaderMaterial).uniforms.size.value = 10;
    (water.material as THREE.ShaderMaterial).uniforms.alpha.value = 0.95;
    grupo.add(water); agua.push(water); mesh.visible = false;
  }

  function update(t: number, dt: number) {
    uTime.value = t;
    for (const n of nubeDatos) { n.s.position.x += n.v * dt * 2; if (n.s.position.x > 800) n.s.position.x = -800; }
    const o = new THREE.Object3D();
    aveDatos.forEach((a, i) => {
      const ang = t * 0.12 * a.s + a.off;
      o.position.set(C[0] + Math.cos(ang) * a.r + Math.sin(t * 0.5 + a.ph) * 6, a.h + Math.sin(t * 0.7 + a.ph) * 3, C[1] + Math.sin(ang) * a.r * 0.8);
      o.rotation.set(0, -ang + Math.PI / 2, Math.sin(t * 9 + a.ph) * 0.55);
      o.scale.setScalar(0.7); o.updateMatrix(); aves.setMatrixAt(i, o.matrix);
    });
    aves.instanceMatrix.needsUpdate = true;
    for (const w of agua) (w.material as THREE.ShaderMaterial).uniforms.time.value = t * 0.6;
  }

  return { update, agua, crearAgua, escenaNubes } as Mundo & { crearAgua: typeof crearAgua };
}

function texturaNormalesAgua() {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d')!;
  const img = g.createImageData(256, 256);
  for (let y = 0; y < 256; y++) for (let x = 0; x < 256; x++) {
    const i = (y * 256 + x) * 4;
    const nx = fbm(x / 23, y / 23, 3) - fbm((x + 1) / 23, y / 23, 3);
    const ny = fbm(x / 23, y / 23, 3) - fbm(x / 23, (y + 1) / 23, 3);
    img.data[i] = 128 + nx * 900; img.data[i + 1] = 128 + ny * 900; img.data[i + 2] = 255; img.data[i + 3] = 255;
  }
  g.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}
