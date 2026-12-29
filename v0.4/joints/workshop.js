// The close-up has its own camera. Reuse the actual GLB buffers and the same
// WebGL context, without moving the live airframe, progress or hatch pivot.
import * as T from 'three'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
import {media,samples} from './catalog.js'
const V=p=>new T.Vector3(...p)
const mid=pts=>new T.Box3().setFromPoints(pts).getCenter(new T.Vector3())
const labels={A:'A 主翼',P0:'P0 背面',BAT:'电池底',B0:'B0 腹脊',B1:'B1 滑靴',H:'H 平盖',C:'C 斜盖',velcro:'毛面',hook:'魔术贴',motor:'电机架',ESC:'电调',RX:'接收机',RT:'RT 上杆',RB:'RB 下杆'}
function short(k){
 if(samples[k])return k.startsWith('mate')?'上试片':'下试片'
 if(/^tapeC/.test(k))return '可揭带'
 if(/^(hinge|tape|skid|patch)/.test(k))return '纤维带'
 if(/^(tab|latch|rear)/.test(k))return '可揭带'
 if(k.startsWith('wire'))return '舵机线'
 if(k.startsWith('wrap'))return '包纸底'
 if(k.startsWith('servo'))return '舵机'
 return labels[k]||k
}
export function workshop({renderer,canvas,guide,source,overlay}){
 const scene=new T.Scene(),cam=new T.OrthographicCamera(-1,1,1,-1,.1,5000)
 const controls=new OrbitControls(cam,canvas)
 controls.minZoom=.3;controls.maxZoom=25;controls.enabled=false
 scene.add(new T.HemisphereLight(0xffffff,0xe6edf7,1.74))
 for(const p of [[-680,950,420],[220,-610,-460]]){
  const light=new T.DirectionalLight(0xffffff,1.45)
  light.position.copy(V(p));scene.add(light)
 }
 const parts=new Map(),paint=new T.Group()
 scene.add(paint)
 function part(k){
  if(parts.has(k))return parts.get(k)
  const sample=samples[k],orig=sample?null:source(k)
  const geometry=orig?orig.geometry:new T.BoxGeometry(...sample)
  const color=orig?orig.material.color.clone():new T.Color(k.endsWith('PP')?'#eaf3f7':'#e0ba84')
  const group=new T.Group()
  const mesh=new T.Mesh(geometry,new T.MeshStandardMaterial({color:color.lerp(new T.Color('#c3d1de'),.34),side:T.DoubleSide}))
  if(sample)mesh.position.y=(k.startsWith('mate')?1:-1)*sample[1]/2
  else if(!guide){
   mesh.scale.setScalar(1000)
   mesh.position.copy(orig.userData.origin).multiplyScalar(1000)
  }
  const outline=new T.LineSegments(new T.EdgesGeometry(geometry,32),new T.LineBasicMaterial({color:0x244861,transparent:true,opacity:.38}))
  mesh.add(outline);group.add(mesh)
  scene.add(group);parts.set(k,group)
  return group
 }
 let pins=[],wood=[]
 function draw(){
  if(!controls.enabled)return
  renderer.render(scene,cam)
  const w=canvas.clientWidth,h=canvas.clientHeight
  overlay.innerHTML=''
  if(!pins.length)return
  const pts=pins.map(([name,p])=>[name,p.clone().project(cam)]).sort((a,b)=>a[1].x-b[1].x)
  const size=w<510?11:13
  pts.forEach(([name,p],i)=>{
   if(Math.abs(p.x)>1||Math.abs(p.y)>1)return
   const x=(p.x+1)*w/2,y=(1-p.y)*h/2
   const bw=name.length*size+14,bx=i?w-bw-9:9
   const by=(guide?41:23)+(h>390?16:0)
   const cx=bx+bw/2,cy=by+11
   overlay.innerHTML+='<g><path d="M'+cx+' '+cy+' L'+x+' '+y+'" fill="none" stroke="#254b61" stroke-width="1.2"/><circle cx="'+x+'" cy="'+y+'" r="3.2" fill="#254b61" stroke="white" stroke-width="1.3"/><rect x="'+bx+'" y="'+by+'" width="'+bw+'" height="22" rx="6" fill="#13374d"/><text x="'+cx+'" y="'+(cy+.4)+'" fill="white" font-weight="600" font-size="'+size+'" text-anchor="middle" dominant-baseline="middle">'+name+'</text></g>'
  })
  // Label the four wooden ends at their own pads, never at the wiring slot.
  for(const [name,pos] of wood){
   const q=pos.clone().project(cam)
   const x=(q.x+1)*w/2,y=(1-q.y)*h/2
   const up=name.startsWith('P')
   const cy=y+(up?-1:1)*(w<510?35:59)
   if(cy<65||cy>h-56||x<18||x>w-18)continue
   overlay.innerHTML+='<g><path d="M'+x+' '+cy+' V'+y+'" stroke="#532689" stroke-width="1.2"/><rect x="'+(x-12)+'" y="'+(cy-9)+'" width="24" height="18" rx="4" fill="#522489"/><text x="'+x+'" y="'+cy+'" fill="white" font-size="11" text-anchor="middle" dominant-baseline="middle">'+name+'</text></g>'
  }
 }
 controls.addEventListener('change',draw)
 function patch(pts,kind){
  const geo=new T.BufferGeometry().setFromPoints(pts)
  const triangles=[]
  for(let i=2;i<pts.length;i++)triangles.push(0,i-1,i)
  geo.setIndex(triangles)
  const color=new T.Color(media[kind][1])
  const mat={color,depthWrite:false,depthTest:false,transparent:true}
  const mesh=new T.Mesh(geo,new T.MeshBasicMaterial({...mat,opacity:.96,side:T.DoubleSide}))
  mesh.renderOrder=6
  paint.add(mesh)
  const rim=new T.LineLoop(new T.BufferGeometry().setFromPoints(pts),new T.LineBasicMaterial({...mat,color:color.clone().multiplyScalar(.64)}))
  rim.renderOrder=7;paint.add(rim)
 }
 function show(j,{split,flip,locate,labels}){
  controls.enabled=false
  for(const mesh of paint.children){mesh.material.dispose();mesh.geometry.dispose()}
  paint.clear()
  for(const p of parts.values())p.visible=false
  const keys=locate?[...new Set([...j.keys,...'A T0 TL TR EL ER FL FR K SL SR B0 B1 P0 RT RB YL YR'.split(' ')])]:j.keys
  for(const k of keys){
   const p=part(k)
   p.visible=true
   p.position.copy(V(split&&!locate&&j.moves[k]||[0,0,0]))
  }
  const pts=[],base=[],lifted=[]
  wood=[]
  for(const f of j.faces){
   const a=parts.get(f.a).position
   // In B only the protective tape footprints exist, not separate GLB nodes.
   const tapeShift=j.id==='strap'?Math.sign(f.p[0][1])*21:50
   const b=f.b?parts.get(f.b).position:V([0,split&&!locate?tapeShift:0,0])
   const at=f.p.map(p=>V(p).add(a)),to=f.p.map(p=>V(p).add(b))
   patch(at,f.kind)
   if(!a.equals(b))patch(to,f.kind)
   pts.push(...at,...to)
   if(labels&&split&&!locate&&j.id==='P0'&&f.kind==='ab')wood.push([f.a,mid(at)])
   if(f===j.faces[0]){base.push(...at);lifted.push(...to)}
  }
  const center=mid(pts),dir=V(locate?[.74,j.dir[1]<0?-1:1,.75]:j.dir).normalize()
  if(flip)dir.negate()
  const target=locate?new T.Vector3(257,0,0):center
  controls.target.copy(target)
  cam.position.copy(target).addScaledVector(dir,1700)
  cam.lookAt(target);cam.updateMatrixWorld()
  const w=canvas.clientWidth,h=canvas.clientHeight
  const projected=pts.map(p=>p.clone().applyMatrix4(cam.matrixWorldInverse))
  const extent=k=>2*Math.max(...projected.map(p=>Math.abs(p[k])))+2*j.pad
  const range=locate?1000:Math.max(16,extent('x'),extent('y'))
  const width=locate?1130:Math.max(extent('x'),range*.5)
  const height=locate?970:Math.max(extent('y'),range*.38)
  const mm=Math.max(width/(w*.82),height/Math.max(h*.42,h-(guide?129:105)))*1.06
  cam.zoom=1;cam.left=-w*mm/2;cam.right=-cam.left
  cam.top=h*mm/2;cam.bottom=-cam.top;cam.updateProjectionMatrix()
  const f=j.faces[0],first=short(f.a),last=f.b?short(f.b):'纤维带'
  const anchor=mid(base)
  pins=!labels?[]:locate?[[j.id,center]]:split?[[first,anchor],[last,mid(lifted)]]:[[first+' · '+last,anchor]]
  if(locate){
   const ring=new T.Mesh(new T.RingGeometry(10*mm,12*mm,48),new T.MeshBasicMaterial({color:'#db334b',depthTest:false,transparent:true,side:T.DoubleSide}))
   ring.position.copy(center);ring.quaternion.copy(cam.quaternion);ring.renderOrder=9;paint.add(ring)
  }
  controls.enabled=true;controls.update();draw()
 }
 return {show,draw,close(){controls.enabled=false;overlay.innerHTML=''}}
}
