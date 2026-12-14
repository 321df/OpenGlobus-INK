"""Two limits on the lateral module. E09, O01, O16 and M20.
MP3-1 is only a comparison package. The mounting hole spacing and the
geometry of the invisible snap elements have NOT been established for ОСМП3.
The visible actuator tips make analytic contact with the sides of the arm.
"""
def new_switches():
 st=random.getstate()
 src='E09 O01 O16 M20 MP3 | B • faces, two hole rows and pivot; H • contact travel, section and retainer'
 tagblock('75B  •  RETURN   /   ARM AND BRACKET',src,'摆臂与止动。固定端断开返回驱动，可调端随预设扇轮转动。额定参数及原机开关内构未知。',mod)
 # Use the same arm, wheel and driver transforms. Rebuild the outer hardware.
 oldface=O['L • Phenolic cover'].data.materials[0]
 oldbody=O['L • Limit switch'].data.materials[0]
 oldink=O['L  •  ОСМП'].data.materials[0]
 teal=O['L • seal'].data.materials[0]
 oldset=list(mod.children_recursive)
 for ob in [O['Contact stroke'],O['Contact stroke.001']]:
  ob.animation_data_clear()
 obsolete=[o for o in oldset if
  o.name.startswith(('Terminal lug','L • tappet','L • fixed lead','L • sweep lead','L • fairlead','L • cover screw','L • seal','L  •  ','L • inspection lozenge','L • stamp trace','L • Cover seal','L • Phenolic cover','L • Insulation liner','L • Limit switch'))]
 remove('M • slot.179','Fixed spacer',*obsolete)
 remove(*[o for o in O if o.name.startswith('W  ·  stop feed ')])
 # X=uw local across stop plate (maps to -Z), y+=up; +z along pivot (+X).
 refbase=O['Stop base']
 holes=[(s*12.4,v) for s in [-1,1] for v in [-5.983,13.357]]
 feet=[(5.9,17.496),(8.26,32.75)]
 # Use a self-supporting bracket behind the fixed switch, relieving the
 # shaft windows and the lip immediately below the worm.
 base=rect(29.64,35.482,2.143,0.,-1.646)|rect(9.814,23.164,1.64,6.682,23.989)
 base-=rect(6.32,10.5,1.157,15.263,16.591)
 base-=rect(15.811,6.282,1.153,0,-15.143)
 base-=disk(0,0,2.82,72)
 base-=disk(-10.742,3.757,2.649,72)
 base-=disk(5.991,-3.425,3.007,80)
 base-=slot((8.218,22.362),(8.267,27.991),2.775)
 for pt in holes:base-=disk(*pt,.873,60)
 for pt in feet:base-=disk(*pt,.877,60)
 base=clean(base,.21)
 replace(refbase,plank('_backplate',base,1.04,dural,N,mod,be=0));rounded(refbase,.125,3)
 attr(refbase,'预设蜗杆与摆臂共用的固定角座。跨过背板，在固定开关两端增加柱座。',src,'H | 轴孔和支承位置依据装配；E09 有两端轴套和板边。')
 for pt in feet:
  turn('K5  ·  fixed standoff',[(.832,-2.803),(1.704,-2.803),(1.815,-2.676),(1.815,-2.289),(1.406,-2.174),(1.406,.723),(1.813,.842),(1.813,1.087),(1.72,1.175),(.832,1.175)],nickel,mod,(*pt,0),n=60)
  fasten('K5  ·  fixing bolt',(*pt,-3.931),mod,6.184,1.118,INV)
  tube('K5  ·  fastening thread',.724,0.,2.366,2.413,steel,mod,pt,be=.052,n=48)
 # Physical overlap between each shank and its pilot is avoided. The
 # clearances of the internal female threads represent minimum bore only.
 # E09: straight light-alloy arm with a narrow wear end in line with the
 # actuator. A bolted extension relieves the rotating lower hub.
 tip=24.152;half=2.02;rad=1.412;zt=6.289
 lever=(disk(0,0,3.87,96)|rect(4.04,26.664,.537,0,13.427))
 lever-=disk(0,0,1.603,72)
 fix=[(-.671,20.392),(.414,23.187)]
 for a0 in fix:lever-=disk(*a0,.433,48)
 old=replace('Stop lever',plank('_lever',clean(lever,.209),1.97,alu,N,arm,be=0));rounded(old,.087,3)
 attr(old,'取力横轴带着摆臂转至两个止点。端部加高，支承两个球头挺杆的相切接触。',src,'B | 外形，H | 端帽及转销')
 strike=rect(4.04,12.443,.411,0,20.567)
 for a0 in fix:strike-=disk(*a0,.433,48)
 # Only the raised wear pad contacts the actuator. Long edges retained
 # parallel over the entire stroke; no bevel at the contact station.
 plank('L • rubbing tip',strike,1.738,nickel,(0,0,6.272),arm,be=.062)
 for x,y in fix:
  turn('L • rivet',[(0,3.041),(.447,3.041),(.543,3.183),(.543,3.351),(.398,3.351),(.398,7.176),(.517,7.176),(.592,7.281),(.579,7.415),(.383,7.483),(.189,7.483),(.145,7.349),(0,7.349)],steel,arm,(x,y,0),n=48)
 # Deep bore, broad upper disc and smaller wire groove. Wires turn in
 # the open gap without touching the arm as it turns under the guide.
 profile=[(1.629,5.428),(2.46,5.428),(2.56,5.514),(2.56,6.02),
  (8.771,6.02),(8.932,6.142),(8.932,6.447),(8.815,6.564),(5.471,6.564),
  (5.353,6.706),(5.353,9.162),(5.492,9.322),(9.269,9.322),(9.421,9.467),
  (9.421,10.791),(9.253,10.963),(3.641,10.963),(3.50,10.826),(3.50,8.223),
  (3.374,8.07),(1.79,8.07),(1.71,7.973),(1.71,6.924),(1.629,6.924)]
 rv=replace('L • recessed pivot',turn('_cap',profile,alu,arm,n=156))
 attr(rv,'摆臂端带通线槽的压盘。槽底留线束弯曲空间。照片能辨出沉孔和两侧凸缘。',src,'B | 可见圆盘与凹心。H | 背槽深度、夹紧方式')
 tube('L • dish insert',3.291,1.813,8.192,8.373,steel,arm,be=.059,n=80)
 tube('L • inner step',1.661,.829,8.126,8.658,cu,arm,be=.078,n=80)
 # Two bright flats and a shallow circular break are visible inside
 # the well in E09. Keep the six-sided head and its seat separately.
 turn('L • central button',[(0,8.09),(.719,8.09),(.78,8.179),(.78,8.719),(.884,8.777),(.884,8.842),(0,8.842)],steel,arm,n=72)
 cap=Polygon([(1.252*cos(.196+j*pi/3),1.252*sin(.196+j*pi/3))for j in range(6)])-disk(0.,0.,.333,56)
 head=plank('L • stop nut',cap,.568,nickel,(0.,0.,9.169),arm,be=.075)
 attr(head,'压盘中心锁帽。实物可见沉孔和银色中心，六角轮廓及孔深为推定。',src,'H | 六角头、孔深与固定方式')
 turn('L • stop witness',[(0,8.881),(.297,8.881),(.297,9.34),(.23,9.39),(.106,9.39),(0,9.315)],iron,arm,n=40)
 # The pivot has two independent functions, rotation and guiding two
 # flexible leads. No assumed torsional coupling of conductors to the arm.
 for sg,holder,suffix in [(1,mod,''),(-1,shift,'.001')]:
  tagblock('75C  •  RETURN   /   MICROSWITCHES',src,('固定开关。回到在轨位置时由摆臂触发。' if sg==1 else '预置开关。随预设轮变位，摆臂触及时指示落点。')+'三片端子按同类封装推定，未还原内置簧片。',holder)
  # Coordinates constrained by the two screw rows in O01. The original
  # "ОСМП3" is visible, the later МП3-1 drawing is a dimensional aid only.
  x=sg*9.574;v=25.666;ww=11.032;hh=19.874
  screws=[(sg*13.134,22.158),(sg*13.134,30.658)]
  pattern=unary_union([disk(*p,.924,64)for p in screws])
  foot=rect(12.36,20.804,.687,x,v)
  if sg>0:
   for pt in feet:foot-=disk(*pt,.829)
  else:
   foot|=slot((0.,0.),(x,20.36),2.529)|disk(0,0,3.582,72)
   # E09 dark shoe continuing below the pulley. Two locating screws
   # cover the short bend of the strap. One inset in the shoulder to
   # keep clear of the carrier. Depth and upper outline assumed.
   pshoe=[(-8.436,-4.837),(-8.785,3.317)]
   foot|=slot(pshoe[0],pshoe[1],1.579)|rect(3.883,3.63,.312,*pshoe[0])
   foot|=slot(pshoe[1],(-6.621,16.894),1.365)|disk(*pshoe[1],1.847)
   for a1 in pshoe:
    foot-=disk(*a1,.881,68)
    tube('K5  ·  sector stay',1.282,.882,-.137,1.216,nickel,holder,a1,be=.052,n=56)
    fasten('K5  ·  sector screw',(*a1,2.39),holder,4.771,1.192,I,nickel)
    nut=Polygon([(1.512*cos(i*tau/6),1.512*sin(i*tau/6))for i in range(6)])-disk(0,0,.842,60)
    plank('K5  ·  sector retainer',nut,.52,steel,(*a1,-1.998),holder,be=.044)
   foot-=disk(0,0,2.316,80)
   foot-=disk(*xy(4.35,atan2(25.8,-8.766)),.502,60)
   foot-=slot((-3.526,7.592),(-6.178,13.252),1.003)
  foot=clean(foot-pattern,.321)
  b0=replace('Contact bracket'+suffix,plank('_pad',foot,1.12,nickel,N,holder,be=0))
  rounded(b0,.093,3);attr(b0,'可调限位座，通过压套与预设扇轮连接。' if sg<0 else '跨在两根支柱上的固定限位座。',src,'H | 端部开口、轴向层次与铆孔。')
  for nm,ma,width,height,lo,hi,fil in [('Insulation liner',lam,ww+.273,hh+.139,2.455,2.727,.081),('Limit switch',oldbody,ww,hh,2.787,8.315,.169),('Cover seal',blueblack,ww-.321,hh-.383,8.356,8.73,.063),('Phenolic cover',oldface,ww-.039,hh-.042,8.782,9.702,.087)]:
   z=(lo+hi)/2
   poly=rect(width,height,.416,x,v)-pattern
   o=plank('L • '+nm,poly,hi-lo,ma,(0,0,z),holder,be=fil)
   o['StopRole']='Earth / fixed' if sg>0 else 'МП / preset'
   if nm=='Limit switch':
    machine(o,ring('_plunger',1.516,6.607,steel,(sg*5.23,tip,zt),holder,RX,be=0,n=72))
    attr(o,'МП3 一类单刀转换微动开关。建模只表现外壳、安装、焊片和球头动作。',src,'B | ОCМП3 字样与比例。H | 8.5 mm 孔距借用 МП3-1 同类件，未认定二者相同。')
  for x0,y in screws:
   u=fasten('L • cover screw',(x0,y,10.012),holder,8.677,1.293,I,nickel)
   tube('L • insulating cup',1.914,1.013,9.737,9.969,cu,holder,(x0,y),n=60,be=.047)
   tube('L • solder lock',1.43,.915,.604,1.203,nickel,holder,(x0,y),n=6,be=.073)
  # Press-fit collar and the moving ball ram use an actual blind hole.
  tube('L • plunger lip',1.486,1.442,4.096,4.795,steel,group('L • bush seat',(0,tip,zt),holder,RX if sg==1 else RX@INV),be=.013,n=72)
  button=O['Contact stroke'+suffix]
  button.location=(sg*half,tip,zt)
  q=RX if sg>0 else RX@INV
  up=[(rad*sin(t*pi/56),rad-rad*cos(t*pi/56)) for t in range(29)]
  pin=turn('L • tappet',up+[(rad,4.713),(1.218,4.87),(0,4.87)],steel,button,q=q,n=88)
  attr(pin,'摆臂侧面与球头相切。全压程 0.94 mm，弹簧反力未标定。',src,'H | 理想球头、行程和挺杆直径')
  # At relative angle d, tip x = (half + R) / cos(d) - v tan(d) - R.
  # Limit free extension. A 3 micrometre numerical tolerance separates
  # the triangulated faces; it is not an instrument deadband.
  arg='min(.085,max(0,a+2*pi))' if sg>0 else 'min(.085,max(0,p*pi/180-a-2*pi))'
  dep(button,'location',0,f'{sg}*max(1.083,3.435/cos({arg})-24.152*tan({arg})-1.412)',a=(arm,'rotation_euler[2]'),p=val(mod,'Preset_deg'))
  # Legible portion of the mark, original orientation along the package.
  def stamp(s0,px,py,h,r=.883):
   mark=write(s0,(px,py,9.731),h,oldink,holder,rz(pi/2),r)
   mark.name='L  •  '+s0
   return mark
  if sg>0:
   title=stamp('ОСМП3',6.464,24.045,2.074,.839)
   attr(title,'E09、O01 固定开关顶面可见印记，末字符按数字 3 处理。',src,'B | 读字，非出厂鉴定。')
   stamp('VII–73г.',9.022,24.331,1.815,.858)
   for r in (1.139,1.552):tube('L • stamp ring',r,r-.095,9.721,9.742,oldink,holder,(6.986,32.169),n=60,be=.006)
  else:
   poly=Polygon([(0,2.17),(1.471,0),(0,-2.17),(-1.471,0)])
   plank('L • inspection lozenge',poly-poly.buffer(-.221),.019,oldink,(-8.312,25.922,9.733),holder,rz(-.052),0)
   plank('L • stamp trace',LineString([(-.377,.627),(.324,.39),(-.266,-.612)]).buffer(.159),.018,oldink,(-8.312,25.922,9.733),holder,rz(-.052),0)
  for j in range(3):
   t0=18.998+j*7.146
   tube('L • terminal circle',.694,.627,9.726,9.746,oldink,holder,(sg*13.450,t0),n=60,be=.005)
   stamp(str(j+1),sg*13.452,t0,.776,.821)
   # Flat terminal with a punched solder eye on the right-hand edge.
   a=rect(2.421,1.82,.325,17.183,0)-disk(17.51,0,.572,48)
   pinroot=group('L • tab '+str(j+1),(0,t0,5.756),holder,rz(pi*(sg<0))@Q(X,pi/2))
   blade=plank('L • punched tab',a,.425,cu,N,pinroot,be=.073)
   attr(blade,'开关背侧焊片。三位编号参照 E09，穿孔轮廓借鉴 MP3 图。未确定端子的电气次序。',src,'H | 焊片形式和接线')
   block('L • insulator seat',(.779,2.037,2.069),black,(15.524,0,0),pinroot,be=.196)
 random.setstate(st)
new_switches()
