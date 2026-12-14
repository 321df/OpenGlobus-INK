"""INK mechanical family • O01, M13, O24, O16, E09.
A cylindrical envelope fitted to photographs, two-module design revised to
a common module. This file does not assume the motor type or a winding spec.
Local coordinates here are motor coordinates (x,z,-y in the instrument).
"""
def turn_motor():
 st=random.getstate()
 ref='M13 O24 O01 O16 | B silhouette and seams; H • axes, depths and threaded retention'
 upper=O['LM • case'];can=O['Magnetic case']
 tagblock('86D  •  MOTOR   /   SHELL',ref,'落点电机外筒和可拆端盖。尾盖上可见三处固定点，螺纹、密封垫及背面的止口推定。',upper)
 # The casing is an envelope. The motor rotor and output shaft remain separate,
 # rotation never carries the spindle bush, stamping or end cap round with it.
 rad=9.12
 shell=[(0,-18.359),(8.861,-18.359),(9.12,-18.267),(9.12,-15.62),(8.963,-15.571),(8.963,-15.419),(9.12,-15.362),
 (9.12,-11.492),(8.963,-11.441),(8.963,-11.281),(9.12,-11.211),(9.12,.48),(9.046,.538),(9.046,.719),
 (10.442,.719),(10.56,.85),(10.56,12.47),(10.474,12.57),(10.474,12.802),(10.636,12.802),(10.745,12.97),
 (10.745,16.),(10.633,16.134),(10.357,16.188),(7.927,16.188),(7.927,17.763),(7.712,17.92),(2.58,17.92),(2.58,17.67),(0,17.67)]
 replace(can,turn('_revolve',shell,alu,upper,n=224))
 # A shallow concavity and milled relief under the upper flange.
 machine(can,ring('_cut',5.041,9.4,iron,(-.18,-14.789,9.705),upper,RX,n=152,be=.19))
 # One port, two wires. Its mounting is visible in O01 and the E09 oblique view.
 ang=.153;fq=rz(ang)@RX
 o=V((0.,0.,-13.486))
 feed=group('LM • outlet seat',o,upper,fq)
 machine(can,ring('_bore',1.48,5.154,steel,(0,0,10.314),feed,n=72,be=0))
 # Three short tapped bores in a removable cap. Preserve the two visible gaps
 # around the seam instead of superposing a black ring on a continuous cylinder.
 cap=turn('LM • pressed end cap',[(0,-19.97),(6.089,-19.97),(6.31,-19.908),(6.426,-19.794),(6.485,-19.638),(6.485,-19.33),(8.456,-19.33),(8.71,-19.305),(8.986,-19.199),(9.112,-19.038),(9.112,-18.65),(9.031,-18.589),(8.952,-18.589),(8.952,-18.54),(0,-18.54)],alu,upper,n=192)
 # Seam inserts follow the new diameters. Hollow at the joint.
 for j,nm in enumerate(['LM • seam','LM • seam.001','LM • seam.002']):
  obj0=O[nm];z0=(-18.45,-15.495,-11.36)[j]
  replace(obj0,ring('_join',9.017,.094 if j else .152,blueblack,N,upper,ri=8.987 if j else 8.774,be=.009,n=144))
  obj0.location=(0,0,z0)
 # The three screws correspond to the dark marks at the periphery, not the
 # handwritten inspection mark at the centre, which is deliberately left unread.
 for j in range(3):
  a=radians(-78+120*j)
  u,v=xy(7.667,a)
  collar=group('LM • tail seat',(u,v,0),upper)
  machine(can,ring('_hole',.526,2.55,steel,(0,0,-18.23),collar,n=56,be=0))
  machine(cap,ring('_hole',.548,2.27,steel,(0,0,-18.95),collar,n=56,be=0))
  bolt=fasten('LM • tail screw',(0,0,-19.348),collar,2.038,.704,INV,nickel)
  ring('LM • sealant dab',.167,.035,redlac,(.146,.471,.687),bolt,n=32,be=.016)
 # Subtle annular tool marks on the inner end face. A radial turn, not a rating.
 for k in range(2):
  turn('LM • drawn tail line',[(5.648+k*.204,-19.989),(5.693+k*.204,-19.994),(5.728+k*.204,-19.989),(5.72+k*.204,-19.978),(5.66+k*.204,-19.978)],champ,upper,n=128)
 # Asymmetric flange tab, shallow underside spot face and pilot screw (O24).
 foot=disk(.532,-10.927,1.961,72)|Polygon([(-7.637,-6.784),(-.532,-12.552),(1.692,-12.433),(7.005,-7.22),(4.72,-6.386),(-6.023,-6.152)])
 foot=clean(foot,.228)-disk(0,0,10.774,224)-disk(.532,-11.828,.536,56)
 tab=plank('LM • offset lug',foot,2.73,alu,(0,0,14.614),upper,be=.067)
 attr(tab,'上法兰外缘的偏心凸耳。O24 可见下侧圆形痕迹，孔深和固定件为几何推定。',ref,'B | 轮廓，H | 紧固件')
 fasten('LM • lug screw',(.532,-11.828,13.227),upper,2.109,.559,INV,champ)
 # Contour and lettering density come from M13. Preserve only the legible segment.
 glyph=O['LM • stencil fragment']
 glyph.data=glyph.data.copy()
 for v in glyph.data.vertices:
  l=hypot(v.co.x,v.co.y)
  f=(l-10.89+rad)/l
  v.co.x*=f;v.co.y*=f
 glyph.rotation_quaternion=rz(-.705)
 for obj0 in (cap,can):
  for f in obj0.data.polygons:f.use_smooth=True
  edge_mark(obj0.data,.41);rounded(obj0,.028,3,.48)
 attr(can,'上段外圆直径 21.12，下段 18.24 模型毫米。侧面出线孔、浅铣槽和端盖由多视图定位。未见机内电枢及绕组，保留封闭包络。',ref,'B | 外形。U | 内部')
 # Ferrule and rubber. The lumen is continuous and carries both cores.
 turn('LM • cable gland',[(1.121,7.774),(1.409,7.774),(1.439,7.863),(1.439,9.157),(1.683,9.157),(1.807,9.239),(1.807,9.493),(1.708,9.581),(1.211,9.581),(1.121,9.528)],champ,feed,n=88)
 turn('LM • double grommet',[(.981,7.819),(1.084,7.819),(1.084,9.61),(1.535,9.61),(1.617,9.719),(1.617,9.933),(1.498,10.047),(1.368,10.047),(1.368,10.23),(1.418,10.32),(1.418,10.653),(1.328,10.787),(1.093,10.787),(.981,10.661)],rubber,feed,n=80)
 # The clamp belongs to the stationary housing, with separate halves.
 ka=O['LM • split collar']
 tagblock('86E  •  MOTOR   /   RETAINER',ref,'两片分体抱箍及安装端。螺栓与夹板孔贯通，支承脚落在背板的凸台上。',ka)
 O['LM • clamp stud.001'].location.x=18.11
 O['LM • orange boot'].location.x=18.11
 for j,nm in enumerate(('LM • half collar','LM • half collar.001')):
  # Crown, neck and two different length lugs. The second half rises to two pedestal feet.
  rim=disk(M_DX,0,11.057,192)
  rim|=rect(38.,4.677,.32,1.32,0)
  if j:
   for xc in (-15.47,18.11):
    rim|=rect(4.432,12.813,.216,xc,6.536)
   rim|=rect(35.57,2.618,1.035,1.18,4.84)
  rim=clean(rim,.53)-disk(M_DX,0,9.181,200)
  rim&=box(-23.,.222,23.,15.) if j else box(-23.,-15.,23.,-.222)
  half=plank('_split',rim,5.93,alu,(0,0,-4.97),ka,be=.119)
  for xc,br in [(-15.47,.861),(18.11,1.084)]:
   machine(half,ring('_tap',br,31.,steel,(xc,0,-4.97),ka,RY,n=64,be=0))
  h=replace(nm,half)
  rounded(h,.073,3,.53)
  attr(h,'抱箍两端贯通孔与背板支座同心。开缝 0.444，内径 18.362 模型毫米，未计算预紧变形。',ref,'H | 可见外形约束的结构')
 # A thin, split packing strip on each half transmits clamp pressure.
 for s in (-1,1):
  band=(disk(M_DX,0,9.17,200)-disk(M_DX,0,9.133,200))&box(-10.,.27 if s>0 else -14.,16.,14. if s>0 else -.27)
  plank('LM • packing strip',band,5.57,spice,(0,0,-4.97),ka,be=.007)
 random.setstate(st)
 return feed
lm_feed=turn_motor()
def terminal_strip():
 st=random.getstate()
 old=O['LM • terminal block']
 remove(*[o for o in list(old.children) if o.name.startswith(('LM • insulated lead','LM • thread tie','LM • feedthrough','LM • ferrule'))])
 ref='O01 E09 O16 O24 M13 | B • two cores at side gland; H • connections and standoffs'
 tagblock('86F  •  MOTOR   /   TERMINAL',ref,'侧面出线护套与四眼小接线板。两根线共用一个护套。接线关系、线长及背面垫圈按空间复原，未复刻原机电路。',old)
 terminal=group('LM • side junction',(-MX,MZ*-1,MY),old,Q(X,-pi/2))
 # Coordinates below are in the instrument datum; the subassembly still moves
 # with the motor in an exploded view. The first child has local normal +X.
 slab=rect(5.104,14.89,.727,17.698,11.2)-disk(17.41,6.09,.791,72)-disk(17.41,11.13,.791,72)
 tab=replace('LM • laminate',plank('_plaque',slab,1.74,lam0,N,old,be=.066))
 rounded(tab,.057,3)
 attr(tab,'电机后侧接线片。两个眼孔穿透板厚，接线端由双线回弯接至侧端子。',ref,'B | 位置，H | 孔径及接线')
 board=group('LM • phenolic tag',(117.413,MY+4.97,-114.50),terminal,RX)
 support=O['LM • half collar.001'];bolts=[.15,-2.43]
 a=rect(6.18,9.07,.993,-.172,2.853)
 for h in bolts:
  a-=disk(h,0,.471,52)
  machine(support,ring('_socket',.458,3.812,steel,(h,0,-.407),board,RX@RX,be=0,n=48))
  tube('LM • phenolic spacer',.991,.494,-1.324,-.679,champ,board,(h,0),be=.021,n=56)
  fasten('LM • contact board screw',(h,0,.678),board,2.775,.631,I,steel)
 # Pair of short formed jumpers; the spacing is measured in the local plane
 # of the clamping ear. Connectors, solder menisci and cable ends have bores.
 dark=colour('A • Bottle green varnish',(.014,.146,.158),.351,.241)
 tag=colour('A • Terminal fibre',(.239,.072,.031),.172,.443)
 for j,h in enumerate([-1.375,1.502]):
  for y in [2.764,5.681]:
   a-=disk(h,y,.61,56)
   boss=group('LM • crimp',(h,y,0),board)
   turn('LM • brass eyelet',[(.424,-.889),(.738,-.889),(.817,-.835),(.817,-.694),(.568,-.694),(.568,.689),(.808,.689),(.868,.758),(.868,.932),(.767,.998),(.414,.998)],brass,boss,n=48)
   turn('LM • tinted solder',[(.367,1.021),(.701,1.021),(.788,1.107),(.786,1.323),(.745,1.454),(.664,1.553),(.514,1.611),(.367,1.611)],dark,boss,n=56)
  jump=slot((h,2.764),(h,5.681),.542)-disk(h,2.764,.272,44)-disk(h,5.681,.272,44)
  plank('LM • flat jumper',jump,.147,tinned,(0,0,-.992),board,be=.032)
 plank('LM • insulated strip',a,1.299,tag,N,board,be=.074)
 # A natural bend, as in O01 and E09, from the twin grommet to the card.
 # Near the grommet, the offsets are measured in its local basis, along Y.
 P=V((MX+M_DX,MY+13.486,MZ));d=V((cos(.153),0,sin(.153)));t=V((-d.z,0,d.x))
 for j,h in enumerate([-1.375,1.502]):
  side=[1,-1][j]
  z=-114.50-h;y1=MY+4.97+5.681;y2=MY+4.97+2.764
  path=[P+d*7.82+t*(side*.45),P+d*11.645+t*(side*.45),
        (113.7,-1.79,z+.309),(116.43,-1.816,z+.609),(119.792,-3.175,z+.332),(120.055,-6.731,z),(119.313,-6.731,z),(117.021,y1,z)]
  w=silkstrand('LM • motor pair',path,.338,seafoam if not j else fawn,terminal,2.072,3)
  attr(w,'电机侧面双线，穿过护套进入接线板。端接位置为推定，不代表原机线序或极性。',ref,'B | 外部回弯，H | 接点')
  # The terminal strip on the upright web is a separate part from this small card.
  # The original pair of pink and cream leads to the fixed switch is retained.
  yi=-23.467-5.04*j;zp=-121.083
  p=[(117.012,y2,z),(119.735+.081*j,y2,z),(119.814+.158*j,-12.341,z-.393),(118.857+1.273*j,-16.93,-117.584-1.53*j),
     (118.812+1.345*j,yi+2.438,zp+1.27*j),(118.401+1.423*j,yi,zp),(115.832,yi,zp)]
  # Straight conductor passes through the solder eye, the jacket turns after it.
  w0=clip3(p[:2]+[(p[1][0],y2-1.281,z)],.568,.411)[:-1]+clip3([(p[1][0],y2-1.281,z)]+p[2:],1.49,.692)
  pcord('LM • insulated lead',w0,.341,fawn if j else leadpink,terminal,3)
  for k,dist in enumerate([7.156,12.598,16.429]):
   g=min(guides(w0),key=lambda u:abs(u[0]-dist))
   tieclip(terminal,g,.473,.094,flake,True,0.)
 random.setstate(st)
terminal_strip()
