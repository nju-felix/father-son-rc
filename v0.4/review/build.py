"""Build the dated review supplement without editing the public viewer or F1 templates."""
import subprocess, shutil, sys, tempfile
from pathlib import Path
import fitz

HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent/'src'
OUT=HERE/'DD01-v04-workshop.pdf'
def checklist(tmp):
    src=tmp/'src'
    src.mkdir()
    (src/'package.json').write_text('{"type":"module"}')
    for filename in ['bonds.js','details.js','step-links.js']:
        shutil.copyfile(SOURCE/filename,src/filename)
    shutil.copyfile(SOURCE/'steps.js',src/'original.js')
    shutil.copyfile(HERE/'checklist.js',src/'steps.js')
    template=(SOURCE/'steps_pdf.py').read_text()
    for a,b in [
        ('·　v0.4　　 {label}', '·　v0.4 复核附册　　 {label}'),
        ('扫码进入手机清单　·　单位 mm　·　仅供制作和地面检查','扫码看原版 3D　·　装配按本册复核尺寸　·　单位 mm'),
        ('<th>本册页</th>', '<th>附册页</th>'),
        ('先做第 1 章，保留余料，暂不钻孔或上胶。每章可单独打印。页角二维码直达对应清单，点每步的 3D 链接可看接头。','先做第 1 章，暂不钻孔或上胶。扫码查看原版清单，电装与托台以本册和图 03、04 为准。'),
        ('时间未含固化、等待与返工。','估时另加试件、固化与返工时间。'),
        ('<title>DD01 纸燕 840', '<title>DD01 复核附册 纸燕 840')
    ]:
        assert a in template, a
        template=template.replace(a,b)
    script=src/'steps_pdf.py'
    script.write_text(template)
    subprocess.run([sys.executable,script],check=True)
    return tmp/'DD01-v04-steps.pdf'

def main():
    titles=['整机定位与动手顺序','椴木排样与选胶','托台安装与磁铁净空','电装试摆与线束']
    with tempfile.TemporaryDirectory() as d:
        tmp=Path(d)
        subprocess.run([sys.executable,HERE/'plates.py',tmp/'plates.pdf'],check=True)
        chapters=checklist(tmp)
        with fitz.open(tmp/'plates.pdf') as doc, fitz.open(chapters) as guide:
            assert len(doc)==4 and len(guide)==12
            toc=[[1,'图 0'+str(i)+' · '+t,i] for i,t in enumerate(titles,1)]
            toc.append([1,'附册 · 从裁好板到地面检查',5])
            toc.extend([2,t,n+4] for lvl,t,n in guide.get_toc() if lvl==1 and n>1)
            doc.insert_pdf(guide)
            # Chromium uses named destinations. insert_pdf drops them, so rebuild
            # the contents links and "back" buttons as explicit page targets.
            for i, page in enumerate(guide):
                for link in page.get_links():
                    if link['kind']==fitz.LINK_NAMED and 'page' in link:
                        doc[i+4].insert_link(dict(kind=fitz.LINK_GOTO, **{
                            'from':link['from'], 'page':link['page']+4, 'to':fitz.Point(0,0)}))
            doc.set_toc(toc)
            doc.set_metadata({'title':'DD01 纸燕 840 · v0.4 复核操作图与 55 步清单','author':'DD01','subject':'基于 6aa3a1b 的装配复核，图 01–04 与逐章附册'})
            doc.save(OUT,garbage=4,deflate=True)
    with fitz.open(OUT) as doc:
        assert len(doc)==16 and all(len(p.get_links())>=2 for p in doc)
        assert all(f'{i}.5' in doc[i+4].get_text() for i in range(1,12))
        assert {it.get('page') for it in doc[4].get_links() if it['kind']==fitz.LINK_GOTO}>=set(range(5,16))
        print(OUT.name,len(doc),'pages',sum(len(p.get_links()) for p in doc),'links')
if __name__=='__main__':main()
