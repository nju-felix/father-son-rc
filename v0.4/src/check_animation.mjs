// Validate the exported clip independently of the viewer's angle slider.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {AnimationMixer, Box3, Vector3} from '../../src/node_modules/three/build/three.module.js'
import {GLTFLoader} from '../../src/node_modules/three/examples/jsm/loaders/GLTFLoader.js'

const data=fs.readFileSync('../DD01-v04.glb')
const {scene, animations}=await new GLTFLoader().parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),'')
assert.equal(animations.length,1)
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
 for(const [id,x] of [['F',60],['R',230]]){
  expect('H'+id+'p',[x,-30.2,51.7])
  expect('M'+id+'b',[x,17,42.5])
  expect('B'+id,[x,17,40])
  expect('M'+id,[x,-30.2+47.2*c+7.2*s,51.7+47.2*s-7.2*c])
 }
}
console.log('GLB animation OK at six key and intermediate times')
