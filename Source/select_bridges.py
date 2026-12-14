"""Bearing spiders, shouldered screws and sockets for the selector.
The M09 photograph does not resolve how its input is supported in plan."""
tagblock('90M  •  SETTING   /   BEARING SPIDERS',fineref,'双层桥板支承调节惰轮的两端。输入中继轮轴线共用，两个轴端插入同一固定衬套，各自转动。',upr)
def selector_plates():
 def bridge(label,pts,z,pegs,bores,w=.708,wide=1.825,finish=champ,spider=None):
  data0=[slot(p,q,wide)for p,q in zip(pts,pts[1:])]
  data0.extend(slot(pt,min(pts,key=lambda j:train.D(j,pt)),1.505)for pt in pegs)
  shape=unary_union(data0+[disk(*p,wide+.25)for p in pts])
  if spider is not None:shape|=spider
  shape=clean(shape,.262)
  if label=='tenth lead bridge':shape-=disk(*cpt,7.555,96)
  for p,rr in zip(pts,bores):
   shape-=disk(*p,rr+.364)
   ring('K3  ·  journal bronze',rr+.327,w+.115,cu,(*p,z),upr,ri=rr,n=44,be=.048)
  for p in pegs:
   shape-=disk(*p,.587)
  assert shape.is_valid and shape.geom_type=='Polygon',label
  plank('K3  ·  '+label,shape,w,finish,(0,0,z),upr,be=.051)
 def post(p,levels,fix=(1,-1),r=1.142):
  for z0,z9 in zip(levels,levels[1:]):
   tube('K3  ·  octagonal spacer',r,.569,z0+.379,z9-.379,steel,upr,p,be=.064,n=8)
  bottom,top=levels[0]-.388,levels[-1]+.388
  depth=min((top-bottom)/2-.04,2.974)
  for h,q,s in [(bottom,INV,-1),(top,I,1)]:
   if s in fix:tapping((*p,h),upr,depth,.711,q)
  if top-bottom>2*depth+.154:tube('K3  ·  spacer screw core',.507,0,bottom+depth+.051,top-depth-.051,nickel,upr,p,n=36)
 def base(p,z0,r=1.271):
  tube('K3  ·  panel stanchion',r,.536,z0+.388,-5.573,steel,upr,p,n=8)
  tube('K3  ·  flange',r+.412,0,-5.521,-5.079,nickel,upr,p,n=44)
  tube('K3  ·  anchorage pin',.486,0,z0+.301,-5.566,steel,upr,p,n=36)
 # Lower trims; the two positions on the bridging lug lie clear of the orbit counter drive.
 h1,h2=-38.685,-36.375
 tpost=[(90.931,.833),(100.873,-9.197)]
 for zz in (h1,h2):
  bridge('tenth lead bridge',tpts[1:],zz,tpost,[.763,.763,.798],wide=1.666,finish=dural)
 for p in tpost:post(p,[h1,h2])
 # Crossing corrections and digital branch have a pair of common pillars.
 b0,b1=-33.672,-31.194
 a0,a1=-28.805,-26.235
 pegs=[(98.634,31.921),(114.765,23.917)]
 for zz in (b0,b1):bridge('minute lead bridge',mpts[1:],zz,pegs,[.763,.763,.801],wide=1.722,finish=oxide)
 out0=[(133.761,30.122),(132.601,64.814)]
 for zz in (a0,a1):
  bridge('tenth scale bridge',tens,zz,pegs+out0,[.976]+[.789]*4,wide=1.76)
 for p in pegs:post(p,[b0,b1,a0,a1])
 for p in out0:
  post(p,[a0,a1],(-1,))
  base(p,a1)
 # Confronting shafts share a bearing at the primary gears.
 sing=[(93.96,39.836),(121.,26.)]
 bridge('intermediate eye',[pts2[-1]],-17.09,sing,[.981],w=1.139)
 for p in sing:
  tapping((*p,-17.691),upr,2.934,.71,INV)
  tube('K3  ·  bridge register',1.207,.562,-16.47,-14.781,cu,upr,p,n=48)
  base(p,-15.015)
 # Minute double-drum drive. Distant row and the front spindle are carried
 # from the same keyed column. End gear lies behind the barrel.
 low,high=-36.956,-34.55
 legs=[(65.173,24.648),(64.256,50.57),(87.74,33.736)]
 for zz in (low,high):bridge('minute scale bridge',whls,zz,legs,[.973,.788,.788,.788],wide=1.863,finish=dural)
 bridge('minute counter return',wpts[-1:],-21.47,[legs[0],legs[-1]],[.976],wide=2.081,finish=oxide)
 for j,p in enumerate(legs):
  groupz=[low,high] if j==1 else [low,high,-21.47]
  post(p,groupz,(-1,))
  base(p,groupz[-1])
selector_plates()
