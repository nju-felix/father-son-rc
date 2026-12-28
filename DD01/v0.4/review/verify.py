"""Check the released v0.4 R2 solids and independent front/rear latch sliders."""
import sys
from pathlib import Path
import numpy as np
from plates import cutlist

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from design import BAT, balance, hatch, meshes, parts, overlap, rod
from check_wires import check


def with_stacks(front, rear):
    ms=meshes.copy()
    for tag,x,h in zip('FR',hatch.STATIONS,(front,rear)):
        for key in ('B'+tag,'M'+tag+'b'):
            ms[key]=ms[key].copy().apply_translation([0,0,hatch.STACK-h])
        middle=45.5-h/2
        for key,lo,hi in [('padM'+tag,middle,43.5),('padM'+tag+'b',47.5-h,middle)]:
            if h==4:
                del ms[key]
            else:
                ms[key]=rod([x,17,lo],[x,17,hi],5,48)
        assert np.isclose(ms['B'+tag].bounds[1,2],45.5-h)
    return ms


def check_review():
    assert len(cutlist())==6
    mass,cg,_=balance()
    assert np.allclose([mass,cg],[594.027,186.922],atol=.002)
    for key,span in [('ESC',[8,66]),('RX',[246,294]),('XT60',[74,104]),('pin0',[231,246])]:
        assert np.allclose(meshes[key].bounds[:,0],span),key
    assert np.allclose([meshes['H'].bounds[0,2]-meshes['XT60'].bounds[1,2],
                        meshes['XT60'].bounds[0,2]-meshes['BAT'].bounds[1,2]],1.5)
    print(f'mass={mass:.4f}, CG={cg:.3f}, XT60 clearances 1.5/1.5')
    for f,r in [(4.7,4.7),(4.6,4.8),(4.8,4.6),(4,6),(6,4),(6,6)]:
        ms=meshes.copy() if f==r==hatch.STACK else with_stacks(f,r)
        clearance=ms['BF'].bounds[0,2]-ms['PR'].bounds[1,2]
        print('Stack',f,r,'gap',round(clearance,2))
        assert np.isclose(clearance,7-f)
        for bx in (125,137,159):
            ms['BAT']=meshes['BAT'].copy().apply_translation([bx-BAT,0,0])
            assert not overlap(ms)
            assert np.isclose(ms['BAT'].bounds[0,0]-ms['ESC'].bounds[1,0],bx-119)
        ms['BAT']=meshes['BAT']
        hatch.validate_hatch(ms,parts,overlap,BAT)
        if f==r and f in (hatch.STACK,6):
            check(ms)


if __name__=='__main__':check_review()
