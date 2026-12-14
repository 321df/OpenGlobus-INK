"""Outer drawn cover and fixing rail. A single thin casing, two actual interior depths and the relieved connector pocket."""
bodyref='E15 O24 O25 M00 M20 | B/H • lip dimensions, fasteners, wall gauge'
remove(*[ob for ob in shell.children if ob.name!='Seam'])
tagblock('96  •  CASE   /   REAR COVER',bodyref,'带后凸台及插座缺角的薄壁机壳。正面敞开，沿后方抽离。',shell)
def footprint(x0,x1,y0,y1,cutx,cuty,r):
 shape=Polygon([(x0,y0),(x1,y0),(x1,cuty),(cutx,cuty),(cutx,y1),(x0,y1)])
 return shape.buffer(-r,quad_segs=8).buffer(2*r,quad_segs=8).buffer(-r,quad_segs=8).simplify(.009)
def deepform(t):
 shape=rect(277.4-2*t,175.8-2*t,5.4-t)
 rearbox=footprint(-1+t,140.22, -89.94,90.21,88.-t,37.-t,1.77)
 return shape,shape&rearbox
def block_profile(poly,lo,hi):
 return plank('H  ·  forming tool',poly,hi-lo,paint,(0,0,(lo+hi)/2),shell,be=0)
def blank(gauge,z0,z1,z2):
 face,deep=deepform(gauge)
 p0=block_profile(face,z1,z0)
 p1=block_profile(deep,z2,z1+.784)
 machine(p0,p1,'UNION')
 return p0
housing0=blank(0.,-7.298,-117.71,-146.254)
inside=blank(1.843,-5.42,-115.375,-143.877)
machine(housing0,inside)
housing0.name='H  ·  drawn cover'
housing0['wall_mm']=1.843
machine(housing0,block_profile(rect(37.458,37.516,2.154,113,62),-120.,-113.63))
screwpoints=[(-96.94,14.8),(15.4,14.8),(56.,14.8),(111.,14.8)]
hholes=unary_union([disk(x,y,1.209,44) for x,y in screwpoints])
for sy in (-1,1):
 tool=plate('Mill',hholes,4.38,steel,(0,sy*87.41,0),shell,RY,be=0)
 machine(housing0,tool)
# Dissolve coplanar micro-splits at the Boolean union of the two steps.
me0=housing0.data
bm=bmesh.new();bm.from_mesh(me0);bm.normal_update()
bmesh.ops.dissolve_limit(bm,angle_limit=.0011,verts=list(bm.verts),edges=list(bm.edges),use_dissolve_boundaries=False)
bm.normal_update();bm.to_mesh(me0);bm.free();me0.update()
for fa in me0.polygons:fa.use_smooth=True
edge_mark(me0,.85)
rounded(housing0,.467,4,.48)
# Hem and continuous narrow gasket abut, but do not occupy the side screws' volume.
rh0=rect(278.1,176.5,5.672)-rect(273.754,172.316,3.518)
plank('H  ·  hem',rh0,1.813,paint,(0,0,-6.351),shell,be=.313)
# Stamped scale in E15. The two figures are copied as shapes; their reading is deliberately not asserted.
st=group('H  ·  factory inspection',(112.875,21.18,-146.302),shell,Q(Y,pi))
stampink=colour('A • Stencil',(.598,.58,.497),.12,.594)
aa=Polygon([(-7.214,-5.847),(7.214,-5.847),(4.469,5.847),(-5.845,5.847)])
aa=aa.buffer(-.677).buffer(.677)
plank('H  ·  inspection cartouche',aa-aa.buffer(-.362),.014,stampink,N,st,be=.003)
def strokeink(k,vv,r=.225):
 p=unary_union([LineString(k0).buffer(r,quad_segs=6) for k0 in vv])
 if p.geom_type=='Polygon':plank('H  ·  stamp '+k,p,.014,stampink,N,st,be=.002)
strokeink('a',[[(-.566,1.55),(-1.061,2.48),(-2.32,2.983),(-3.413,2.386),(-3.52,1.136),(-2.27,.172),(-1.247,-.623),(-.814,-2.09),(-1.481,-2.992),(-2.849,-3.106),(-3.661,-2.455),(-3.541,-1.098),(-2.324,.172),(-1.342,.763),(-1.306,1.906),(-2.17,2.933)]],.318)
strokeink('b',[[(3.276,2.367),(2.432,2.967),(1.343,2.66),(.491,1.406),(.457,-1.027),(1.064,-2.717),(2.067,-3.028),(3.344,-2.601),(3.748,-1.236),(3.186,.014),(1.901,.37),(.808,-.268)]],.333)
strokeink('underline',[[(-5.382,-4.73),(-1.26,-4.756),(5.73,-4.597)]],.262)
# Captive flange screws thread into bent lugs on the chassis.
tagblock('96A  •  CASE   /   ANCHORS',bodyref,'外壳固定螺钉、内侧螺纹块与封漆。螺钉在检查模式下随罩壳移出。',shell)
holdfasts=[]
for h,(xx,pz) in enumerate(screwpoints):
 for sy in [-1,1]:
  s0=fasten('H  ·  shell screw',(xx,sy*87.929,-pz),shell,7.911,1.646,RY if sy==1 else RY@INV)
  holdfasts.append((s0,sy))
  s0['Seating']='withdraw radially before lifting cover'
  sr=rect(6.19,6.072,.641,xx,14.712)-disk(xx,pz,1.192)
  plank('H  ·  anchor nut',sr,5.321,oxide,(0,82.112*sy,0),O['L • Chassis'],RY,.172)
# Touch-up on preexisting thrust faces. Bushings and static bolts are audited alongside live rotors.
tagblock('96B  •  SEATS   /   PULSE GROUP','M08 M19 E05 E06 M01 | B/H','两套执行器的磁轭钻孔、减速轮侧垫圈与导向件。',B)
for i,k in enumerate(['Impulse pinion • 20T','First reduction • 50T','E1 • pinion • 15T','E1 • 5 min • 75T','E2 • pinion • 15T','E2 • 30 min • 90T']):
 g=O[k];m0=O['Gear boss.%03d'%(60+i)]
 # Stock gears are machined directly on the shaft bore; two thrust rings flank them.
 lo=min(hypot(v.co.x,v.co.y) for v in m0.data.vertices)
 hi=max(hypot(v.co.x,v.co.y) for v in m0.data.vertices)
 t=max(abs(v.co.z) for v in g.data.vertices)
 for s1 in [-1,1]:ring('E  ·  gear thrust ring',hi,.156,m0.data.materials[0],(0,0,g.location.z+s1*(t+.108)),g.parent,ri=lo,n=56,be=.038)
 remove(m0)
zdims(O['Arbor.075'],4.529,6.905)
for j in [0,1]:
 g=O['Orbit' if not j else 'Earth']
 for h0 in [0,1]:
  nm='Yoke'+('.%03d'%(2*j+h0) if j or h0 else '')
  p=O[nm]
  machine(p,ring('Drill',3.608,6.,iron,tuple(p.location),g,RX,be=0,n=64))
 kp=O['Magnet keeper'+('.001' if j else '')]
 for sg in [-1,1]:
  machine(kp,ring('Drill',2.141,4.16,iron,(sg*4.,29.86,3.0),g,RY,n=48,be=0))
 p=O['Slot guide'+('.001' if j else '')]
 p.location.y-=.048
for p in selectprefix('Preload coil'):
 if p.data.users>1:p.data=p.data.copy()
 for sp0 in p.data.splines:
  for v in sp0.points:v.co.x=(v.co.x+1.66)*.94-1.66
for p in selectprefix('Side return'):p.location.z+=.04
for p in selectprefix('Lamp post'):p.location.z-=.562
# Reduce the low profile heads to stay below the 1.84 mm drawn wall.
for p in O['L • Chassis'].children:
 if not p.name.startswith('M • slot') or abs(p.location.y)<84.51:continue
 for z0 in p.children:
  if 'slotted screw' in z0.name:
   z0.scale.z*=.824
   z0.location.z+=.041
