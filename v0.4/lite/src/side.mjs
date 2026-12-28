import fs from 'node:fs'
import path from 'node:path'
import {build} from '../../../src/node_modules/esbuild/lib/main.js'
process.chdir(import.meta.dirname)
const np=path.resolve('../../../src/node_modules')
const app=await build({absWorkingDir:import.meta.dirname,entryPoints:['side.js'],nodePaths:[np],bundle:true,write:false,format:'iife',minify:true,
 define:{__GLB__:JSON.stringify(fs.readFileSync('../side/DD01-S.glb').toString('base64'))}})
fs.writeFileSync('../side/index.html',fs.readFileSync('side.html','utf8').replace('/*APP*/',()=>app.outputFiles[0].text.replace(/[ \t]+$/gm,"").replace(/<\/script/gi,'<\\/script'))+'\n<!-- '+fs.readFileSync(np+'/three/LICENSE','utf8')+' -->\n')
