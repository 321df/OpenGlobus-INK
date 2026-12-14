"""Bored side frames, journals and bridge seats. In-board pinions remain between the plates."""
PR='M01 M13 M20 M23 O01 O16 O24 | B/H • thicknesses, apertures and fastening pattern'
frameassy=assembly('85  •  FRAMES   /   BEARINGS',PR,'左右承力板、固定销、轴套和止推垫。钻孔由转轴坐标生成。')
postsA=[(-76.,-105.),(-76.,-21.),(76.,-105.),(76.,-21.),(5.285,-118.047),(26.657,-116.861),(61.,-40.)]
postsB=[(1.8,-100.5),(64.,-99.8),(65.,-73.),(13.5,-69.5)]
for pt0 in postsA[:]:
 if pt0==(61.,-40.):postsA.remove(pt0)
plates={};pads={};lugs=[(-59.03,-112.3),(-46.78,-112.3)]
PAfeet=(13.547,33.823,40.325)
def loading(i):
 data_=[]
 for k,sr in network.r.items():
  p=sr.p
  if k=='OR' or k=='OUT' or k=='E4' or k=='J8' or k.startswith('D') and k[-1] in ('A','B'):continue
  if k=='IN':
   if i==0:data_.append((k,p,5.745))
   if i==1:data_.append((k,p,1.807))
   continue
  xplane=[29.25,61.15,64.95,96.85][i]
  if sr.span[0]-.001>xplane or sr.span[1]+.001<xplane:continue
  if k in ('T','S','I61','I62','I63','F4','F6','U1','U2','U3') and i>1:continue
  if k=='F4' and i==0 or k in ('J5','S','K','I61','I62','I63','F6','I1','I3') or k[0] in ('D','J','L','T','F','U','X','Z','M','P','R','C','I','Q','N'):
   data_.append((k,p,(1.836 if i==3 and k=='D02C' else .902 if k=='J5' else sr.r)+.036))
 return data_
def body_plate(i,loc,pins,fix,xtra=None):
 left=i%2==0
 if i<2:
  horiz=rect(109.5,166.,4.45,62.5,0)
  # Relief chips on the front edge either side of the direction shaft.
  for yy0 in [-40,1,37]:
   horiz-=rect(9,21.5,2.45,8.3,yy0)
  windows=[(50,-66,11.65),(51,-89,9.83),(26,-72,9.67),(16,-60,7.44),(7,-21,6.5),(-7,-26,7.69),(35,-23,6.83),
  (36,-51,6.86),(0,-95,9.22),(-19.9,-97.2,7.22),(-25.,-27,6.56),(-31.2,-45,4.1),(-55,-38,6.28),(-65,-67.5,7.52),(-53,-87.2,8.64),(-41,-91,5.42),(-72.63,-47,5.53),(64,-34,6.52)]
  allow=[((65,-63),(65,-96),4.68),((25,-70),(37,-80),4.28),((-69,-30),(-69,-36),3.62),((10,-58),(13.5,-80),3.763)]
  # The lower two round openings on the outward face of P1 are well seen in M13.
  # Stock carries on to the return lip at the rear edge. Only a local bridge ear is needed at P0.
  # O24 and M23 expose two drilled spacers either side of the D09 gear.
  for py,pz in fix[4:6]:horiz|=rect(13.24,11.4,3.85,-pz-1.27,py)
  if i==1:
   horiz|=rect(10.73,68.41,3.302,116.668,-32.44)
   windows=[hole for hole in windows if (hole[0],hole[1]) not in {(-19.9,-97.2),(-41,-91),(-53,-87.2)}]
   windows.extend([(-31.887,-110.518,8.443),(-10.78,-110.305,7.922)])
  if i==1:allow+=[((21.5,-20),(47,-20),3.36)]
 else:
  horiz=rect(38.1,77.2,3.12,86.2,30.8)
  if i==2:
   horiz=horiz|yzslot(network.r['R01'].p,(30.,-71.22),4.164)
  # Clear the rolling envelope of the motor barrel and the feed spindle.
  horiz-=rect(13.5,18,3.1,72.,-12.12)
  horiz-=rect(18.,15.,2.5,108.,-9.93)
  horiz-=rect(18.,11.,1.45,113.3,-.69)
  horiz-=rect(8.4,14.,1.59,65.,13.3)
  horiz|=yzdisc((13.5,-69.5),3.756)
  windows=[(43.,-80.,6.826),(16.55,-85.5,5.87),(30.,-96.72,4.04),(53.,-96.17,4.08),(6.,-95.5,3.706)]
  allow=[]
 prot=[yzdisc(p,max(4.1,r+2.26)) for k,p,r in pins]+[yzdisc(p,4.58) for p in fix]+[yzdisc(p,2.7) for p in xtra or []]
 preserve=unary_union(prot)
 protected=horiz.buffer(-2.253,quad_segs=8)
 for u in [yzdisc((y,z),r,80) for y,z,r in windows]+[yzslot(u,v,r) for u,v,r in allow]:
  cut=(u-preserve)&protected
  if i<2:cut=cut&horiz.buffer(-1.404,quad_segs=7)
  cut=cut.buffer(-.782,quad_segs=5).buffer(.782,quad_segs=5)
  if cut.is_empty or cut.area<12:continue
  face=(horiz-cut)
  if face.geom_type=='Polygon' and face.is_valid:horiz=face
 horiz=clean(horiz,.51)
 # Round off narrow tongues between adjacent inspection windows before drilling.
 if i<2:
  outer=horiz.buffer(-.133,quad_segs=6).buffer(.133,quad_segs=6)
  if outer.geom_type=='Polygon':horiz=outer.simplify(.00087)
 for k,p,ri in pins:
  rb=ri+(.645 if ri>=4 else .774)
  hole=yzdisc(p,7.164,176) if i==1 and k=='T' else yzdisc(p,rb+.031,76)
  assert horiz.contains(hole),(i,k,p,horiz.distance(hole))
  horiz-=hole
 for p in fix:horiz-=yzdisc(p,1.004)
 for p in xtra or []:horiz-=yzdisc(p,.843)
 if i==1:
  horiz-=yzdisc((75.65,-42.6),3.338,76)
  for ctr in [(-49.348,-94.473),(-42.137,-90.483)]:
   bore=yzdisc(ctr,.856,72)
   assert horiz.contains(bore)
   horiz-=bore
 if i==2:
  horiz-=yzdisc(network.r['F6'].p,1.59)
  for yt in PAfeet:
   s3=yzdisc((yt,-103.084),.672,52)
   assert horiz.contains(s3)
   horiz-=s3
 tagblock('85  •  FRAMES   /   BEARINGS',PR,'D1–D3 校正夹板' if i>1 else 'D4–D10 计算夹板',frameassy)
 pa=group(['A  ·  inner plate','B  ·  outer plate','C  ·  timing base','D  ·  timing cover'][i],N,frameassy)
 plates[i]=pa
 v=yzplate('P%d  ·  drilled sideplate'%i,horiz,2.04,oxide if i in (0,3) else champ,loc,pa,.088)
 v['Hole_count']=len(pins)
 for j,(k,p,ri) in enumerate(pins):
  rb=ri+(.645 if ri>=4 else .774)
  # Outboard bronze rim, oil trap, slit washer. Metal at x≥63.8 stays clear of starboard feed.
  q0=Q(Y,-pi/2) if left else RX
  u=group('P%d  ·  '%i+k+' / bearing',(loc,*p),pa,q0)
  u['Station_code']=k
  depth=1.452
  if k=='J5' and i==1:depth=1.288
  if k in ('I61','I62','I63','S','P1','P2'):depth=2.235
  if k=='R01' or k=='R02':depth=1.191
  if k=='T':depth=1.96
  if k=='IN' and i==1:
   depth=3.352
   inward=turn('P1  ·  blind socket',[(ri,-depth),(rb-.066,-depth),(rb,-depth+.075),(rb,1.05),(rb+.39,1.05),(rb+.47,1.108),(rb+.47,1.407),(rb+.36,1.49),(0,1.49),(0,.98),(ri,.98)],nickel,u)
  else:
   if k in ('U1','U2','U3'):depth=1.036
   if k in ('I61','U2'):rb-=.168
   turn('P%d  ·  '%i+k+' / bronze cup',[(ri+.07,-depth),(rb-.119,-depth),(rb,-depth+.091),(rb,1.04),(rb+.378,1.04),(rb+.455,1.114),(rb+.455,1.342),(rb+.327,1.443),(ri+.111,1.443),(ri,1.299),(ri,-depth+.1)],cu if k.startswith('D') else nickel,u,n=72)
  if k=='IN' and i==0:continue
  if k in ('U1','U2','U3'):continue
  if i==3 and k in ('D01C','D02C','D03C'):continue
  if k not in ('T','F4','F6','IN','R01','R02','R03') and not (k in ('P3','N4','Q3') and i==0):
   # Oil hole and iridescent central journal face; centre shafts do not penetrate the cover.
   tube('P  ·  end insert',ri-.065,0,1.461,1.668,steel,u,be=.055,n=40)
   tube('P  ·  witness pit',.354,.16,1.688,1.72,blueblack,u,be=.011,n=32)
  if k in ('D05C','D07C','D08C','D09C','D10C','D01C','D03C','D04C'):
   z1=1.733
   # Detachable cover ring around the recessed oil insert.
   tube('P  ·  seal',ri+.383,ri+.065,1.46,1.62,redlac,u,n=64,be=.041)
 return pa
for ii,xx in enumerate([29.25,61.15,64.95,96.85]):
 pads[ii]=loading(ii)
 body_plate(ii,xx,pads[ii],postsA if ii<2 else postsB,lugs if ii==1 else [])
 print('Plate',ii,len(pads[ii]),flush=True)
def spacers(pt,xx,xr,i,drilled):
 # Escutcheon sleeves locate the two sides. On the rear pair a cross-drill accepts the assembly tool (M23).
 pa=group('P  ·  bridge %02d'%i,(xx,*pt),frameassy,RX)
 hh=xr-xx
 d=3.63 if drilled else 3.19
 prof=[(1.05,1.049),(d,1.049),(d+.09,1.158),(d+.09,2.128),(d,2.211),(d-.437,2.211),(d-.589,2.379),(d-.589,hh-2.379),(d-.437,hh-2.211),(d,hh-2.211),(d+.09,hh-2.128),(d+.09,hh-1.158),(d,hh-1.049),(1.05,hh-1.049)]
 spacer=turn('P  ·  distance post',prof,dural,pa)
 if drilled:
  if 'post' not in meshes:
   tool=ring('Mill',.858,8.,iron,(0,0,hh*.5),pa,RX,be=0,n=48);machine(spacer,tool);meshes['post']=spacer.data
  spacer.data=meshes['post'];rounded(spacer,.028)
  attr(spacer,'P0 到 P1 的定距支承。侧向小孔可见，用途及螺接方式未证实。','M13 M23 O24 | H • end fixings','B | M23、O24 孔心投影定位。深度按 M13 边缘、斜视和齿顶包络估算。')
 for sg in (0,1):
  if sg==0 and xx<50 and i==4:
   # Flush shoulder under the potentiometer instead of a protruding head.
   tube('P  ·  shoulder',1.78,1.071,-1.324,-1.039,steel,pa)
   continue
  if (xx>50 and not sg) or (xx<50 and sg and pt[0]>0 and pt[1]<-64. and pt[0]<70 and not drilled):
   tube('P  ·  shoulder',1.91,1.071,-1.36 if not sg else hh+1.04,-1.04 if not sg else hh+1.36,steel,pa)
   continue
  tapping((0,0,-1.041 if not sg else hh+1.041),pa,4.34,1.376,INV if not sg else I)
for j,pt in enumerate(postsA+postsB):
 tagblock('85  •  FRAMES   /   BEARINGS',PR,'承力间隔柱与可拆螺钉。',frameassy)
 spacers(pt,29.25 if pt in postsA else 64.95,61.15 if pt in postsA else 96.85,j,j in (4,5))
