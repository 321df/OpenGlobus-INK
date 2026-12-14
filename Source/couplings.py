"""Visible LM2 fastener and projecting thread in the beam slot from M13.
The section through the end of the screw, local dimensions and clocking are
inferences. The keyed V3 register connection is a separate functional hypothesis.
"""
def connect_v3():
 refresh()
 hub=O['V3  ·  setting hub ↻']
 upstream=O['V3  ·  tube over counter spindle']
 downstream=O['Drum sleeve.003']
 note='M00 M02 M11 | H • counter slip drive, locating pin arrangement'
 tagblock('92P  •  COUNT   /   DRIVE FIT',note,'输入套轴经端面销带动 ВИТКИ 十分位鼓。摩擦片的两面在装订时允许滑动。',hub)
 # Wall of drum 1.600..2.390 and tube 1.546..2.038 at their common land.
 for j in [0,1]:
  xy0=xy(1.827,.701+j*pi)
  for item in [upstream,downstream]:
   machine(item,ring('_drill',.158,3.478,iron,(*xy0,104.55),hub,n=40,be=0))
  pin=tube('V3  ·  end drive pin',.147,0,103.108,106.022,blueblack,hub,xy0,n=48,be=.022)
  attr(pin,'圈数十分位鼓与同轴套筒相接。双销规格、方位均为推定。',note,'H | 装订侧传力')
  pin['Fit_H']='ø0.294 in ø0.316. Driven tube → drum only. NOT a rigid link across the friction face.'
 for item in [upstream,downstream]:
  item['Fit_H']='92P | 2 × ø0.294. Joint stays locked on the downstream side of the independent counting clutch.'
  rounded(item,.024,2,.562)
 # A locked adjuster with two face drillings and a single dished thrust spring.
 # Clearances allow both sides to rotate independently at preset.
 spring=replace('V3  ·  pressure spring',turn('_disc spring',[(1.424,117.525),(1.467,117.492),(2.873,117.069),(2.987,117.049),(3.026,117.091),(3.026,117.212),(2.967,117.259),(1.567,117.69),(1.484,117.712),(1.415,117.664)],blueblack,hub,n=96))
 spring.location=N;spring.rotation_mode='QUATERNION';spring.rotation_quaternion=I
 attr(spring,'碟簧在压板外缘与调整螺母内缘之间传递预紧力。轮廓与材料均属推定，图中为压缩位。',note,'H | 等效预紧结构')
 nut=replace('V3  ·  pressure nut',turn('_lock ring',[(1.393,117.74),(2.107,117.74),(2.152,117.795),(2.152,118.081),(2.095,118.141),(1.394,118.141)],iron,hub,n=88))
 nut.location=N;nut.rotation_mode='QUATERNION';nut.rotation_quaternion=I
 for j in [0,1]:
  machine(nut,ring('_slot',.204,.452,iron,(*xy(1.775,.42+j*pi),118.077),hub,n=40,be=0))
 rounded(nut,.016,2,.621)
 attr(nut,'碟簧预紧螺母。两个端面孔用于销式扳手，内螺纹以孔包络代替。',note,'H | 预紧结构')
connect_v3()
def external_screw():
 # M13: round slotted head on lower left collar, broad axial relief behind upper wheel.
 # Spindle Z is the local -Y axis of the complete instrument. In the observed attitude
 # the flat supporting the screw faces the back (-Z). The carrier turns with LM2.
 ref='M13 O24 | B head & collar. H screw engagement, material and phase.'
 tagblock('80P  •  MOTOR   /   DRIVE FIT',ref,'第二级轮毂上的径向槽头螺钉，旋转包络避开第一级大轮。',ls2)
 prof=[(1.284,20.243),(2.865,20.243),(2.946,20.309),(2.974,20.424),(2.974,22.694),(3.036,22.768),(3.459,22.821),(3.484,22.923),(3.445,22.948),(2.276,22.948),(2.276,24.835),(2.01,24.835),(2.01,24.956),(1.928,25.005),(1.284,25.005)]
 boss=replace('LM2  ·  press boss',turn('_reworked',prof,champ,ls2,n=120))
 sp=O['LM2  ·  power spindle']
 u=rz(-.173)@Q(X,pi/2);z0=21.548
 origin=V((0,0,z0))
 def at(r):return origin+u@V((0,0,r))
 machine(boss,ring('_spot',1.426,1.544,iron,at(3.364),ls2,u,be=0,n=72))
 for o in [boss,sp]:
  machine(o,ring('_drill',.61,3.194,steel,at(2.264),ls2,u,be=0,n=64))
  o['Fit_H']='LM2 set screw. Flat r=2.592. Screw root seats in a shallow blind spindle hole (hypothesis).'
  rounded(o,.027,2,.487)
 st=random.getstate()
 cl=fasten('LM2  ·  radial screw',at(2.606),ls2,1.864,.846,u,champ)
 random.setstate(st)
 cl.rotation_quaternion=u@rz(-.802)
 for ob0 in cl.children:
  if ob0.name.startswith('Slotted'):
   attr(ob0,'M13 左侧轮毂上的槽头。角相位按照片设置，随轮毂转动。',ref,'B | 可见槽口，尺寸拟合')
  else:attr(ob0,'轮毂锁紧螺钉的内部装配解释。',ref,'H | 连接方式未见')
 attr(boss,'M13 左下铜色台阶轮毂和侧向槽头。局部剖面按上下夹板间距和相邻轮廓推定。',ref,'B | 轮毂外形，内部连接未证')
external_screw()
def slot_tip():
 base=O['LM • slot seat'];ref='M13 | B visible threaded tip, H fastener form'
 tagblock('86C  •  SUPPORTS   /   STUD',ref,'双窗间长槽下的螺纹端。仅以照片约束其外形及朝向。',base)
 remove('LM • window stud')
 collar=replace('LM • window boss',turn('_shelf',[(.767,.006),(1.786,.006),(1.845,.068),(1.845,.249),(1.796,.307),(1.321,.307),(1.321,.529),(1.268,.573),(.767,.573)],champ,base,n=72))
 # Hex flats and an outward thread, integrated instead of a flush cap.
 q=rz(.149)
 hex0=Polygon([xy(1.815,i*pi/3) for i in range(6)])-disk(0,0,.764,56)
 nut=plank('LM • slotted window locknut',hex0,1.382,champ,(0,0,1.284),base,q,.085)
 attr(collar,'支耳外端座圈。不可据此识别实际螺纹制式。',ref,'H | 支承垫圈')
 attr(nut,'M13 的狭长窗内可见有平边的铜色紧固体。六角轮廓按照片推定。',ref,'B | 平边，六角为推定')
 # Construct a continuous double-ended stud independently of any cap.
 nv=40;ng=271;lo=-2.032;hi=5.248;pitch=.306
 v=[];f=[]
 for j in range(ng+1):
  z=lo+(hi-lo)*j/ng
  for i in range(nv):
   p=(z/pitch-i/nv)%1.
   crest=min(1,max(0,1.133-2.777*abs(p-.5)))
   end=min(hi-z,z-lo)
   r=(.568+.139*crest*min(1,end/.158))-.054*max(0,1-end/.114)
   v.append((*xy(r,i*2*pi/nv),z))
   if j:
    i1=(j-1)*nv+i;i2=(j-1)*nv+(i+1)%nv;f.append((i1,i2,i2+nv,i1+nv))
 f+=[tuple(reversed(range(nv))),tuple(range(nv*ng,nv*(ng+1)))]
 stud=obj('LM • window stud',data('LM • fine helical end',v,f,[True]*(ng*nv)+[False,False]),N,base,I,cu)
 attr(stud,'M13 双孔梁中央狭槽可见的外露螺纹。规格按突出长度和支耳孔径推定。',ref,'B | 露端，H | 牙形规格')
slot_tip()
