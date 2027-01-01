import {panel} from '../../joints/panel.js'
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { STEPS, GLUE_META } from './steps_data.js';
import { setupWoodSheets } from './wood_sheets.js';

const META = __META__;
const GLB_B64 = __GLB__;
const glbBytes = Uint8Array.from(atob(GLB_B64), c => c.charCodeAt(0));

const $ = id => document.getElementById(id);
const joints = panel(true,(step,id)=>goToStep(+step-1,true,id))
const showWoodSheets = setupWoodSheets();
$('panelScroll').insertAdjacentHTML('afterbegin',
  '<section id="noseChoice" hidden><b>实机已修 · 双层防火墙共 6 mm</b><div>两层粘合，十字架螺栓穿透两层，未装报警器实称 557 g。下方原设计仍显示单板，N86 为另一方案。</div><a href="./repair/">看实机分层示意 ↗</a>　<a href="./cg/">量重心 ↗</a>　<a href="./nose/">备选 N86 ↗</a></section>');
const midNotes = {
  2: '原版用 11 片。若试装中舱桥架，另留 4 片的材料，先看下料图。',
  7: '选中舱桥架时，跳过本页电池带口、带口补片和舱底毛面。先试摆，保留舵机过线。',
  9: '当前图为原版 X129。试装中舱时改用 X143 桥板双带，电调与接收机保留原位。',
  10: '原版估算 X187.4。装中舱架后暂估 X190.3，用实测复核。两者均未验证可飞范围。'
};
$('panelScroll').insertAdjacentHTML('afterbegin',
  '<section id="midChoice" hidden><b>电池固定二选一</b><div id="midNote"></div><a href="./mid/">中舱试装 3D ↗</a>　<a href="./mid/DD01-M143-A4.pdf">中舱 A4 图纸 ↗</a></section>');
$('panelScroll').insertAdjacentHTML('afterbegin',
  '<section id="servoCn" hidden><b>中文 FS-i6X · 拆桨调舵</b><div>先检查升降和滚转，再调两根拉杆。</div><a href="./servo-cn/">跟做教程 ↗</a>　<a href="./servo-cn/#p7">判断舵向 ↗</a>　<a href="./servo-cn/DD01-FSi6X-CN.pdf">A4 图解 ↗</a></section>');
const stageEl = $('stage');
const canvas = $('gl');

// App state
const STORE_KEY = 'dd01_guide_done_v1';
let doneSteps = new Set(JSON.parse(localStorage.getItem(STORE_KEY) || '[]'));
let currentIdx = 0; // 0..9
let isExploded = false;
let isXray = false;
let isFullPlane = false;
let isHatchOpen = false;
let showCG = false;
let showProp = false;
let selectedPartId = null;

// Animation targets
let explodeAmt = 0, explodeTarget = 0;
let hatchAmt = 0, hatchTarget = 0;
let camLerp = null;

// Three.js objects
let scene, camera, renderer, controls, rootGroup, hatchPivot, cgGroup;
const partMap = new Map(); // id -> { mesh, basePos, meta, origColor, edge }

// Coordinate helper: airframe (X, Y, Z) mm -> glTF (X, Z, -Y) mm
const airToGltf = ([x, y, z]) => new THREE.Vector3(x, z, -y);

function init3D() {
  scene = new THREE.Scene();

  renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;

  camera = new THREE.OrthographicCamera(-400, 400, 300, -300, 1, 6000);
  controls = new OrbitControls(camera, canvas);
  controls.enableDamping = true;
  controls.dampingFactor = 0.1;
  controls.screenSpacePanning = true;
  controls.minZoom = 0.45;
  controls.maxZoom = 8.0;

  // Cancel scripted camera fly-to when user grabs the viewport
  controls.addEventListener('start', () => { camLerp = null; });

  // Clean 3-point studio lighting (bright & crisp on both phone GPU and software WebGL)
  scene.add(new THREE.HemisphereLight(0xffffff, 0xdbeafe, 1.85));
  const keyLight = new THREE.DirectionalLight(0xfffbeb, 1.65);
  keyLight.position.set(-450, 950, 520);
  scene.add(keyLight);

  const rimLight = new THREE.DirectionalLight(0xe0f2fe, 1.05);
  rimLight.position.set(420, -520, -480);
  scene.add(rimLight);

  // Subtle workshop grid at floor level (Z = -78 mm -> y = -78)
  const grid = new THREE.GridHelper(1100, 22, 0x94a3b8, 0xcbd5e1);
  grid.position.set(250, -78, 0);
  grid.material.transparent = true;
  grid.material.opacity = 0.35;
  scene.add(grid);
  controls.addEventListener('change', () => { grid.visible = camera.position.y >= -78; });

  rootGroup = new THREE.Group();
  scene.add(rootGroup);

  // Hatch hinge pivot at airframe [0, -29, 50.5] -> glTF [0, 50.5, +29.0]
  const piv = airToGltf(META.hatch_pivot);
  hatchPivot = new THREE.Group();
  hatchPivot.position.copy(piv);
  rootGroup.add(hatchPivot);

  // Bench marks in whole millimetres. The actual CG must be measured.
  cgGroup = new THREE.Group();
  cgGroup.position.set(Math.round(META.cg_x), 0, 0);
  const cgMat = new THREE.MeshBasicMaterial({ color: 0xcf4b12, depthTest: false, transparent: true, opacity: 0.92 });
  const cgBall = new THREE.Mesh(new THREE.SphereGeometry(7, 20, 16), cgMat);
  const cgBar = new THREE.Mesh(new THREE.CylinderGeometry(1.6, 1.6, 460, 16), cgMat);
  cgBar.rotation.x = Math.PI / 2;
  cgBall.renderOrder = 20;
  cgBar.renderOrder = 19;
  cgGroup.add(cgBall, cgBar);
  // Display markers, not physical holes. Both underside contacts are at Z -2.5.
  for(const y of [-100, 100]){
    const mark = new THREE.Group();
    mark.position.copy(airToGltf([0, y, -2.5]));
    for(const [r, color, order] of [[15, 0x102e40, 21], [13, 0xffffff, 22], [10, 0x00796f, 23]]){
      const part = new THREE.Mesh(new THREE.SphereGeometry(r, 24, 16),
        new THREE.MeshBasicMaterial({ color, transparent: true, depthTest: false, depthWrite: false }));
      part.renderOrder = order;
      mark.add(part);
    }
    cgGroup.add(mark);
  }
  cgGroup.visible = false;
  rootGroup.add(cgGroup);

  // Load embedded GLB
  const loader = new GLTFLoader();
  loader.parse(glbBytes.buffer, '', gltf => {
    const meshes = [];
    gltf.scene.traverse(obj => { if (obj.isMesh) meshes.push(obj); });

    for (const m of meshes) {
      const id = m.name;
      const pMeta = META.parts[id];
      if (!pMeta) continue;

      // Convert metres -> mm and recompute crisp unit vertex normals
      m.geometry.scale(1000, 1000, 1000);
      m.geometry.computeVertexNormals();
      m.position.set(0, 0, 0);
      m.rotation.set(0, 0, 0);
      m.scale.set(1, 1, 1);

      const col = new THREE.Color(pMeta.color);
      m.material = new THREE.MeshStandardMaterial({
        color: col,
        roughness: pMeta.group === 'pp' || pMeta.group === 'wood' ? 0.68 : 0.40,
        metalness: pMeta.group === 'gear' ? 0.18 : 0.03,
        transparent: true,
        opacity: 1.0,
        side: THREE.DoubleSide,
      });

      // Crisp subtle CAD outlines
      const edges = new THREE.LineSegments(
        new THREE.EdgesGeometry(m.geometry, 26),
        new THREE.LineBasicMaterial({ color: 0x1e293b, transparent: true, opacity: 0.28 })
      );
      m.add(edges);

      if (pMeta.group === 'hatch') {
        m.position.set(-piv.x, -piv.y, -piv.z);
        hatchPivot.add(m);
      } else {
        rootGroup.add(m);
      }

      partMap.set(id, {
        mesh: m,
        basePos: m.position.clone(),
        meta: pMeta,
        origColor: col.clone(),
        edge: edges,
      });
    }

    setupPicker();
    resize();
    joints.init({renderer,canvas,controls,source:k=>partMap.get(k).mesh,prepare(){
      if(isExploded){
        isExploded=false;explodeAmt=explodeTarget=0
        for(const e of partMap.values())e.mesh.position.copy(e.basePos)
      }
    },restore(){
      const step=STEPS[currentIdx]
      updateVisibilityAndHighlight()
      flyCamera(step.cam.dir,step.cam.target,step.cam.span,true)
    }})
    function route(){
      if(location.hash==='#step-10/cg') return viewBalance()
      const [step,id]=location.hash.split('/bond/')
      const n=Number(step.replace('#step-',''))
      goToStep(Number.isInteger(n)?n-1:0,true,id)
    }
    window.addEventListener('hashchange',route)
    route()
    document.body.dataset.ready = 'true';
    animate();
  });

  new ResizeObserver(resize).observe(stageEl);
}

function resize() {
  const w = stageEl.clientWidth || 390;
  const h = stageEl.clientHeight || 360;
  renderer.setSize(w, h, false);
  const aspect = w / h;
  const frustum = 360;
  camera.left = -frustum * aspect;
  camera.right = frustum * aspect;
  camera.top = frustum;
  camera.bottom = -frustum;
  camera.updateProjectionMatrix();
  joints.refresh();
}

function flyCamera(dir, target, span, instant = false) {
  const w = stageEl.clientWidth || 390;
  const h = stageEl.clientHeight || 360;
  const aspect = w / h;
  const frustumH = 720;
  const frustumW = frustumH * aspect;
  const desiredZoom = Math.min(frustumW / span, frustumH / (span * 0.78));
  const d = new THREE.Vector3(...dir).normalize().multiplyScalar(1350);
  const tgt = new THREE.Vector3(...target);
  const pos = tgt.clone().add(d);

  if (instant) {
    camera.position.copy(pos);
    controls.target.copy(tgt);
    camera.zoom = Math.max(0.55, Math.min(5.5, desiredZoom));
    camera.updateProjectionMatrix();
    controls.update();
    camLerp = null;
  } else {
    camLerp = {
      startPos: camera.position.clone(),
      endPos: pos,
      startTgt: controls.target.clone(),
      endTgt: tgt,
      startZoom: camera.zoom,
      endZoom: Math.max(0.55, Math.min(5.5, desiredZoom)),
      t: 0,
    };
  }
}

function updateVisibilityAndHighlight() {
  const step = STEPS[currentIdx];
  const stepNum = step.id;
  const focusSet = new Set(step.focusParts);

  for (const [id, entry] of partMap.entries()) {
    const { mesh, meta, origColor, edge } = entry;
    const isProp = meta.group === 'prop';

    let visible = false;
    let opacity = 1.0;
    let emissiveHex = 0x000000;
    let emissiveInt = 0.0;

    if (isProp) {
      visible = showProp || (isFullPlane && showProp);
    } else if (isFullPlane) {
      visible = true;
      opacity = isXray && meta.group === 'pp' ? 0.25 : 1.0;
      if (focusSet.has(id)) {
        emissiveHex = 0xf97316;
        emissiveInt = 0.22;
      }
    } else if (step.showMode === 'wood_kit') {
      // Step 2: show ghost wing A + crisp 11 wood parts + 4 carbon rods
      if (id === 'A') {
        visible = true;
        opacity = 0.16;
      } else if (focusSet.has(id)) {
        visible = true;
        opacity = 1.0;
        emissiveHex = id === 'P0' ? 0xea580c : 0xd97706;
        emissiveInt = id === 'P0' ? 0.34 : 0.18;
      }
    } else {
      // Progressive assembly: show everything up to currentStep
      if (meta.step <= stepNum) {
        visible = true;
        const isNew = focusSet.has(id) || meta.step === stepNum;
        if (isXray && !isNew && meta.group === 'pp') {
          opacity = 0.22;
        } else if (isXray && meta.group === 'pp' && stepNum >= 5 && id === 'A') {
          opacity = 0.30;
        } else {
          opacity = 1.0;
        }
        if (isNew && stepNum > 1) {
          emissiveHex = 0xf97316;
          emissiveInt = 0.24;
        }
      }
    }

    // Selected part pulse overrides highlight
    if (selectedPartId && id === selectedPartId) {
      visible = true;
      opacity = 1.0;
      emissiveHex = 0x0ea5e9;
      emissiveInt = 0.52;
    }

    mesh.visible = visible;
    mesh.material.color.copy(origColor);
    mesh.material.opacity = opacity;
    mesh.material.depthWrite = opacity > 0.7;
    mesh.material.emissive.setHex(emissiveHex);
    mesh.material.emissiveIntensity = emissiveInt;
    edge.material.opacity = opacity > 0.5 ? 0.26 : 0.12;
  }

  cgGroup.visible = showCG;
}

function setupPicker() {
  const raycaster = new THREE.Raycaster();
  let downPos = null;
  canvas.addEventListener('pointerdown', e => { downPos = [e.clientX, e.clientY]; });
  canvas.addEventListener('pointerup', e => {
    if (!downPos || joints.active) return;
    if (Math.hypot(e.clientX - downPos[0], e.clientY - downPos[1]) > 6) return;
    const rect = canvas.getBoundingClientRect();
    const ndc = {
      x: ((e.clientX - rect.left) / rect.width) * 2 - 1,
      y: -((e.clientY - rect.top) / rect.height) * 2 + 1,
    };
    raycaster.setFromCamera(ndc, camera);
    const candidates = [];
    for (const entry of partMap.values()) {
      if (entry.mesh.visible) candidates.push(entry.mesh);
    }
    const hits = raycaster.intersectObjects(candidates, false);
    const hit = hits.find(h => h.object.material.opacity > 0.4) || hits[0];
    if (hit && META.parts[hit.object.name]) {
      selectPart(hit.object.name);
    } else {
      selectPart(null);
    }
  });
}

function stepGlue(id,fallback) {
  if(STEPS[currentIdx].id===2)return {color:'#edf4ff',label:'本步先干摆，勿涂胶'}
  if(/^(P0|[YPUJS][LR]|B1|RT|servo[LR])$/.test(id))return {color:'#e6d3ff',label:'按接触面分胶，点「粘贴」查看'}
  if(/^(velcro|BAT|RX)$/.test(id))return {color:'#badaff',label:'魔术贴，另加保险带'}
  if(/^(latch|tapeC|C$)/.test(id))return {color:'#ffd5ea',label:'可揭胶带'}
  if(id.startsWith('wrap'))return {color:'#ffd59a',label:'美纹纸包层'}
  return GLUE_META[fallback]
}

function selectPart(id) {
  selectedPartId = id;
  const tip = $('partTip');
  if (!id || !META.parts[id]) {
    tip.hidden = true;
  } else {
    joints.choose(id)
    const p = META.parts[id];
    const g = stepGlue(id,p.glue);
    tip.innerHTML = `
      <div class="pt-top"><b>${p.id}</b> · ${p.name}</div>
      <div class="pt-sub">${p.dim || ''} ${g ? `· <span style="color:${g.color};font-weight:700">${g.label}</span>` : ''}</div>
    `;
    tip.hidden = false;
  }
  updateVisibilityAndHighlight();
  document.querySelectorAll('.part-chip').forEach(el => {
    el.classList.toggle('active', el.dataset.part === id);
  });
}

function focusOnPart(id) {
  joints.close();
  selectPart(id);
  const p = META.parts[id];
  if (!p) return;
  const c = airToGltf(p.center);
  const b0 = p.bounds[0], b1 = p.bounds[1];
  const diag = Math.hypot(b1[0] - b0[0], b1[1] - b0[1], b1[2] - b0[2]);
  const span = Math.max(130, Math.min(720, diag * 2.1));
  const dir = p.center[2] < -2.5 ? [0.4, -0.85, 0.55] : [-0.55, 0.65, 0.72];
  flyCamera(dir, [c.x, c.y, c.z], span, false);
}

function viewBalance(){
  goToStep(9, true);
  joints.close();
  // Near-normal view from below. The slight tilt keeps the nose at the top.
  flyCamera([-0.02, -1, 0], [227, 0, 0], 978, true);
  history.replaceState(null, '', '#step-10/cg');
}

function goToStep(idx, instant = false, joint) {
  joints.close(false)
  isFullPlane=isExploded=isXray=isHatchOpen=false
  explodeAmt=explodeTarget=hatchAmt=hatchTarget=hatchPivot.rotation.x=0
  for(const e of partMap.values())e.mesh.position.copy(e.basePos)
  for(const id of ['btnFull','btnExplode','btnXray','btnHatch'])$(id).classList.remove('on')
  currentIdx = Math.max(0, Math.min(STEPS.length - 1, idx));
  const step = STEPS[currentIdx];
  selectedPartId = null;
  $('partTip').hidden = true;
  const route='#step-'+step.id+(joint?'/bond/'+joint:'')
  if(location.hash!==route)history.replaceState(null,'',route)
  // Auto-show CG marker on Step 10
  showCG = step.id === 10;
  $('btnCG').classList.toggle('on', showCG);

  updateVisibilityAndHighlight();
  flyCamera(step.cam.dir, step.cam.target, step.cam.span, instant);
  renderUI();
  joints.step(step.id,joint)
}

function renderUI() {
  const step = STEPS[currentIdx];
  const isDone = doneSteps.has(step.id);
  showWoodSheets(step.showMode === 'wood_kit');
  $('servoCn').hidden = step.id !== 9;
  $('balanceGuide').hidden = step.id !== 10;
  if (step.id === 10) $('panelScroll').prepend($('balanceGuide'));
  $('noseChoice').hidden = ![1,2,5,9,10].includes(+step.id);
  $('midChoice').hidden = !midNotes[step.id];
  $('midNote').textContent = midNotes[step.id] || '';

  $('stepBadge').textContent = `第 ${step.id} / ${STEPS.length} 步 · ${step.short}`;
  $('progressFill').style.width = `${(doneSteps.size / STEPS.length) * 100}%`;
  $('progressText').textContent = `已完成 ${doneSteps.size} / ${STEPS.length} 步`;

  // Render step number rail
  const rail = $('stepRail');
  rail.innerHTML = STEPS.map((s, i) => {
    const done = doneSteps.has(s.id);
    const active = i === currentIdx;
    return `<button class="rail-btn ${active ? 'active' : ''} ${done ? 'done' : ''}" data-idx="${i}">
      <span class="r-num">${done ? '✓' : s.id}</span>
      <span class="r-txt">${s.short}</span>
    </button>`;
  }).join('');
  rail.querySelectorAll('.rail-btn').forEach(btn => {
    btn.onclick = () => goToStep(Number(btn.dataset.idx));
  });
  const activeBtn = rail.querySelector('.rail-btn.active');
  if (activeBtn) activeBtn.scrollIntoView({ behavior: 'smooth', inline: 'center', block: 'nearest' });

  // Glue badges
  const glueHtml = step.glues.map(gKey => {
    const g = GLUE_META[gKey];
    return `<span class="glue-pill" style="color:${g.color};background:${g.bg};border-color:${g.color}44">${g.label}</span>`;
  }).join('');

  // Interactive part chips (deduplicate display for clarity, keep all clickable)
  const chipsHtml = step.focusParts
    .filter(id => META.parts[id] && META.parts[id].group !== 'prop')
    .map(id => {
      const p = META.parts[id];
      const clean = p.name.split('（')[0].replace(id, '').trim();
      return `<button class="part-chip" data-part="${id}"><b>${id}</b> ${clean}</button>`;
    }).join('');

  const links={
    1:[null,null,null,'samplePP'],3:['T0','RB','YL','QL'],4:[null,'RT','RTtape'],
    5:['PL','P0wood','P0'],6:['B0','GL','B1','skid'],7:['SL','PSL','patchL'],
    8:['FL',null,'EL'],9:['motor','BAT','RX','servoL'],10:['hinge','CL']
  }
  const actionsHtml = step.actions.map((txt, i) => {
    const joint=links[step.id]?.[i]
    const jump=joint?'<button class="zJump" data-open="'+joint+'">查看接触面 ↗</button>':''
    const formatted = txt
      .replace(/\*\*(.+?)\*\*/g, '<b>$1</b>')
      .replace(/`(.+?)`/g, '<code>$1</code>');
    return `<li><span class="step-idx">${i + 1}</span><div>${formatted}${jump}</div></li>`;
  }).join('');

  const videoHtml = step.video ? `
    <a class="video-card" href="${step.video.url}" target="_blank" rel="noopener">
      <div>
        <div class="vc-title">${step.video.title}</div>
        <div class="vc-sub">${step.video.sub}</div>
      </div>
      <span class="vc-play">▶ 播放</span>
    </a>` : '';

  $('cardContent').innerHTML = `
    <div class="step-meta">
      <span class="time-pill">⏱ ${step.time}</span>
      ${glueHtml}
    </div>
    <h2 class="step-title">${step.id}. ${step.title}</h2>
    ${videoHtml}
    <div class="chips-wrap">
      <div class="chips-label">点击零件在 3D 中放大定位：</div>
      <div class="chips">${chipsHtml}</div>
    </div>
    <ol class="action-list">${actionsHtml}</ol>
    <div class="callout check">
      <div class="c-head">✅ 10 秒验收标准</div>
      <div>${step.check.replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/`(.+?)`/g, '<code>$1</code>')}</div>
    </div>
    <div class="callout pitfall">
      <div class="c-head">⚠️ 本步最易踩坑</div>
      <div>${step.pitfall.replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/`(.+?)`/g, '<code>$1</code>')}</div>
    </div>
  `;

  $('cardContent').querySelectorAll('.zJump').forEach(b=>b.onclick=()=>joints.open(b.dataset.open))
  $('cardContent').querySelectorAll('.part-chip').forEach(btn => {
    btn.onclick = () => focusOnPart(btn.dataset.part);
  });
  $('panelScroll').scrollTop = 0;

  $('btnPrev').disabled = currentIdx === 0;
  $('btnNext').disabled = currentIdx === STEPS.length - 1;
  $('btnDone').classList.toggle('checked', isDone);
  $('btnDone').textContent = isDone ? '✓ 本步已完成' : '标记本步完成';
}

function bindControls() {
  $('btnPrev').onclick = () => goToStep(currentIdx - 1);
  $('btnNext').onclick = () => goToStep(currentIdx + 1);
  $('btnDone').onclick = () => {
    const id = STEPS[currentIdx].id;
    if (doneSteps.has(id)) doneSteps.delete(id);
    else doneSteps.add(id);
    localStorage.setItem(STORE_KEY, JSON.stringify([...doneSteps]));
    renderUI();
    if (doneSteps.has(id) && currentIdx < STEPS.length - 1) {
      setTimeout(() => goToStep(currentIdx + 1), 320);
    }
  };

  $('btnExplode').onclick = () => {
    isExploded = !isExploded;
    explodeTarget = isExploded ? 1 : 0;
    $('btnExplode').classList.toggle('on', isExploded);
  };
  $('btnXray').onclick = () => {
    isXray = !isXray;
    $('btnXray').classList.toggle('on', isXray);
    updateVisibilityAndHighlight();
  };
  $('btnFull').onclick = () => {
    isFullPlane = !isFullPlane;
    $('btnFull').classList.toggle('on', isFullPlane);
    updateVisibilityAndHighlight();
    if (isFullPlane) flyCamera([-0.75, 0.65, 0.85], [240, 10, 0], 860, false);
    else {
      const s = STEPS[currentIdx];
      flyCamera(s.cam.dir, s.cam.target, s.cam.span, false);
    }
  };
  $('btnHatch').onclick = () => {
    joints.close()
    isHatchOpen = !isHatchOpen;
    hatchTarget = isHatchOpen ? 1 : 0;
    $('btnHatch').classList.toggle('on', isHatchOpen);
    if (isHatchOpen && !isFullPlane && STEPS[currentIdx].id < 10) {
      isFullPlane = true;
      $('btnFull').classList.add('on');
      updateVisibilityAndHighlight();
    }
  };
  $('viewBalance').onclick = viewBalance;
  $('btnCG').onclick = () => {
    showCG = !showCG;
    $('btnCG').classList.toggle('on', showCG);
    updateVisibilityAndHighlight();
  };
  $('btnReset').onclick = () => {
    if(location.hash==='#step-10/cg') history.replaceState(null, '', '#step-10');
    isExploded = false; explodeTarget = 0; $('btnExplode').classList.remove('on');
    isFullPlane = false; $('btnFull').classList.remove('on');
    selectedPartId = null; $('partTip').hidden = true;
    updateVisibilityAndHighlight();
    const s = STEPS[currentIdx];
    flyCamera(s.cam.dir, s.cam.target, s.cam.span, false);
  };

  $('btnDownload').onclick = () => {
    const blob = new Blob([glbBytes], { type: 'model/gltf-binary' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'DD01-Final.glb';
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 2000);
  };
}

function animate() {
  requestAnimationFrame(animate);

  if(joints.active)return
  // Smooth camera transition
  if (camLerp) {
    camLerp.t = Math.min(1, camLerp.t + 0.085);
    const e = 1 - Math.pow(1 - camLerp.t, 3);
    camera.position.lerpVectors(camLerp.startPos, camLerp.endPos, e);
    controls.target.lerpVectors(camLerp.startTgt, camLerp.endTgt, e);
    camera.zoom = camLerp.startZoom + (camLerp.endZoom - camLerp.startZoom) * e;
    camera.updateProjectionMatrix();
    if (camLerp.t >= 1) camLerp = null;
  }

  // Smooth explode animation (only active step's parts or full plane)
  if (Math.abs(explodeAmt - explodeTarget) > 0.002) {
    explodeAmt += (explodeTarget - explodeAmt) * 0.14;
    const step = STEPS[currentIdx];
    const focusSet = new Set(step.focusParts);
    for (const [id, entry] of partMap.entries()) {
      const active = isFullPlane || focusSet.has(id) || entry.meta.step === step.id;
      const factor = active ? explodeAmt : 0;
      const ex = airToGltf(entry.meta.explode);
      entry.mesh.position.copy(entry.basePos).addScaledVector(ex, factor);
    }
  }

  // Smooth tape-hinged hatch animation (rotate around glTF +X axis = left side hinge!)
  if (Math.abs(hatchAmt - hatchTarget) > 0.002) {
    hatchAmt += (hatchTarget - hatchAmt) * 0.12;
    hatchPivot.rotation.x = hatchAmt * (78 * Math.PI / 180);
  }

  controls.update();
  renderer.render(scene, camera);
}

bindControls();
init3D();
