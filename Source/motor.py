"""M13 / M20 / O24. Twin apertures face the rear, i.e. -Z. No game assets."""
# Replace all old locked parallel-axis 'output' gears. Preserve the machined motor can, terminals, lacing, clamp and observed web.
remove(*[x for x in M.children if x!=MO.parent and not x.name.startswith('LM •')],*list(MO.children),'LM • bridge return')
MX=95.75;Ls=network.r['T'].p
MY=Ls[0]+34.56;MZ=Ls[1]-10.063;WAX=MX-19.56
MQ=Q(X,pi/2);MREF='M13 O24 M20 | H • ratio, bridge and couplings'
mount(M,(MX,MY,MZ),B,MQ)
attr(M,'落点电机，双级减速后经动力蜗杆驱动横轴。','M13 M20 O24 | A/B axes, H gearing')
mount(mod,(123.937,*Ls),B,RX)
attr(mod,'落点反馈与行程预设。摆臂轴心和穿板轮轴心在本方案中共轴。','O24 M13 M20 E09 | H')
tagblock('80  •  MOTOR   /   REDUCTION',MREF,'落点电机至纵向动力蜗杆。传动比与相位为自洽重建。',M)
# M is a machining datum on the web. Move the whole motor axis, including the
# stationary bearing, with both reduction meshes at m=0.30. The worm stays put.
# The change is a photo-constrained design alternative, not an observed module.
M_DX=4.44;M_CS=-6.36
MO.parent.location.x=M_DX
O['LM • case'].location.x=M_DX
assert abs(M_DX-M_CS-(22+50)*.15)<1.e-7 and abs(M_CS+19.56-(18+70)*.15)<1.e-7
ls1=localrot('LM1  ·  compound',M,(M_CS,0,0))
ls2=localrot('LM2  ·  worm shaft',M,(-19.56,0,0))
bind(MO,'40*L*50*70/(22*18)')
bind(ls1,'-40*L*70/18')
bind(ls2,'40*L')
profile('LM0  ·  output spindle',[(0,17.93),(1.24,17.93),(1.38,18.04),(1.38,20.87),(1.17,20.91),(1.17,22.76),(1.04,22.91),(0,22.91)],steel,MO)
shoulder('LM0  ·  collar',20.95,21.108,1.79,MO,champ,1.195,.022)
GA=ingr('LM0  ·  pinion',steel,MO,21.76,22,.30,1.26,1.19)
GB=ingr('LM1  ·  reduction',brass,ls1,21.76,50,.30,1.26,1.677,pi/50,5)
GC=ingr('LM1  ·  pinion',steel,ls1,24.13,18,.30,1.33,.945)
GD=ingr('LM2  ·  worm wheel input',champ,ls2,24.13,70,.30,1.17,2.294,pi/70,6)
profile('LM1  ·  stepped spindle',[(0,18.049),(.73,18.049),(.91,18.133),(.91,20.44),(1.02,20.5),(1.02,23.28),(.915,23.37),(.915,27.66),(.81,27.77),(0,27.77)],steel,ls1)
flanged('LM1  ·  press boss',ls1,21.76,1.26,1.658,1.045,cu,.38,.52)
profile('LM2  ·  power spindle',[(0,16.96),(.735,16.96),(.94,17.14),(.94,20.76),(1.262,20.89),(1.262,24.96),(.817,25.14),(.817,44.81),(.728,44.92),(0,44.92)],steel,ls2)
flanged('LM2  ·  press boss',ls2,24.13,1.17,2.276,1.284,cu,2.28,.29)
shoulder('LM2  ·  backing flange',22.98,23.516,4.82,ls2,oxide,2.306)
# Two small bridges bored before extrusion, clearance on all three shafts.
feet=[(2.38,-5.58),(2.38,5.58),(-28.85,-8.727),(-28.85,8.727)]
def motor_bridge(z,h,top):
 g0=rect(38.503,13.56,1.21,-11.8785,0)|rect(4.416,20.84,1.077,-28.85,0)
 g0|=rect(6.06,14.97,1.51,2.38,0)
 g0|=disk(M_DX,0,4.38,72)
 g0-=disk(M_DX,0,3.19)
 g0-=disk(M_CS,0,1.55)
 g0-=disk(-19.56,0,1.56)
 g0-=slot((-15.67,1.67),(-12.67,1.67),1.51)
 if not top:g0=g0|rect(37,4,1.28,-1.36,0)
 g0-=disk(M_DX,0,3.19)
 g0-=disk(M_CS,0,1.55)
 g0-=disk(-19.56,0,1.56)
 # Clear the fillet at the inner side of the web, outside the pillar seat.
 g0-=rect(3.402,7.731,.62,-31.836,-9.497)
 for pt in feet:g0-=disk(*pt,.641)
 return plank('LM  ·  upper plate' if top else 'LM  ·  drive plate',clean(g0,.045),h,nickel if top else oxide,(0,0,z),M,be=.062)
motor_bridge(19.18,.97,False);motor_bridge(26.01,1.02,True)
for xx,a,b1 in [(M_CS,.952,.956),(-19.56,.978,.851)]:
 for zz,ri,top in [(19.18,a,False),(26.01,b1,True)]:
  peg=group('LM  ·  oil cup',(xx,0,zz),M,I if top else INV)
  turn('LM  ·  bronze liner',[(ri,-.864),(1.417,-.864),(1.514,-.809),(1.514,.54),(1.826,.54),(1.912,.609),(1.912,.84),(1.802,.932),(ri+.123,.932),(ri,.795)],cu,peg)
  tube('LM  ·  end float',1.381,ri+.017,.964,1.168,steel,peg,be=.022)
for j1,(x1,y1) in enumerate(feet):
 v1=group('LM  ·  bridge stay',(x1,y1,0),M)
 turn('LM  ·  pillar',[(.675,19.682),(1.125,19.682),(1.125,20.062),(.891,20.24),(.891,24.82),(1.124,25.039),(1.124,25.481),(.675,25.481)],dural,v1)
 fasten('LM  ·  stud',(0,0,18.677),v1,7.73,.878,INV,low=True)
 tube('LM  ·  seal dot',.394,0,26.528,26.64,redlac,v1,be=.04)
# End bearing / top flange just behind the aperture and a vertical bridge connecting it to the stack.
top=rect(15.16,10.85,1.5,-20.24,-.68)-disk(-19.56,0,1.51)
top-=slot((-24.42,-2.1),(-24.42,1.05),1.02)
for x0 in [-26.36,-14.26]:top-=disk(x0,-4.7,.578)
plank('LM2  ·  bridge cap',top,1.035,alu,(0,0,43.22),M,be=.068)
ring('LM2  ·  top journal',1.471,1.897,cu,(-19.56,0,43.251),M,ri=.856,be=.079)
ring('LM2  ·  cap ring',1.94,.331,nickel,(-19.56,0,44.376),M,ri=.873,be=.06)
for x0 in [-26.36,-14.26]:
 fasten('LM2  ·  cap bolt',(x0,-4.7,43.75),M,2.4,.79)
 ring('LM2  ·  top riser',1.197,1.93,alu,(x0,-4.7,41.71),M,ri=.591,be=.049)
# The single-start pair copies the tested envelope of the separate preset drive, rigidly rotated into the power-train orientation.
tagblock('81  •  WORM   /   CROSS SHAFT',MREF,'独立动力蜗轮副、穿板铜色端轮与行程反馈轴。',B)
housing=group('TR  ·  横轴及支承',N,B)
cross=localrot('TR  ·  feedback shaft',housing,(0,*Ls),RX)
bind(cross,'L')
# Rotation of +X,+Y,+Z of the setting gear frame onto +Y,+Z,+X.
qmap=Matrix([Y,Z,X]).transposed().to_quaternion()
originworm=O['Drive worm']
wp=clone_keep(originworm,'TR  ·  power worm 1S',(0,0,34.56),ls2,MQ.inverted()@qmap@O['Worm journal'].rotation_quaternion@rz(40*radians(74))@originworm.rotation_quaternion)
wg=clone_keep(wheel,'TR  ·  driven 40T',(0,0,WAX),cross,RX.inverted()@qmap@wheel.rotation_quaternion)
attr(wp,'动力蜗杆。它和前面板设角蜗杆是两个不同的零件。',MREF,'H | 借用验证过的单头等效副')
wg['z_teeth']=40;wg['module_mm']=.4;wg['pitch_mm']=16.
attr(wg,'动力蜗轮，与横轴锁定。40 齿为等效取值。',MREF,'H | 40:1')
turn('TR  ·  long steel arbor',[(0,51.28),(1.18,51.28),(1.39,51.44),(1.39,52.41),(1.235,52.41),(1.235,52.72),(1.46,52.72),(1.46,64.02),(1.732,64.02),(1.83,64.13),(1.83,65.1),(1.465,65.218),(1.465,73.81),(1.76,73.81),(1.84,73.95),(1.84,74.68),(1.46,74.68),(1.46,78.45),(1.709,78.45),(1.795,78.54),(1.795,78.97),(1.465,79.06),(1.465,111.4),(1.18,111.54),(1.18,115.778),(1.052,115.929),(0,115.929)],steel,cross,n=96)
flanged('TR  ·  worm boss',cross,WAX,1.52,2.548,1.486,nickel,.531,.807)
shoulder('TR  ·  star washer',77.891,78.373,2.038,cross,cu,1.483)
snap('TR  ·  open keeper',cross,52.556,1.266,a=1.18)
shoulder('TR  ·  end collar',52.79,54.321,2.418,cross,brass,1.493)
# Solid arm shaft originally started at x=118.927; extend with a receiver and a slotted dog, no duplicate solid core.
turn('TR  ·  split collet',[(1.493,109.31),(2.17,109.31),(2.371,109.51),(2.371,111.84),(2.294,111.92),(2.294,112.13),(2.371,112.21),(2.371,117.23),(2.19,117.42),(1.616,117.42),(1.616,115.99),(1.207,115.99),(1.207,111.78),(1.493,111.56)],champ,cross)
shoulder('TR  ·  clamp band',111.946,112.101,2.347,cross,blueblack,2.307,.029)
turn('TR  ·  arm coupling',[(0,-7.917),(1.43,-7.917),(1.577,-7.817),(1.577,-5.067),(0,-5.067)],steel,arm)
# Panel K5 spindle follows the front end of the same worm. Clear steel shaft in an ivory tube, with two socket sleeves.
tagblock('82  •  SETTING   /   LONG ROD','M20 M01 E09 | B','预设调节轴，从前面板 K5 接入侧面蜗杆。',B)
presetshaft=localrot('K5  ·  shaft',B,(123,-67.08,0),I)
bind(presetshaft,'(preset-74)*pi*96/180')
zface=Ls[1]+12.74
turn('K5  ·  long drive',[(0,zface+.043),(.712,zface+.043),(.817,zface+.136),(.817,-86.9),(1.02,-86.68),(1.02,-15.91),(1.18,-15.75),(1.18,-9.055),(0,-9.055)],steel,presetshaft)
zcap=zface-.71
shoulder('K5  ·  worm union',zcap,-87.1,1.6,presetshaft,nickel,.85,.13)
for zz in (-92.21,-88.64):
 shoulder('K5  ·  blue band',zz,zz+.19,1.662,presetshaft,blueblack,1.612)
turn('K5  ·  socket',[(1.21,-15.55),(1.545,-15.55),(1.632,-15.465),(1.632,-14.39),(1.52,-14.346),(1.52,-14.015),(1.68,-13.944),(1.68,-9.165),(1.6,-9.085),(1.21,-9.085)],champ,presetshaft,n=88)
shoulder('K5  ·  insulator',-61.66,-16.19,1.6,presetshaft,ivory,1.08,.175)
for zz in (-62.51,-16.1):
 shoulder('K5  ·  ferrule',zz,zz+.54,1.662,presetshaft,steel,1.218)
