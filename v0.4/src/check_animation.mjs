// Validate the exported clip independently of the viewer's angle slider.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {AnimationMixer, Box3, Vector3} from '../../src/node_modules/three/build/three.module.js'
import {GLTFLoader} from '../../src/node_modules/three/examples/jsm/loaders/GLTFLoader.js'

// The Node test only needs texture metadata. The browser checks the real bitmaps.
globalThis.self=globalThis
globalThis.createImageBitmap=async blob=>{
 const data=Buffer.from(await blob.arrayBuffer())
 assert.equal(data.subarray(1,4).toString(),'PNG')
 return {width:data.readUInt32BE(16),height:data.readUInt32BE(20)}
}
const data=fs.readFileSync('../DD01-v04.glb')
const {scene, animations,parser}=await new GLTFLoader().parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),'')
assert.equal(animations.length,1)
const paint=parser.json.extras.dd01.livery
assert.equal(Object.keys(paint).length,13)
for(const [key,{parent}] of Object.entries(paint)){
 const mesh=scene.getObjectByName('livery_'+key)
 assert.equal(mesh.parent.name,parent)
 assert(mesh.material.map.image.width>0)
 assert.equal(mesh.geometry.attributes.uv.count,6)
}
for(const [i,id] of ['BB','BBtray','BBrail','BBlead'].entries()){
 const node=scene.getObjectByName(id)
 assert.equal(node.userData.dd01Number,String(91+i))
 assert(node.children.length>1)
}
for(const id of ['power','control','leadL','leadR','phase'])assert(scene.getObjectByName('wire_'+id))
const wiring=parser.json.extras.dd01.wiring
assert.deepEqual(wiring.channels.map(c=>[c.num,c.wire]),[[1,'leadR'],[2,'leadL'],[3,'control']])
assert.equal(wiring.leads.length,5)
const clip=animations[0], mixer=new AnimationMixer(scene)
assert.equal(clip.name,'DD01_Hatch')
mixer.clipAction(clip).play()
function expect(id,expected){
 const v=new Box3().setFromObject(scene.getObjectByName(id),true).getCenter(new Vector3())
 const mm=[1000*v.x,-1000*v.z,1000*v.y]
 assert(mm.every((n,i)=>Math.abs(expected[i]-n)<.001),id+' '+mm+' vs '+expected)
}
for(const [time,angle] of [[0,0],[.7,45],[1.4,90],[2.6,90],[3.3,45],[4,0]]){
 mixer.setTime(time)
 scene.updateMatrixWorld(true)
 const c=Math.cos(angle*Math.PI/180), s=Math.sin(angle*Math.PI/180)
 expect('BBtray',[234,-7.75,28]);expect('BBrail',[234,-21.65,34])
 expect('ESC',[37,0,10.5]);expect('RX',[270,0,10]);expect('XT60',[89,-7,39])
 for(let j=0;j<6;j++)expect('pin'+j,[j<3?238.5:242.45,9-3*j,10])
 for(const [id,x] of [['F',60],['R',230]]){
  expect('H'+id+'p',[x,-30.2,51.7])
  expect('M'+id+'b',[x,17,41.8])
  expect('padM'+id+'b',[x,17,42.975])
  expect('padM'+id,[x,-30.2+47.2*c+8.375*s,51.7+47.2*s-8.375*c])
  expect('B'+id,[x,17,32.3])
  expect('M'+id,[x,-30.2+47.2*c+7.2*s,51.7+47.2*s-7.2*c])
 }
}
console.log('GLB animation OK at six key and intermediate times')
