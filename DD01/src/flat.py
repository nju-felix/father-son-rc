from shapely import Polygon
import numpy as np
# quadrilateral horseshoe influence in xy, 1/4 chord
def locate(b=330,l=480,c=280,nose=30,ny=40,nx=10):
 def le(y):return np.maximum(0,(abs(y)-nose)*c/(b-nose))
 yy=np.linspace(-b,b,ny+1)
 u=np.arange(nx)
 def mesh(y,e):
  x=le(y[:,None])+(l-le(y[:,None]))*(u+e)/nx
  return np.column_stack((x.ravel(),np.repeat(y,nx)))
 a=mesh(yy[:-1],.25);z=mesh(yy[1:],.25)
 cp=(mesh(yy[:-1],.75)+mesh(yy[1:],.75))/2
 fd=lambda a:np.column_stack((np.full(len(a),1e6),a[:,1]))
 def seg(p,a,b):
  v=p[:,None]-a; w=p[:,None]-b;cr=v[:,:,0]*w[:,:,1]-w[:,:,0]*v[:,:,1]
  val=np.sum((b-a)*(v/np.linalg.norm(v,axis=2)[:,:,None]-w/np.linalg.norm(w,axis=2)[:,:,None]),axis=2)
  return np.divide(val,cr,out=np.zeros_like(val),where=abs(cr)>1e-6)
 w=seg(cp,fd(a),a)+seg(cp,a,z)+seg(cp,z,fd(z))
 g=np.linalg.solve(w,-np.ones(len(w)))
 return round(np.average((a[:,0]+z[:,0])/2,weights=g),2)
if __name__=='__main__':
 for ny,nx in [(22,6),(44,8),(66,12),(88,14)]:print(ny,nx,locate(ny=ny,nx=nx))
