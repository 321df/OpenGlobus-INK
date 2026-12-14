"""Kinematic rebuilding. Inputs externally recorded: two ratchets and arm. No new torque integration."""
cfg.name='VIEW  •  Atlas  |  整机控制'
tagblock('00A  •  CONTROLS','M02 | H','检查视图、分解及独立手动输入')
solve=group('Σ  •  mechanics  |  rad',N,B)
flag('Manual',False,'关时使用时间轴。开时用下列角度检查各轴。')
flt(cfg,'Orbit_deg',0.,-360.,360.,'正常公转校准。改变内轴，外套随动。')
flt(cfg,'Earth_deg',0.,-180.,180.,'日转校准。仅改变极轴和读数。')
flt(cfg,'Set_deg',74.,36.,74.,'预设角。建模验证范围 36 至 74 度。')
flt(cfg,'Travel_deg',0.,0.,74.,'电机等效行程。到预设角停止。')
flt(cfg,'Explode',0.,0.,1.,'0 装配，1 分解。分解时仅检查零件归属。')
sources={k:val(cfg,k) for k in ('Manual','Orbit_deg','Earth_deg','Set_deg','Travel_deg','Explode')}
def exprvars(exp):return {k:sources[k] for k in dict.fromkeys(re.findall(r'\b[a-zA-Z][a-zA-Z0-9_]*\b',exp)) if k in sources}
def prop(k,ex,ob=solve):
 ob[k]=0.;dep(ob,'["'+k+'"]',-1,ex,**exprvars(ex));sources[k]=val(ob,k)
 ob[k+'_formula']=ex
def bind(ob,exp,baseangle=0,replace_action=True):
 if isinstance(ob,str):ob=O[ob]
 if replace_action:clear(ob)
 if ob.rotation_mode!='XYZ':ob.rotation_mode='XYZ';ob.rotation_euler=(0,0,0)
 unbind(ob,'rotation_euler',2)
 dep(ob,'rotation_euler',2,'('+exp+')+('+str(baseangle)+')',**exprvars(exp))
 ob['Drive']=exp;ob['Zero_rad']=baseangle
 return ob
def motioncopy(ob,name):
 z=group(name,N,B);z.rotation_mode='XYZ'
 a=ob.animation_data;za=z.animation_data_create();za.action=a.action
 if a.action_slot:za.action_slot=a.action_slot
 return z
record=motioncopy(arm,'Track  •  motor stroke')
value=motioncopy(mod,'Track  •  switch command');value['Preset_deg']=54.
mod.animation_data.action=None;mod['Preset_deg']=74.
mod.id_properties_ui('Preset_deg').update(min=36.,soft_min=36.,max=74.,soft_max=74.,description='模型展示角 36°–74°，原件止挡范围未标定')
run('direct')
sources.update(raw=axleprop(record),cmd=val(value,'Preset_deg'),pulseO=axleprop(overrun),pulseE=axleprop(O['Impulse • Earth ↻']))
# Preset & power are independent. Keep arm's old -2pi convention for the existing tappet drivers.
dep(mod,'["Preset_deg"]',-1,'Set_deg if Manual else cmd',**exprvars('Set_deg Manual cmd'))
sources['preset']=val(mod,'Preset_deg')
prop('L','min(Travel_deg,preset)*pi/180 if Manual else min(preset*pi/180,max(0,raw+2*pi))')
run('timelaw')
prop('Hand','Orbit_deg*pi/180 if Manual else 0')
prop('East','Earth_deg*pi/180 if Manual else 0')
prop('Normal','V+Hand')
prop('Day','Yd+East')
prop('G','Normal+L')
prop('North','Day+L/16')
prop('Sleeve','G-2*North')
prop('Rel','Sleeve-G')
prop('Corr','atan2((0.618865483685-1)*sin(G)*cos(G),cos(G)**2+0.618865483685*sin(G)**2)')
prop('Phi','asin(0.785496984783*sin(G))')
prop('Lam','G-North+Corr')
bind(arm,'L',-tau)
# K5 at the front faces +Z. Its extended shaft faces the back (-Z) at the worm.
bind(knob,'(preset-74)*pi*96/180',-.93)
attr(knob,'调角旋钮连接长轴。相对预调蜗杆的局部正轴反向。','M20 E09 | B')
attr(arm,'反馈摆臂。与穿板端和动力蜗轮假定刚接。','M13 M20 O24 E09 | H')
bind(fr,'G')
for kk,rotor0 in enumerate(rr):bind(rotor0,'Rel' if kk!=1 else '-Rel')
bind(pole,'North')
bind('lon • readout ↻','-Lam',1.5*pi-100*pi/180)
bind('lat • readout ↻','Phi',pi)
bind('sun • readout ↻','.5*Normal',1.5*pi-.12)


bind('Cone • period ↻','-CamA')
flt(cfg,'Count_start',48,0,9999,'ВИТКИ 装订值，单位 0.1 圈。48 表示 004,8。设置 99，增加 541 个脉冲，查看 010,0。')
sources['Count_start']=val(cfg,'Count_start')
# 'Drum0' is for the display. A single Blender driver float cannot resolve one
# second against a preset of 9999. Keep each fractional turn small throughout
# the mechanical chain; allow unwrapped movement through the rollover.
prop('Drum0','floor(Count_start+.5)/10+V/(2*pi)')
# M02: 012.3. M00: 004,8. An entire right-hand drum revolution per orbit.
# Pass a continuous and unwrapped fraction of the last interval (9..10)
# into the next drum. The interval can be crossed twice in 5811 ticks.
prop('Step0','5*V/pi')
for carry_i in range(4):
 units='floor(floor(Count_start+.5)/%d)'%(10**carry_i)
 if carry_i:
  prop('Step%d'%carry_i,'floor(Digit%d/10)+max(0,Digit%d%%10-9)'%(carry_i-1,carry_i-1))
  bind('Carry arbor %d ↻'%carry_i,'('+units+'%9+Step'+str(carry_i)+')*2*pi/9',-pi/2)
 prop('Digit%d'%carry_i,units+'%10+Step'+str(carry_i))
 bind('VITKI %d ↻'%(3-carry_i),'-Digit%d*pi/5'%carry_i,-1.1*pi)
prop('Revs','-(Digit0-8)*pi/5')
bind('K4 • control ↻','Revs')
for dn in ['D01','D02','D03','D04','D05','D06','D07','D08','D09','D10']:
 remove(dn+' • cassette')
# A: -X end. B: +X end. C: spider carrier. Angles in common world +X sense.
terms={
'T':'L','S':'-L','K':'L/2','L5':'-26*L/64','L7':'-21*L/32',
'D04A':'V/2','D04B':'-Normal/2','D04C':'-Hand/4',
'D05A':'L','D05B':'-G','D05C':'-Normal/2',
'D06A':'Day','D06B':'-Yd','D06C':'East/2',
'D07A':'7*L/8','D07B':'2*Day-7*L/8','D07C':'Day',
'D08A':'-Sleeve','D08B':'7*L/8-2*Day','D08C':'-Normal/2',
'D09A':'-Sleeve','D09B':'-G','D09C':'North-G',
'D10A':'-Corr','D10B':'Lam','D10C':'(G-North)/2',
'J4':'Normal*16/40','J5':'Normal*16/27','J6':'-Day*34/37',
'J7':'-(2*Day-7*L/8)*36/30','J8':'(2*Day-7*L/8)*36/23',
'D01A':'-Base','D01B':'Min','D01C':'(Min-Base)/2',
'D02A':'V-Min','D02B':'Min-Ten','D02C':'(V-Ten)/2',
'D03A':'Min-V','D03B':'-Min','D03C':'-V/2',
'I1':'-1.5*Min','I3':'1.5*Min','U1':'V*17/36','U2':'-V*17/36','U3':'V*17/36','F4':'-V/2',
'F6':'-Yd','I61':'Yd','I62':'-.8*Yd','I63':'.6*Yd','E4':'Yd',
'M4':'Hand*30/88','M6':'-East*54/44','OR':'-.4*Ticks','R01':'.1*Ticks','R02':'-.05*Ticks','R03':'Ticks/48',
'P1':'G*36/28','P2':'-G*36/38','P3':'G',
'C10':'-Corr','I10':'Corr*34/54','Q1':'-3*Lam','Q2':'9*Lam','Q3':'-12*Lam','N1':'2*Normal/3','N2':'-2*Normal','N3':'108*Normal/22','N4':'-6*Normal',
'V0':'V','V1':'-V*2/3','V2':'V*3/5','V3':'-V',
'IN':'G','OUT':'Sleeve'}
# Remove invalidated rectangular mounts, old buses and misleading channel names.
remove(*['Plate '+str(i) for i in range(4)],'Landing bridge')
remove(*[u for u in B.children if u.name.startswith(('Cross shaft','Spacer','Longitudinal beam','Cable •','Control bus','Lacing'))])
# Period unit goes at the rear, opposite the landing motor (M11).
cmp=O['Period comparator']
mount(cmp,(115.7,15.6,-62.),B,rz(pi/2))
cmp.scale=(.844,)*3
remove('Feedback')
remove('Cam • Latitude','Cam • Longitude')
remove(*[z for z in B.children if z.name.startswith('M • slot')])
remove(*[z for z in O if z.name.startswith(('Tail','Terminal lead','Lamp lead'))])
bind('Orbit • reducer ↻','-.4*Ticks')
from standards import DAY_SCALE
for s0,ratio in zip(['Earth • reducer ↻','Earth • half hour ↻','E3 • three hours ↻','E4 • day output ↻'],DAY_SCALE[1:]):
 bind(s0,'%.14g*Yd'%float(ratio))
O['Thrust shim.028'].location.z-=.014
O['Thrust shim.028'].scale.z=.835
for v0 in ['Retainer.002','Retainer.003']:O[v0].location.z-=.085
O['Hundredth spindle ↻'].location.z=.211

sc.frame_set(1);refresh()
