import {badge} from './livery.mjs'
import "./steps-guide.mjs"
import {installBondData} from './bond-data.mjs'
installBondData('../DD01-v04.glb')
import fs from 'node:fs'
import path from 'node:path'
import {build} from '../../src/node_modules/esbuild/lib/main.js'
const modules=path.resolve('../../src/node_modules'), png='../views/hero.png'
const data = fs.readFileSync('plan.json','utf8')
const js=await build({entryPoints:['viewer.js'],bundle:true,write:false,minify:true,format:'iife',target:'es2020',nodePaths:[modules],define:{
  __PLAN__:data,
  __GLB__:JSON.stringify(fs.readFileSync('../DD01-v04.glb').toString('base64')),
  __STILL__: JSON.stringify(fs.existsSync(png)?fs.readFileSync(png).toString('base64'):'')}})
const html=fs.readFileSync('viewer.html','utf8').replace('<!--badge-->',badge).replace('/*atlas*/',()=>fs.readFileSync('atlas.css','utf8')+'\n'+fs.readFileSync('guided.css','utf8')+'\n'+fs.readFileSync('placement.css','utf8')).replace('/*app*/',()=>js.outputFiles[0].text.replace(/[ \t]+$/gm,'').replace(/<\/script/gi,'<\\/script'))
fs.writeFileSync('../DD01-v04-3D.html',html+'\n<!-- '+fs.readFileSync(modules+'/three/LICENSE','utf8')+' -->\n')
