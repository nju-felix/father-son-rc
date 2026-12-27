import fs from 'node:fs'
import path from 'node:path'
import {build} from '../../src/node_modules/esbuild/lib/main.js'
const mods=path.resolve('../../src/node_modules')
const js=await build({entryPoints:['viewer.js'],bundle:true,minify:true,write:false,format:'iife',target:'es2020',nodePaths:[mods],define:{__PLAN__:fs.readFileSync('plan.json','utf8')}})
fs.writeFileSync('../DD01-v02-3D.html',fs.readFileSync('viewer.html','utf8').replace('/*app*/',()=>js.outputFiles[0].text.replace(/[ \t]+$/gm,""))+'\n<!-- '+fs.readFileSync(mods+'/three/LICENSE','utf8')+' -->')
