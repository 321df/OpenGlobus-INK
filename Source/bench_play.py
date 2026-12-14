"""Build and check a native Blender replay, without Python drivers or handlers."""
import bpy, os, sys, numpy as np, csv, json, math, hashlib, time
from pathlib import Path
K=Path(__file__).resolve().parent;A=K.parent;C=A/'Checks';sys.path.insert(0,str(K))
from bench_pose import Bench
sc=bpy.context.scene;O=sc.objects
mode=sys.argv[-1]
cfg=next(o for o in O if o.name.startswith('VIEW  •'))
file=A/'Globus-Bench.blend'
def hashof(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if mode=='save':
 public=json.loads((Path(os.environ['ASCRATCH'])/'Landing_topology.json').read_text('utf8'))
 reference=json.loads((C/'Landing_topology.json').read_text('utf8'))
 assert public['names']==reference['names'] and public['links']==reference['links']
 assert np.allclose(public['matrix_kg_m2'],reference['matrix_kg_m2'],rtol=1e-6,atol=1e-12)
 with (C/'Landing_runs.csv').open(encoding='utf-8-sig')as records:
  nominal=next(csv.DictReader(records))
 data=dict(file_sha256=public['file_sha256'],nominal={f:float(nominal[f]) for f in ['t_out_s','t_home_s']})
 assert data['file_sha256']==hashof(Path(bpy.data.filepath))
 play=Bench(C)
 # Several clock armatures and preload seats carry keyed rotations or axial
 # strokes upstream of Manual. Detach those actions at rest. Keep the native
 # output drivers and all original actions in the untouched master file.
 frozen=[]
 for ob in O:
  if ob.animation_data and ob.animation_data.action:
   frozen.append(ob.name)
   ob.animation_data.action=None
 print('FROZEN',len(frozen),flush=True)
 assert 20<=len(frozen)<=25
 sc.render.fps=60;sc.render.fps_base=1.;sc.frame_start=1;sc.frame_end=3841;sc.use_preview_range=False
 sc.timeline_markers.clear()
 for sec,tag in [(0,'零位'),(1.5,'+12 V'),(data['nominal']['t_out_s'],'触及活动限位'),(32,'−12 V'),(data['nominal']['t_home_s'],'触及固定限位'),(64,'停机')]:
  sc.timeline_markers.new(tag,frame=1+round(sec*60))
 n=len(play.rows);assert n==3841
 chan={k:np.array([float(row[k])for row in play.rows])for k in play.rows[0]}
 channels=[]
 def animate(o,path,v,k=-1,step=False):
  o.keyframe_insert(data_path=path,index=k,frame=1,group='C++  ·  12 V  |  60 Hz')
  fc=next(h for la in o.animation_data.action.layers for st in la.strips for bag in st.channelbags for h in bag.fcurves if h.data_path==path and h.array_index==max(k,0))
  pts=fc.keyframe_points
  assert len(pts)==1,(path,o.name,len(pts))
  val=np.array(v,dtype='f');use=np.ones(n,bool);use[1:-1]=(val[1:-1]!=val[2:])|(val[1:-1]!=val[:-2])
  keep=int(use.sum())
  pts.add(keep-1)
  pts.foreach_set('co',np.ascontiguousarray(np.column_stack((np.arange(1,n+1)[use],val[use])),dtype='f').ravel())
  pts.foreach_set('interpolation',np.full(keep,0 if step else 1,dtype='i'))
  fc.extrapolation='CONSTANT';fc.update()
  channels.append([o.name,path,k,keep])
 animate(cfg,'["Travel_deg"]',chan['T_deg'])
 animate(play.motion,'["G"]',chan['rad_G'])
 animate(play.motion,'["North"]',-.5*chan['rad_R1'])
 for o,k,z in play.roots:animate(o,'rotation_euler',chan['rad_'+k]+z,2)
 ref=bpy.data.objects.new('TEST  •  Landing 12 V  |  solved channels',None)
 sc.collection.objects.link(ref);ref.empty_display_size=.1;ref.hide_render=True
 for lab,values in [
  ('Seconds',chan['seconds']),('Voltage_V',chan['command_V']),('Amps',chan['current_A']),('Motor_RPM',chan['omega_motor_rad_s']*30/math.pi),
  ('T_deg',chan['T_deg']),('G_deg',chan['G_deg']),('P_deg',chan['P_deg']),('G_minus_T_deg',chan['G_deg']-chan['T_deg']),
  ('P_minus_T16_deg',chan['P_deg']-chan['T_deg']/16),('Supply_J',chan['battery_J'])]:
  ref[lab]=float(values[0]);animate(ref,'["'+lab+'"]',values,step=lab=='Voltage_V')
 ref['Source']='Checks/Landing_trace.csv'
 ref['Boundary']='Fixed D05 D07 D08 carriers. Outputs kinematic. No periodic clock input. Motor and load data assumed.'
 cfg['View']=69;cfg['EL_power']=False
 cfg['台架说明']='只改 View。请在 TEST 空物体读电流、转速与角度。主工程另存于 Globus-Atlas.blend。'
 cfg.update_tag()
 txt=bpy.data.texts.new('00   ·   12 V 落点传动台')
 txt.write("""此文件回放 12 V 台架在 74° 预设下的解。第 1 帧为 0 s，60 帧/秒。轨迹可在曲线编辑器修改。
直接按空格播放，需看真实时间可选“丢帧”。较慢设备可在网页 Viewer/bench.html 中播放。
选中 VIEW 控制器，只改 View。69 总成，12 双孔梁，78 电机，13 动力蜗杆，17 摆臂，
66 穿板，68 分流，15 差速器，10 同轴，09 球心，01 开盖，00 整机。
VIEW 的手动输入、脉冲与拆解控件保留自母版。修改它们会破坏此台架的固定边界条件。
读数从 TEST 空物体查看。忽略母版旧的 Direct 输入诊断和其他文字块中有关主时间线的时序。
第 91 帧给出正向指令，1921 帧换向，接触限位后电压归零。命令曲线按每个积分步结束时采样。
电压、电机常数、阻尼、密度、间隙取法与接线均非原机测量。三个行星架固定。
27 个自由度按 4800 Hz 积分，回放每秒 60 个样本。只给显示机构提供无载随动。
G、P 分别是球架角和相对球架的极轴角。因齿隙，回程后不会全部归零。
详见 动力学说明.md。母版、网页主线、台架与电影具有不同时间轴。
""")
 for scr in bpy.data.screens:
  for ar in scr.areas:
   if ar.type=='TEXT_EDITOR':ar.spaces.active.text=txt
 sc['Branch']='27 DOF  |  Landing  |  4800 Hz → 60 Hz'
 sc['Trace_sha256']=hashof(C/'Landing_trace.csv');sc['Master_sha256']=data['file_sha256']
 sc.render.filepath='//TestFrames/'
 sc.sync_mode='FRAME_DROP'
 bpy.context.preferences.filepaths.save_version=0
 sc.frame_set(541)
 for ob in bpy.context.selected_objects:ob.select_set(False)
 cfg.select_set(True);bpy.context.view_layer.objects.active=cfg
 bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=False)
 (C/'Playback_channels.json').write_text(json.dumps(channels,indent=1,ensure_ascii=False),'utf8')
 print('NATIVE TIMELINE',len(channels),sum(k[3]for k in channels),flush=True)
elif mode=='verify':
 assert Path(bpy.data.filepath)==file
 assert sc['Trace_sha256']==hashof(C/'Landing_trace.csv')and sc['Master_sha256']==hashof(A/'Globus-Atlas.blend')
 work=Path(os.environ.get('ASCRATCH',A/'Temp'))
 d=json.loads((work/'Web_dynamics.json').read_text('utf-8'))
 obs=[O[n] for n in d['parts']];assert len(obs)==json.loads((C/'Model.json').read_text('utf8'))['physical_objects']
 cfg['View']=0;cfg.update_tag()
 ma=mr=0;worst=[]
 for i,ref in d['poses']:
  sc.frame_set(1+i);bpy.context.view_layer.update()
  actual=np.array([o.matrix_world for o in obs],dtype=float)[:,:3,:]
  delta=abs(actual-np.array(ref).reshape((-1,3,4)))
  shake=delta[:,:,3]
  if float(shake.max())>ma:
   k=np.unravel_index(np.argmax(shake),shake.shape)
   ma=float(shake.max());worst=[i,obs[k[0]].name,int(k[1])]
  mr=max(mr,float(delta[:,:,:3].max()))
  if i in (0,762,3357):print('SAMPLE',i,ma,mr,worst,flush=True)
 bad=[(o.name,fc.data_path)for o in O if o.animation_data for fc in o.animation_data.drivers if not fc.driver.is_valid]
 print('VALIDATION',ma,mr,worst,len(bad),bad[:3])
 info=dict(sha256=hashof(file),master=sc['Master_sha256'],trace=sc['Trace_sha256'],n=len(obs),poses=len(d['poses']),max_mm=ma,max_basis=mr,worst=worst,invalid=bad)
 (C/'Playback.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),'utf8')
 assert ma<.002 and mr<.00015 and not bad
else:raise ValueError(mode)
