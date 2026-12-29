import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import esbuild from '../../../src/node_modules/esbuild/lib/main.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const OUT = path.dirname(HERE);

const glbB64 = fs.readFileSync(path.join(OUT, 'DD01-Final.glb')).toString('base64');
const metaJson = fs.readFileSync(path.join(HERE, 'model_meta.json'), 'utf8');

const res = await esbuild.build({
  entryPoints: [path.join(HERE, 'guide.js')],
  bundle: true,
  minify: true,
  format: 'esm',
  write: false,
  nodePaths: [path.join(HERE, '../../../src/node_modules')],
  define: {
    __META__: metaJson,
    __GLB__: JSON.stringify(glbB64),
  },
});

const jsCode = res.outputFiles[0].text;
const tpl = fs.readFileSync(path.join(HERE, 'template.html'), 'utf8');
const finalHtml = tpl.replace('__BUNDLE__', () => jsCode);
const outHtml = path.join(OUT, 'index.html');
fs.writeFileSync(outHtml, finalHtml, 'utf8');
console.log(`Built ${outHtml}: ${(Buffer.byteLength(finalHtml) / 1024).toFixed(1)} KB`);
