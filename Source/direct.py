"""Use solved local input coordinates from Direct, NOT the superseded coupled trial.
Three seconds to preset, then the complete 34 s record. The new downstream kinematic
graph does not feed torque back to the archived C++ calculation.
"""
def use_direct():
 from hashlib import sha256
 meta=json.loads((S/'Drive/Origin.json').read_text('utf8'))
 raw0=S/'Drive/Direct.csv'
 assert sha256(raw0.read_bytes()).hexdigest()==meta['extract_sha256']
 baseline=np.genfromtxt(raw0,names=True,delimiter=',',encoding='utf8')
 assert len(baseline)==2041
 d={k:baseline[k]for k in baseline.dtype.names}
 with np.load(S/'Drive/Pulse4800.npz') as files:
  frac_frames=181.+files['tick'].astype(np.float64)/80.
  for k in files.files:
   if k!='tick':d[k]=files[k].copy()
 sc.frame_start=1;sc.frame_end=2221;sc.render.fps=60;sc.render.fps_base=1.
 tagblock('96G  •  IMPULSE   /   OVERRUN (H)','Direct • 12 V | H','上行单向阻尼在外部动力学记录中计算。小轮与棘轮独立。',B)
 def bake(o,path,k,x,col):
  if type(o)==str:o=O[o]
  if o not in used:
   if o.animation_data:o.animation_data_clear()
   used.add(o)
  o.keyframe_insert(data_path=path,index=k,frame=181,group='Direct  |  C++ • 4800 Hz → 60 Hz')
  fc=next(h for la in o.animation_data.action.layers for st in la.strips for bag in st.channelbags for h in bag.fcurves if h.data_path==path and h.array_index==max(k,0))
  points=fc.keyframe_points
  v=np.asarray(x,dtype=np.float32)
  n=len(v)
  f=np.arange(181,2222) if n==2041 else frac_frames
  sel=np.ones(n,dtype=bool);sel[1:-1]=(v[1:-1]!=v[:-2])|(v[1:-1]!=v[2:])
  n0=int(sel.sum())
  points.add(n0-1)
  points.foreach_set('co',np.array([f[sel],v[sel]],dtype=np.float32).T.copy().ravel())
  points.foreach_set('interpolation',np.full(n0,1,dtype='i'))
  fc.update();fc.extrapolation='CONSTANT'
  o['Motion']='Direct | '+col
  o['System_channel']=col
  return o
 used=set()
 parent=O['Impulse • Orbit ↻']
 upstream=group('O1  ·  overrun output ↻',N,parent.parent)
 upstream.rotation_mode='XYZ'
 attr(upstream,'20 齿小轮单独取 pinO 通道。有间隙的驱动肩，机架单向阻尼在原模型中用力矩表示。','Globus-12V/Direct • H','H | 防反驱工程假设')
 bake(upstream,'rotation_euler',2,d['pinO']-tau,'pinO')
 for i0,s0 in enumerate(('Earth','Orbit')):
  a=s0[0]
  bake('Impulse • '+s0+' ↻','rotation_euler',2,d[a]-tau,a)
  bake('Armature • '+s0,'location',0,d['slide'+a]*1000.,'slide'+a)
  bake('Rocker • '+s0,'rotation_euler',2,d['arm'+a],'arm'+a)
  anchor0=O['Return spring • '+s0];anchor0['Stroke_mm']=0.
  bake(anchor0,'["Stroke_mm"]',-1,-1000.*d['slide'+a],'slide'+a)
  anchor0.scale=(1.,1.,1.)
  for j0,tag0 in enumerate(['Lock','Push']):
   suf=2*i0+j0
   key=tag0.lower()+a;h=1000*d[key]
   bake(tag0+' • '+s0,'location',0,9.31+h,key)
   seat0=O['Preload seat'+('.%03d'%suf if suf else '')];seat0['Stroke_mm']=0.
   bake(seat0,'["Stroke_mm"]',-1,h,key);seat0.scale=(1.,1.,1.)
 bake(record,'rotation_euler',2,d['landing']-tau,'landing')
 diagnostics=group('Δ  •  Direct  |  12 V record',N,B)
 for k in ['stepE','stepO','IE','IO','IM','VM','VA','brakePin','drivePin']:
  diagnostics[k]=0.
  bake(diagnostics,'["'+k+'"]',-1,d[k],k)
 diagnostics['Motion']='Direct 12 V | retained scan channels. Auto only, f181…2221.'
 diagnostics['System_channel']='stepE,stepO,IE,IO,IM,VM,VA,brakePin,drivePin'
 diagnostics['Source_digest']=meta['input_sha256']
 diagnostics['Interpretation']='Solver trace, not a new torque solution. 0.025 rad window is an engineering assumption.'
 sc.frame_set(1);refresh()
 return upstream
overrun=use_direct()
