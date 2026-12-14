"""Compare the saved animation tracks to the corrected, independent 12 V input tracks.
Endpoints use world matrices. Archived currents and forces are not new simulation results."""
from pathlib import Path
from math import pi,tau,atan2,degrees
import numpy as np,bpy,sys,os,json,hashlib,csv,math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
S=Path(__file__).resolve().parent
dst=S.parent/'Checks' if 'final'in sys.argv else Path(os.environ['ASCRATCH'])
b=bpy.data;sc=bpy.context.scene;O=sc.objects
c=next(o for o in O if o.name.startswith('VIEW  •'));s=next(o for o in O if o.name.startswith('Σ  •'))
c['View']=0;c['Manual']=False;c['Auto_strip']=False;c['Add_steps']=0;c['Explode']=0.;c.update_tag();sc.frame_set(1)
raw=S/'Drive/Direct.csv'
ref=json.loads((S/'Drive/Origin.json').read_text('utf8'))
assert hashlib.sha256(raw.read_bytes()).hexdigest()==ref['extract_sha256']
d=np.genfromtxt(raw,names=True,delimiter=',',encoding='utf8');frames=181+np.arange(len(d))
def read_curve(o,k,i):
 a=O[o].animation_data.action
 f=next(f for l in a.layers for t in l.strips for h in t.channelbags for f in h.fcurves if f.data_path==k and f.array_index==i)
 return np.array([f.evaluate(int(v))for v in frames])
def slot_track(o):return read_curve(o,'rotation_euler',2)+tau
def maximum(z):return float(abs(z).max())
pulses={}
for j0,name in enumerate(['Earth','Orbit']):
 u=name[0]
 ang=slot_track('Impulse • '+name+' ↻')
 arm=read_curve('Rocker • '+name,'rotation_euler',2)
 push=read_curve('Push • '+name,'location',0)-9.31
 hold=read_curve('Lock • '+name,'location',0)-9.31
 striker=read_curve('Armature • '+name,'location',0)
 phases=ang*30/pi
 total=d['step'+u].astype(int)
 steps=np.flatnonzero(np.diff(total)>0)+1
 dwell=np.remainder(d['s']+.00001,1)>.30
 count=(phases-phases[0]).round(0).astype(int)
 rel=(d['s'][steps]*1000)%1000
 row=dict(steps=len(steps),start=int(total[0]),end=int(total[-1]),round_end=int(count[-1]),
          steps_per_second=np.diff(total[::60]).tolist(),confirmed_per_second=np.diff(count[::60]).tolist(),max_abs_interval_error_teeth=maximum(np.diff(phases[::60])-1.),
          timing_ms_from_second=[float(min(rel)),float(max(rel))],peak_dwell_error_teeth=maximum(phases[dwell]-total[dwell]),
          wheel_err_rad=maximum(ang-d[u]),lever_err_rad=maximum(arm-d['arm'+u]),pusher_err_mm=maximum(push-1000*d['push'+u]),
          stop_err_mm=maximum(hold-1000*d['lock'+u]),armature_err_mm=maximum(striker-1000*d['slide'+u]))
 pulses[name]=row
 print('PULSE',name,len(steps),row['timing_ms_from_second'],row['wheel_err_rad'],row['peak_dwell_error_teeth'])
 assert all(h==1 for col in ['steps_per_second','confirmed_per_second'] for h in row[col])
 assert max(v for k,v in row.items() if '_err_'in k)<.000002
o1=slot_track('O1  ·  overrun output ↻');o0=slot_track('Impulse • Orbit ↻')
dg=o1-o0;ff=int(frames[dg.argmax()])
land=slot_track('Track  •  motor stroke')
act=dict(landing_err_rad=maximum(land-d['landing']),pinion_err_rad=maximum(o1-d['pinO']),overrun_min_rad=float(min(dg)),overrun_max_rad=float(max(dg)),maximum_frame=ff)
assert min(dg)>-1.e-6 and max(dg)<.025 and act['landing_err_rad']<1.e-6 and act['pinion_err_rad']<1.e-6
print('DRIVE',act)
def rigid(a,b):
 return O[a].matrix_world.inverted()@O[b].matrix_world
relations=[('TR  ·  feedback shaft ↻',n) for n in ['T  ·  40T','Arbor.081','TR  ·  driven 40T','Travel arm ↻','Stop lever','KY  ·  radial pin 2','KY  ·  lever pin']]
relations.extend([('O1  ·  overrun output ↻',n)for n in ['Impulse pinion • 20T','OV  ·  lost motion slots']])
rest=[np.array(rigid(a,b)) for a,b in relations]
test=sorted(set([1,161,181,185,186,187,188,189,191,195,271,375,506,514,515,516,771,1201,1208,1222,1300,1419,1423,1424,1425,2221,ff])|set(range(181,2222,13 if 'final'in sys.argv else 69)))
refax=O['TR  ·  feedback shaft ↻']
values=[];axisdev=[];rig=[];lamp=[]
for f in test:
 sc.frame_set(f)
 row=[]
 for j,(a,b) in enumerate(relations):row.append(maximum(np.array(rigid(a,b))-rest[j]))
 rig.append(row)
 psi=max(0.,o1[max(0,f-181)])
 d0=rigid('Impulse • Orbit ↻','O1  ·  overrun output ↻')
 m=refax.matrix_world
 offset=(m.inverted()@O['Travel arm ↻'].matrix_world.translation)
 axisdev.append(math.hypot(offset.x,offset.y))
 actual=float(s['L'])
 lamp.append([f,int(O['Return stop module']['EL_on'])])
 values.append([f,abs(atan2(d0[1][0],d0[0][0])-dg[max(0,f-181)]),abs(float(s['Ticks'])-psi),abs(actual-d['landing'][max(0,f-181)])])
mx=np.max(np.asarray(values)[:,1:],axis=0)
print('WORLD',mx,max(axisdev),np.array(rig).max(),[e for e in lamp if e[0]in [514,515,516,1201,1300,1424,1425]])
report=dict(record_sha256=ref['input_sha256'],trace_sha256=ref['extract_sha256'],record_frames=len(frames),pre_roll_frames=180,pulses=pulses,
  movement=act,world_poses=len(test),angle_error_rad=dict(zip(['overrun','pinionTicks','travel'],mx.tolist())),axis_error_mm=max(axisdev),
  max_rigid_transform_error={n:float(v)for (a,n),v in zip(relations,np.max(rig,axis=0))},lamp=lamp)
(dst/'Drive.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
assert max(mx)<.000002 and max(axisdev)<.00012 and np.max(rig)<.00012
