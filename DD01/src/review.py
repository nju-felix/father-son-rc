"""DD01 v0.1 design review. All X positions in mm from the wing nose.
This is a fixed historical comparison, not a controller or a flight envelope.
Run from the repo root with OPENBLAS_NUM_THREADS=1 python3 src/review.py.
"""
from math import hypot, sin, isclose
from pathlib import Path
import numpy as np
import openpyxl
import model
from flat import locate

ROOT = Path(__file__).resolve().parents[1]

# Moment of a uniform lamina about x=0 via shoelace, independent of Shapely's centroid.
def lamina(outline, count):
    xy = np.array(outline.exterior.coords)
    x, y = xy.T
    cross = x[:-1]*y[1:] - x[1:]*y[:-1]
    area = abs(cross.sum())/2
    centroid = np.dot(x[:-1]+x[1:],cross)/(3*cross.sum())
    return area*count*163/(900*500), centroid

foam = [lamina(part,n) for part,n in [(model.wing,1),(model.fin,2),(model.wall,2),
                                     (model.lid,2),(model.keel,1)]]
# From main@16c0cc6 docs/log.md. All locations here belong to DD01.
weighed = [(165.8,145), (38.1,44), (47,-20), (15,244), (2*17,277)]
prop = [(13.5/2,-43)]
estimates = [(15,18),(10,145),(8,361),(13.6,304),(7.1,161),(24,242),(15,180)]
parts = foam + weighed + prop + estimates
mass = sum(g for g,x in parts)
moment = sum(g*x for g,x in parts)
cg = moment/mass
# Linearly tapering 300 mm on each side plus 60 mm full chord at the root.
area = 60*480 + 300*(480+200)
mac = (60*480**2 + 600*(480**2+480*200+200**2)/3)/area
arm = 430-cg
travel = 12*165.8
diagonal = hypot(277-45,270-45)
pushrod = hypot(438-281,26-18)
protrusion = 152.4/2-22.5-2.5
# Old model rotates a square 5 mm edge about the centre of the seam.
overlap = 2.5*sin(.25)
# 10 g pad/straps stay at X145, as in the original mass ledger.
def scenario(bat=145, extra=0, station=0):
    return (moment+165.8*(bat-145)+extra*station)/(mass+extra)

def removal(count):
    # Only remove these ledger rows. All other masses and locations stay constant.
    omit = [prop[0], weighed[2], weighed[1], weighed[0]][:count]
    total = mass-sum(g for g,x in omit)
    return total, (moment-sum(g*x for g,x in omit))/total

def slim_grid(n,m):
    """Symmetric, break-aligned span grid, cosine chord grid, analytic
    semi-infinite trailing legs. Sum circulation * panel span for forces.
    Output X_np and dCL/dalpha in rad^-1 for the bare thin flat wing only.
    """
    # Each half span has n strips, cosine spacing near tip. A strip ends at the kink.
    k=round(n/14)
    half=np.r_[np.linspace(0,30,k+1)[:-1],30+300*np.sin(np.linspace(0,np.pi/2,n-k+1))]
    y=np.r_[-half[:0:-1],half]
    u=(1-np.cos(np.linspace(0,np.pi,m+1)))/2
    le=np.maximum(0,abs(y)-30)*280/300
    xx=le[:,None]+(480-le[:,None])*u
    bound=.75*xx[:,:-1]+.25*xx[:,1:]
    coll=.25*xx[:,:-1]+.75*xx[:,1:]
    x1,x2=bound[:-1].ravel(),bound[1:].ravel()
    y1,y2=np.repeat(y[:-1],m),np.repeat(y[1:],m)
    xp=((coll[:-1]+coll[1:])/2).reshape(-1,1)
    yp=((y1+y2)/2)[:,None]
    a,b=xp-x1,yp-y1
    c,d=xp-x2,yp-y2
    r,s=np.hypot(a,b),np.hypot(c,d)
    w=(a*d-b*c)*(1/r+1/s)/(r*s+a*c+b*d)+(1+c/s)/d-(1+a/r)/b
    gamma=np.linalg.solve(w,-4*np.pi*np.ones(len(w)))
    lift=gamma*(y2-y1)
    return np.average((x1+x2)/2,weights=lift),2*lift.sum()/232800

def audit():
    for a,b in [(mass,model.mass),(cg,model.cg),(mac,model.mac),(area/1e4,model.area)]:
        assert isclose(a,b)
    ledger = openpyxl.load_workbook(ROOT/'DD01-balance.xlsx',data_only=True).active
    assert all(ledger[f'{k}{i}'].value is None for i in range(6,26) for k in 'DE'), 'Use unedited v0.1 workbook'
    for key,value in [('B27',mass),('B28',cg),('B29',mass/(area/1e4)),('B30',1658/mass)]:
        assert isclose(ledger[key].value,value)
    print(f'mass {mass:.4f} g   moment {moment:.3f} g mm   cg {cg:.3f} mm')
    print(f'area {area/1e4} dm2   MAC {mac:.3f}   aspect {660**2/area:.3f}')
    print(f'CG offset per battery mm {165.8/mass:.5f}, aft extra mass at X430 consuming forward travel {travel/arm:.3f} g')
    for g,x in [(0,0),(10,0),(10,430),(20,430),(15,330)]:
        print(f'+{g}g X{x}: ',[round(float(scenario(b,g,x)),3) for b in (133,145,157)])
    print(f'prop {protrusion:.1f} below sheet, link {pushrod:.2f}, diagonal {diagonal:.3f}, hinge interference {overlap:.3f}')
    assert scenario(133,10,430)>cg
    assert 2*pushrod>300
    assert 2*620+2*diagonal+8 > 4000-sum([802,934,944,812.4])
    for count in range(5):
        g,x = removal(count)
        print(f'removed {count} rows: {g:.2f} g   X{x:.2f} mm')
    assert removal(2)[1]<194<removal(3)[1]
    grids=[]
    for span,chord in [(22,6),(44,8),(66,12),(88,14),(110,18)]:
        other,slope=slim_grid(span//2,chord)
        original=locate(ny=span,nx=chord) if span<=88 else None
        print('grid',span,chord,'legacy',original,'alternate',round(other,3),
              'CL_alpha',round(slope,3),'margin %',round(100*(other-cg)/mac,3))
        if original is not None:
            assert abs(original-other)<.2
        grids.append((span,chord,original,other))
    vals = [row[-1] for row in grids]
    assert abs(vals[-1]-vals[-2])<.2
    assert 193<vals[-1]<195
    return grids

if __name__ == '__main__':
    audit()
