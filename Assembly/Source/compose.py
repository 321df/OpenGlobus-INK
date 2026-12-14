"""Save a standalone derivative. No add-on, Python playback hook, geometry cache or external asset needed."""
import bpy,sys,os,csv,math,time,numpy as np,json
from pathlib import Path
from mathutils import Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
from timing import *
sys.path.insert(0,str(K))
from studio import device,size
from extract import rest
sc=bpy.context.scene;b=bpy.data;O=sc.objects;cc=sc.camera
assert sha(Path(b.filepath))==sha(A/'Globus-Atlas.blend')
v=rest()
motion=channels()
def channels(o):
 return [fc for la in o.animation_data.action.layers for strip in la.strips for bag in strip.channelbags for fc in bag.fcurves]
def curve(o,path,j,x,stepped=False):
 x=np.asarray(x,dtype=float)
 o.keyframe_insert(data_path=path,index=j,frame=1)
 fc=next(ch for ch in channels(o)if ch.data_path==path and ch.array_index==max(j,0))
 use=np.ones(frames,dtype=bool);use[1:-1]=(x[1:-1]!=x[:-2])|(x[1:-1]!=x[2:])
 n=int(use.sum());pts=fc.keyframe_points;pts.add(n-1)
 pts.foreach_set('co',np.column_stack((t[use],x[use])).astype('f').ravel())
 pts.foreach_set('interpolation',np.full(n,0 if stepped else 1,dtype='i'))
 fc.update();fc.extrapolation='CONSTANT'
def vector(o,path,y):
 for j,seq in enumerate(np.array(y).T):
  if np.any(seq):curve(o,path,j,seq)
# Start at V2 assembly datum, then retime all 19 direct-drive owners.
owners=[o for o in O if o.animation_data and o.animation_data.action]
assert len(owners)==21
for o in owners:
 for ch in channels(o):
  level=ch.evaluate(181);pts=ch.keyframe_points
  for key in pts:key.co[1]=level;key.interpolation='CONSTANT'
  ch.update()
updated=set()
def replace(o,path,index,x):
 if type(o)==str:o=O[o]
 if o not in updated:
  o.animation_data.action=None;updated.add(o)
 curve(o,path,index,x)
o=motion
replace('O1  ·  overrun output ↻','rotation_euler',2,o['pinO']-math.tau)
for j,name in enumerate(['Earth','Orbit']):
 a=name[0]
 replace('Impulse • '+name+' ↻','rotation_euler',2,o[a]-math.tau)
 replace('Armature • '+name,'location',0,o['slide'+a]*1000.)
 replace('Rocker • '+name,'rotation_euler',2,o['arm'+a])
 replace('Return spring • '+name,'["Stroke_mm"]',-1,-o['slide'+a]*1000.)
 for m,label in enumerate(['Lock','Push']):
  n=j*2+m
  h=o[label.lower()+a]*1000.
  replace(label+' • '+name,'location',0,9.31+h)
  replace('Preload seat'+('.%03d'%n if n else ''),'["Stroke_mm"]',-1,h)
diag=O['Δ  •  Direct  |  12 V record']
for k in ['stepE','stepO','IE','IO','brakePin','drivePin']:replace(diag,'["'+k+'"]',-1,o[k])
diag['Motion']='1 Hz Direct at 27 V (12 V motor). 0–9 s sampled, then settled full-step indexing. See chapter markers.'
assert len(updated)==18
curve(v,'["Travel_deg"]',-1,travel)
meta={int(k):v for k,v in json.loads((W/'items.json').read_text('utf8')).items()}
delta,vis,spin=matrices(meta)
print('inputs',len(meta),len(spin),len(moves),flush=True)
assert len(meta)==4759 and len(spin)==54
tic=time.time()
for i,row in meta.items():
 o=O[row['name']]
 assert o.get('Part_id')=='P%04d'%i
 # Each independently visible solid retains its mechanical parent. A shared
 # displacement of a nested physical parent must be subtracted only once.
 offsets=delta[i]-delta[row['owner']]
 if np.any(offsets):
  local=offsets@np.linalg.inv(np.array(row['lin'])).T
  local[abs(local)<1.e-9]=0
  vector(o,'delta_location',local)
 x=vis[i]
 edges=np.flatnonzero(np.diff(np.r_[False,x,False])).reshape(-1,2)
 expr='not ('+' or '.join((f'{a+1}<=frame<={h}' if h<frames else f'frame>={a+1}')for a,h in edges)+')'
 for ch in o.animation_data.drivers:
  if ch.data_path in ('hide_render','hide_viewport'):ch.driver.expression=expr
 if i in spin:
  assert o.rotation_quaternion.angle<1.e-5,(i,o.rotation_quaternion)
  o.rotation_mode='XYZ';curve(o,'rotation_euler',2,spin[i])
 if i%1200==0:print('keys',i,round(time.time()-tic,1),flush=True)
# The original camera is retained along with its on-axis fill.
cc.animation_data_clear();cc.data.animation_data_clear()
cc.name='◎   Камера   /   Assembly 80'
cc.rotation_mode='QUATERNION';cc.data.type='PERSP';cc.data.sensor_width=36;cc.data.sensor_fit='HORIZONTAL'
cc.data.clip_start=.04;cc.data.clip_end=10000
cc.data.dof.use_dof=True;cc.data.dof.focus_object=None;cc.data.dof.aperture_blades=9
qtab=[shot(f)for f in t];rail=[camera(f,q)for f,q in zip(t,qtab)]
rot=[]
for p,r,d,fd in rail:
 q=Matrix(r.tolist()).to_quaternion()
 if rot and np.dot(q,rot[-1])<0:q.negate()
 rot.append(list(q))
vector(cc,'location',[r[0]for r in rail]);vector(cc,'rotation_quaternion',rot)
curve(cc.data,'lens',-1,[q['mm']for q in qtab],True)
curve(cc.data,'dof.focus_distance',-1,[r[3]for r in rail])
curve(cc.data,'dof.aperture_fstop',-1,[q['fs']for q in qtab],True)
soft=O['08 • Lens bounce'];assert soft.parent==cc
soft.animation_data_clear();soft.data.animation_data_clear()
curve(soft,'location',2,[372-r[2]for r in rail])
curve(soft.data,'energy',-1,[q['fill']for q in qtab],True)
curve(sc,'view_settings.exposure',-1,[q['ev']for q in qtab],True)
lamp=b.lights.new('09 • Aperture bounce','POINT');lamp.shadow_soft_size=4
probe=b.objects.new(lamp.name,lamp);sc.collection.objects.link(probe)
vector(probe,'location',[r[0]+q.get('probe',[0,[0,0,0]])[1] for q,r in zip(qtab,rail)])
curve(lamp,'energy',-1,[q.get('probe',[0])[0]for q in qtab],True)
alt=cc.copy();alt.data=cc.data.copy();alt.animation_data_clear();alt.data.animation_data_clear()
sc.collection.objects.link(alt);alt.name='CAM • ВИТКИ'
q=score['counter']
p,r,d,fd=camera(q['first'],q)
alt.location=p;alt.rotation_quaternion=Matrix(r.tolist()).to_quaternion()
alt.data.lens=q['mm'];alt.data.dof.focus_distance=fd;alt.data.dof.aperture_fstop=q['fs']
sc.timeline_markers.clear()
for q in shots:sc.timeline_markers.new(f"{q['id']:02d}   {q['name']}",frame=q['first'])
sc.frame_start=1;sc.frame_end=frames;sc.render.fps=fps;sc.render.fps_base=1.;sc.use_preview_range=False
sc.render.use_motion_blur=False;sc.render.use_sequencer=False
size(1920,1080,0);device(48)
sc.render.image_settings.color_depth='8';sc.render.image_settings.compression=17
sc.render.use_persistent_data=True;sc.render.use_overwrite=False;sc.render.use_placeholder=False
sc.render.filepath='//Frames/ASM_';sc.cycles.use_animated_seed=False;sc.cycles.seed=81
sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=3;sc.cycles.max_bounces=7;sc.cycles.transmission_bounces=5
sc.cycles.sample_clamp_indirect=3.2
sc['master']=sha(A/'Globus-Atlas.blend');sc['score']=sha(S/'score.json')
sc.name='Глобус  /  Сборка  ·  80 s'
bpy.context.preferences.filepaths.save_version=0
notes=b.texts.new('00 组装导览  /  ASSEMBLY')
notes.write('Globus ИНК-2С · 80 秒装配与在轨演示\n装配顺序属工程推定。836–1063 帧开架落点往返，1064–1687 帧在轨步进，两路 1 Hz，末尾封壳进行落点试车。\n在轨前 9 秒取 Direct 解，后续为整齿累计。计时脉冲 27 V，12 V 指参考试验的落点电机。每个去壳运行镜头均保留全部 4434 件。\n'+
'\n'.join(f"{q['first']:03d}–{q['end']:03d}    {q['name']}"for q in shots))
for scr in b.screens:
 for area in scr.areas:
  if area.type=='TEXT_EDITOR':area.spaces.active.text=notes
  if area.type=='VIEW_3D':
   area.spaces.active.overlay.show_overlays=False
   area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.region_3d.view_camera_zoom=13
sc.frame_set(1);bpy.context.view_layer.update()
print('visible',sum(not o.hide_render for o in O if o.get('Part_id')))
bpy.ops.wm.save_as_mainfile(filepath=str(A/'Globus-Assembly.blend'),compress=True,relative_remap=False)
print('SAVED',time.time()-tic,flush=True)
