"""Built-in, script-free inspection selector, real longitudinal section and reversible service separations."""
from atlas_views import VIEWS,VINDEX
for ob in [o for o in O if o.name.startswith('MASTER  |') and not o.children]:remove(ob)
tagblock('00B  •  INSPECTION  /  CAMERA','Atlas | presentation','观察工位的镜头与可见性。',cfg)
optical=group('◎  •  Inspection routing',N,cfg)
slices=set()
def cut_globe():
 """Retain a closed 180 degree longitudinal half, preserving the original UV at both meridians."""
 tagblock('00C  •  INSPECTION  /  SECTIONS','Atlas | display alternate','原件的剖切显示替身，不在装配计数内。',groot)
 for sg in [-1,1]:
  pa=O['Gores '+str(sg)]
  for old in list(pa.children):
   if not old.name.startswith(('Spun hemisphere','Lithographed shell')):continue
   me=old.data.copy();me.name='Longitudinal cut | '+old.name
   bm=bmesh.new();bm.from_mesh(me)
   bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.y<-.00004],context='VERTS')
   nm=[e for e in bm.edges if e.is_boundary]
   new=bmesh.ops.holes_fill(bm,edges=nm,sides=0)['faces']
   assert new and all(e.is_manifold for e in bm.edges)
   me.materials.append(nickel if old.name.startswith('Spun') else material(12))
   for f in new:f.material_index=len(me.materials)-1;f.smooth=False
   for e in nm:e.smooth=False
   bmesh.ops.triangulate(bm,faces=new,ngon_method='EAR_CLIP')
   bm.normal_update();assert bm.calc_volume(signed=True)>0
   bm.to_mesh(me);bm.free();me.update()
   z=obj('CUT  /  '+old.name,me,N,pa)
   z['Alternate']=old.name
   z['Purpose']='Section display only, not an additional component'
   slices.add(z)
cut_globe()
run('cuts')
slices.add(loom_section_ob)
# No imported scripts or auto-registration needed at file open, only Blender's simple expressions.
for name in ['History','Legend']:
 if name in cfg:del cfg[name]
cfg['View']=0
cfg.id_properties_ui('View').update(min=0,max=len(VIEWS)-1,soft_min=0,soft_max=len(VIEWS)-1,description='检查工位编号。0 整机，1 开盖，2 分解，6 球仪剖面，12 双孔梁，14 横轴，15 差速器，19 周期机构。')
flag('Auto_strip',False,'在自动演示的到位停留段中拆装。第 535 到 1170 帧。')
flag('EL_power',True,'指示灯供电。着陆预报到达预设角时才亮。')
dep(mod,'["EL_supply"]',-1,'s',s=val(cfg,'EL_power'))
cfg['Index']='  |  '.join('%02d %s'%(i,o[1])for i,o in enumerate(VIEWS))
cfg['Unit']='mm  ·  ИНК-2С  ·  kinematic model'
def camera_value(k,ex,**var):
 optical[k]=0.;dep(optical,'["'+k+'"]',-1,ex,**var)
 return val(optical,k)
varg=val(cfg,'View')
e00=camera_value('Disassembly','(max(0,min(1,(frame-535)/237,(1170-frame)/237)) if (auto and not hand) else max(0,min(1,amount))) if m==0 else (1 if m==2 else 0)',m=varg,amount=val(cfg,'Explode'),auto=val(cfg,'Auto_strip'),hand=val(cfg,'Manual'))
def ease(k,us,lo,hi):
 d0=camera_value(k+'_lin','min(1,max(0,(u-%g)/%g))'%(lo,hi-lo),u=us)
 return camera_value(k,'s*s*(3-2*s)',s=d0)
a_fix=ease('Radial screws',e00,0.,.126)
a_cover=ease('Rearward',e00,.136,.569)
a_eject=ease('Face',e00,.321,.791)
a_ring=ease('Clamp',e00,.751,.976)
a_top=ease('Scales',e00,.696,1.)
a_eyebolts=ease('Sight fasteners',e00,.532,.694)
a_zoom=ease('Camera shift',e00,0.,.919)
def slide(o,i,amount,src):
 if isinstance(o,str):o=O[o]
 assert not (o.animation_data and o.animation_data.drivers.find('location',index=i)),o.name
 dep(o,'location',i,'%.10g+(%.10g)*f'%(o.location[i],amount),f=src)
 o['Withdraw']='XYZ'[i]+' %+.3g mm'%amount
for o,sy in holdfasts:slide(o,1,sy*24.,a_fix)
slide(shell,2,-217.,a_cover)
slide(panel,2,179.,a_eject)
slide(viewframe,2,31.,a_ring)
for o in viewframe.children:
 if o.name.startswith('A · screw'):slide(o,2,21.,a_eyebolts)
# Individual perimeter scale cassettes leave along their bearing axes.
for o in O['L • Chassis'].children:
 if o.name.startswith(('H  ·  anchor nut','Mounting bar','M • slot')):slide(o,1,55. if o.location.y>0 else -55.,a_top)
for o in O['J • Perimeter cassette'].children:
 n=o.name
 if n in ('Indicator • lon','Q  ·  end support LON','Return rail','Longitudinal beam.002','M • slot.140','Amber relay','Lamp post','Lamp post.001'):slide(o,1,55.,a_top)
 elif n in ('Indicator • sun','S0  ·  indexer','S1  ·  indexer','Return rail.001','P • Terminal deck','Longitudinal beam','M • slot.134','S0  ·  return angle','S1  ·  return angle'):slide(o,1,-55.,a_top)
 elif n in ('Indicator • lat','Q  ·  end support LAT','West spacers'):slide(o,0,-59.,a_top)
slide(lamph,1,55.,a_top)
# Release the two complete angle drives with the dial rings, leaving the X bearing strut in place.
for key0,sy0 in [('Q3',1),('N4',-1)]:
 for o in O[key0+'  ·  head'].children:
  if any(w0 in o.name for w0 in ('line bush','anchor ring','strut')):continue
  slide(o,1,sy0*55.,a_top)
run('inspection_fits')
# Detail stages. View 8 and 16 are fixed separations; there are no extra parts in the assembled view.
a_shell=camera_value('Polar division','1 if m==8 else 0',m=varg)
a_diff=camera_value('D05 divided','1 if m==16 else 0',m=varg)
for side0 in [-1,1]:slide('Gores '+str(side0),2,81.*side0,a_shell)
for o in O['D05  ·  carrier ↻'].children:
 if o.name.startswith('D05C'):slide(o,2,24.5,a_diff)
 elif o.name.startswith('D05  ·  B end'):slide(o,2,16.28,a_diff)
 elif o.name.startswith('D05  ·  A end'):slide(o,2,-20.11,a_diff)
sc.frame_set(1);refresh()
def below(*roots):
 result=set()
 for n in roots:
  if type(n)==str:n=O[n]
  result.update([n,*n.children_recursive])
 return result
allvisible=set(o for o in O if o.type in ('MESH','FONT','CURVE'))
real=allvisible-slices
cosmetic=below(panel,shell)
dialset=below('Indicator • lon','Indicator • lat','Indicator • sun')
globeset=below(groot)&real
surface=below('Gores 1','Gores -1')&real
planets=globeset-surface
arms=below('Landing','TR  ·  横轴及支承','Return stop module',tails)
banks=below(frames['D01'].parent)
assert all(frames['D%02d'%k] in banks for k in range(1,11))
assert all(x.parent==frames['D01'].parent for x in frames.values())
angle=below('K5 • gland','K5  ·  shaft  ·  座','LAND','LA  ·  register quill  ·  座')
relayset=below('Orbit','Earth')
rotset=below('J • Counters')
subsets={}
def inspect(key,*sets):
 views=set()
 for arr in sets:views.update(arr)
 if key not in ('section','seat_t','seat_w','seat_link','count_fit','clutch','power_boss','drum_core','spindle','loom_cavity','slipper','phi_register','lam_register'):views-=slices
 subsets[VINDEX[key]]=views&allvisible
def stage(*codes):
 return {o for o in real if o.get('Stage','').startswith(codes)}
def prefix(*codes):
 return {o for o in real if o.name.startswith(codes)}
for key in ('hero','explode','face','glass','shadow','el','data'):inspect(key,real)
for key in ('back_open','front_open','outboard'):inspect(key,real-cosmetic)
inspect('section',planets,globe_slices)
for key in ('bare_globe','polar'):inspect(key,planets)
# This station starts after removal of both outer journal sectors, the main shaft,
# cams and R1/R2. Otherwise the shells would foul the nearly tangential shafts.
core8=below('G.03 • Web','G.P • polar · axis','G.R3 • surface relay · axis')&real
inspect('separated_globe',core8)
inspect('coaxial',prefix('G • coaxial','G • extension','G • cross drilled','Daily coupling','Orbital coupling','G • radial','G • pinion','G • arbor shim','Input • split boss','R1 • stepped tubular journal'),below(frames['D05'],frames['D08'],frames['D09']))
# Select full casings by their shared mechanical parent. Every differential must be
# present here, independently of which switch wafer was built last.
inspect('bank',banks,below('B  ·  outer plate','D  ·  timing cover'),stage('84','88','90A'),prefix('G • coaxial','Daily coupling','Orbital coupling','Input • split boss'))
assert stage('83.') <= subsets[VINDEX['bank']] and len(stage('83.'))>210
assert not any(x.name.startswith('K2  ·  deck') or x.get('Stage','').startswith('98') for x in subsets[VINDEX['bank']])
inspect('beam',arms,banks,stage('80','81','84','85  ','86','82'))
inspect('power',below(MO,ls1,ls2,cross,'LM • case','LM • split collar','LM • terminal block'))
cascade=below(rotors['J5'],rotors['J7'],rotors['J8'])
inspect('split',cascade,below('TR  ·  横轴及支承',frames['D05'],frames['D07'],frames['D08']),below('LM2  ·  worm shaft  ·  座','Travel arm ↻'),prefix('Orbital coupling','Daily coupling'))
for key in ('d05','ends'):inspect(key,below(frames['D05']))
inspect('stop',below(mod,tails),stage('82'),prefix('TR  ·  long','KY  ·  radial','TR  ·  split','TR  ·  clamp'))
inspect('k5',angle,stage('72A','72B'),counter_hooks[1])
inspect('time',below(cmp,frames['D01'],frames['D02'],frames['D03']))
inspect('cone',below(cmp)-stage('91','90F','90G','90A'),stage('90.'))
inspect('click',stage('91.1')-prefix('C1  ·  inner driving plate','C1  ·  friction','C1  ·  clutch','C1  ·  spacing','C1  ·  Belleville','C1  ·  retainer','C1  ·  adjustable','C1  ·  pack spacer'),prefix('C1  ·  inner output'))
inspect('impulse',relayset,stage('96B'))
inspect('orbit',below('Orbit'))
inspect('daily',below('Earth'))
assert not subsets[VINDEX['orbit']] & subsets[VINDEX['daily']]
inspect('fine',stage('90','91'),below('K3 • gland','Period comparator','MIN'),counter_hooks[2])
count_stack=below(*(rotors['V'+str(k)] for k in range(4)))
inspect('registers',rotset,count_stack,stage('92','85D','72B'),prefix('V0  ·  timing arm','V0  ·  lead','V0  ·  driver','V0  ·  collar'),below('K4 • gland','K3 • gland'),stage('90F','90K','90L','90G','90H'))
pincers8={n:below(n+'  ·  jaw frame',n+'  ·  cam pair',n+'  ·  forked crosshead')for n in ['λ','φ']}
inspect('longitude',pincers8['λ'],stage('89H'),prefix('λ','LON','C10','I10','D10A','G • coaxial','G • extension','G • cross drilled'),below(frames['D10']))
inspect('latitude',pincers8['φ'],stage('89G'),prefix('φ','LAT','G • return stub'),below('Indicator • lat','Q  ·  end support LAT'))
inspect('light',below('Indicator • sun','N4  ·  head','K0 • gland','K1 • gland','S0  ·  indexer','S1  ·  indexer','S0  ·  return angle','S1  ·  return angle'))
inspect('hands',stage('98H'),stage('87')-prefix('OR ·','E2  ·  pilot','E4  ·  tubular coupling'),below('K6 • gland',frames['D04'],frames['D06']),prefix('M4','M6'))
inspect('pot',stage('88'),prefix('P1  ·','P2  ·','P3  ·','D05B','P0  ·')-stage('85'),below('A  ·  inner plate','B  ·  outer plate'))
inspect('wafers',stage('98')-stage('98H'),below('K2 • gland','W  ·  K2 tails'))
for key in ('card','solder'):inspect(key,below(deck))
for key in ('rs32','terminal'):inspect(key,below('Connector','FR  ·  RS32 fits'),prefix('RS  ·  bracket screw','FR  ·  socket bridge'))
inspect('wire',stage('94','95','98','99'),below(deck))
inspect('joint',below('TR  ·  横轴及支承','LM2  ·  worm shaft  ·  座'),stage('81S'),prefix('P1  ·  T','P1  ·  S','LM • folded','P1  ·  drilled sideplate'))
inspect('pwr_in',cascade,arms-stage('85','86','99B'),below(frames['D05'],frames['D07'],frames['D08']),stage('81'))
inspect('counters',below('VITKI')-prefix('Printed strip','Drum','Cross tie','Counter spider','End cheek','M  ·  slotted screw','Lock washer'))
em_posts=below('Insulator','Insulator.001','Solder post','Solder post.001')
inspect('orbit_coil',below(orbit_coil,'Magnet keeper'),em_posts,stage('96E'))
for key in ['coil_section','coil_full','wire_macro']:inspect(key,below(orbit_coil)-coil_skin-stage('96E'),em_posts)
inspect('shaft',below(cross,arm))
for idx,key in enumerate(['through_fit','worm_fit']):inspect(key,{long_shaft,*hub_pairs[idx][0:4]})
inspect('sleeve_fit',below(arm),{long_shaft},prefix('KY  ·  radial','TR  ·  split','TR  ·  clamp'))
inspect('keepers',em_posts,below('Magnet keeper',orbit_coil),stage('96E'))
inspect('day_wheel',below('Earth'))
inspect('overrun',below('Impulse • Orbit ↻',overrun))
inspect('override',below(overrun),prefix('OV  ·  ','Arbor.057'))
inspect('seat_t',section_t)
inspect('seat_w',section_w)
inspect('seat_link',section_link)
inspect('preset',below(mod),prefix('TR  ·  split','TR  ·  clamp','KY  ·  radial'))
inspect('manual_worm',below('Worm journal',*[o for o in O if o.name.startswith('K5  ·  sector screw')]),prefix('K5  ·  sector','Sector • 36 teeth · Z96','Landing hub','Seat','Arbor.081','Through bush'))
inspect('digit_drive',below('K5  ·  shaft ↻',ldR,'LAND 2 ↻'),prefix('K5 • gland'))
inspect('yoke',below(M,tails,mod),stage('86','80'),below('B  ·  outer plate'))
inspect('bridge',arms,banks,stage('80','81','84','85  ','86','82'))
inspect('landing_train',angle,counter_hooks[1],below(mod,tails),stage('72A','72B','72C','82'))
t_end=prefix('TR  ·  long','TR  ·  end collar','TR  ·  open keeper','T  ·  ','T • projected','KY  ·  T40')
steelset=below(rotors['S'])
k_take=below(rotors['K'])-prefix('K  ·  52T','K  ·  42T','K  ·  boss.001','K  ·  boss.002','K  ·  turned bush','K  ·  oil groove')
inspect('taps',t_end,steelset,k_take)
inspect('pillow',steelset,stage('81S'),prefix('P1  ·  S /'))
inspect('branches',t_end,steelset,below(rotors['K'],rotors['L5'],rotors['L7'],frames['D05'],frames['D07']))
inspect('chain',arms,stage('80','81','86','82'))
# Only the removed three-digit register is turned on the bench. Keep the bevel 
# input and preset worm in the instrument, out of the bench view.
inspect('bench',below(unitl,ldR),counter_hooks[1],stage('72C'),prefix('LA  ·  sleeve bearing','LA  ·  bearing shoulder'))
inspect('index',stage('72B'))
both_cams=set()
for symbol,code0,ids0,pa0 in [('φ','phi','89G','latitude'),('λ','lam','89H','longitude')]:
 pk=symbol+'  ·  '
 shaft8=prefix('G • return stub') if symbol=='φ' else prefix('G • extension sleeve','G • coaxial drive')
 rack8=prefix(pk)-prefix(pk+'return angle',pk+'return rail')
 mount8=pincers8[symbol]
 both_cams.update(rack8|mount8)
 inspect(pa0+'_rack',prefix(pk),stage(ids0),mount8,shaft8,prefix('C10  ·  spindle') if symbol=='λ' else set())
 inspect(code0+'_pair',mount8,shaft8)
 inspect(code0+'_jaw',below(pk+'jaw frame',pk+'forked crosshead'))
 inspect(code0+'_track',shaft8,below(pk+'cam pair',pk+'roller ↻',pk+'opposed roller ↻'),
   prefix(pk+'metering roller pin',pk+'return roller pin',pk+'metering roller thrust',pk+'return roller thrust'))
inspect('phi_register',section_phi)
inspect('lam_register',section_lam)
inspect('orbit_location',both_cams,planets,prefix('C10  ·  spindle','LAT  ·','LON  ·','G • return stub','G • coaxial drive','G • extension sleeve','λ  ·','φ  ·'),stage('89G','89H'))
inspect('flute',prefix('C3  ·  flute','C3  ·  sector pinion','C3  ·  roller','C3  ·  swing fork','C3  ·  rocker bearing','C3  ·  input quill','C3  ·  spring shoulder','C3  ·  end journal','C3  ·  inner race','C3  ·  lead screw','C3  ·  nut','C3  ·  pressed ring'))
inspect('count_drive',below('VITKI','K4 • gland'),count_stack,counter_hooks[0],stage('92'),prefix('V0  ·  ','V1  ·  ','V2  ·  ','V3  ·  '))
inspect('count_fit',section_count)
inspect('clutch',section_pack)
inspect('reduction',below(MO,ls1,ls2))
inspect('power_boss',section_lm)
inspect('setting',real)
inspect('barrel',stage('90F','90H')-prefix('K3  ·  guide ear','K3  ·  guide foot'),prefix('Arbor.008'))
inspect('slider',stage('90F','90H'),prefix('Arbor.008'),below(sleeve3))
inspect('screw_pick',stage('90F','90J'),prefix('C1  ·  lead screw','C2  ·  lead screw','C3  ·  lead screw'))
inspect('drums',stage('90F','90K','90L'),below('MIN'))
inspect('drum_core',section_k3,prefix('K3  ·  T counter','K3  ·  counter •','K3  ·  T mitre','K3  ·  mitre','K3  ·  counter stem.002','K3  ·  counter stem.006'))
boostset=below('PC  ·  multiplier 1 ↻','PC  ·  multiplier 2 ↻','V0  ·  one turn quill ↻')
inspect('gain',boostset,prefix('PC · return','PC  ·  D03C','PC  ·  input bushing','PC  ·  shaft retainer','PC  ·  cam spindle'))
inspect('spindle',section_core,below('V0  ·  one turn quill ↻'),prefix('PC · return III / 1','PC  ·  shaft retainer','V0  ·  mitre','V0  ·  spindle'))
inspect('aft_lid',real-cosmetic-below('Connector','FR  ·  RS32 fits')-stage('99'),below(tails))
inspect('aft_arms',stage('91','91C','91B'))
inspect('loom',below(M,mod,tails,'C  ·  timing base','D  ·  timing cover'),stage('86','91','99D'),prefix('RS  ·  terminal carrier'))
inspect('loom_cavity',stage('99D')-{sleeve_ob},{loom_section_ob})
inspect('under_can',stage('91.3','91C'),below('LM • case','P3  ·  drilled sideplate'),prefix('PA · hundredth','PA  ·  3.'))
inspect('slipper',section_esc,{O['C1  ·  inner output']})
inspect('nose',{O['C1  ·  detent'],O['C1  ·  ratchet 126T']})
inspect('loop',prefix('C1  ·  ','C1.','PC  ·  variable spiral cone','PC  ·  cam spindle','PC  ·  D01C arbor'))
lside=stage('91.1','91.2','91.3')-prefix(*['C%d  ·  '%j+s for j in range(1,4) for s in ['inner driving plate','friction','clutch','spacing','Belleville','retainer','adjustable','pack spacer','slotted blade','spring core','return wire','arm collet','waisted head','pawl cap','headed stud','spring rivet','spring seat','seat flange']])
inspect('aft_locks',lside,stage('91B'),prefix('C1  ·  inner output','C2  ·  inner output','C3  ·  inner output'))
inspect('aft_tenth',lside&stage('91.2'),prefix('PA · tenth','PA  ·  2.','C2  ·  inner output','PA  ·  press ring'))
inspect('aft_hundredth',lside&stage('91.3'),prefix('PA · hundredth','PA  ·  3.','C3  ·  inner output','PA  ·  inboard ring'))
inspect('aft_spring',stage('91.1')-prefix('C1  ·  pawl cap','C1  ·  waisted head','C1  ·  headed stud'),stage('91C'))
assert len(subsets)==len(VIEWS)
# Use one visibility expression per class, then native boolean animation channels on the member objects.
# A single selector drives both viewport and camera. No dependency on registered add-ons.
filters={}
for ob in sorted(allvisible,key=lambda o:o.name):
 levels=tuple(i for i,shot0 in enumerate(VIEWS) if ob in subsets[i])
 assert levels,ob.name
 if levels not in filters:
  predicate=' or '.join(f'm=={i}' for i in levels)
  assert len(predicate)<241,(ob.name,levels)
  fn=camera_value('Hide%02d'%len(filters),'0 if '+predicate+' else 1',m=varg)
  filters[levels]=fn
 for name in ['hide_viewport','hide_render']:dep(ob,name,-1,'h',h=filters[levels])
def aim_pose(focus,direction,width,up):
 z=V(direction).normalized();x=V(up).cross(z).normalized();y=z.cross(x)
 q=Matrix([x,y,z]).transposed().to_quaternion()
 if q.w<0:q.negate()
 return [*(V(focus)+z*724.),*q,width]
positions=[aim_pose(*v[2:]) for v in VIEWS]
cc=sc.camera;cc.name='◎  •  Atlas  |  检查相机'
cc.data.type='ORTHO';cc.data.sensor_fit='HORIZONTAL'
cc.rotation_mode='QUATERNION';cc.data.clip_start=1.;cc.data.clip_end=5600.
cc.data.passepartout_alpha=.967;cc.data.show_passepartout=True
cc.data.dof.use_dof=False
# Large, off-axis bounce source accompanies the inspection lens, mainly for the underside and click.
bounce=b.lights.new('Lens bounce','AREA');bounce.shape='RECTANGLE'
bounce.size=349.;bounce.size_y=276.;bounce.color=(.895,.946,1.0)
soft=b.objects.new('08 • Lens bounce',bounce);sc.collection.objects.link(soft)
soft.parent=cc;soft.location=(-149.,117.,-352.)
soft.rotation_mode='QUATERNION';soft.rotation_quaternion=(V((0,0,-724))-soft.location).to_track_quat('-Z','Y')
dep(bounce,'energy',-1,'551000 if m>=100 and m!=106 else (865000 if m==72 or m==73 else 5670000 if m==46 or m==48 else 1470000 if (m==33 or m==41 or m==22 or m==28 or m==44 or m==11 or m>=45) else (607000 if m>=6 and m<40 and m!=36 else 0))',m=varg)
for j in range(8):
 # Five to six short scalar selectors per camera channel, keeping expressions in Blender's safe subset.
 funcs={}
 for k0,first in enumerate(range(0,len(VIEWS),8)):
  expression='+'.join('(%.10g)*(m==%d)'%(positions[i][j],i) for i in range(first,min(len(VIEWS),first+8)))
  funcs['y%d'%k0]=camera_value('Cam%d_%d'%(j,k0),expression,m=varg)
 expr='+'.join(funcs)+'+(%.10g)*z*(m==0)'%(positions[2][j]-positions[0][j])
 path0='location' if j<3 else 'rotation_quaternion' if j<7 else 'ortho_scale'
 # Centre the bench lens on the gear as it leaves the long journal.
 if j==0:expr+='+((1-min(1,max(0,r/.55)))*(10.66*(m==50)-30.6*(m==51)))'
 if j==2:
  funcs['p3']=val(solve,'Pitch3')
  expr+='+p3*(m==74)'
 if j==7:expr+='-44*(1-min(1,max(0,r/.55)))*(m==51)'
 dep(cc if j<7 else cc.data,path0,j if j<3 else j-3 if j<7 else -1,expr,z=a_zoom,m=varg,r=val(cfg,'Fit_sep'),**funcs)
legend=[(i,k,lab,len(subsets[i]),w)for i,(k,lab,c,d,w,u) in enumerate(VIEWS)]
sc['Inspection_stations']=json.dumps(legend,ensure_ascii=False)
sc['record']='Atlas • angular kinematics. Recorded arm and step motion with functional reconstructed gear stages. Millimetres.'
sc['Version']='Atlas 1.2  |  ИНК-2С'
sc['Fitted_reference']='Shirriff photographs and gear map. Fabrication sizes and occluded stages are reconstructed.'
sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=.001;sc.unit_settings.length_unit='MILLIMETERS'
sc.name='ИНК-2С  |  Atlas'
for m in list(sc.timeline_markers):sc.timeline_markers.remove(m)
for f,lab in [(1,'预置 054'),(161,'074'),(181,'脉冲运行'),(271,'МП · 正转'),(515,'到位'),(535,'可选拆装'),(772,'拆开'),(933,'收回'),(1170,'合拢'),(1201,'З · 复位'),(1425,'限位'),(2221,'结束')]:
 sc.timeline_markers.new(lab,frame=f)
def text_block(tag,body):
 block0=b.texts.new(tag);block0.write(body)
 block0.current_line_index=0
 block0.use_module=False
for t in list(b.texts):b.texts.remove(t)
text_block('00 阅读我  |  ATLAS',"""ГЛОБУС   ИНК-2С       /       机电式航天位置指示器
————————————————————————————————————————————————————————
默认选中 VIEW  •  Atlas。打开物体属性最下方的「自定义属性」。
改 View 进入不同检查工位。数字小键盘 0 回到检查相机。F12 渲染。
空格播放。Alt+A 取消选择后仍可在大纲里找 VIEW。
需要中文侧栏时，打开 03 控制面板 脚本，Alt+P 运行一次，再按 N → Globus。
脚本未设置为自动运行。所有机构与工位在不运行脚本时也有效。

View 0 为整机。Explode 在 0…1 之间调拆装进度。View 2 直接预览拆开状态。
Auto_strip 打开后，在自动演示停留区间拆开一次并归位。其余工位单独查看组件。
View 6 是同一几何沿经线剖去前半的替代显示，不计作额外的四个零件。
View 8 从已移除两端扇形夹板、支轴及 R1/R2 的状态开始，沿极轴取出两半球。
View 45 为轨道线圈，46 为 90° 剖开，47 为逐匝完整绕组，48 观察换层。切换后等待几秒。
合盖时保留引出端和外层，46/47 使用同一条 4,300 匝中心线的几何节点。
View 49 为横轴总成。50 穿板端，51 动力蜗轮，52 连接套。拖动 Fit_sep 从 0 到 1 试拆。
工位 50 和 51 从已取下挡圈、垫圈和相邻传动的状态开始，52 已卸掉外部支承。
连接形式未见原件内部，是供检查的一种推定。54 看日转棘轮扇形孔。
工位 55 / 56 为轨道小轮和限位肩（模型假设），工位 57 至 59 直接观察装配剖面。
工位 60 至 62 为落点限位、手调蜗杆和角度个位。63、64 检查电机与梁，65 检查手调全链。
预设角在 36°…74° 内改变时，手调蜗轮与上下限位之一同步。电机动力蜗杆为另一套传动。
工位 66 至 69 逐步显示穿板取力、内轴座、D05 与 D07 的分流及去主夹板后的动力总成。
工位 70 / 71 取下计数器单独驱动。调 Bench_deg 约 98 到 101，验证个位、十位向百位的两次进位。
此时预设手柄和活动限位均留在机内，不允许把试验读数当作整机可调角度。
工位 72 和 73 看纬度与经度齿条。74 查看百分位小齿轮与长齿轴，Fine 改变时仍保持啮合。
View 16 分解一套独立的 D05 差速器。返回其它工位恢复啮合和装配坐标。

75 看圈数传动全貌，76 看十分位套销，77 看碟簧和摩擦片。改变圈数初值只转动出力侧。
78 看电机双级减速，79 看第二级轮毂紧定螺钉剖面。手动行程角 9° 对应蜗杆一周。
80–85 看周期旋钮、双槽换挡、六角滑套、三根丝杠、读数传动与红字嵌套轴剖面。86–87 看反馈增速和圈数芯轴。88–93 从实物背照的方向查看后夹板、止逆轮、三只拨片和回簧。
94–95 为护套的外观与剖口，96 沿侧面看百分位拨片，97–99 查看整分支路的双轴滑摩、爪尖和完整取力路径。
100–101 双凸轮，102–103 取下轮片查看夹爪和横槽，104–105 随轴转动的轮毂剖面，106 两端取力定位，107–108 仅显示滚轮和轮片的接触关系。
两片凸轮与拉簧夹爪有实物依据。其型线、独立摆心尺寸、横槽和轮毂横销为等效假设。
设定前停在第 1 帧，Manual 开，Add_steps 置 0。Band 选 1、2 或 3，再连续调相应数位。换挡间隙内三个数位保持在整刻度。
关掉 Manual，时间轴从 054° 调到 074°，到位后反转回零。EL_power 控制落点灯。
打开 Manual，在第 1 帧调整下列输入。Travel_deg 是电机行程，会被 Set_deg 截止。
先将 Travel_deg 归零，再调整 Orbit_deg 与 Earth_deg 验证两套同轴输入。
Minutes、Tenths、Fine 对应整分、十分位、百分位。资料标定区间为 86.85 至 96.85 分钟。Add_steps 增加整秒脉冲。
仅在手动第 1 帧、零脉冲下，可连续调整周期读数。运行演示时取最近整档。
Count_start 每单位为 0.1 圈。填 99，周期为 90.11 分，选 541 个增量脉冲，观察 009,9 → 010,0。
Shadow_pct 为暗段比例。Light_phase_deg 调整明暗环初相。
关闭 Manual 后加步停用。调档、明暗比例及圈数初值仍保留，可在侧栏一键复原。
F12 使用 Cycles。玻璃在实体预览中让出视线，渲染才完整显示。

A 为照片或文字证实的特征，B 为按比例重建，H 为等效或推定。详见独立报告。
这是一台基于实物研究的运动学装配。未测得的尺寸、齿数和隐蔽连接不作为历史定论。
""")
text_block('01 检查工位  |  INDEX','\n'.join('%02d     %s    /    %s'%(i,lab,key)for i,key,lab,_,_ in legend))
text_block('02 轴与证据  |  EVIDENCE',"""XYZ 单位毫米，前视右为 +X，上为 +Y，朝操作者为 +Z。面板前表面为 Z=0。
以 M02 功能图为骨架，M13、O24、M20、O16 支持横轴与铜轮共轴的解释。
钢色轮另轴。穿板段的扭矩连接、分流站与比例按可运动结构推定。
M13 局部轮缘拟合约 40.6、40.2，取 40 对 40。小轮配 20 对 40 为功能等效。
手调扇轮包含 36 齿。E09 可辨 34 个，另两齿推定，整圆等效 96 齿。电机动力蜗轮另设 40 齿。两根蜗杆的头数均属推定。
D01–03 轨道周期组合。D04 公转校正。D05 落点进角。D06 日转校正。
D07 落点日转补偿。D08 套轴合成。D09 经度线性项。D10 经度凸轮修正。
各差速器在同一参考正向下 A+B=2C。极轴锥齿 20/40 为等效比值。
读取 Σ  •  mechanics 的自定义属性可以找到通道方程。源文件见 Source。
相机视图改变显示范围，不直接控制齿轮。分解状态用于观察，装配状态用于校核。
资料按 Shirriff 的单台 ИНК-2С 照片和分析整理。未使用外来三维模型。
参考材料及核验范围详见随附的 README 和 Checks。""")
if (S/'controls.py').exists():
 panel_text=(S/'controls.py').read_text('utf8').replace('##NAMES##',repr([v[1]for v in VIEWS]))
 text_block('03 控制面板  |  Alt+P.py',panel_text)
for ob in O:
 if ob.type=='EMPTY' and ob!=cfg:
  ob.empty_display_type='PLAIN_AXES'
  ob.empty_display_size=.526
 elif ob.type=='LIGHT':
  ob.hide_select=True
cfg.empty_display_type='PLAIN_AXES';cfg.empty_display_size=19.;cfg.show_name=False
for ob in bpy.context.selected_objects:ob.select_set(False)
cfg.hide_set(False);cfg.hide_viewport=False;cfg.hide_select=False
cfg.select_set(True);bpy.context.view_layer.objects.active=cfg
size(2160,1440);device(48);sc.cycles.max_bounces=7;sc.cycles.transmission_bounces=5;sc.cycles.diffuse_bounces=2
sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.025
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8';sc.render.image_settings.compression=16
cfg.update_tag();sc.frame_set(1);refresh()
for scr in b.screens:
 for area in scr.areas:
  if area.type=='PROPERTIES' and scr==bpy.context.screen:
   area.spaces.active.context='OBJECT'
  if area.type=='TEXT_EDITOR':area.spaces.active.text=b.texts[0]
  if area.type=='VIEW_3D':
   v0=area.spaces.active
   v0.clip_start=.53;v0.clip_end=7200.
   rg=v0.region_3d
   rg.view_location=(0.,0.,-53.);rg.view_distance=428.;rg.view_rotation=cc.rotation_quaternion.copy()
   rg.view_perspective='CAMERA';rg.view_camera_zoom=12;rg.view_camera_offset=(0,0)
   v0.overlay.show_overlays=False;v0.show_gizmo=False
   v0.shading.type='SOLID';v0.shading.color_type='TEXTURE'
   v0.shading.light='STUDIO';v0.shading.show_xray=False
   v0.shading.studio_light='paint.sl' if 'paint.sl' in bpy.context.preferences.studio_lights.keys() else v0.shading.studio_light
   v0.shading.show_cavity=True;v0.shading.cavity_type='WORLD';v0.shading.curvature_ridge_factor=1.16;v0.shading.curvature_valley_factor=1.24
   v0.shading.background_type='VIEWPORT';v0.shading.background_color=(.013,.017,.023)
if not 'test' in args:
 with (ROOT/'Checks'/'Inspection_views.csv').open('w',encoding='utf-8-sig',newline='') as pfile:
  writer=csv.writer(pfile);writer.writerow(['View','key','name','visible','width_mm']);writer.writerows(legend)
print('INSPECTIONS',len(filters),len(VIEWS),len(real),len(allvisible),len(b.texts),flush=True)
