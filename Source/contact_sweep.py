"""Continuous separation test of the saved pawl profiles against the full toothed wheel.
The projection may give a conservative false positive. A *separating* XY projection is a
sufficient test in 3D. Each interval is a linear F-curve segment. Bound path curvature in
the rotating frame by the chord residual max |r''| / 8. Millimetres, radians, fractional frames.
Run after dog_export.py, outside Blender with numpy and shapely>=2.
"""
from pathlib import Path
import sys,os,json,csv,numpy as np,shapely as sp
from shapely.geometry import Polygon
dest=Path(__file__).resolve().parents[1]/'Checks' if 'final' in sys.argv else Path(os.environ['ASCRATCH'])
d=np.load(Path(os.environ['ASCRATCH'])/'PulseMesh.npz')
def outline(v,fs):
 t=v[fs,:2]
 edge=t[:,1:,:]-t[:,:1,:]
 area=abs(edge[:,0,0]*edge[:,1,1]-edge[:,1,0]*edge[:,0,1])
 p=sp.union_all(sp.polygons(t[area>1e-10]),grid_size=1.e-7)
 if p.geom_type!='Polygon':p=max(p.geoms,key=lambda g:g.area)
 return Polygon(p.exterior).simplify(2.e-7)
def eqz(z):return z[:,0]+1j*z[:,1]
def coords(z):return np.stack((z.real,z.imag),-1)
def measure(k,part,gear):
 key=k+part
 v=d[key+'v'][:,:2]
 vv=eqz(v)
 # Cut against a plane normal to the guide just beyond the largest addendum.
 # Everything outside this plane stays outside: its projection onto the guide is
 # greater than the tip radius even at the most negative lift. Clipping the mesh
 # edges before hulling avoids falsely filling the recessed shoulder.
 u=d[key+'u'];assert abs(u[2])<1.e-5 and abs(np.linalg.norm(u)-1)<1.e-5
 axis=u[:2]/np.linalg.norm(u[:2]);bound=10.082
 assert np.max(abs(eqz(d[k+'rim'])))<bound-.018
 ed=d[key+'i'];ij=np.c_[ed.ravel(),np.roll(ed,1,axis=1).ravel()]
 side=v@axis-bound
 ia,ib=ij[(side[ij[:,0]]<=0.)&(side[ij[:,1]]>0.)].T
 cross=v[ia]+(v[ib]-v[ia])*(side[ia]/(side[ia]-side[ib]))[:,None]
 hull=sp.convex_hull(sp.multipoints(np.vstack((v[side<=0.],cross))))
 pp=eqz(sp.get_coordinates(hull)[:-1])
 u=complex(u[0],u[1])
 wheel=d[k+'ticks'];rock=d[k+'arm'];advance=d[key+'path']
 t=np.unique(np.concatenate([a[:,0] for a in [wheel,advance,rock]]))
 t=np.r_[1.,t]
 angle=-(np.interp(t,*wheel.T)-wheel[0,1])
 if part=='Push':angle+=np.interp(t,*rock.T)-rock[0,1]
 h=np.interp(t,*advance.T)-advance[0,1]
 assert min(h)>-.0001
 npeak=max(abs(vv));val=np.inf;unresolved=[];vis=0;maxdepth=0
 eps=.000063 # projection precision + local transform and key interpolation budget, mm
 def examine(x0,x1,a0,a1,h0,h1,depth):
  nonlocal val,vis,maxdepth
  maxdepth=max(depth,maxdepth);vis+=len(x0)
  z0=(pp+u*h0[:,None])*np.exp(1j*a0[:,None])
  z1=(pp+u*h1[:,None])*np.exp(1j*a1[:,None])
  hull=sp.convex_hull(sp.multipoints(coords(np.c_[z0,z1])))
  sep=sp.distance(hull,gear)
  alpha=abs(a1-a0)
  err=((npeak+np.maximum(abs(h0),abs(h1))*abs(u))*alpha**2+2.*alpha*abs(h1-h0)*abs(u))*.125
  low=sep-err-eps
  passed=low>0
  if passed.any():val=min(val,float(min(low[passed])))
  if passed.all():return
  pool=[z[~passed]for z in (x0,x1,a0,a1,h0,h1)]
  x0,x1,a0,a1,h0,h1=pool
  if depth>=7:
   for elem in zip(x0,x1,a0,a1,h0,h1):unresolved.append(elem)
   return
  mid=[(p+q)*.5 for p,q in [(x0,x1),(a0,a1),(h0,h1)]]
  examine(x0,mid[0],a0,mid[1],h0,mid[2],depth+1)
  examine(mid[0],x1,mid[1],a1,mid[2],h1,depth+1)
 for i in range(0,len(t)-1,3000):
  examine(*[x for z in (t[i:i+3001],angle[i:i+3001],h[i:i+3001]) for x in (z[:-1],z[1:])],0)
 report=dict(pair=key,teeth=60,knots=len(t),tested_intervals=vis,max_subdivision=maxdepth,precision_allowance_mm=eps,minimum_certified_gap_mm=val if not unresolved else None,unresolved_intervals=len(unresolved),example=unresolved[:2])
 print(key,'wheel vertices',len(gear.exterior.coords),'tip',len(pp),len(t),'intervals',vis,'unresolved',len(unresolved),'gap',val,'example',unresolved[:1],flush=True)
 return report
results=[]
for k in 'EO':
 gear=outline(d[k+'rim'],d[k+'g'])
 assert gear.is_valid and 240<gear.area<365
 for part in ['Lock','Push']:results.append(measure(k,part,gear))
(dest/'Pawl_sweep.json').write_text(json.dumps(results,indent=2),'utf8')
assert sum(p['unresolved_intervals']for p in results)==0
