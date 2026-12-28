"""Reproduce the solid checks and shifted ESC centre-line conflicts of 6aa3a1b."""
import json
import sys
import subprocess
from pathlib import Path
import numpy as np
from plates import cutlist

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from design import BAT, HERE, PLY, balance, hatch, meshes, parts, overlap, rod
from check_wires import intersects

def shifted_airframe(h):
    """Use axial envelopes, adding half of the stack allowance to each disc."""
    ms=meshes.copy()
    for k in ms:
        if k=='ESC' or k.startswith('heat'):
            ms[k]=ms[k].copy().apply_translation([6,0,0])
    for tag,x in zip('FR',hatch.STATIONS):
        ms['B'+tag]=ms['B'+tag].copy().apply_translation([0,0,4-h])
        for key,z in [('M'+tag,45.5), ('M'+tag+'b',45.5-h/2)]:
            ms[key]=rod([x,17,z-h/2],[x,17,z],5,48)
    return ms

def trace(ms):
    js="""import {routes} from './details.js'
    console.log(JSON.stringify([125,137,159].map(x=>[x,routes(x)])))"""
    info=json.loads(subprocess.check_output(['node','--input-type=module','-e',js],cwd=HERE))
    for x,paths in info:
        clashes=set()
        for route in paths:
            pts=np.asarray(route['pts'])
            for i,(a,b) in enumerate(zip(pts,pts[1:])):
                direction=(b-a)/np.linalg.norm(b-a)
                probe=rod(a+(.2*direction if i==0 else 0),
                          b-(.2*direction if i==len(pts)-2 else 0),.05,12)
                for k,m in ms.items():
                    if (k=='ESC' or k.startswith('heat')) and intersects(m,probe):
                        clashes.add((route['id'],i,k))
        print('X',x,'existing wire conflicts',sorted(clashes))
        expected={('power',3,'ESC'),('power',3,'heat5'),('control',0,'ESC')}
        assert clashes==(set() if ms is meshes else expected),clashes

def check_review():
    assert len(cutlist())==6
    mass,cg,_=balance()
    extra=2*(20*14+10*10)*PLY
    wood=extra+2*16*14*PLY
    total=mass+wood+3.6
    moment=mass*cg+(wood+3.6)*np.mean(hatch.STATIONS)
    print(f'wood={wood:.4f}, delta={extra:.4f}, mass={total:.4f}, CG={moment/total:.3f}, ESC+6={(moment+6*38.1)/total:.3f}')
    for h in (4.0,4.6,4.7,4.8):
        ms=shifted_airframe(h)
        clearance=ms['BF'].bounds[0,2]-ms['PR'].bounds[1,2]
        print('Stack',h,'gap',round(clearance,2))
        assert np.isclose(clearance,7-h)
        for bx in (125,137,159):
            ms['BAT']=meshes['BAT'].copy().apply_translation([bx-BAT,0,0])
            assert not overlap(ms)
            assert np.isclose(ms['BAT'].bounds[0,0]-ms['ESC'].bounds[1,0],bx-119)
        ms['BAT']=meshes['BAT']
        hatch.validate_hatch(ms,parts,overlap,BAT)
    trace(meshes)
    trace(ms)

if __name__=='__main__':check_review()
