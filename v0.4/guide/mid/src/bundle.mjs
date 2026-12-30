import fs from 'node:fs'
import path from 'node:path'
import {fileURLToPath} from 'node:url'
import esbuild from '../../../../src/node_modules/esbuild/lib/main.js'
const src=path.dirname(fileURLToPath(import.meta.url)),out=path.dirname(src)
const {outputFiles}=await esbuild.build({entryPoints:[path.join(src,'mid.js')],write:false,bundle:true,minify:true,format:'esm',nodePaths:[path.join(src,'../../../../src/node_modules')],define:{__GLB__:JSON.stringify(fs.readFileSync(path.join(out,'DD01-M143.glb')).toString('base64'))}})
fs.writeFileSync(path.join(out,'index.html'),fs.readFileSync(path.join(src,'page.html'),'utf8').replace('__BUNDLE__',()=>outputFiles[0].text.replace(/[ \t]+$/gm,'')))
