"""СВЕТ–ТЕНЬ. M00, M14, O16, M23 and Sirius §ИНК. The tooth counts and preset
couplings are proposed working equivalents. Every indexing wheel has its own axis.
Local XY in dial plane, +Z toward globe, +Y toward aft. Mechanical limit pi/2."""
sundrum=O['sun • readout ↻'];sunrack=O['Indicator • sun']
sunref='M00 M14 O16 M23 | Sirius §ИНК, Shirriff §light/shadow | A/B • wheel topology & graduations'
remove('Vernier • sun','Dial rim.002','Slotted drum web.002','Eccentric flange.002','M • slot.058','M • slot.059','M • slot.060','Hairline.002','Scale bridge.004','Scale bridge.005')
tagblock('97  •  ECLIPSE   /   SCALES',sunref,'明暗盘。外白环两处四分之一开口，内环涂黑两个四分区。蓝标为每轨百分数，红标为固定分钟。',sunrack)
porcelain=colour('A • White cellulose lacquer',(.724,.677,.522),.109,.423)
lightalloy=colour('A • Conversion • eggshell',(.57,.59,.502),.532,.369)
shadowblack=colour('A • Dial black',(.016,.014,.021),.107,.363)
tickblue=colour('A • Dial blue',(.022,.08,.201),.183,.413)
skyblue=colour('A • Shadow blue',(.098,.365,.788),.131,.403)
scarlet=colour('A • Printed carmine',(.306,.023,.012),.141,.377)
parallax0=.288
flt(cfg,'Shadow_pct',35.,0.,50.,'明暗盘的遮蔽百分数。弧槽仅允许相对转动 90°，每轨转 180°。')
flt(cfg,'Light_phase_deg',0.,-180.,180.,'调整明暗相位，输入为轨道角。双环移动此角的一半，不更改地球仪。')
sources.update(Shadow_pct=val(cfg,'Shadow_pct'),Light_phase_deg=val(cfg,'Light_phase_deg'))
prop('Bright','Light_phase_deg*pi/360+'+str(parallax0))
prop('Dark','-Shadow_pct*pi/100')
sunto=bind(localrot('N  ·  outer / СВЕТ',sundrum),'Bright')
sunti=bind(localrot('N  ·  inner / ТЕНЬ',sunto),'Dark')
alpha_s=1.5*pi-.12
# Pilot holes and a genuine curved slot for the relative end stop.
def cookie(ri,ro,a0,a1,sp=116):
 pts=[(ri,a0),(ro,a0)]
 pts+=[(ro,a0+(a1-a0)*i/sp) for i in range(1,sp+1)]
 pts+=[(ri,a0+(a1-a0)*i/sp) for i in range(sp,-1,-1)]
 return Polygon([xy(r,a) for r,a in pts])
def spokeform(ro,rin,rhub,rout,arms=4,aw=3.555,offset=0):
 d=disk(0,0,ro,384)-disk(0,0,rin,96)
 a0=pi/arms
 interior=[]
 for r,s in [(rhub,1),(rout,-1)]:
  phi0=a0-asin(aw/r)
  interior.extend(xy(r,phi0*(j/30-1)*s) for j in range(61))
 h0=Polygon(interior)
 h0=h0.buffer(-1.801).buffer(1.801).simplify(.007)
 for i in range(arms):d-=rot(h0,offset+i*tau/arms)
 return d
pin0=2.735;pr0=15.42;pinrad=.771
arcpath=LineString([xy(pr0,pin0-t*pi/180) for t in range(91)])
elipse=spokeform(50.716,5.475,18.612,43.812,4,4.74,pi/4+.186)
elipse-=arcpath.buffer(.814,quad_segs=15)
def seatpattern(r,off,rad=.727):
 return unary_union([disk(*xy(r,i*tau/3+off),rad,36) for i in range(3)])
elipse-=seatpattern(7.64,pi/6)
plank('N  ·  sector plate with ninety degree stop',elipse,1.416,lightalloy,(0,0,-2.715),sunto,be=.144)
plank('N  ·  recessed inner spider',spokeform(50.474,5.475,17.813,45.168,4,3.341,.264)-disk(*xy(pr0,pin0),.853)-seatpattern(7.64,.743),1.273,alu,(0,0,1.894),sunti,be=.132)
pinpt=xy(pr0,pin0)
tube('N  ·  travel pin',pinrad,0,-3.887,2.548,steel,sunti,pinpt,be=.069,n=44)
ring('N  ·  stop collar',1.135,.474,nickel,(*pinpt,2.804),sunti,ri=.519,be=.065,n=48)
# Thin index washer sliding on shaft. Split rings provide the friction take-up.
for s1,who,off in [(-1,sunto,pi/6),(1,sunti,.743)]:
 zlo,zhi=((-3.565,-.165) if s1<0 else (.157,2.778))
 tube('N  ·  sleeve',5.403,3.173,zlo,zhi,cu,who,n=84)
 z1,z2=((-1.963,-1.004) if s1<0 else (.221,1.226))
 fld=disk(0,0,9.345,96)-disk(0,0,5.437,80)-seatpattern(7.64,off)
 plank('N  ·  friction hub',fld,z2-z1,dural,(0,0,.5*(z1+z2)),who,be=.077)
 for i in range(3):
  a=xy(7.64,i*tau/3+off)
  tapping((*a,-3.446 if s1<0 else 2.558),who,2.348 if s1<0 else 2.261,.948,INV if s1<0 else I)
tube('N  ·  fibre clutch face',5.286,3.186,-.144,.136,burg,sundrum,n=72,be=.046)
tube('N  ·  spring seat',4.617,3.178,2.803,3.298,champ,sundrum,n=72)
tube('N  ·  thrust',4.104,3.176,-4.272,-3.583,nickel,sundrum,n=72)
# White sectors are open physical profiles. Thin black quadrants under them rotate with the inner drum.
tube('N  ·  annular ledge',51.96,49.15,-3.685,-3.475,lightalloy,sunto,n=384,be=.038)
tube('N  ·  shoulder',51.96,50.774,-3.461,-1.916,porcelain,sunto,n=384,be=.061)
for i in range(2):
 a0=pi*i
 plank('N  ·  white sector',cookie(51.507,51.991,a0,a0+pi/2),6.213,porcelain,(0,0,1.2135),sunto,be=.051)
 for j in range(2):
  lo=a0+j*pi/2
  plank('N  ·  hidden band' if j else 'N  ·  shadow sector',cookie(50.538,51.354,lo+.000474,lo+pi/2-.000474),6.021,shadowblack if not j else porcelain,(0,0,1.187),sunti,be=.043)
# Fixed markings on the front glazing (reading order directly from M00).
front0=O['F  ·  port 03']
block('N  ·  silver sill',(67.156,1.317,.218),lightalloy,(0,-3.595,-2.392),front0,be=.082)
for j in range(5):
 x0=(2-j)*9.139
 block('N  ·  minute stroke',(.424,2.019,.035),scarlet,(x0,2.755,-.216),front0,be=.009)
 write(str(5*j),(x0,-2.057,-.218),3.268,scarlet,front0,ratio=.768)
# Convert the actual glyph outlines into thin, curved, manifold ink marks.
typebook={}
def letters(body):
 if body in typebook:return typebook[body]
 u=write(body,N,2.71,steel,sunrack,ratio=1)
 u.data.extrude=.012;u.data.resolution_u=5
 me=bpy.data.meshes.new_from_object(u);remove(u)
 bm=bmesh.new();bm.from_mesh(me)
 bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00041)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 bm.to_mesh(me);bm.free()
 v=[(p.co.x*.778,p.co.y,p.co.z) for p in me.vertices];f=[tuple(q.vertices) for q in me.polygons]
 typebook[body]=(v,f);b.meshes.remove(me)
 return v,f
def divided(who,r,colour0,offset,name):
 vs=[];fs=[]
 def place(v,f,angle,yoff):
  ix=len(vs)
  for x,y,z in v:
   a=angle+x/r
   vs.append((*xy(r+.045+z,a),yoff+y))
  for row in f:fs.append(tuple(idx+ix for idx in row))
 for j in range(2):
  for h0 in range(0,50,2):
   maj=h0%10==0
   t=pi*j+offset+h0*pi/100
   if h0>0:
    xx=.263 if maj else .136
    lo=2.139 if maj else 2.677
    pts=[(x,y,z) for z in (-.012,.012) for x,y in [(-xx,lo),(xx,lo),(xx,4.101),(-xx,4.101)]]
    place(pts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],t,0)
   if maj:
    place(*letters(str(h0)),t+(.022 if h0==0 else 0),.631)
 return obj(name,data(name,vs,fs),N,who,I,colour0)
divided(sunto,51.991,tickblue,0,'N  ·  print / СВЕТ')
divided(sunti,51.354,skyblue,0,'N  ·  print / ТЕНЬ')
divided(sunti,51.354,tickblue,pi/2,'N  ·  print / continuation')
# Interchangeable indexing heads. Two pinions, separated axially from the N4 drive.
# No tooth count, sector-to-gear attachment, or clutch construction is known here.
slotref='M14 M23 M00 O16 | H • exact preset drive & hidden clutch geometry unknown'
tagblock('97B  •  ECLIPSE   /   INDEXING',slotref,'明暗设定等效支路。随盘滚动的齿轮与旋钮之间留端面离合间隙，调整是装订位置演示。',sunrack)
adj_y=(56.16**2-42**2)**.5
adj_z=-58.25+adj_y
adj_centers=[]
for j,who in enumerate([sunti,sunto]):
 sg=1 if j else -1
 tilt0=atan2(-adj_y,sg*42)
 xp0=sg*42-46
 seatZ=-4.266 if j else 5.019
 yy0=seatZ-2.35
 df0='(.5*Normal+Bright'+('' if j else '+Dark')+')'
 ph=(234*tilt0-pi)/18
 headname='S'+str(j)
 pack0=group(headname+'  ·  indexer',(xp0,-76,adj_z),O['J • Perimeter cassette'])
 adj_centers.append((xp0,-76,adj_z))
 dialgear=ingr(headname+'  ·  set ring',nickel,who,seatZ,216,.48,.938,49.267,-alpha_s)
 spindle0=bind(localrot(headname+'  ·  idler',pack0,N,RY),'-12*'+df0,ph)
 gear0=ingr(headname+'  ·  roller',champ,spindle0,yy0,18,.48,.975,.839)
 ep0=group(headname+'  ·  change of hand',N,spindle0,I if sg==1 else INV)
 # Aperture for clutch shaft. Eighteen-tooth angular pick-up uses 20-tooth mitres.
 bevl=3.497 if j else 2.455
 r_bore=.807 if j else .606
 r_pin=r_bore-.043
 gearY=bevel(ep0,20,bevl,pi/4,r_bore,brass,0,headname+'  ·  bevel Y')
 gearZ0=bind(localrot(headname+'  ·  shaft',pack0),'%d*'%int(sg*12)+df0,-sg*ph)
 gearZ=bevel(gearZ0,20,bevl,pi/4,r_bore,steel,pi/20,headname+'  ·  bevel Z')
 zy0=-7.481 if j else -5.468
 zy1=4.984 if j else 5.08
 tube(headname+'  ·  cross journal',r_pin,0,zy0,zy1,steel,spindle0,n=56)
 for p0,sw0 in [(yy0-.774,-1),(yy0+.774,1)]:
  ring(headname+'  ·  lock ring',1.355,.471,cu,(0,0,p0),spindle0,ri=.817,n=48,be=.081)
 tube(headname+'  ·  pilot',r_pin,0,.921,-adj_z-10.613,steel,gearZ0,n=48)
 tube(headname+'  ·  face',2.156,.822,-adj_z-10.542,-adj_z-10.016,champ,gearZ0,n=48)
 tube(headname+'  ·  lining',1.961,.885,-adj_z-9.983,-adj_z-9.715,burg,gearZ0,n=48)
 for pos0 in ([(-3.721,3.207)] if j else [(-4.094,2.024)]):
  p0,h0=pos0
  ring(headname+'  ·  idler bush',1.523,h0,cu,(0,p0,0),pack0,RY,r_bore+.014,.086)
 ring(headname+'  ·  gland',1.633,2.317,cu,(0,0,5.757),pack0,I,r_bore+.021,.095)
 rot0=O['K%d • control ↻'%j]
 bind(rot0,('6*Light_phase_deg*pi/180' if j else '-6*Light_phase_deg*pi/180+12*(Shadow_pct-35)*pi/100'),-tau)
 attr(rot0,'明暗位置调整' if j else '暗段占比调整',slotref,'H | 仅预装值关联，未模拟离合压入')
 tube(headname+'  ·  drive disc',2.144,0,-9.575,-9.059,nickel,rot0,n=52)
 if not j:
  tube('N  ·  upper bed',51.195,49.856,4.231,4.505,alu,sunti,n=256,be=.044)
  tube('N  ·  inner lip',50.466,49.852,2.609,4.207,alu,sunti,n=256,be=.075)
# Bottom bow tie in O16. Axial posts and the four lock-painted screws, clear of both drums.
tagblock('97C  •  ECLIPSE   /   SUPPORT',sunref+' | H • post depth and fixing seats','明暗轮外侧的四角桥板和轴衬。弧形开口可见限位销。',sunrack)
remove('Sleeve.006','Bushing lip.006','Circlip.006')
# Conditional planar calibration against O16. The four seat centres stay fixed.
# The broad web is offset from the pivot, matching the upper and lower outline.
bridge0=rect(75.73,19.62,3.209,0,-2.5)
jposts=[]
for s1 in [-1,1]:
 bridge0|=Polygon([(s1*x,y) for x,y in [(54.159,29.313),(54.374,-35.256),(48.057,-36.516),(31.246,-12.31),(27.846,-11.963),(27.846,6.621),(31.884,7.31),(47.769,31.686)]])
 jposts.extend([(s1*50.937,29.348),(s1*51.125,-35.282)])
 for xy0 in jposts[-2:]:bridge0|=disk(*xy0,3.503,64)
bridge0=clean(bridge0,3.116).buffer(-1.768).buffer(1.768)-disk(0,0,.987)
for xy0 in jposts:bridge0-=disk(*xy0,.871)
sun_plate=colour('A • Warm passivated saddle',(.414,.261,.137),.708,.442)
bow=plank('N  ·  saddle',bridge0,.691,sun_plate,(0,0,-6.801),sunrack,be=.102)
attr(bow,grade='B | O16 四角扁桥，几何由透视校正估计，18 为该件的可见白色标记。')
n18=write('18',(36.41,-2.672,-7.174),2.583,ivory,sunrack,INV@rz(pi/2),.893)
attr(n18,'O16 桥板上的白色标记。','O16','A | 可见 18，含义不作判断。')
# The lower journal now sits behind the bridge. An oil access plug, not a large protruding boss.
# Short relief for the original shaft end which stands 0.07 above the inner face.
machine(bow,ring('Spotface',3.297,.804,steel,(0,0,-6.226),sunrack,be=.019,n=80))
tube('N  ·  lower bush',3.833,3.187,-6.404,-4.325,cu,sunrack,n=72)
tube('N  ·  foot',4.765,3.898,-6.408,-5.857,cu,sunrack,n=72,be=.069)
turn('N  ·  oil plug',[(0,-7.219),(.761,-7.219),(.895,-7.146),(.895,-6.598),(0,-6.598)],cu,sunrack,n=64)
for jj,xy0 in enumerate(jposts):
 tube('N  ·  saddle column',2.057,.871,-6.421,5.456,lightalloy,sunrack,xy0,n=56,be=.119)
 # M14 shows a countersunk slotted head outlined by a narrow spot of lacquer.
 # Use the threaded body generated by the common screw maker; replace both the
 # oversized spring washer and the pan head at these four seats.
 ss=fasten('N  ·  flush screw',(*xy0,-7.169),sunrack,4.425,.947,INV,steel,True)
 ss.rotation_quaternion=INV@rz([.37,-.912,1.016,.441][jj])
 syhead=next(o for o in ss.children if o.name.startswith('Slotted cap'))
 sywasher=next(o for o in ss.children if o.name.startswith('Washer •'))
 replace(sywasher,ring('_thin',1.804,.087,redlac,N,ss,ri=1.66,be=.016,n=72))
 sywasher.location=(0,0,.118)
 attr(sywasher,'M14 可见螺钉外侧细红色漆痕。材料未知。','O16 M14','B | 漆痕与沉头形状')
 # Set a through bore and a conical countersink from the screw's local seat.
 machine(bow,turn('_counterbore',[(0,-.645),(.869,-.645),(1.612,-.036),(1.636,.221),(0,.221)],steel,ss,n=96))
 usehead=turn('_drawn',[(0,-.546),(.826,-.546),(1.534,.04),(1.557,.134),(1.551,.204),(1.484,.249),(1.31,.27),(0,.27)],steel,ss,n=96)
 machine(usehead,block('_kerf',(3.865,.377,.592),steel,(0,0,.19),ss,be=.021))
 replace(syhead,usehead);rounded(syhead,.019,3)
 # Preserve thread start but trim its tip inside the new head, no coaxial overlap.
 male=next(o for o in ss.children if o.name.startswith('Stud •'))
 male.location.z=-.727
 attr(syhead,'桥板沉头开槽紧固件。','O16 M14','B | 头部比例，H | 螺纹与沉孔')
 ring('N  ·  shoulder washer',2.503,.262,nickel,(*xy0,-6.309),sunrack,ri=2.122,be=.053)
 seatz=7.886 if jj%2==0 else 6.652
 tube('N  ·  seating sleeve',2.49,.925,5.488,seatz,lightalloy,sunrack,xy0,n=56,be=.116)
 if jj%2:
  # Two drilled angle cleats; the rear screws run along +Y of the dial towards the fork.
  sx0=xy0[0]
  heel=(rect(4.317,9.447,.479,sx0,-37.62)|disk(*xy0,2.157))-disk(*xy0,.873)
  shoe=plank('N  ·  heel',heel,3.168,lightalloy,(0,0,8.29),sunrack,be=.079)
  machine(shoe,ring('Bore',.763,6.5,steel,(sx0,-40.398,8.29),sunrack,RY,be=0,n=40))
  tube('N  ·  heel pilot',.717,0,3.428,10.435,nickel,sunrack,xy0,n=42)
  tube('N  ·  split lip',1.892,.745,9.913,10.314,nickel,sunrack,xy0,n=56)
