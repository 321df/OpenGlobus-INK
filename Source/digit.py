"""Preset readout. Turn the original visual coupling into geared geometry and adapt
the earlier 18/20 intermittent decimal transfer to the shorter three-place register.
Gear ratio 18:48: +96 deg / degree on K5 gives -36 deg / degree on the units drum.
No attribution of these teeth or gears to the original instrument.
"""
unitl=O['LAND']
# The third numeral is never indexed by a 36…74 degree setting. Exercise it
# only on the detached register, with the upstream 18-tooth bevel removed.
cfg['View']=0
flt(cfg,'Bench_deg',99.5,98.,101.,'仅在 70 / 71 号离机工位生效。转动拆下的输入套轴，检查百位进位。不是实际落点角。')
sources.update(bench_rot=val(cfg,'Bench_deg'),bench_view=val(cfg,'View'))
prop('RegTrial','max(98,min(101,bench_rot)) if bench_view==70 or bench_view==71 else preset')
presetref='M00 M20 E08 E09 | H • bevel pickoff, two 18-tooth carry pinions'
tagblock('72A  •  LANDING   /   REGISTER',presetref,'落点角设定支路。圆锥齿轮副接预设长轴，空心轴带动角度个位。',unitl)
ldR=bind(localrot('LA  ·  register quill',B,(0,-67.08,-17.8),RX),'-(RegTrial-74)*pi/5')
remove('Sleeve.011','Circlip.011','Bushing lip.011')
zdims(O['K5  ·  insulator'],-61.66,-26.61)
O['K5  ·  ferrule.001'].location.z-=10.488
# Two pitch cones share a point on the setting axis, a 90 degree mitered branch.
nm0=group('LA  ·  takeoff',(0,0,-17.8),presetshaft,INV)
nm1=group('LA  ·  drum drive',(0,0,123),ldR,INV)
bevel(nm0,18,8.24,atan(18/48),1.069,steel,0,'LA  ·  driver')
bevel(nm1,48,8.24,atan(48/18),1.349,brass,pi/48,'LA  ·  follower')
turn('LA  ·  coupling',[(1.581,104.593),(2.112,104.593),(2.112,107.632),(2.367,107.773),(2.367,108.282),(2.012,108.519),(1.309,108.519),(1.309,120.993),(1.171,121.12),(0,121.12),(0,107.174),(1.586,107.174)],steel,ldR,n=68)
shoulder('LA  ·  carrier sleeve',108.613,114.826,1.769,ldR,nickel,1.351)
shoulder('LA  ·  wheel hub',113.219,114.702,2.73,ldR,cu,1.823)
shoulder('LA  ·  collar',110.256,110.695,2.083,ldR,champ,1.821)
xring('LA  ·  sleeve bearing',(-67.08,-17.8),104.717,107.27,2.538,2.175,cu,unitl.parent)
xring('LA  ·  bearing shoulder',(-67.08,-17.8),107.309,107.609,3.042,2.172,cu,unitl.parent)
# Preserve the calibrated offsets of the period-specific printed strips.
prop('Tens','floor(RegTrial/10)+max(0,RegTrial%10-9)')
prop('Hundreds','floor(Tens/10)+max(0,Tens%10-9)')
for it,ex in enumerate(('Hundreds','Tens','RegTrial-70')):
 ld0=bind('LAND '+str(it)+' ↻','-.2*pi*('+ex+')',-1.1*pi)
 attr(ld0,'角度计数器（百、十、个位）。与摆臂行程相互独立。',presetref,'H | 预设角显示')
def carrydup(ob,pa,zadd=0):
 u=dup(ob,'LA  ·  '+re.split(r'\.\d+$',ob.name)[0],V(ob.location)+V((0,0,zadd)),pa,ob.rotation_quaternion)
 for k in ('z_teeth','pitch_mm','module_mm'):
  if k in ob:u[k]=ob[k]
 return u
for it in range(2):
 tagblock('72B  •  LANDING   /   CARRY',presetref,'角度滚筒内的进位片、传递轮、九缺口锁止轮和高位齿圈。',unitl)
 l0=O['LAND %d ↻'%(2-it)];l1=O['LAND %d ↻'%(1-it)]
 tx=(.5-it)*9.12
 g0=group('LA  ·  transfer '+str(it+1),(0,6.46,tx),unitl)
 dr0=bind(localrot('LA  ·  carry '+str(it+1),g0),'(Tens%9)*2*pi/9' if it==0 else '(Hundreds%9)*2*pi/9',-pi/2)
 carrydup(O['Fixed separator'],unitl,tx-8.83)
 for ob0 in O['Carry arbor 1 ↻'].children:carrydup(ob0,dr0)
 for nm in ['Drive segment','Driving land','Stop disc','Driving land.001','Drive register']:carrydup(O[nm],l0,-.145)
 for nm in ['Receiving rim 20T','Output collar','Driven register']:carrydup(O[nm],l1,.145)
def lock_quill():
 # Parallel pegs at the annular mating plane, entirely within BOTH actual sleeve walls.
 # The drill is generated in quill coordinates at frame 1. Both ends turn together.
 refresh()
 tagblock('72C  •  LANDING   /   FIT',presetref,'手调预设取数套轴与角度个位数筒端面相接，轴向销定位。',ldR)
 pair=O['LA  ·  coupling'],O['Drum sleeve.006']
 for j in (0,1):
  xy0=xy(1.852,j*pi+.784)
  for dst in pair:machine(dst,ring('_drill',.172,3.819,steel,(*xy0,104.574),ldR,n=36,be=0))
  pin=tube('LA  ·  quill driving dowel',.162,0,103.047,106.21,blueblack,ldR,xy0,n=40,be=.027)
  pin['Fit_H']='LA quill ↔ drum sleeve | Ø0.324 mm axial pin'
 for dst in pair:
  dst['Fit_H']='两只端面销。两件同相转动，齿比由 96 × 18 / 48 = 36 确定。'
  rounded(dst,.029,2,.527)
lock_quill()
