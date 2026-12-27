import * as T from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'

const P = __PLAN__
const D = P.dims
const S = P.summary
const $ = s => document.querySelector(s)
const stage = $('#stage'), can = $('canvas'), tip = $('#tip')

const scene = new T.Scene()
scene.background = new T.Color(0xeaf1f5)
const root = new T.Group()
scene.add(root)

const cam = new T.PerspectiveCamera(36, 1, 5, 5000)
const renderer = new T.WebGLRenderer({ canvas: can, antialias: true })
renderer.setPixelRatio(Math.min(devicePixelRatio, 2))
renderer.shadowMap.enabled = true
renderer.shadowMap.type = T.PCFSoftShadowMap

const orbit = new OrbitControls(cam, can)
orbit.enableDamping = true
orbit.minDistance = 160
orbit.maxDistance = 1800

scene.add(new T.HemisphereLight(0xfffcf5, 0xc3d9ec, 1.55))
const sun = new T.DirectionalLight(0xfffcf2, 1.45)
sun.position.set(-220, 720, -380)
sun.castShadow = true
sun.shadow.mapSize.set(2048, 2048)
sun.shadow.bias = -0.0005
sun.shadow.normalBias = 0.8
Object.assign(sun.shadow.camera, { left: -600, right: 600, top: 600, bottom: -600, near: 20, far: 2000 })
scene.add(sun)
scene.add(new T.DirectionalLight(0xdff5ff, 0.55).position.set(420, 200, 380))

// Coordinate helper: aircraft (X aft, Y right, Z up) -> Three.js (x=X-220, y=Z, z=Y)
const V = (x, y, z) => new T.Vector3(x - 220, z, y)

const C = {
  white: 0xf4f6f1, navy: 0x103348, teal: 0x006f76, fire: 0xd94e1f,
  gold: 0xf0aa2e, carbon: 0x1a2733, wood: 0xc99152, smoke: 0xd4e3e8,
  bat: 0x17636d, esc: 0xc95252, rx: 0x2b5575, silver: 0xb6c5cc,
}

const parts = []
function addMesh(group, name, geo, color, pos = [0, 0, 0], explode = [0, 0, 0], edge = true) {
  const mat = color.isMaterial ? color : new T.MeshStandardMaterial({
    color, roughness: color === C.silver ? 0.35 : 0.62, metalness: color === C.silver ? 0.45 : 0.04, side: T.DoubleSide,
  })
  const m = new T.Mesh(geo, mat)
  m.position.copy(V(...pos))
  m.name = name
  m.castShadow = !mat.transparent
  m.receiveShadow = true
  m.userData = { orig: m.position.clone(), explode: new T.Vector3(explode[0], explode[2], explode[1]), mat }
  if (edge) {
    m.add(new T.LineSegments(new T.EdgesGeometry(geo, 28), new T.LineBasicMaterial({ color: 0x18384a, transparent: true, opacity: 0.45 })))
  }
  group.add(m)
  parts.push(m)
  return m
}

function sheetH(group, name, xy, zBot, thick, color, explode = [0, 0, 0]) {
  const sh = new T.Shape(xy.map(([x, y]) => new T.Vector2(x - 220, -y)))
  const geo = new T.ExtrudeGeometry(sh, { depth: thick, bevelEnabled: false })
  geo.rotateX(-Math.PI / 2)
  const m = addMesh(group, name, geo, color, [220, 0, zBot], explode)
  return m
}

function sheetV(group, name, xz, yCenter, thick, color, explode = [0, 0, 0]) {
  const sh = new T.Shape(xz.map(([x, z]) => new T.Vector2(x - 220, z)))
  const geo = new T.ExtrudeGeometry(sh, { depth: thick, bevelEnabled: false })
  geo.translate(0, 0, -thick / 2)
  return addMesh(group, name, geo, color, [220, yCenter, 0], explode)
}

function boxM(group, name, cx, cy, cz, lx, wy, hz, color, explode = [0, 0, 0]) {
  return addMesh(group, name, new T.BoxGeometry(lx, hz, wy), color, [cx, cy, cz], explode)
}

function rodM(group, name, a, b, r, color, explode = [0, 0, 0]) {
  const A = V(...a), B = V(...b), mid = A.clone().lerp(B, 0.5)
  const geo = new T.CylinderGeometry(r, r, A.distanceTo(B), 20)
  const m = addMesh(group, name, geo, color, [mid.x + 220, mid.z, mid.y], explode, false)
  m.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), B.clone().sub(A).normalize())
  return m
}

// Main airframe group (pivots about front skid contact point for landing pitch preview!)
const craft = new T.Group()
root.add(craft)

// Ground plane at Z = -72
const gndGroup = new T.Group()
root.add(gndGroup)
const floor = new T.Mesh(
  new T.PlaneGeometry(1600, 1600),
  new T.MeshStandardMaterial({ color: 0xdce7ec, roughness: 0.9, side: T.DoubleSide }),
)
floor.rotation.x = -Math.PI / 2
floor.position.set(0, D.skid_z - 0.2, 0)
floor.receiveShadow = true
gndGroup.add(floor)
const grid = new T.GridHelper(1200, 24, 0x9ab4c0, 0xc3d6df)
grid.position.set(0, D.skid_z, 0)
gndGroup.add(grid)

// 1. Main wing (with elevon cutouts)
const [ey0, ey1] = D.elev_y
const hx = D.hinge_x, Lx = D.length
const wingCut = [
  [0, -36], [290, -380], [Lx, -380], [Lx, -ey1], [hx, -ey1], [hx, -ey0], [Lx, -ey0],
  [Lx, ey0], [hx, ey0], [hx, ey1], [Lx, ey1], [Lx, 380], [290, 380], [0, 36],
]
sheetH(craft, 'W · 主翼 760×475×5 mm', wingCut, -2.5, 5, C.white)

// Racing stripes on wing top
for (const s of [-1, 1]) {
  const stripe = (pts, col, dz) => {
    const sh = new T.Shape(pts.map(([x, y]) => new T.Vector2(x - 220, -s * y)))
    const geo = new T.ExtrudeGeometry(sh, { depth: 0.15, bevelEnabled: false })
    geo.rotateX(-Math.PI / 2)
    addMesh(craft, '纸燕涂装', geo, col, [220, 0, 2.55 + dz], [0, 0, 0], false)
  }
  stripe([[2, 36], [290, 378], [335, 378], [92, 108]], C.navy, 0)
  stripe([[2, 36], [290, 378], [305, 378], [62, 92]], C.fire, 0.1)
  stripe([[398, ey0], [398, ey1], [417, ey1], [417, ey0]], C.teal, 0)
}

// 2. Beveled elevons pivoting cleanly at (hx, Z=+2.5)
const elevPivots = []
for (const s of [-1, 1]) {
  const piv = new T.Group()
  piv.position.copy(V(hx, 0, 2.5))
  craft.add(piv)
  // Cross-section in (dx, dz) with 45 deg underside bevel!
  const cs = new T.Shape([
    new T.Vector2(0, 0), new T.Vector2(Lx - hx, 0),
    new T.Vector2(Lx - hx, -5), new T.Vector2(5, -5),
  ])
  const geo = new T.ExtrudeGeometry(cs, { depth: ey1 - ey0, bevelEnabled: false })
  geo.translate(0, 0, s > 0 ? ey0 : -ey1)
  const em = new T.Mesh(geo, new T.MeshStandardMaterial({ color: C.smoke, roughness: 0.6, side: T.DoubleSide }))
  em.name = (s > 0 ? '右' : '左') + '升降副翼（底面45°斜切，±35°不卡死）'
  em.castShadow = em.receiveShadow = true
  em.add(new T.LineSegments(new T.EdgesGeometry(geo, 25), new T.LineBasicMaterial({ color: 0x18384a, transparent: true, opacity: 0.5 })))
  piv.add(em)
  elevPivots.push(piv)
  // Top tape hinge strip
  boxM(craft, '20 mm 纤维胶带铰链', hx, s * (ey0 + ey1) / 2, 2.75, 18, ey1 - ey0, 0.35, C.fire)
  // MG90S servo + straight pushrod + horn
  boxM(craft, 'MG90S 舵机 (17 g)', D.servo[0], s * D.servo[1], 13.5, 23, 12, 22, C.navy, [0, s * 20, 45])
  rodM(craft, '舵机拉杆', [D.servo[0] + 6, s * D.servo[1], 24], [hx + 10, s * D.servo[1], 15], 0.9, C.silver, [0, s * 20, 45])
  boxM(craft, '舵角', hx + 10, s * D.servo[1], 9, 8, 2.2, 14, C.fire, [0, s * 20, 45])
}

// 3. Upturned 78 mm wingtip fins & 45 mm rear triangular crest K
for (const s of [-1, 1]) {
  sheetV(craft, (s > 0 ? '右' : '左') + '翼尖垂尾 205×78 mm', P.fin.map(([x, z]) => [x, z + 2.5]), s * 377.5, 5, C.navy, [0, s * 75, 55])
}
sheetV(craft, 'K · 尾部中央三角背鳍 130×45 mm', P.crest.map(([x, z]) => [x, z + 2.5]), 0, 5, C.fire, [20, 0, 80])

// 4. Top spine bay (walls S1/S2, rear cover C, removable ventilated hatch H)
const hatchGroup = new T.Group()
craft.add(hatchGroup)
for (const s of [-1, 1]) {
  sheetV(craft, 'S · 机背设备舱侧壁 325×42 mm', P.spine_wall.map(([x, z]) => [x, z + 2.5]), s * D.spine_wall_y, 5, C.white, [0, s * 45, 50])
  boxM(craft, '椴木前座侧传力片 65×20 mm', 32.5, s * 20.5, 12.5, 65, 3, 20, C.wood, [-25, s * 25, 25])
}
// Rear fixed sloping cover C
const rearAng = Math.atan2(42, 120)
const cMesh = boxM(craft, 'C · 机背后斜盖', 265, 0, 23.5 + 2.5, D.rear_cover_len, D.spine_out_w, 5, C.smoke, [30, 0, 95])
cMesh.rotation.z = -rearAng
// Removable front ventilated hatch H
boxM(hatchGroup, 'H · 可拆前舱盖 205×54 mm（磁铁固定）', 102.5, 0, 47.0, D.hatch_len, D.spine_out_w, 5, C.fire, [0, 0, 130])
for (let i = 0; i < 4; i++) {
  boxM(hatchGroup, '散热通风槽', 22 + i * 11, 0, 49.7, 3.5, 34, 0.5, C.carbon, [0, 0, 130])
}

// 5. Fixed belly launch keel K0 + gussets G1/G2 + wood wear strips
sheetV(craft, 'K0 · 机腹固定手抛龙骨 346×66.5 mm', P.keel.map(([x, d]) => [x, -2.5 - d]), 0, 5, C.teal, [0, 0, -90])
for (const s of [-1, 1]) {
  sheetV(craft, 'G · 龙骨防侧倾三角加强 150×20 mm', P.keel_gusset.map(([x, d]) => [x + 10, -2.5 - d]), s * 5.0, 5, C.smoke, [0, s * 22, -60])
}
boxM(craft, '椴木腹底耐磨条 200×5.5×3 mm', 110, 0, -70.5, 200, 6, 3, C.wood, [0, 0, -110])

// 6. Direct-truss carbon rods (2 x 1 m rods!)
for (const z of [-4, 4]) {
  rodM(craft, (z > 0 ? '上' : '下') + '主碳杆 580 mm (X295)', [D.spar_x, -D.spar_half, z], [D.spar_x, D.spar_half, z], 1.5, C.carbon, [0, 0, z > 0 ? 35 : -35])
}
for (const s of [-1, 1]) {
  rodM(craft, '斜拉碳杆 389 mm（直顶前座木侧片）', [D.diag_p0[0], s * D.diag_p0[1], -4], [D.diag_p1[0], s * D.diag_p1[1], -4], 1.5, C.carbon, [0, s * 25, -45])
  boxM(craft, '椴木杆端搭片 24×16 mm', D.spar_x - 2, s * D.diag_p1[1], -6.5, 24, 16, 3, C.wood, [0, s * 25, -55])
}

// 7. Electronics ON TOP OF WING (ESC, Battery on wood floor, RX)
boxM(craft, '好盈 30A V2 电调 (38.1 g)', D.esc_x, 0, 10.5, 58, 26, 16, C.esc, [-15, 0, 75])
boxM(craft, '椴木电池受压底板 100×36 mm', D.bat[0], 0, 4.0, 100, 36, 3, C.wood, [0, 0, 45])
const batMesh = boxM(craft, '格氏 3S 2200 mAh 电池 (165.8 g)', D.bat[0], 0, 19.0, D.bat[1], D.bat[2], D.bat[3], C.bat, [0, 0, 85])
boxM(craft, '富斯 iA6B 接收机 (15 g)', D.rx_x, 0, 10.0, 48, 27, 15, C.rx, [20, 0, 70])

// 8. Front motor firewall, A2208 motor (+3.3 deg up-thrust), 6040 prop & translucent prop disc
boxM(craft, '椴木前座防火墙 50×50×3 mm', -1.5, 0, 20.5, 3, 50, 50, C.wood, [-45, 0, 10])
const motorGrp = new T.Group()
motorGrp.position.copy(V(0, 0, D.motor_z))
motorGrp.rotation.z = -THREE_DEG()
craft.add(motorGrp)
function THREE_DEG() { return Math.PI * S.up_thrust_deg / 180 }

const motorCyl = new T.Mesh(new T.CylinderGeometry(14, 14, 28, 28), new T.MeshStandardMaterial({ color: C.fire, roughness: 0.45 }))
motorCyl.rotation.z = Math.PI / 2
motorCyl.position.set(-16, 0, 0)
motorCyl.name = '新西达 A2208 KV1800 (+3.3°上拉)'
motorGrp.add(motorCyl); parts.push(motorCyl)

const shaft = new T.Mesh(new T.CylinderGeometry(3, 3, 18, 16), new T.MeshStandardMaterial({ color: C.silver, metalness: 0.6, roughness: 0.3 }))
shaft.rotation.z = Math.PI / 2
shaft.position.set(-37, 0, 0)
motorGrp.add(shaft)

const propMesh = new T.Mesh(new T.BoxGeometry(2.5, D.prop_r * 2, 13), new T.MeshStandardMaterial({ color: C.carbon, roughness: 0.4 }))
propMesh.position.set(-40, 0, 0)
propMesh.name = '6040 螺旋桨 (Ø152.4 mm)'
motorGrp.add(propMesh); parts.push(propMesh)

const diskGroup = new T.Group()
motorGrp.add(diskGroup)
const disc = new T.Mesh(
  new T.CircleGeometry(D.prop_r, 72),
  new T.MeshBasicMaterial({ color: C.fire, transparent: true, opacity: 0.18, side: T.DoubleSide, depthWrite: false }),
)
disc.rotation.y = Math.PI / 2
disc.position.set(-40, 0, 0)
diskGroup.add(disc)
const rim = new T.Mesh(new T.TorusGeometry(D.prop_r, 0.9, 8, 90), new T.MeshBasicMaterial({ color: C.fire }))
rim.rotation.y = Math.PI / 2
rim.position.set(-40, 0, 0)
diskGroup.add(rim)

// 9. Live CG marker (red bar + sphere) & NP marker (teal triangle)
const cgGrp = new T.Group()
craft.add(cgGrp)
const cgSphere = new T.Mesh(new T.SphereGeometry(6.5, 20, 16), new T.MeshStandardMaterial({ color: 0xc62828 }))
cgGrp.add(cgSphere)
const cgBar = new T.Mesh(new T.CylinderGeometry(1.3, 1.3, 240, 12), new T.MeshBasicMaterial({ color: 0xc62828 }))
cgBar.rotation.x = Math.PI / 2
cgGrp.add(cgBar)

// Camera presets
const PRESETS = [
  ['斜俯视', [-580, 460, 700], [35, 0, 0]],
  ['俯视', [20, 1020, 1], [20, 0, 0]],
  ['侧视/桨隙', [-10, 25, 920], [-10, -10, 0]],
  ['仰视/龙骨', [-480, -320, 560], [10, -20, 0]],
  ['前座特写', [-260, 140, 260], [-190, 12, 0]],
]
const vBox = $('#views')
PRESETS.forEach(([label, pos, tgt], idx) => {
  const b = document.createElement('button')
  b.textContent = label
  if (idx === 0) b.classList.add('on')
  b.onclick = () => {
    vBox.querySelectorAll('button').forEach(x => x.classList.remove('on'))
    b.classList.add('on')
    cam.position.set(...pos)
    orbit.target.set(...tgt)
    orbit.update()
  }
  vBox.appendChild(b)
})
cam.position.set(...PRESETS[0][1])
orbit.target.set(...PRESETS[0][2])

// Interactive state & live physics readout
let st = { hatch: false, xray: false, disk: true, explode: false, batX: D.bat[0], elev: 5, pitch: 0 }

function calcCG(batX) {
  let m = 0, mx = 0, mz = 0
  for (const r of P.rows) {
    const x = r.code === 'bat' ? batX : r.x
    m += r.g; mx += r.g * x; mz += r.g * r.z
  }
  return { m, x: mx / m, z: mz / m }
}

function calcClearance(pitchDeg) {
  const t = pitchDeg * Math.PI / 180
  const gap0 = (D.motor_z - D.prop_r) - D.skid_z
  const arm = pitchDeg <= 0 ? (10 - D.prop_x) : (210 - D.prop_x)
  return gap0 * Math.cos(t) + arm * Math.sin(t)
}

function refresh() {
  hatchGroup.visible = !st.hatch
  diskGroup.visible = st.disk
  gndGroup.visible = st.disk
  // Battery position
  batMesh.userData.orig.x = st.batX - 220
  // Explode & xray
  for (const m of parts) {
    if (!m.userData.orig) continue
    m.position.copy(m.userData.orig)
    if (st.explode) m.position.add(m.userData.explode)
    if (m.userData.mat) {
      m.userData.mat.transparent = st.xray
      m.userData.mat.opacity = st.xray ? 0.34 : 1.0
    }
  }
  // Elevon deflection (positive = trailing edge UP!)
  const er = st.elev * Math.PI / 180
  for (const p of elevPivots) p.rotation.z = er
  // Landing pitch about front skid contact point (X=10, Z=-72)
  const pr = st.pitch * Math.PI / 180
  const piv = V(10, 0, D.skid_z)
  craft.rotation.z = pr
  // Keep pivot fixed on the ground plane
  const off = piv.clone().applyAxisAngle(new T.Vector3(0, 0, 1), pr)
  craft.position.copy(piv).sub(off)

  // Update CG marker & live numbers
  const cg = calcCG(st.batX)
  const sm = (S.np_x - cg.x) / S.planform.mac * 100
  const clr = calcClearance(st.pitch)
  cgGrp.position.copy(V(cg.x, 0, 58))
  $('#h-mass').textContent = `${cg.m.toFixed(1)} g`
  $('#h-cg').textContent = `X${cg.x.toFixed(1)}`
  $('#h-sm').textContent = `${sm.toFixed(1)}% MAC`
  $('#v-bat').textContent = `X${st.batX} mm`
  $('#v-elev').textContent = `${st.elev >= 0 ? '+' : ''}${st.elev}°` + (st.elev === 5 ? ' (推荐上反)' : '')
  $('#v-pitch').textContent = `${st.pitch}°`
  $('#live').innerHTML =
    `重心：<b>X${cg.x.toFixed(1)} mm</b>（Z +${cg.z.toFixed(1)}）｜ 静裕度：<span class="${sm >= 6 && sm <= 10.5 ? 'ok' : 'warn'}">${sm.toFixed(1)}% MAC</span><br>` +
    `桨尖离硬地（${st.pitch}°）：<span class="${clr > 0 ? 'ok' : 'warn'}">${clr >= 0 ? '+' : ''}${clr.toFixed(1)} mm</span>` +
    (clr <= 0 ? '（已触地）' : '（安全）')
}

$('#b-hatch').onclick = e => { st.hatch = !st.hatch; e.target.classList.toggle('on', st.hatch); refresh() }
$('#b-xray').onclick = e => { st.xray = !st.xray; e.target.classList.toggle('on', st.xray); refresh() }
$('#b-disk').onclick = e => { st.disk = !st.disk; e.target.classList.toggle('on', st.disk); refresh() }
$('#b-explode').onclick = e => { st.explode = !st.explode; e.target.classList.toggle('on', st.explode); refresh() }
$('#s-bat').oninput = e => { st.batX = +e.target.value; refresh() }
$('#s-elev').oninput = e => { st.elev = +e.target.value; refresh() }
$('#s-pitch').oninput = e => { st.pitch = +e.target.value; refresh() }

// Click part inspection
const ray = new T.Raycaster(), mouse = new T.Vector2()
can.addEventListener('pointerdown', e => {
  const r = can.getBoundingClientRect()
  mouse.x = ((e.clientX - r.left) / r.width) * 2 - 1
  mouse.y = -((e.clientY - r.top) / r.height) * 2 + 1
  ray.setFromCamera(mouse, cam)
  const hit = ray.intersectObjects(parts, false)[0]
  if (hit && hit.object.name) tip.textContent = `选中零件：${hit.object.name}`
})

function resize() {
  const w = stage.clientWidth, h = stage.clientHeight
  cam.aspect = w / h
  cam.updateProjectionMatrix()
  renderer.setSize(w, h, false)
}
addEventListener('resize', resize)
resize()
refresh()

;(function loop() {
  requestAnimationFrame(loop)
  orbit.update()
  renderer.render(scene, cam)
})()
