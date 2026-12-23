// Run from studio/ with node round/build.mjs
import {build} from 'esbuild';
import {readFileSync as read,writeFileSync as write} from 'node:fs';
import {execFileSync} from 'node:child_process';
const flat=execFileSync(process.env.PYTHON || 'python3',['geometry.py'],{encoding:'utf8'}).trim();
const res=await build({entryPoints:['round/round.js'],bundle:true,minify:true,write:false,format:'iife',target:'es2020',define:{__PP5__:flat}});
const template=read('round/round.html','utf8').replace('/*BUNDLE*/',()=>res.outputFiles[0].text.replace(/[ \t]+$/gm,''));
write('../Su27-PP5-nose.html',template+'\n<!-- Three.js license\n'+read('node_modules/three/LICENSE','utf8')+'\n-->');
