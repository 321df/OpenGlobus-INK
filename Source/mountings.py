"""Peripheral dial supports. Hidden folded ends are assembly inferences,
not original production drawings. Coordinates are millimetres."""
refseat='M01 M20 O01 O16 O24 E03 E04 | H • concealed joints, supporting lands and fastener patterns'
tagblock('97D  •  INDICATORS   /   END SUPPORTS',refseat,'经纬度双侧轴承的固定耳及折边。跨过旋转轮缘接到框架。',O['J • Perimeter cassette'])
insta=group('Q  ·  end support LON',N,O['J • Perimeter cassette'])
# Folded clamping tabs. Face end of each bridge is visible outside the rotating sleeve.
for sy0,ys,yb0 in [(-1,68.89,65.553),(1,82.11,84.302)]:
 xx=-45.471
 # Distinct arms on opposite sides. The outward one seats under the upper rail.
 ze0=-11.653 if sy0==1 else -5.116
 ybase=ys+.562*sy0
 ylo0,yhi0=sorted([ybase,yb0+1.113*sy0])
 p0=rect(6.614,yhi0-ylo0,.466,xx,(ylo0+yhi0)/2)|disk(xx,yb0,1.635)
 p0-=disk(xx,yb0,.721,48)
 plank('Q  ·  pressed ear',p0,1.439,dural,(0,0,-18.792),insta,be=.104)
 tube('Q  ·  anchor post',1.497,.763,-18.02,ze0,lightalloy,insta,(xx,yb0),n=48,be=.092)
 tapping((xx,yb0,-19.557),insta,ze0+19.49,.942,INV)
 block('Q  ·  return bend',(6.682,.944,3.231),dural,(xx,ys,-14.581),insta,be=.127)
# West side, a saddle wraps both sides of the latitude dial and fastens to the rear tie.
instb=group('Q  ·  end support LAT',N,O['J • Perimeter cassette'])
for sd0,xx in [(-1,-134.8),(1,-119.4)]:
 pb0=(-63.,-57.831)
 p0=yzslot((-48.341,-57.8),pb0,2.274)-yzdisc(pb0,.731)
 p0-=yzslot((-52.766,-57.803),(-58.482,-57.812),.777)
 yzplate('Q  ·  pierced leg',p0,.994,dural,xx,instb,.089)
 if sd0==-1:
  xring('Q  ·  lat spacer',pb0,-134.248,-129.731,1.541,.744,champ,instb,.081)
 tapping((xx+sd0*.564,*pb0),instb,5.816 if sd0<0 else 2.62,.943 if sd0<0 else .704,RX@Q(Y,pi*(sd0<0)))

# A cross tie with a genuine tubular bore spanning both return plates.
xring('Q  ·  bottom tie',pb0,-129.669,-119.956,2.353,.775,nickel,instb,.171)
block('Q  ·  mounting web',(9.363,3.117,1.404),nickel,(-124.932,-63.,-60.932),instb,be=.151)
# Light/shadow idlers have an L-foot carrying each of the two perpendicular journals.
tagblock('97E  •  INDICATORS   /   INDEX BRACKETS',refseat,'两组明暗调节轴的正交支座和定位螺钉。轴承外套固定，输入盘可转。',O['J • Perimeter cassette'])
for j,xx in enumerate((-88.,-4.)):
 ps0=group('S%d  ·  return angle'%j,N,O['J • Perimeter cassette'])
 side=1 if j else -1
 center0=-79.712 if j else -80.094
 sh0=-20.968
 flange=rect(7.373,10.227,.96,xx,-17.948)-disk(xx,sh0,1.573)
 flange-=disk(xx-side*5.317,-14.839,2.216)
 flange-=slot((xx-1.253,-17.536),(xx+1.253,-17.536),.786)
 plank('S  ·  lower bearing plate',flange,1.271,oxide,(0,center0,0),ps0,RY@Q(X,pi),be=.092)
 foot0=(xx+side*2.336,-69.799)
 ee=(xx,-76.0)
 a0=unary_union([slot(ee,foot0,2.716),slot(ee,(xx,center0+2.467),1.777)])-disk(*ee,1.691)-disk(*foot0,.73)
 a0-=rect(8.328,5.096,.06,xx,center0-1.866)
 p3toe=(-46+side*51.125,-70.06)
 a0|=slot(foot0,p3toe,2.116)-disk(*foot0,.73)-disk(*p3toe,.781)
 tapping((*p3toe,-14.536),ps0,5.326,.959)
 plank('S  ·  upper fork',clean(a0,.153),1.26,oxide,(0,0,-15.211),ps0,be=.079)
 tube('S  ·  collar',1.873,.771,-14.529,-5.127,nickel,ps0,foot0,n=45)
 tapping((*foot0,-15.883),ps0,9.853,.91,INV)
# A removable stand-off through the eye visible on the right end of E03.
tagblock('95D  •  CONTROL   /   CARD SUPPORTS',refseat,'板端金属孔的支柱和固定耳，孔位按照片，背部的固定方式按空间重建。',deck)
xx,yy=EC(991,172)
tube('EC  ·  standoff',1.938,1.101,-11.251,-1.289,lightalloy,deck,(xx,yy),be=.105)
tube('EC  ·  flange washer',2.079,1.096,1.284,1.607,cu,deck,(xx,yy))
tapping((xx,yy,1.644),deck,13.427,1.394)
p0=rect(5.487,8.915,.744,xx,yy+2.241)-disk(xx,yy,1.074,48)
plank('EC  ·  carrier angle',p0,1.187,dural,(0,0,-11.887),deck,be=.089)
