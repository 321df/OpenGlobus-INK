"""Reopen the composed Blender file. Compare every exposure to the assembly schedule."""
import bpy,sys,os,time,hashlib,numpy as np,csv,json,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from timing import *
sc=bpy.context.scene;O=sc.objects
meta={int(k):v for k,v in json.loads((W/'items.json').read_text('utf8')).items()}
delta,vis,spin=matrices(meta)
v=next(o for o in O if o.name.startswith('VIEW  •'));M=next(o for o in O if o.name.startswith('Σ  •  mechanics'))
ref=np.load(W/'rest.npy')
objs=list(O);ids=np.array([objs.index(O[x['name']]) for x in meta.values()])
total=len(objs)
mx=np.empty((total,4,4),'f');hidden=np.empty(total,bool)
tic=time.time();bad=[]
channel=[O[n] for n in ('G.01 • Orbit ↻','G.P • polar ↻','Travel arm ↻')]
assert len(ids)==4759 and len(sc.timeline_markers)==25
assert sc.frame_end==frames and sc.render.fps==24 and sha(A/'Globus-Atlas.blend')==sc['master']
sweep=[];movement=[];uu=np.zeros(4759,bool)
for i in spin:uu[i-1]=True
def rot(t):
 a=math.cos(t);b=math.sin(t);return [[a,-b,0],[b,a,0],[0,0,1]]
sc.frame_set(1791);bpy.context.view_layer.update()
O.foreach_get('matrix_world',mx.ravel())
closed=mx[ids].transpose(0,2,1)[:,:3,:].astype(float)
np.save(W/'closed.npy',closed)
trace=[];steps=channels()
drums=[O['VITKI %d ↻'%j]for j in (3,2,1,0)]
for f in range(1,frames+1):
 sc.frame_set(f);bpy.context.view_layer.update()
 O.foreach_get('matrix_world',mx.ravel());O.foreach_get('hide_render',hidden)
 live=~hidden[ids]
 assert np.array_equal(live,vis[1:,f-1]),(f,1+np.flatnonzero(live!=vis[1:,f-1])[:12])
 t=mx[ids].transpose(0,2,1)[:,:3,:].astype(float)
 xref=(closed if f>=1634 else ref).copy()
 k=f-1
 for part,key in [('Orbit','O'),('Earth','E')]:
  assert abs(O['Impulse • '+part+' ↻'].rotation_euler.z-(steps[key][k]-math.tau))<.00002
  assert abs(O['Armature • '+part].location.x-1000*steps['slide'+key][k])<.00005
 for i,z in enumerate(drums):assert abs(z.rotation_euler.z+1.1*math.pi+M['Digit%d'%i]*math.pi/5)<.00002
 assert abs(M['Ticks']-max(0,steps['pinO'][k]))<.00002,(f,M['Ticks'],steps['pinO'][k])
 assert abs(M['Yd']-max(0,steps['E'][k])*60/84952)<.00001
 if f>=1064:
  assert live.sum()==(4434 if f<1688 else 4735 if f<1753 else 4759)
  trace.append([f,clock[k],steps['stepO'][k],steps['stepE'][k],steps['IO'][k],1000*steps['slideO'][k],math.degrees(steps['O'][k]),math.degrees(M['Normal']),math.degrees(M['Yd']),M['Drum0'],M['Digit0'],M['Digit1'],math.degrees(M['Phi']),math.degrees(M['Lam']),v['Travel_deg']])
 displacement=angle=0.
 if travel[f-1]==0 and (f<=1076 or f>=1634):
  xref[:,:,3]+=delta[1:,f-1,:]
  for j,s in spin.items():
   if s[f-1]!=0 and live[j-1]:xref[j-1,:,:3]=ref[j-1,:,:3]@rot(s[f-1])
  e=np.abs(t[live]-xref[live]);displacement=float(np.max(e[:,:,3]));angle=float(np.max(e[:,:,:3]))
  if displacement>.00018 or angle>.00004:
   print('DRIFT',f,displacement,angle,sorted([(round(np.max(np.abs(t[i]-xref[i])),6),i+1)for i in np.flatnonzero(live)],reverse=True)[:3],flush=True)
   raise RuntimeError('assembly frame mismatch')
 else:
  g,p,a=[o.rotation_euler[2]for o in channel]
  assert abs(g-M['G'])<.00001 and abs(p-M['North'])<.00001 and abs(a+math.tau-math.radians(v['Travel_deg']))<.00001
  assert abs(v['Travel_deg']-travel[f-1])<.0001
  movement.append([f,v['Travel_deg'],g,p,a,*t[7,:,2]])
 assert (v['View']==0 and v['Explode']==0 and v['Manual'])
 sweep.append([f,shot(f)['id'],int(live.sum()),displacement,angle])
 if f%80==0 or f in [1,835,943,1058,1063,1164,1170,1296]:print('VERIFY',*sweep[-1],round(time.time()-tic,1),flush=True)
for ob in [*O,sc,sc.camera.data]:
 if ob.animation_data:
  for fc in ob.animation_data.drivers:
   if not fc.driver.is_valid:bad.append((ob.name,fc.data_path))
assert not bad,bad[:8]
assert np.linalg.norm(t[7,:,2]-ref[7,:,2])>.5
assert all(sweep[f-1][2:]==[4434,0.,0.] for f in (835,1058,1063))
assert all(sweep[f-1][2:]==[4759,0.,0.] for f in (1788,1790,1794))
assert 4.999<trace[-1][9]<5.001,trace[-1]
with (C/'Orbit.csv').open('w',newline='',encoding='utf-8-sig')as file:
 writer=csv.writer(file);writer.writerow('frame,s,stepO,stepE,IO,slideO_mm,ratchetO_deg,orbit_deg,earth_deg,revolutions,Digit0,Digit1,lat_deg,lon_deg,travel_deg'.split(','));writer.writerows(trace)
assert not any(np.any(vis[:,q['first']-1:q['end']]!=vis[:,q['first']-1,None]) for q in shots)
for filename,h,rr in [('positions',['frame','shot','visible','max_translation_error_mm','max_basis_error'],sweep),('motion',['frame','travel_deg','G_rad','P_rad','arm_rad','pole_x','pole_y','pole_z'],movement)]:
 with (C/(filename+'.csv')).open('w',newline='',encoding='utf-8-sig')as f:
  w=csv.writer(f);w.writerow(h);w.writerows(rr)
report=dict(master=sc['master'],timeline_sha256=sha(Path(bpy.data.filepath)),score=sc['score'],poses=len(sweep),final_visible=sweep[-1][2],no_switch_inside_shots=True,open_return_frame=1058,closed_at=1788,open_orbit_objects=4434,orbital_seconds=1082,matrices_checked=sum(r[2]for r in sweep if travel[r[0]-1]==0 and (r[0]<=1076 or r[0]>=1634)),displacement_mm=max(r[3]for r in sweep),basis=max(r[4]for r in sweep),invalid_drivers=bad,stroke_deg=v['Travel_deg'],end_state=movement[-1])
(C/'Rig.json').write_text(json.dumps(report,indent=2),'utf8')
print('OK',report)
