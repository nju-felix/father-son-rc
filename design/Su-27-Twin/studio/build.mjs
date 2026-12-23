import {build} from 'esbuild';
import {readFileSync as read,writeFileSync as write} from 'node:fs';
import {execFileSync} from 'node:child_process';
const flat=execFileSync(process.env.PYTHON || 'python3',['geometry.py'],{encoding:'utf8'}).trim();
const res=await build({entryPoints:['viewer.js'],bundle:true,minify:true,write:false,format:'iife',target:'es2020',define:{__PP5__:flat}});
const template=read('shell.html','utf8').replace('/*BUNDLE*/',()=>res.outputFiles[0].text.replace(/[ \t]+$/gm,''));
const license=read('node_modules/three/LICENSE','utf8');
write('../Su27-PP5-3D.html',template+'\n<!-- Three.js license\n'+license+'\n-->');
