import {faces,png} from './livery.mjs'
import assert from 'node:assert/strict'

// Textures live in the GLB. A hatch/fin/aileron moves its paint by inheritance.
export function paint(root,binary){
 const old=binary.subarray(8),chunks=[old],cache=new Map()
 let offset=old.length
 const view=data=>{
  const result=root.bufferViews.push({buffer:0,byteOffset:offset,byteLength:data.length})-1
  chunks.push(data);offset+=data.length
  const pad=(4-offset%4)%4
  chunks.push(Buffer.alloc(pad));offset+=pad
  return result
 }
 const attr=(values,n=3)=>{
  const options={componentType:5126,count:values.length/n,type:'VEC'+n}
  if(n===3)for(const k of ['min','max'])options[k]=[0,1,2].map(i=>Math[k](...values.filter((_,j)=>j%3===i)))
  return root.accessors.push({...options,bufferView:view(Buffer.from(new Float32Array(values).buffer))})-1
 }
 assert(!root.textures?.length||root.images.every(i=>i.name.startsWith('DD01_')))
 root.images=[];root.textures=[]
 root.extensionsUsed=[...new Set([...(root.extensionsUsed||[]),'KHR_materials_unlit'])]
 const info={}
 for(const [id,key,w,h,d,xyz,scale] of faces){
  const name='livery_'+key
  let material=cache.get(d)
  if(material===undefined){
   const bufferView=view(png(w,h,d,scale))
   const source=root.images.push({name:'DD01_'+key,mimeType:'image/png',bufferView})-1
   const index=root.textures.push({source})-1
   material=root.materials.push({name,alphaMode:'BLEND',extensions:{KHR_materials_unlit:{}},
    pbrMetallicRoughness:{baseColorTexture:{index},metallicFactor:0,roughnessFactor:1}})-1
   cache.set(d,material)
  }
  const index=root.materials[material].pbrMetallicRoughness.baseColorTexture.index
  info[key]={parent:id,image:root.textures[index].source,width:w,height:h}
  // The drawing faces outward. Reverse the triangles on the far faces.
  const flip=(key==='tipRout'||key==='tipLin'||key==='crestR')
  const uv=(flip?[0,1,2,0,2,3]:[0,2,1,0,3,2]).map(i=>[[0,0],[1,0],[1,1],[0,1]][i])
  const positions=uv.flatMap(([u,v])=>{
   const [x,y,z]=xyz(u*w,v*h)
   return [x/1000,z/1000,-y/1000].map(Math.fround)
  })
  const attributes={POSITION:attr(positions),TEXCOORD_0:attr(uv.flat(),2)}
  const mesh=root.meshes.push({name,primitives:[{attributes,material}]})-1
  const parent=root.nodes.find(n=>n.name===id)
  ;(parent.children??=[]).push(root.nodes.push({name,mesh,extras:{finish:id,face:key}})-1)
 }
 root.extras.dd01.livery=info
 root.buffers[0].byteLength=offset
 const header=Buffer.from(binary.subarray(0,8))
 header.writeUInt32LE(offset)
 return Buffer.concat([header,...chunks])
}
