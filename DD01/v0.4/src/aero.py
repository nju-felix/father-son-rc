"""Symmetric flat-wing VLM adapted from v0.3/review/audit.py."""
import numpy as np
CL=.6

def vlm(n=1):
    """Linear thin flat wing, zero twist. Half-wing horseshoes with symmetric
    images. Solve unit alpha and unit upward flap angle [rad] simultaneously.
    Chordwise cell endpoints explicitly include hinge. Force proportional to
    circulation * projected bound dy. No propwash, sides, thickness or stall.
    """
    h, e0, e1 = 420,69,378
    def mesh(stations, count):
        chunks = [np.linspace(a,b,k*n+1)[:-1] for a,b,k in
                  zip(stations,stations[1:],count)]
        return np.r_[np.concatenate(chunks), stations[-1]]
    y = mesh([0,40,e0,e1,h],[3,2,18,3])
    def row(v):
        return mesh([max(0,320*(v-40)/(h-40)),464,525], [13,4])
    left, right, control, flap = [], [], [], []
    for ya, yb in zip(y, y[1:]):
        u, v = row(ya), row(yb)
        for a, b, c, d in zip(u,u[1:],v,v[1:]):
            left.append([0.75*a+0.25*b,ya])
            right.append([0.75*c+0.25*d,yb])
            control.append([(a+c+3*(b+d))/8,(ya+yb)/2])
            flap.append(a>=464 and e0<(ya+yb)/2<e1)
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
    area = 525*840-320*(h-40)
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
                trim_186_deg=trim(186))
