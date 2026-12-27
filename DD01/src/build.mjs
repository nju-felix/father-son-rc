import fs from 'node:fs'
import {createRequire} from 'node:module'
import path from 'node:path'
const root=process.env.NODE_MODULES||path.resolve('node_modules')
const require=createRequire(path.join(root,'index.js'))
const {build}=require('esbuild')
const out=await build({entryPoints:['dd.js'],bundle:true,minify:true,write:false,format:'iife',target:'es2020',nodePaths:[root],define:{__GEO__:fs.readFileSync('model.json','utf8')}})
fs.writeFileSync('out/DD01-3D.html',fs.readFileSync('app.html','utf8').replace('/*app*/',()=>out.outputFiles[0].text)+'\n<!-- '+fs.readFileSync(path.join(root,'three/LICENSE'),'utf8')+' -->')
