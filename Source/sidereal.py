"""Replace the old civil-day reduction. Retain the old press fits, thrust stack
and shaft centres. The four pairs form an exact rational equivalent. RU5 gives
the period including precession, not these intermediate ratios or axes.
"""
from standards import INC,DAY,DAY_CENTRES,DAY_PAIRS,DAY_STEPS,INCL_SOURCE
def machine_day():
 tags=['296 s','1 813 s','10 878 s','84 952 s']
 tagblock('96E  •  EARTH   /   PRECISION',INCL_SOURCE,'日转支路。根据第 5 节所列修正周期反求整数齿数，保持轴心距，非实测。',O['Earth'])
 refresh()
 for j,((p,q),length)in enumerate(zip(DAY_PAIRS,DAY_CENTRES)):
  key=f'E{j+1} • '
  pin,wheel=sorted((v for v in O if v.name.startswith(key)and v.get('z_teeth')),key=lambda v:v['z_teeth'])
  v=pin.parent.matrix_world.inverted()@wheel.matrix_world.translation
  assert abs(hypot(v.x,v.y)-length)<.0001
  phase=atan2(v.y,v.x)
  m=length*2/(p+q)
  for h0,(part,nt) in enumerate([(pin,p),(wheel,q)]):
   r0=min(hypot(v.co.x,v.co.y) for v in part.data.vertices)
   tw=max(v.co.z for v in part.data.vertices)-min(v.co.z for v in part.data.vertices)
   pt=phase if h0==0 else phase+pi+pi/nt
   stage=tags[j]if h0 else 'pinion'
   role=('日转第 %d 级。每 %.0f 秒一转，%d 齿。'%(j+1,DAY_STEPS[j+h0],nt))
   tool=ingr('Calibration blank',part.active_material,part.parent,part.location.z,nt,m,tw,round(r0,4),pt,[5,6,6,6][j] if h0 else 0,22.5 if p<17 else 20)
   # Preserve collection, local coordinate system, tags, parent and links.
   part.data=tool.data;part.rotation_mode='QUATERNION';part.rotation_quaternion=rz(pt)
   for md in list(part.modifiers):part.modifiers.remove(md)
   for md in list(tool.modifiers):
    z=part.modifiers.new(md.name,md.type)
    if md.type=='BEVEL':
     z.width=md.width;z.limit_method=md.limit_method;z.angle_limit=md.angle_limit;z.segments=md.segments;z.harden_normals=md.harden_normals
    if md.type=='WEIGHTED_NORMAL':z.keep_sharp=True
   for s in ['z_teeth','module_mm','pitch_mm','phase_rad','axis_bore_mm','face_width_mm','flank']:part[s]=tool[s]
   remove(tool);part.name=key+stage+' • '+str(nt)+'T'
   attr(part,role,'M19 E06 '+INCL_SOURCE,'H | 齿数按修正日转周期选取。')
   part['Period_s']=float(DAY_STEPS[j+h0])
   attr(part.parent,role,'M19 E06 '+INCL_SOURCE,'H')
 for old,title in [('Earth • half hour ↻','Earth • 1813 s ↻'),('E3 • three hours ↻','E3 • 10878 s ↻')]:
  O[old].name=title
 print('EARTH',DAY,DAY_PAIRS,flush=True)
machine_day()
def set_true_axis():
 # The cone half angle is a quarter of 90° − i. Change the bearing axes,
 # polar shell, and tooth surfaces together around the common apex.
 da=radians(51.8-INC);delta=radians((90-INC)/4)
 for ob in [O['G.03 • Web'],O['G.P • polar · axis']]:
  ob.rotation_quaternion=rz(da)@ob.rotation_quaternion
  ob['Inclination_deg']=INC;ob['Nominal']=INCL_SOURCE
 for j0 in range(3):
  for ax0 in [O['G.R%d • surface relay · axis'%(j0+1)],*(v for v in O if v.name.startswith('Journal • ')and v.name.endswith('/ '+str(j0)))]:
   ax0.rotation_quaternion=rz(da*j0/2)@ax0.rotation_quaternion
  ob=next(x for x in O if x.name.startswith('R%d • spherical'%(j0+1)))
  me=ob.data=ob.data.copy()
  mat=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',mat.ravel())
  r=np.hypot(mat[:,0],mat[:,1]);L=np.hypot(r,mat[:,2])
  idx=(r>11.)&np.any(np.abs(L[:,None]-np.array([68.94,68.982,71.058,71.10]))<.0001,axis=1)
  assert idx.sum()==4*1296,idx.sum()
  ang=np.arctan2(r[idx],mat[idx,2])+da/4
  mat[idx,:2]*=(L[idx]*np.sin(ang)/r[idx])[:,None];mat[idx,2]=L[idx]*np.cos(ang)
  me.vertices.foreach_set('co',mat.ravel());me.update()
  ob['module_mm']=2*71.10*sin(delta)/81;ob['pitch_mm']=81*ob['module_mm']
  ob['half_angle_deg']=degrees(delta);ob['Inclination_deg']=INC
  attr(ob,ref='M04 M17 '+INCL_SOURCE,grade='B/H | 外轮排列来自实物，按倾角重算球面节锥。')
 refresh()
 print('POLAR',INC,degrees(delta),flush=True)
set_true_axis()
