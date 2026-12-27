import {createRequire} from 'node:module'
import fs from 'node:fs'
const requireStudio=createRequire(new URL('../studio/package.json',import.meta.url))
const {build}=requireStudio('esbuild')
const data=fs.readFileSync(0,'utf8')
const out=await build({entryPoints:['viewer.js'],bundle:true,minify:true,write:false,format:'iife',target:'es2020',nodePaths:[process.cwd()+'/../studio/node_modules'],define:{__DATA__:data}})
const template=fs.readFileSync('viewer.html','utf8')
fs.writeFileSync('Su27-R31-3D.html',template.replace('/*app*/',()=>out.outputFiles[0].text)+'\n<!-- '+fs.readFileSync('../studio/node_modules/three/LICENSE','utf8')+' -->')
