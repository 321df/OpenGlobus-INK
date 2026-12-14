"""Independent sweep of the latitude and longitude conjugate pairs.

Checks the working section in the evaluated (bevelled) model, not an
auxiliary mesh. Chord bounds refer to the ideal motion and rigid section,
not the floating point error of the drivers or a manufacturing tolerance.
"""
from pathlib import Path
import sys,os,csv,json,bpy
import numpy as np
from math import *
S=Path(__file__).resolve().parent;ROOT=S.parent
WORK=Path(os.getenv('ASCRATCH',ROOT/'Checks'))
final='final' in sys.argv;out=ROOT/'Checks' if final else WORK
sys.path[:0]=[str(S),os.environ.get('INK_DEPS',str(S/'Deps'))]
import shapely,cam_pair
from shapely.geometry import LineString,Point,Polygon
sc=bpy.context.scene;O=sc.objects
solve=O['Σ  •  mechanics  |  rad']
cfg=next(o for o in O if o.name.startswith('VIEW  •'))
for k,v in dict(View=0,Manual=True,Travel_deg=0.,Set_deg=74.,Earth_deg=0.,Orbit_deg=0.,Explode=0.,Auto_strip=False,Add_steps=0).items():cfg[k]=v
cfg.update_tag();sc.frame_set(1);bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
def section(o):
 # Reconstruct closed loops from faces cut by the central datum plane.
 # Same directed intersection of an edge for both adjacent faces.
 ob=o.evaluated_get(dg);me=ob.to_mesh()
 vv=np.array([v.co[:] for v in me.vertices]);pts={}
 for ed in me.edges:
  u,v=sorted(ed.vertices)
  p,q=vv[u],vv[v]
  if (p[2]>=0)==(q[2]>=0):continue
  pts[u,v]=p[:2]+(p[:2]-q[:2])*p[2]/(q[2]-p[2])
 lines=[]
 for f in me.polygons:
  ps=[pts[e] for e in f.edge_keys if e in pts]
  if len(ps)==2:lines.append(ps)
  else:assert not ps,(o.name,ps)
 ob.to_mesh_clear()
 loops=shapely.get_parts(shapely.polygonize(shapely.linestrings(lines)))
 assert len(loops)>0,o.name
 return sorted(loops,key=lambda a:-a.area)
def chord_bound(g,j,n):
 # |q - linear interpolant| <= sup|q''| * da^2 / 8.
 # q = exp(-ia) * (pivot + R * exp(i*beta + i*constant)).
 i=radians(51+46/60);c=cos(i);s=sin(i)
 if g.code=='LAT':z,u,v=g.r*i,g.r*s,g.r*tan(i)
 else:z,u,v=g.r*atan((1-c)/(2*sqrt(c))),g.r*(1/c-1),g.r*s*s/(c**3)
 d=sqrt(g.H**2-z*z);u1=u/d;v1=v/d+z*u*u/d**3
 R=g.W if j else g.H
 q2=abs(g.pivot())+R*(1+2*u1+v1+u1*u1)
 return q2*(tau/n)**2/8
def line(q):return LineString(np.c_[np.r_[q,q[0]].real,np.r_[q,q[0]].imag])
def match(a,b):
 # Align the loop in either winding without sorting on polar angle.
 i=np.argmin(abs(a-b[0]));ii=np.arange(len(a))
 return min((a[(i+ii)%len(a)],a[(i-ii)%len(a)]),key=lambda z:abs(z-b).max())
def sweep(g,j,cam,shoe):
 t,q,edge,k,pressure,speed=g.profile(j)
 loop=section(cam)[0].exterior;rr=section(shoe)[0].exterior
 rim=np.asarray(loop.coords)[:-1];outer=np.asarray(rr.coords)[:-1]
 assert len(rim)==len(t),(cam.name,len(rim),len(t))
 saved=match(rim[:,0]+1j*rim[:,1],edge);err=float(max(abs(saved-edge)))
 r=float(np.linalg.norm(outer,axis=1).max())
 ri=Point(0,0).distance(rr)
 bound=chord_bound(g,j,len(t))
 # Minimum distance from any point on the polygonal pitch curve to
 # any edge, plus circle/facet error. Upper via corresponding segments.
 lo=float(loop.distance(line(q)))-r-bound
 hi=float(abs(q-saved).max())-ri+bound
 dense=np.linspace(-pi,pi,14401)
 q2=g.center(dense,j)
 gap=shapely.distance(loop,shapely.points(q2.real,q2.imag))-r
 arm=g.local(t,j)-g.pivot()
 norm=1j*(np.roll(q,-1)-np.roll(q,1))*np.exp(1j*t)
 sense=np.sign(np.imag(arm.conjugate()*norm))
 assert len(set(sense))==1
 rK=g.roller(j)*float(k.max())
 print('CONTACT',cam.name,len(rim),err,'ideal',lo,hi,'pressure',float(max(pressure)),'sign',sense[0],flush=True)
 assert err<2e-6 and abs(r-g.roller(j))<1e-6 and 0<lo<=gap.min()<=gap.max()<=hi<.0004
 assert rK<.95 and max(pressure)<42.
 # High resolution direct numerical integration, independent of the
 # driver's truncated Fourier expression, zero phase at G=0.
 t2=np.linspace(-tau,tau,32769);qt=g.center(t2,j)
 vel=1.-abs(np.gradient(qt,t2,edge_order=2))/r
 a=np.r_[0,np.cumsum((vel[:-1]+vel[1:])*.5*np.diff(t2))]
 a-=a[len(t2)//2]
 info=dict(cam=cam.name,roller=shoe.name,profile_points=len(saved),roller_facets=len(outer),radius_mm=r,
    max_section_error_mm=err,design_relief_mm=float(cam['Normal_relief_mm']),chord_bound_mm=bound,
    min_circle_gap_bound_mm=lo,max_facet_gap_bound_mm=hi,dense_samples=len(gap),min_dense_gap_mm=float(gap.min()),
    max_dense_gap_mm=float(gap.max()),max_pressure_deg=float(max(pressure)),torque_sign=int(sense[0]),max_R_kappa=rK)
 return info,loop,r,t2,a
pairs=cam_pair.pairs()
defs={};outp={'scope':'H / reconstructed conjugate pairs. Geometric ideal bounds in the centre plane, driver checks at saved poses. No tolerances or elastic forces assumed.','profiles':{}}
for g in pairs:
 nm=g.short+'  ·  ';signs=[]
 for j in (0,1):
  cam=O[nm+('return cam' if j else 'envelope cam')]
  shoe=O[nm+('return shoe' if j else 'rolling shoe')]
  info,loop,r,t2,integration=sweep(g,j,cam,shoe)
  outp['profiles'][g.code+'AB'[j]]=info
  defs[g,j]=cam,shoe,loop,r,t2,integration
  signs.append(info['torque_sign'])
 assert signs[0]*signs[1]==-1,(nm,signs)
 pin=O[nm+'pin slot'];L=section(pin)
 defs[g,'slot']=max((o for o in L[1:] if o.area<1.1),key=lambda o:o.area)
 print('SLOT',nm,[round(o.area,4) for o in L],flush=True)
rows=[]
for deg in range(-180,181,1 if final else 10):
 cfg['Orbit_deg']=float(deg);cfg.update_tag();sc.frame_set(1);bpy.context.view_layer.update()
 angle=solve['G']
 assert abs(angle-radians(deg))<2e-6,(deg,angle)
 for g in pairs:
  nm=g.short+'  ·  '
  disp=O[nm+'spring carriage'].location.z-(-58.25 if g.s<0 else -20.7)
  rack_error=abs(disp-g.dz(angle))
  u,v=[O[nm+tag+' spring stud'].matrix_world.translation for tag in ('metering','return')]
  eye_error=abs(hypot(u.y-v.y,u.z-v.z)-O[nm+'extension spring']['Eye_distance_mm'])
  # Project both stud axes on the spring plane. Check the sense of
  # the moment from a unit tensile force, independent of its magnitude.
  eyes=(u.copy(),v.copy());line_of_action=v-u;line_of_action.x=0.
  line_of_action.normalize()
  slot=O[nm+'pin slot'];sp=(slot.matrix_world.inverted()@O[nm+'metering roller pin'].matrix_world).translation
  p=Point(sp[0],sp[1]);sub=defs[g,'slot']
  pin_clearance=sub.exterior.distance(p)-slot['Pin_radius_mm']
  assert sub.contains(p),(nm,deg,sp[:],sub.bounds)
  for j in (0,1):
   cam,shoe,loop,r,t2,integ=defs[g,j]
   v=(cam.matrix_world.inverted()@shoe.matrix_world).translation
   err=abs(complex(v.x,v.y)-g.center(angle,j));gap=loop.distance(Point(v.x,v.y))-r
   pivot=O[nm+('return' if j else 'metering')+' jaw ↻']
   lever=pivot.rotation_euler.z
   torque=(eyes[j]-pivot.matrix_world.translation).cross(line_of_action).x*(-1 if j else 1)
   opp=-torque*outp['profiles'][g.code+'AB'[j]]['torque_sign']
   fret=abs(lever-g.s*g.side*g.angle(angle,j))
   pinion=next(ob for ob in O if ob.name.startswith(nm+'instrument pinion'))
   theta=pinion.parent.rotation_euler.z
   pitch_error=abs((theta-(pi if g.s<0 else 0.))*g.r+g.s*disp)
   spin=shoe.parent.rotation_euler.z+lever
   residual=abs(spin-np.interp(angle,t2,integ))
   rows.append(dict(orbit_deg=deg,pair=g.code,cam='AB'[j],x_mm=v.x,y_mm=v.y,z_error_mm=abs(v.z),
    path_error_mm=err,radial_gap_mm=gap,rocker_deg=degrees(lever),spin_rad=spin,spin_error_rad=residual,
    rack_error_mm=rack_error,eye_spacing_error_mm=eye_error,pin_margin_mm=pin_clearance,
    opposing_spring_arm_mm=opp,jaw_error_rad=fret,pinion_error_mm=pitch_error))
outp['assembly_poses']=len(rows)//4
ok=True
for k,tol in dict(z_error_mm=(0,3e-5),path_error_mm=(0,3e-5),radial_gap_mm=(.00006,.00025),
                   spin_error_rad=(0,6e-5),rack_error_mm=(0,1e-5),eye_spacing_error_mm=(0,3e-5),
                   pin_margin_mm=(.035,.043),opposing_spring_arm_mm=(.1,10.),
                   jaw_error_rad=(0,1.e-5),pinion_error_mm=(0,3.e-5)).items():
 vals=[float(r[k]) for r in rows];ext=[min(vals),max(vals)];outp[k]=ext
 flag=tol[0]<=ext[0]<=ext[1]<=tol[1];ok&=flag
 print('ASSEMBLED',k,ext,flag,flush=True)
outp['passed']=bool(ok)
(out/'Cam_profiles.json').write_text(json.dumps(outp,indent=1,ensure_ascii=False),'utf8')
with (out/'Cam_followers.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
assert ok,'Check actual driver poses'
