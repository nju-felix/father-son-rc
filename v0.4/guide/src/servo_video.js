import * as THREE from 'three';

const canvas = document.getElementById('gl');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.setSize(720, 1280, false);
renderer.setPixelRatio(1);
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(44, 720 / 1280, 1, 2500);

// Clean bright studio lights
scene.add(new THREE.HemisphereLight(0xffffff, 0xdbeafe, 1.9));
const sun = new THREE.DirectionalLight(0xfffbeb, 1.65);
sun.position.set(-180, 420, 260);
scene.add(sun);
const fill = new THREE.DirectionalLight(0xe0f2fe, 1.0);
fill.position.set(220, 180, -260);
scene.add(fill);

// Local scene coordinates centered around right wing servo zone (origin = X359, Y215, Z0 in airframe -> glTF X=x-359, Y=z, Z=-(y-215))
// Wait: let's work directly in clean local mm where:
// x = aft (+X toward elevon/tail, 0 = servo X359, -33 = RT carbon spar X326, +105 = elevon hinge X464, +119 = horn X478)
// y = up (+Y up, 0 = wing top surface Z+2.5!)
// z = inward/outward: -Z = outward toward right wingtip! (shaft points -Z, arm at z = -15.5, servo body z = -12..+10)

function makeBox(w, h, d, color, edgeAlpha = 0.30, extra = {}) {
  const geo = new THREE.BoxGeometry(w, h, d);
  const mat = new THREE.MeshStandardMaterial({
    color,
    roughness: extra.roughness ?? 0.62,
    metalness: extra.metalness ?? 0.05,
    transparent: true,
    opacity: extra.opacity ?? 1,
    side: THREE.DoubleSide,
  });
  const m = new THREE.Mesh(geo, mat);
  if (edgeAlpha > 0) {
    const e = new THREE.LineSegments(
      new THREE.EdgesGeometry(geo, 25),
      new THREE.LineBasicMaterial({ color: 0x1e293b, transparent: true, opacity: edgeAlpha })
    );
    m.add(e);
  }
  return m;
}

// 1. Wing section A (foam panel top surface at y = 0, thickness 5 mm down to -5)
const wing = makeBox(240, 5, 220, 0xf8faf8, 0.22, { roughness: 0.78 });
wing.position.set(-15, -2.5, 0);
scene.add(wing);

// Subtle workshop grid below wing
const grid = new THREE.GridHelper(420, 21, 0x94a3b8, 0xcbd5e1);
grid.position.set(15, -18, 0);
grid.material.transparent = true;
grid.material.opacity = 0.28;
scene.add(grid);

// 2. Top main carbon spar RT at x = -33 (X326)
const sparGeo = new THREE.CylinderGeometry(1.5, 1.5, 220, 20);
sparGeo.rotateX(Math.PI / 2);
const spar = new THREE.Mesh(sparGeo, new THREE.MeshStandardMaterial({ color: 0x26323d, roughness: 0.4 }));
spar.position.set(-33, 1.5, 0);
scene.add(spar);

// Spar cross-tape strip
const sparTape = makeBox(20, 0.4, 20, 0x14b8a6, 0.15);
sparTape.position.set(-33, 3.1, 35);
scene.add(sparTape);

// 3. Elevon ER hinged at x = +105 (X464), top surface at y = 0
const elevPivot = new THREE.Group();
elevPivot.position.set(105, 0, 0);
scene.add(elevPivot);

const elevMesh = makeBox(61, 5, 190, 0xdff0ee, 0.28, { roughness: 0.72 });
elevMesh.position.set(30.5, -2.5, 0);
elevPivot.add(elevMesh);

// Elevon fiberglass hinge tape along x = 105
const hingeTape = makeBox(20, 0.4, 190, 0x14b8a6, 0.15);
hingeTape.position.set(105, 0.25, 0);
scene.add(hingeTape);

// Control horn on elevon at x = +14 from hinge (X478), z = -15.5 (aligned with upright servo arm!)
const hornGroup = new THREE.Group();
hornGroup.position.set(14, 0, -15.5);
elevPivot.add(hornGroup);
const hornBase = makeBox(14, 1.6, 10, 0xea580c, 0.25);
hornBase.position.set(0, 0.8, 0);
const hornFin = makeBox(10, 16, 2.2, 0xea580c, 0.25);
hornFin.position.set(0, 8, 0);
const hornHole = new THREE.Mesh(
  new THREE.CylinderGeometry(1.3, 1.3, 2.8, 16).rotateX(Math.PI / 2),
  new THREE.MeshBasicMaterial({ color: 0xffffff })
);
hornHole.position.set(0, 14, 0);
hornGroup.add(hornBase, hornFin, hornHole);

// 4. Target Zone outline on wing (x = 0, z = -1, size 24 x 22)
const targetPad = makeBox(26, 0.25, 24, 0x0ea5e9, 0.0, { opacity: 0.26 });
targetPad.position.set(0, 0.14, -1);
scene.add(targetPad);
const targetOutline = new THREE.LineSegments(
  new THREE.EdgesGeometry(new THREE.BoxGeometry(26, 0.3, 24)),
  new THREE.LineBasicMaterial({ color: 0x0284c7 })
);
targetOutline.position.set(0, 0.2, -1);
scene.add(targetOutline);

// Alignment guide line along z = -15.5 (from servo arm straight to horn!)
const alignLine = makeBox(130, 0.3, 1.1, 0xf97316, 0.0, { opacity: 0.75 });
alignLine.position.set(55, 0.2, -15.5);
scene.add(alignLine);

// 5. Orange Foam Glue layer on wing (appears in Step 3)
const gluePad = makeBox(24, 0.6, 20, 0xea580c, 0.0, { opacity: 0.82, roughness: 0.25 });
gluePad.position.set(0, 0.3, 0);
gluePad.visible = false;
scene.add(gluePad);

// 6. Side-lying MG90S Servo Assembly Group
// Body: 22.8 (x) x 12.2 (y) x 22.0 (z), shaft at x=+5.5, y=+6.1, pointing -Z to z=-15.5
const servoGroup = new THREE.Group();
scene.add(servoGroup);

// Main blue-black MG90S housing (z from -12 to +10 -> center z = -1, y from 0.5 to 12.7 -> center y = 6.6)
const svBody = makeBox(22.8, 12.2, 22.0, 0x1e293b, 0.38, { roughness: 0.42, metalness: 0.15 });
svBody.position.set(0, 6.6, -1);
servoGroup.add(svBody);

// Blue translucent-feel MG90S top cap accent
const svCap = makeBox(23.0, 12.4, 6.0, 0x0284c7, 0.3, { roughness: 0.35 });
svCap.position.set(0, 6.6, -9);
servoGroup.add(svCap);

// Mounting ears (front & rear on side-lying body)
const svEars = makeBox(32.2, 12.0, 2.4, 0x0f172a, 0.35);
svEars.position.set(0, 6.6, -6.5);
servoGroup.add(svEars);

// Metal gear output shaft pointing OUTWARD (-Z) toward wingtip!
const shaftGeo = new THREE.CylinderGeometry(2.7, 2.7, 4.2, 20);
shaftGeo.rotateX(Math.PI / 2);
const svShaft = new THREE.Mesh(shaftGeo, new THREE.MeshStandardMaterial({ color: 0xe2e8f0, metalness: 0.7, roughness: 0.25 }));
svShaft.position.set(5.5, 6.6, -13.8);
servoGroup.add(svShaft);

// Servo wire coming out inward side (+Z)
const wireGeo = new THREE.CylinderGeometry(1.1, 1.1, 24, 12);
wireGeo.rotateX(Math.PI / 2);
const svWire = new THREE.Mesh(wireGeo, new THREE.MeshStandardMaterial({ color: 0x10b981, roughness: 0.5 }));
svWire.position.set(-4, 4.5, 22);
servoGroup.add(svWire);

// Outward shaft direction arrow (visible in Step 1)
const arrowGroup = new THREE.Group();
const arrowStem = new THREE.Mesh(
  new THREE.CylinderGeometry(1.0, 1.0, 14, 12).rotateX(Math.PI / 2),
  new THREE.MeshBasicMaterial({ color: 0xef4444 })
);
arrowStem.position.set(5.5, 6.6, -24);
const arrowHead = new THREE.Mesh(
  new THREE.ConeGeometry(3.2, 7.5, 16).rotateX(-Math.PI / 2),
  new THREE.MeshBasicMaterial({ color: 0xef4444 })
);
arrowHead.position.set(5.5, 6.6, -34);
arrowGroup.add(arrowStem, arrowHead);
arrowGroup.visible = false;
servoGroup.add(arrowGroup);

// 7. Creamy-yellow Masking Tape Wrap (美纹纸胶带) — animated piece by piece around servo housing!
const maskGroup = new THREE.Group();
servoGroup.add(maskGroup);
const maskBottom = makeBox(23.4, 0.55, 18.5, 0xfde68a, 0.25, { roughness: 0.85 });
maskBottom.position.set(0, 0.28, 0.6);
const maskFront = makeBox(0.55, 12.8, 18.5, 0xfde68a, 0.25, { roughness: 0.85 });
maskFront.position.set(-11.65, 6.6, 0.6);
const maskTop = makeBox(23.4, 0.55, 18.5, 0xfde68a, 0.25, { roughness: 0.85 });
maskTop.position.set(0, 12.95, 0.6);
const maskRear = makeBox(0.55, 12.8, 18.5, 0xfde68a, 0.25, { roughness: 0.85 });
maskRear.position.set(11.65, 6.6, 0.6);
maskGroup.add(maskBottom, maskFront, maskTop, maskRear);
maskGroup.visible = false;

// 8. Teal Longitudinal 55x20mm Fiberglass Tape Hold-Down Strip (along X, clear of shaft!)
const fibGroup = new THREE.Group();
scene.add(fibGroup);
const fibTop = makeBox(24.2, 0.5, 19.5, 0x14b8a6, 0.25, { roughness: 0.45 });
fibTop.position.set(0, 13.45, 0.6);
const fibFrontDrop = makeBox(0.5, 13.2, 19.5, 0x14b8a6, 0.22);
fibFrontDrop.position.set(-12.0, 6.8, 0.6);
const fibRearDrop = makeBox(0.5, 13.2, 19.5, 0x14b8a6, 0.22);
fibRearDrop.position.set(12.0, 6.8, 0.6);
const fibFrontTail = makeBox(15.0, 0.5, 19.5, 0x14b8a6, 0.22);
fibFrontTail.position.set(-19.5, 0.28, 0.6);
const fibRearTail = makeBox(15.0, 0.5, 19.5, 0x14b8a6, 0.22);
fibRearTail.position.set(19.5, 0.28, 0.6);
fibGroup.add(fibTop, fibFrontDrop, fibRearDrop, fibFrontTail, fibRearTail);
fibGroup.visible = false;

// 9. Upright Single Servo Arm (pivots around Z-axis at shaft [5.5, 6.6, -15.5]!)
const armPivot = new THREE.Group();
armPivot.position.set(5.5, 6.6, -15.5);
servoGroup.add(armPivot);
const armHub = new THREE.Mesh(
  new THREE.CylinderGeometry(3.2, 3.2, 2.2, 18).rotateX(Math.PI / 2),
  new THREE.MeshStandardMaterial({ color: 0xf8fafc, roughness: 0.35 })
);
const armBlade = makeBox(4.2, 16.5, 2.0, 0xf8fafc, 0.32, { roughness: 0.35 });
armBlade.position.set(0, 8.2, 0);
const armPin = new THREE.Mesh(
  new THREE.CylinderGeometry(1.4, 1.4, 3.2, 14).rotateX(Math.PI / 2),
  new THREE.MeshStandardMaterial({ color: 0x475569, metalness: 0.6 })
);
armPin.position.set(0, 14.5, 0);
armPivot.add(armHub, armBlade, armPin);
armPivot.visible = false;

// 10. Dynamic Steel Pushrod connecting armPin -> hornHole
const rodMat = new THREE.MeshStandardMaterial({ color: 0x64748b, metalness: 0.75, roughness: 0.25 });
const rodGeo = new THREE.CylinderGeometry(0.95, 0.95, 1, 12);
const pushrod = new THREE.Mesh(rodGeo, rodMat);
pushrod.visible = false;
scene.add(pushrod);

function updatePushrod() {
  const p1 = new THREE.Vector3(0, 14.5, 0);
  armPivot.localToWorld(p1);
  const p2 = new THREE.Vector3(0, 14, 0);
  hornGroup.localToWorld(p2);
  const dir = p2.clone().sub(p1);
  const len = dir.length();
  pushrod.position.copy(p1).addScaledVector(dir, 0.5);
  pushrod.scale.set(1, len, 1);
  pushrod.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize());
}

// Easing helpers
const clamp01 = v => Math.max(0, Math.min(1, v));
const ease = t => 1 - Math.pow(1 - clamp01(t), 3);
const smoothstep = (a, b, x) => {
  const t = clamp01((x - a) / (b - a));
  return t * t * (3 - 2 * t);
};

// HUD elements
const stepPill = document.getElementById('stepPill');
const progFill = document.getElementById('progFill');
const capTitle = document.getElementById('capTitle');
const capBody = document.getElementById('capBody');
const capTag = document.getElementById('capTag');

const SCENES = [
  { t0: 0.0,  t1: 3.5,  pill: '定位基准', tag: '📍 翼顶 X359 · 对准副翼中线', tagBg: '#0284c7',
    title: '0. 找准舵机贴装位置',
    body: '在上主碳杆 (X326) 后方 33 mm 处留出无颜料裸翼面，让摇臂线正对后方副翼舵角。' },
  { t0: 3.5,  t1: 8.0,  pill: '第 1 / 5 步', tag: '📐 宽面贴翼 · 轴朝翼尖', tagBg: '#ea580c',
    title: '1. 侧卧躺平，认准转轴方向',
    body: '把 MG90S 宽大侧面（23×22 mm）朝下躺平，输出轴指向翼尖外侧，重心低、接触面积大一倍！' },
  { t0: 8.0,  t1: 12.5, pill: '第 2 / 5 步', tag: '🟡 美纹纸胶带（米黄色纸胶带）', tagBg: '#ca8a04',
    title: '2. 外壳先缠一圈美纹纸',
    body: '用米黄色美纹纸胶带紧贴机身缠一圈（避开转轴和电线根），以后坏了撕纸无损换新、不撕烂泡沫！' },
  { t0: 12.5, t1: 17.0, pill: '第 3 / 5 步', tag: '🟠 透明航模泡沫胶', tagBg: '#ea580c',
    title: '3. 薄涂泡沫胶，压平贴紧裸翼',
    body: '在美纹纸底面薄涂一层透明泡沫胶，对准 X359 放平压实，静置固化（切记翼面无颜料）。' },
  { t0: 17.0, t1: 21.5, pill: '第 4 / 5 步', tag: '🟢 55×20 mm 竖纹纤维胶带', tagBg: '#0d9488',
    title: '4. 沿前后方向跨贴纤维胶带锁死',
    body: '固化后剪一段 55×20 mm 纤维胶带，沿机头→机尾方向跨过外壳（完全避开转轴），两端压牢翼面。' },
  { t0: 21.5, t1: 26.0, pill: '第 5 / 5 步', tag: '⚫ 拆桨通电回中 · 直推直拉', tagBg: '#1e293b',
    title: '5. 拆桨回中，装竖直单臂连钢丝拉杆',
    body: '开遥控器 Elevon 混控通电回中后，装竖直朝上的单边摇臂并连好钢丝拉杆，上下摆舵顺滑无卡滞！' },
];

function setCamera(pos, tgt) {
  camera.position.set(pos[0], pos[1], pos[2]);
  camera.lookAt(tgt[0], tgt[1], tgt[2]);
}

window.renderAt = function(t) {
  // Update HUD
  const sc = SCENES.find(s => t >= s.t0 && t < s.t1) || SCENES[SCENES.length - 1];
  stepPill.textContent = sc.pill;
  capTag.textContent = sc.tag;
  capTag.style.background = sc.tagBg;
  capTitle.textContent = sc.title;
  capBody.textContent = sc.body;
  progFill.style.width = `${clamp01(t / 26.0) * 100}%`;

  // Reset dynamic states
  targetPad.visible = true;
  targetOutline.visible = true;
  alignLine.visible = true;
  gluePad.visible = false;
  servoGroup.visible = false;
  servoGroup.position.set(0, 0, 0);
  servoGroup.rotation.set(0, 0, 0);
  arrowGroup.visible = false;
  maskGroup.visible = false;
  fibGroup.visible = false;
  fibGroup.position.set(0, 0, 0);
  armPivot.visible = false;
  armPivot.rotation.set(0, 0, 0);
  pushrod.visible = false;
  elevPivot.rotation.set(0, 0, 0);

  // Scene 0 (0 - 3.5s): Wing target zone overview (shows RT spar, X359 target, horn & elevon)
  if (t < 3.5) {
    const p = t / 3.5;
    const ang = -0.25 + p * 0.45;
    setCamera([40 + Math.sin(ang) * 140, 320 - p * 40, -240 * Math.cos(ang)], [38, 0, -5]);
    targetPad.material.opacity = 0.18 + 0.18 * Math.sin(t * 7);
  }
  // Scene 1 (3.5 - 8.0s): Servo flies in and lays flat on its side, shaft outward
  else if (t < 8.0) {
    const u = ease((t - 3.5) / 1.8);
    servoGroup.visible = true;
    servoGroup.position.set(0, 48 * (1 - u) + 12 * u, 0);
    servoGroup.rotation.x = (1 - u) * (-Math.PI / 2);
    arrowGroup.visible = t > 5.2;
    const pulse = Math.sin((t - 5.2) * 8) * 2.5;
    arrowGroup.position.z = pulse;
    const orbit = (t - 3.5) / 4.5;
    setCamera([-125 + orbit * 55, 130, -175 + orbit * 30], [2, 10, -10]);
  }
  // Scene 2 (8.0 - 12.5s): Wrap masking tape around housing!
  else if (t < 12.5) {
    servoGroup.visible = true;
    servoGroup.position.set(0, 18, 0);
    maskGroup.visible = true;
    const p = (t - 8.0) / 3.2;
    maskBottom.visible = p > 0.05;
    maskBottom.scale.x = clamp01((p - 0.05) / 0.22);
    maskFront.visible = p > 0.27;
    maskFront.scale.y = clamp01((p - 0.27) / 0.22);
    maskTop.visible = p > 0.49;
    maskTop.scale.x = clamp01((p - 0.49) / 0.22);
    maskRear.visible = p > 0.71;
    maskRear.scale.y = clamp01((p - 0.71) / 0.22);
    const ang = -0.35 + (t - 8.0) * 0.26;
    setCamera([Math.sin(ang) * 145 - 50, 115, Math.cos(ang) * 155], [0, 22, -2]);
  }
  // Scene 3 (12.5 - 17.0s): Apply orange foam glue & press servo down flat onto wing
  else if (t < 17.0) {
    servoGroup.visible = true;
    maskGroup.visible = true;
    maskBottom.scale.set(1, 1, 1); maskFront.scale.set(1, 1, 1);
    maskTop.scale.set(1, 1, 1); maskRear.scale.set(1, 1, 1);

    gluePad.visible = true;
    const gIn = ease((t - 12.5) / 1.1);
    gluePad.scale.set(gIn, 1, gIn);

    const drop = ease((t - 14.0) / 1.4);
    servoGroup.position.set(0, 26 * (1 - drop), 0);
    setCamera([-140, 125, 165], [4, 10, -2]);
  }
  // Scene 4 (17.0 - 21.5s): Longitudinal 55x20mm fiberglass tape glides down along X
  else if (t < 21.5) {
    servoGroup.visible = true;
    maskGroup.visible = true;
    gluePad.visible = true;
    fibGroup.visible = true;

    const drop = ease((t - 17.2) / 1.6);
    fibGroup.position.set(0, 38 * (1 - drop), 0);
    const press = smoothstep(18.8, 20.0, t);
    fibFrontTail.scale.x = 0.2 + 0.8 * press;
    fibRearTail.scale.x = 0.2 + 0.8 * press;
    const orbit = (t - 17.0) / 4.5;
    setCamera([-135 + orbit * 85, 130, 175 - orbit * 65], [2, 10, -2]);
  }
  // Scene 5 (21.5 - 26.0s): Upright arm + pushrod + LIVE elevon actuation demo!
  else {
    servoGroup.visible = true;
    maskGroup.visible = true;
    gluePad.visible = true;
    fibGroup.visible = true;
    armPivot.visible = true;
    pushrod.visible = true;

    const armDrop = ease((t - 21.5) / 0.7);
    armPivot.position.set(5.5, 6.6, -15.5 - 16 * (1 - armDrop));

    let swing = 0;
    if (t > 22.3) {
      swing = Math.sin((t - 22.3) * 4.2) * 0.46; // ±26 deg
    }
    armPivot.rotation.z = -swing;
    elevPivot.rotation.z = -swing * 0.92;

    scene.updateMatrixWorld(true);
    updatePushrod();

    const orbit = (t - 21.5) / 4.5;
    setCamera([35 + orbit * 45, 195 - orbit * 20, -340 + orbit * 65], [56, 8, -10]);
  }

  renderer.render(scene, camera);
};

// Initial frame
window.renderAt(0);
document.body.dataset.ready = 'true';
