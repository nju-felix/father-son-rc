import {media} from '../../joints/catalog.js'
import {validate} from '../../joints/plan.js'
import {STEPS} from './steps_data.js'
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import esbuild from '../../../src/node_modules/esbuild/lib/main.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const OUT = path.dirname(HERE);

const glbB64 = fs.readFileSync(path.join(OUT, 'DD01-Final.glb')).toString('base64');
const metaJson = fs.readFileSync(path.join(HERE, 'model_meta.json'), 'utf8');

const joints=validate(true,STEPS,new Set(Object.keys(JSON.parse(metaJson).parts)))
const res = await esbuild.build({
  entryPoints: [path.join(HERE, 'guide.js')],
  bundle: true,
  loader: {'.css':'text'},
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

// The printable lookup and the deep links use the same pairs as the viewer.
const url='https://nju-felix.github.io/father-son-rc/guide/#step-'
const lookup=['# DD01 纸燕 840 · 10 步极简版粘贴与固定索引',
  '最新实机为[胶合双层防火墙](repair/README.md)，总厚 6 mm，螺栓穿过两层。下方 P0 仍为原单板设计。',
  '备选方案见 [N86 可拆机头](nose/README.md)。替换 P0 时用独立胶面图，N0 与 N1 之间禁止上胶。',
  '下表为原版 X129。选用 [M143 中舱试装](mid/README.md) 时按单独的 [桥架胶面与双带图](mid/DD01-M143-A4.pdf) 操作，跳过原版带口、补片和舱底毛面。',
  '点零件名打开对应的 3D 局部。X 自翼鼻中点向后，D 从中线向外，单位 mm。左右按飞机自身区分。位置取自模型，硬件按实物复核。请勿与修订 B 的穿带和舵机装法混用。',
  '成人断电拆桨操作。先用同材边料做试件。图中两面同色表示相互贴合，涂一面还是两面依胶瓶说明。碳杆接触线在屏幕上加宽，不能当作裁切模板。']
for(const step of STEPS){
  const row=joints[step.id]
  lookup.push('## ['+step.id+'　'+step.short+']('+url+step.id+')')
  if(row.note)lookup.push(row.note)
  if(row.items.length)lookup.push(['| 零件与接触面 | 用胶或固定方式 | 位置与留白 |','|---|---|---|',
    ...row.items.map(j=>'| ['+j.title+']('+url+step.id+'/bond/'+j.id+') | '+j.kinds.map(k=>media[k][0]).join('、')+' | '+j.how+' |')].join('\n'))
}
fs.writeFileSync(path.join(OUT,'contacts.md'),lookup.join('\n\n')+'\n')
