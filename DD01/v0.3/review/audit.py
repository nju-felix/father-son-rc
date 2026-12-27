"""DD01 v0.3 review. Run python3 audit.py [--grid] from any directory.
Nothing in the original design is regenerated. Units mm/g unless noted.
"""
from pathlib import Path
import json
import math
import sys
import numpy as np
from shapely.geometry import Polygon

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
import layout as L

G = 9.80665
RHO = 1.225
M, X, Z = L.balance()
BAT = next(r["g"] for r in L.ROWS if r['code'] == 'bat')
MAC = L.planform_metrics()['mac']
S = L.WING.area
CL = 0.6


def vlm(span, n=1):
    """Linear thin flat wing, zero twist. Half-wing horseshoes with symmetric
    images. Solve unit alpha and unit upward flap angle [rad] simultaneously.
    Chordwise cell endpoints explicitly include hinge. Force proportional to
    circulation * projected bound dy. No propwash, sides, thickness or stall.
    """
    h = span / 2
    e0, e1 = 62 * span/760, 342 * span/760
    def mesh(stations, count):
        chunks = [np.linspace(a,b,k*n+1)[:-1] for a,b,k in
                  zip(stations,stations[1:],count)]
        return np.r_[np.concatenate(chunks), stations[-1]]
    y = mesh([0,36,e0,e1,h],[3,2,18,3])
    def row(v):
        return mesh([max(0,290*(v-36)/(h-36)),420,475], [13,4])
    left, right, control, flap = [], [], [], []
    for ya, yb in zip(y, y[1:]):
        u, v = row(ya), row(yb)
        for a, b, c, d in zip(u,u[1:],v,v[1:]):
            left.append([0.75*a+0.25*b,ya])
            right.append([0.75*c+0.25*d,yb])
            control.append([(a+c+3*(b+d))/8,(ya+yb)/2])
            flap.append(a>=420 and e0<(ya+yb)/2<e1)
    A,B,P = map(np.asarray, (left,right,control))
    def influence(a,b):
        # z component, finite straight bound vortex and semi-infinite wakes.
        x1, y1 = p[:,0,None]-a[:,0], p[:,1,None]-a[:,1]
        x2, y2 = p[:,0,None]-b[:,0], p[:,1,None]-b[:,1]
        r1, r2 = np.hypot(x1,y1), np.hypot(x2,y2)
        cross = x1*y2-x2*y1
        dot = (x1/r1-x2/r2)*(b-a)[:,0] + (y1/r1-y2/r2)*(b-a)[:,1]
        bound = np.divide(dot, cross, out=np.zeros_like(dot), where=abs(cross)>1e-9)
        return (bound-(1+x1/r1)/y1+(1+x2/r2)/y2)/(4*np.pi)
    w = np.empty((len(P),len(P)))
    for i in range(0,len(P),96):
        p = P[i:i+96]
        w[i:i+len(p)] = influence(A,B)+influence(B*[1,-1],A*[1,-1])
    gamma = np.linalg.solve(w,np.column_stack((-np.ones(len(P)),flap)))
    area = 475*span-290*(h-36)
    f = 4*gamma*(B-A)[:,1:2]/area
    cl = f.sum(axis=0)
    first = ((A+B)[:,0]/2) @ f
    neutral = first[0]/cl[0]
    def trim(cg):
        # At prescribed CL, determine up deflection for zero pitching moment.
        mat = np.vstack([cl,first-cg*cl])
        alpha, delta = np.linalg.solve(mat,[CL,0])
        return [float(np.degrees(alpha)),float(np.degrees(delta))]
    return dict(panels_one_side=len(P), np_mm=float(neutral),
                cla_rad=float(cl[0]), cl_up_rad=float(cl[1]),
                trim_168_deg=trim(168),trim_165_deg=trim(165),trim_170_deg=trim(170))


def speed(m,area,cl=CL):
    return math.sqrt(2*m/1000*G/(RHO*area*1e-6*cl))*3.6


def variant(span):
    """Only widen the main planform, scale spanwise elevon & spar stations.
    Existing fins, hinge x, nose width, hardware weights held constant. Ignore
    joint, reinforcement and wire penalties. Thus an optimistic comparison.
    """
    f = span/760
    h = span/2
    wing = Polygon([(0,-36),(0,36),(290,h),(475,h),(475,-h),(290,-h)])
    right = Polygon([(0,0),(0,36),(290,h),(475,h),(475,0)])
    spar = 580*f
    diag = math.hypot(290,285*f-25.5)
    dm = [(wing.area * L.RHO_PP,wing.centroid.x),
          (-S * L.RHO_PP,L.WING.centroid.x),
          (2*(spar-580)*L.RHO_CARBON,295),
          (2*(diag-L.DIAG_LEN)*L.RHO_CARBON,150)]
    mass = M+sum(m for m,x in dm)
    moment = M*X+sum(m*x for m,x in dm)
    cg = moment/mass
    mac = 2*(475-wing.centroid.x)
    index = L.directional_stability(cg)['vv_net']*S*760/(wing.area*span)
    vl = vlm(span,2)
    return dict(span=span,area_dm2=wing.area/10000,ar=span**2/wing.area,mac=mac,
                estimated_g=mass,cg135=cg,bat_for_168=135+(168*mass-moment)/BAT,
                loading=mass*10000/wing.area,
                speed_kmh=speed(mass,wing.area),speed_ratio=speed(mass,wing.area)/speed(M,S),
                root_moment_Nm=mass*G*right.centroid.y/2e6,
                index=index,ctrl_area_pct=100*f*30800/wing.area,
                spar=spar,diag=diag,cut_mm=spar+diag+4,
                sm_pct=100*(vl['np_mm']-cg)/mac,vlm=vl)


def reinforced(case,height,servo):
    """Common 15 g envelope plus taller tip plates and changed servo station.
    Extra mass is a what-if allocation, not a strength calculation.
    """
    span,area = case['span'], case['area_dm2']*10000
    extra_tip_area = 2*L.FIN.area*(height/78-1)
    fx = L.FIN.centroid.x
    added = [(6,60),(4,295),(5,150),(extra_tip_area*L.RHO_PP,fx)]
    m = case['estimated_g']+sum(g for g,x in added)
    moment = case['estimated_g']*case['cg135']+sum(g*x for g,x in added)+34*(servo-318)
    target=168
    index = (L.directional_stability(target)['vv_net']*S*760
             + extra_tip_area*(fx-target))/(area*span)
    b=135+(target*m-moment)/BAT
    return dict(span=span,fin_mm=height,servo_x=servo,tip_extra_g=added[-1][0],
                estimated_g=m,loading=m*10000/area,cg135=moment/m,bat_for_168=b,
                speed_kmh=speed(m,area),index_at_168=index,
                root_Nm=case['root_moment_Nm']*m/case['estimated_g'],
                x_min_5_tail=(moment-12*BAT+5*430)/(m+5))


def scaled_two_sheet(base,extra):
    """Same aspect ratio, 840 x 525. Keep the equipment bay, keel and power
    stations. Scale outlines/stations but not material gauges. Edge mass is
    incremental over the original ledger and the common joint allowance.
    """
    f=840/760
    changes=[]
    for i,row in enumerate(L.ROWS):
        g,x=row['g'],row['x']
        if i in (0,1,2):  # main wing, tip plates and crest
            g*=f**2
        if i in (18,19):  # carbon lengths
            g*=f
        if i in (0,1,2,12,15,18,19):  # plus servos & outer tabs
            x*=f
        changes.append((g,x))
    changes.extend([(6,60),(4,295*f),(5,150),(extra,475)])
    mass=sum(g for g,x in changes)
    moment=sum(g*x for g,x in changes)
    cg=moment/mass
    # Scale the wing-only neutral point. The unscaled fuselage contributes
    # to the geometric yaw proxy separately. No coupled aerodynamics.
    vv=L.directional_stability(cg/f)['vv_fins']+L.directional_stability(cg)['vv_fuse']/f**3
    target=X*f
    m0=base['estimated_g']
    # Packing check: dimensions of enclosing rectangles, no cutting allowance
    # within each part. Tail band is a blank, not five pre-separated pieces.
    from shapely.geometry import box
    from itertools import combinations
    wing=box(30,12,870,12+420*f)
    blanks=[
        (30,10,840,55*f),                      # full rear strip
        (10,82,346,66.5),(366,82,325,42),      # keel and wall
        (10,158,325,42),(345,158,205,54),      # wall and removable cover
        (565,158,L.REAR_COVER_LEN,54),
        (10,222,205*f,78*f),(250,222,205*f,78*f),
        (490,222,130*f,45*f),                 # scaled crest
        (10,318,150,20),(170,318,150,20),(330,318,74,42)]
    rects=[box(u,v,u+w,v+h) for u,v,w,h in blanks]
    assert all(box(6,6,894,494).covers(rect) for rect in [wing]+rects)
    assert min(a.distance(b) for a,b in combinations(rects,2))>=6
    assert 580*f+2 < 1000 and 2*L.DIAG_LEN*f+4 < 1000
    return dict(span=840,length=525,area_dm2=S*f*f/10000,
        hinge_x=420*f,hinge_chord=55*f,tip_h=78*f,crest_h=45*f,
        spar_mm=580*f,diagonal_mm=L.DIAG_LEN*f,rod_x=L.SPAR_X*f,
        servo_x=318*f,edge_g=extra,estimated_g=mass,loading=mass*1e4/(S*f*f),
        cg135=cg,np_scaled=L.NP_X_REF*f,sm_pct=100*(L.NP_X_REF*f-cg)/(MAC*f),
        target_x=target,bat_for_scaled_margin=135+(target*mass-moment)/BAT,
        speed_kmh=speed(mass,S*f*f),speed_ratio=math.sqrt(mass/m0)/f,
        root_ratio=f*mass/m0,side_proxy=vv)


def audit(grid=False):
    base = L.run_checks()[0]
    saved = json.loads((HERE.parent/'src'/'plan.json').read_text())
    assert L.ROWS == saved['rows'] and base == saved['summary']
    assert [r['g'] for r in L.ROWS[7:13]] == [165.8,47,6.75,38.1,15,34]
    assert np.isclose(M,533.6) and abs(X-168.64)<.01
    assert abs(S-261240)<.01 and abs(MAC-367.44)<.01
    assert len(L.WOOD_SLOTS)==3 and np.isclose(L.DIAG_LEN,389.15325)
    assert math.isclose(L.WING.centroid.x,475-MAC/2,abs_tol=.001)
    changes = []
    for grams, pos in [(0,430),(5,430),(10,430),(15,430),(5,-40)]:
        def xcg(bat):
            return (M*X+BAT*(bat-135)+grams*pos)/(M+grams)
        changes.append(dict(grams=grams,at=pos,x123=xcg(123),x135=xcg(135),
                            x160=xcg(160),bat_for_168=135+(168-xcg(135))*(M+grams)/BAT))
    assert changes[3]['x123']>170
    cases = [variant(k) for k in [760,820,840,880,960]]
    assert abs(cases[0]['estimated_g']-M)<1e-8 and abs(cases[0]['cg135']-X)<.001
    # Vary the mesh without changing the underlying geometry
    conv = [vlm(760,1),cases[0]['vlm'],vlm(760,3)]
    assert abs(conv[1]['np_mm']-conv[2]['np_mm']) < 2.0
    assert abs(conv[1]['trim_168_deg'][1]-conv[2]['trim_168_deg'][1]) < 0.6
    reinforced_cases = [reinforced(cases[0],78,318),reinforced(cases[1],90,278),
                        reinforced(cases[2],94,268)]
    assert all(123 <= row['bat_for_168'] <=160 for row in reinforced_cases)
    scaled = [scaled_two_sheet(reinforced_cases[0],g) for g in (0,5,10,15)]
    assert scaled[2]['bat_for_scaled_margin']>123>scaled[3]['bat_for_scaled_margin']
    result = dict(baseline=base,reinforced=reinforced_cases,scaled=scaled,weight_groups=[sum(r['g'] for r in L.ROWS[i:j])
                    for i,j in [(0,7),(7,13),(13,18),(18,20),(20,23)]],
            sensitivity=changes,spans=cases,grid=conv,
            cg_168_battery=135+(168-X)*M/BAT,
            max_tail_at_170=(170-L.balance(123)[1])*M/(430-170),
            speed_examples={str(c):speed(M,S,c) for c in [.35,.4,.5,.6,.7,.8,1.0]},
            trim_cases=[dict(cl=c,alpha=conv[1]['trim_168_deg'][0]*c/CL,
                             up_mm=55*math.sin(math.radians(conv[1]['trim_168_deg'][1]*c/CL)))
                        for c in [.35,.4,.6]],
            required_cl={str(v):CL*(speed(M,S)/v)**2 for v in [22,26]},
            sm_np_shift10=[100*(196.2+t-X)/MAC for t in [-10,0,10]],
            thrust_angle_wall=math.degrees(math.atan2(24-Z,X)),
            skid_tilt_deg=math.degrees(math.atan2(5.5/2,72+Z)),
            rx_top_clearance=(325-274)*42/120-15,
            x160_unsupported=160+53-(135+50),
            overhang_fixed=135+53-(135+50))
    if grid:
        original = {dx:L.vlm_np(dx,dx)[0] for dx in [16.,13.,12.,10.5,10.,9.5,8.5]}
        assert round(original[10.5],1)==196.2
        print('Original staircase grid, cell width -> NP (mm)', original)
    # Round only the exported file to suppress display noise across platforms.
    def clean(obj):
        if isinstance(obj,dict): return {k:clean(v) for k,v in obj.items()}
        if isinstance(obj,list): return [clean(v) for v in obj]
        return round(float(obj),6) if isinstance(obj,(float,np.floating)) else obj
    return clean(result)


if __name__=='__main__':
    values=audit('--grid' in sys.argv)
    body=json.dumps(values, ensure_ascii=False, indent=2,default=float)
    (HERE/'results.json').write_text(body+'\n')
    print(body)
