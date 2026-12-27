import fs from 'node:fs'
import path from 'node:path'
import { build } from '../../src/node_modules/esbuild/lib/main.js'

const mods = path.resolve('../../src/node_modules')
const js = await build({
  entryPoints: ['viewer.js'],
  bundle: true,
  minify: true,
  write: false,
  format: 'iife',
  target: 'es2020',
  nodePaths: [mods],
  define: { __PLAN__: fs.readFileSync('plan.json', 'utf8') },
})
const html = fs.readFileSync('viewer.html', 'utf8').replace('/*app*/', () => js.outputFiles[0].text.replace(/[ \t]+$/gm, ''))
fs.writeFileSync('../DD01-v03-3D.html', html + '\n<!-- ' + fs.readFileSync(mods + '/three/LICENSE', 'utf8') + ' -->')
console.log('Built DD01-v03-3D.html:', (Buffer.byteLength(html) / 1024).toFixed(1), 'KB')
