"""Cross-check R7 installation drawings, the GLB position index and the guide."""
from collections import Counter
import csv
import json
from math import dist, atan2, degrees
from pathlib import Path
import re

import fitz
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
PRINT = ROOT / 'print'
MM = 72 / 25.4
SITE = 'https://nju-felix.github.io/father-son-rc/'
glb = (ROOT / 'DD01-v04.glb').read_bytes()
end = 20 + int.from_bytes(glb[12:16], 'little')
model = json.loads(glb[20:end])
data = model['extras']['dd01']

# A web rebuild updates metadata, but the actual GLB wire solids come from design.py.
# Check the exported rings around each bend all the way through the servo seat.
for side in ('leadL', 'leadR'):
    wire = next(w for w in data['wiring']['leads'] if w['id'] == side)
    node = next(n for n in model['nodes'] if n.get('name') == 'wire_' + side)
    primitive = model['meshes'][node['mesh']]['primitives'][0]
    acc = model['accessors'][primitive['attributes']['POSITION']]
    view = model['bufferViews'][acc['bufferView']]
    offset = end + 8 + view.get('byteOffset', 0) + acc.get('byteOffset', 0)
    assert acc['componentType'] == 5126 and view.get('byteStride', 12) == 12
    points = np.frombuffer(glb, '<f4', count=acc['count'] * 3, offset=offset).reshape(-1, 3)
    xyz = points[:, [0, 2, 1]] * [1000, -1000, 1000]
    assert len(wire['ties']) == 3 and wire['seatPort'] in wire['pts']
    for center in wire['pts'][wire['pts'].index(wire['cross']):]:
        radial = np.linalg.norm(xyz - center, axis=1)
        assert np.count_nonzero(abs(radial - wire['radius']) < 0.001) >= 12, (side, center)

positions = data['positions']
assert positions['edition'] == 'R7'
with (ROOT / 'DD01-v04-positions.csv').open(encoding='utf-8-sig', newline='') as stream:
    table = list(csv.reader(stream))[1:]
assert len(table) == len(positions['items']) == len(data['numberIndex']) == 94

book = fitz.open(PRINT / 'DD01-v04-fit.pdf')
rods = fitz.open(PRINT / 'DD01-v04-rods.pdf')
f1 = fitz.open(PRINT / 'DD01-v04-A4.pdf')
guide = fitz.open(ROOT / 'DD01-v04-steps.pdf')
assert (len(book), len(rods), len(guide)) == (21, 3, 12)
for pdf in [book, rods, guide]:
    for p in pdf:
        dims = sorted(v / MM for v in (p.rect.width, p.rect.height))
        assert dist(dims, [210, 297]) < 0.3, (pdf.name, p.number, dims)


def links(page):
    return [link.get('uri', '') for link in page.get_links()]


def check_rectangles(page, *expected):
    drawn = {tuple(round(x / MM, 2) for x in d['rect']) for d in book[page - 1].get_drawings()}
    for item in expected:
        assert item in drawn, (page, item)


# Calibration, both B1 faces, split front seat, rear seat, W0 and W1.
check_rectangles(1, (15, 46, 115, 146))
check_rectangles(3, (16, 53, 216, 77), (16, 96, 216, 120))
check_rectangles(5, (46, 64, 54, 70), (46, 76, 54, 82), (78, 64, 86, 82))
check_rectangles(7, (34, 64, 109, 102), (109, 64, 184, 102))
for n in [1, 2]:
    assert rods[n].get_pixmap().digest == f1[24 + n].get_pixmap().digest, n
assert SITE + 'DD01-v04-rods.pdf' in links(book[20])
guide_urls = [url for page in guide for url in links(page)]
assert guide_urls.count(SITE + 'DD01-v04-rods.pdf') == 5
sections = re.split(r'^### (\d+\.\d+)　', (ROOT / 'steps.md').read_text(), flags=re.M)
steps = dict(zip(sections[1::2], sections[2::2]))
assert len(steps) == 55

# The F1 plate alone does not include the eight shelf cuts. Verify R7 net
# sizes, matching mobile previews and per-step PDF page targets together.
wood_jobs = {
    1: '2.1 2.2 2.3 3.3 3.5 4.1 4.2 4.3 4.5 5.3 5.4 6.5 7.1 7.2 7.3 7.4 7.5 8.4 9.2 10.3',
    2: '2.1 4.2 4.3 8.4 9.2',
    3: '2.1 2.2 2.3 3.3 3.5 4.1 4.2 4.5 5.3 5.4 6.5 7.1 7.2 7.3 7.4 7.5 8.4 10.3',
    4: '2.1 2.2 2.3 4.2 4.3 8.4 9.2',
}
# Independently match every 1:1 PDF outline to the top-left coordinates in the CSV.
outlines = {1: Counter(), 3: Counter(), 4: Counter()}
cut_lists = {'A': {}, 'B': {}}
with (PRINT / 'DD01-R7-wood-cuts.csv').open(encoding='utf-8-sig') as file:
    rows = csv.reader(file)
    next(rows)
    for plan, gap, sheet, num, code, name, *dims in rows:
        i, n = int(sheet) - 1, int(num)
        assert int(gap) == {'A': 1, 'B': 2}[plan]
        assert n == (1 if plan == 'A' else 3 if i < 6 else 4)
        assert 0 <= i < (6 if plan == 'A' else 7)
        u, v, w, h, depth = map(float, dims[:5])
        a, b = map(float, dims[6:8])
        assert 0 <= u <= 100-w and 0 <= v <= 50-h and depth == 3
        assert (w, h) == ((b, a) if dims[5] == '是' else (a, b))
        assert code not in cut_lists[plan]
        cut_lists[plan][code] = (a, b)
        x, y = ((12, 30) if n == 4 else (12 + i%2*141, 29 + i//2*56))
        outlines[n][(x+u, y+v, x+u+w, y+v+h)] += 1
assert cut_lists['A'] == cut_lists['B'] and len(cut_lists['A']) == 51
assert sum(w*h for w, h in cut_lists['A'].values()) == 27311
with fitz.open(PRINT / 'DD01-R7-wood-A4.pdf') as wood:
    assert len(wood) == 4
    for n, page in enumerate(wood, 1):
        assert dist((page.rect.width / MM, page.rect.height / MM), (297, 210)) < .01
        preview = fitz.Pixmap(str(PRINT / f'DD01-R7-wood-{n}.png'))
        assert page.get_pixmap(matrix=fitz.Matrix(2, 2)).digest == preview.digest
        counts = Counter((round(d['rect'].width / MM, 2), round(d['rect'].height / MM, 2))
                         for d in page.get_drawings())
        assert counts[(50, 0)] == 1  # calibration bar
        words = ''.join(page.get_text().split())
        if n in outlines:
            actual = Counter(tuple(round(v/MM, 2) for v in d['rect']) for d in page.get_drawings()
                             if d['fill'] and d['color']
                             and bytes(round(c*255) for c in d['color']).hex() == '192e3b')
            assert actual == outlines[n], (n, actual - outlines[n], outlines[n] - actual)
        if n == 1:
            assert counts[(100, 50)] == 6 and counts[(100, 22)] == 2
        elif n == 4:
            assert counts[(100, 50)] == 1 and '27＋1＋22＝50' in words
        elif n == 3:
            assert counts[(8, 6)] == 12
            assert '斜边约14.14' in words and '45°' in words and '90°' in words
            assert words.count('留') >= 4 and '10×10×3' in words
            # Verify the labels on both sets of shelf blanks, not just the side notes.
            for x, y, w in [(231, 62, 20), (90, 118, 20), (75, 174, 16), (216, 174, 16)]:
                clip = fitz.Rect(x * MM, y * MM, (x + w) * MM, (y + 14) * MM)
                assert f'{w}×14×3' in ''.join(page.get_text(clip=clip).split())
            assert counts[(100, 50)] == 6 and counts[(50, 50)] == 1
            assert all(counts[size] == 2 for size in [(45, 16), (75, 38), (11.5, 30), (100, 22),
                                                     (60, 27), (60, 19), (26, 30), (20, 14), (16, 14)])
            assert counts[(10, 10)] == 8  # four square outlines and four retained triangles
        else:
            assert counts[(8, 18)] == 14 and counts[(8, 6)] == 12
            assert counts[(38, 16)] == counts[(38, 23.5)] == 1
            # Compare the printed checklist to all 51 cuts. The 10×10 entry uses leg lengths.
            table_area = fitz.Rect(0, 155.6 * MM, page.rect.width, 188 * MM)
            rows = page.get_text(clip=table_area).splitlines()
            assert len(rows) == 45
            sizes = [(50, 50), (45, 16), (75, 38), (11.5, 30), (100, 22),
                     (60, 27), (60, 19), (26, 30), (16, 14), (20, 14),
                     (10, 10), (8, 18), (8, 6), (38, 23.5), (38, 16)]
            quantities = [1]+[2]*9+[4, 14, 12, 1, 1]
            assert Counter(cut_lists['A'].values()) == dict(zip(sizes, quantities))
            for i, ((width, height), qty) in enumerate(zip(sizes, quantities)):
                assert ''.join(rows[3*i+1].split()) == f'{width}×{height}×3'
                assert ''.join(rows[3*i+2].split()) == f'{qty}片'
            assert SITE + '#alarm-tray' in links(page) and SITE + '#build-8-4' in links(page)
        url = SITE + f'DD01-R7-wood-A4.pdf#page={n}'
        expected = wood_jobs[n].split()
        assert [key for key in steps if url in steps[key]] == expected
        assert guide_urls.count(url) == len(expected)
        for chapter, count in Counter(int(key.split('.')[0]) for key in expected).items():
            assert links(guide[chapter]).count(url) == count

# The temporary sheet omits only the two magnetic shelf assemblies.
with fitz.open(PRINT / 'DD01-R7-wood-C.pdf') as wood:
    assert len(wood) == 1
    page = wood[0]
    assert dist((page.rect.width / MM, page.rect.height / MM), (297, 210)) < .01
    preview = fitz.Pixmap(str(PRINT / 'DD01-R7-wood-C.png'))
    assert page.get_pixmap(matrix=fitz.Matrix(2, 2)).digest == preview.digest
    cuts = Counter(tuple(sorted([round(d['rect'].width / MM, 2), round(d['rect'].height / MM, 2)]))
                   for d in page.get_drawings() if d['fill'] and d['color']
                   and bytes(round(c*255) for c in d['color']).hex() == '192e3b')
    assert cuts == Counter(tuple(sorted(size)) for k, size in cut_lists['A'].items() if k[0] not in 'BTS')
    assert sum(cuts.values()) == 43
    url = SITE + 'DD01-R7-wood-C.pdf'
    assert [k for k in steps if url in steps[k]] == ['2.1', '2.2', '2.3']
    assert links(guide[2]).count(url) == 3

# Keep the two R7 plates in sync with the installation notes and job links.
sheets = ROOT / 'closeups'
overview = (sheets / 'index.html').read_text()
with fitz.open(sheets / 'DD01-v04-碳杆与防火墙安装特写.pdf') as original:
    assert len(original) == 2
    for n, (name, image, bond, jobs) in enumerate([
        ('carbon', 'carbon-spars', 'QL', ['2.4', '2.5', '5.3', '5.4', '5.5']),
        ('firewall', 'firewall-install', 'P0wood', ['4.1', '4.5', '7.1', '7.2', '9.1'])
    ]):
        url = SITE + 'closeups/#' + name
        joint = SITE + '#bond-' + bond
        page = original[n]
        assert dist((page.rect.width / MM, page.rect.height / MM), (210, 297)) < .01
        words = ''.join(page.get_text().split())
        assert 'v0.4R7' in words and not re.search(r'\bR[24]\b', page.get_text())
        if name == 'carbon':
            expected = ('390.49', '393.67', '401', '652', 'X326')
        else:
            expected = ('P0下沿比U底面低0.5mm', 'P0背面齐X0', 'Z−6', 'Z−5.5', '3.5', '4:1')
            # Rear view at 1:1 and the lower joint at 4:1, in printed mm.
            rects = {tuple(round(v / MM, 2) for v in d['rect']) for d in page.get_drawings()}
            assert {(28, 197, 78, 247), (28, 243.5, 44, 246.5), (62, 243.5, 78, 246.5),
                    (101, 197, 113, 231), (113, 217, 147, 229)} <= rects
        assert all(t in words for t in expected), name
        assert joint in links(page) and joint in overview
        assert image + '-closeup.png' in overview
        pix = fitz.Pixmap(str(sheets / (image + '-closeup.png')))
        assert (pix.width, pix.height) == (2481, 3508)
        assert f'id="{name}"' in overview and guide_urls.count(url) == len(jobs)
        for job in jobs:
            assert url in steps[job] and url in links(guide[int(job.split('.')[0])])
for key, body in steps.items():
    refs = re.findall(re.escape(positions['book']) + r'#page=\d+', body)
    assert refs and all(url in links(guide[int(key.split('.')[0])]) for url in refs), key

for i, (entry, row, station) in enumerate(zip(positions['items'], table, data['numberIndex'])):
    f = entry['fit']
    num = f'{i + 1:02d}'
    assert entry['number'] == row[0] == num and row[1] == entry['id'] == station['id']
    assert row[2:4] == [entry['name'], entry['datum']]
    assert list(map(float, row[4:13])) == entry['point'] + sum(entry['bounds'], [])
    assert all(row[15:]) and row[15:19] == [f[k] for k in ('basis', 'size', 'mount', 'check')]
    assert row[19].split(' / ') == f['steps']
    assert 1 <= f['page'] <= 8 and f['index'] == 9 + i // 8 == int(row[21])
    refs = links(book[f['index'] - 1])
    assert row[22] == entry['link'] == SITE + '#place-' + num and row[22] in refs
    assert row[20] == positions['book'] + '#page=' + str(f['page']) and row[20] in refs
    for key in f['steps']:
        assert key in steps and SITE + '#build-' + key.replace('.', '-') in refs, (num, key)

for i in (16, 17):
    a, b = positions['items'][i]['lines'][0]
    dx, dy = abs(a[0] - b[0]), abs(a[1] - b[1])
    length = dist(a, b)
    for value in (length, length + 3 * dy / dx, degrees(atan2(dx, dy))):
        assert f'{value:.2f}' in rods[0].get_text()
print('R7 OK: 94 linked records, 55 jobs, A4 footprints, mirrored rod ends and original F1 gauges.')
