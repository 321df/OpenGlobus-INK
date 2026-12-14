"""Mounting hardware. Windows are opened for moving envelopes on both sides,
bearing bosses register the arbors and cable bends are kept clear of gears."""
ch_ref='O01 O16 O24 M01 M08 M13 M19 M20 | B/H • concealed lands, mounting pattern and fasteners'
subfrm=assembly('85B  •  FRAME   /   RIGHT TIES',ch_ref,'盒形机架的立柱、角座和侧撑。立柱对照片确定，孔位和支承板按空间复建。')
chalk=colour('A • Anodised spacer',(.497,.504,.431),.56,.349)
postpts=[(124.088,80.865),(124.411,-81.355)]
for sign,(x0,y0) in zip((1,-1),postpts):
 pa=group('FR  ·  pillar '+('north' if sign==1 else 'south'),(x0,y0,0),subfrm)
 turn('FR  ·  distance column',[(1.147,-105.421),(2.857,-105.421),(2.955,-105.284),(2.955,-101.902),(2.772,-101.781),(2.772,-86.213),(2.646,-86.038),(2.646,-42.643),(2.784,-42.498),(2.784,-14.388),(2.549,-14.284),(2.516,-14.095),(2.516,-12.689),(2.276,-12.495),(1.147,-12.495)],chalk,pa,n=72)
 tube('FR  ·  pillar shoulder',3.052,2.821,-15.634,-14.497,nickel,pa,n=56)
 tube('FR  ·  pillar foot',3.317,1.174,-12.439,-11.694,cu,pa,n=64)
 pad0=rect(11.103,7.748,1.477,x0,y0-sign*.812)-disk(x0,y0,1.17)
 pad0-=rect(14.,6.365,.151,x0,sign*86.418)
 plank('FR  ·  pillar plate',pad0,5.996,dural,(0,0,-8.627),subfrm,be=.116)
 tube('FR  ·  red lock band',2.98,2.807,-16.126,-15.741,redlac,pa,n=64,be=.06)
 tube('FR  ·  bottom thread',1.098,0,-18.359,-5.911,steel,pa,n=48)
# Aft cross-member tying the two right cheeks into the individual modules.
subtop=slot((76.516,79.158),(132.45,81.32),3.142)|slot((68.842,74.711),(76.516,79.158),3.142)
subtop-=slot((95.477,79.68),(116.529,80.889),1.275)
for xy0,rb in [((68.842,74.711),1.264),(postpts[0],1.139)]:
 subtop-=disk(*xy0,rb)
for x0,y0,r0 in [(90.31,76.61,2.196),(99.7,75.30,2.168),(126.3,75.30,2.168),(131.65,75.09,2.108)]:
 subtop-=disk(x0,y0,r0)
plank('FR  ·  socket bridge',subtop,2.031,champ,(0,0,-106.509),subfrm,be=.108)
# Hexagon and two bright lands in O16. Extent and attachment to the plate remain hypotheses.
tagblock('85F  •  FRAME   /   CONNECTOR SUPPORTS','O24 O16 E16 | B/H • insert, two lower seats','插座两颗沉头螺钉下方的螺纹立柱和垫座。对角支承由实照，后方座深按间隙配合。',subfrm)
pillarRS=group('FR  ·  RS32 fits',N,subfrm)
sspt=(132.45,43.46)
rs6=tube('FR  ·  hex pillar',2.815,1.421,-106.33,-95.403,steel,pillarRS,sspt,n=6,be=.149)
rs6.rotation_quaternion=rz(.118)
attr(rs6,grade='B | O16 E16 六角外形。H | 下端座和长度。')
for z0,z1 in [(-107.564,-106.372),(-95.369,-94.528)]:
 tube('FR  ·  bright land',2.768,1.236,z0,z1,alu,pillarRS,sspt,n=60,be=.108)
fasten('FR  ·  riser screws',(*sspt,-93.675),pillarRS,5.575,1.324,I,nickel)
tube('FR  ·  insert',2.117,1.421,-105.456,-103.624,steel,pillarRS,(68.842,74.711),n=6,be=.102)
tagblock('85B  •  FRAME   /   RIGHT TIES',ch_ref,'立柱的下端折边和连接螺钉。',subfrm)
# Folded return of the right stop bracket. A recessed fastener runs into each long pillar.
rearfoot=rect(9.689,6.38,1.275,122.798,-81.355)|rect(5.371,6.36,.114,120.637,-81.355)
rearfoot-=disk(*postpts[1],1.168)
plank('FR  ·  boss for south post',rearfoot,2.131,oxide,(0,0,-106.563),subfrm,be=.102)
fasten('FR  ·  lower tie screw',(*postpts[1],-107.673),subfrm,7.162,1.327,INV)
fasten('FR  ·  upper tie screw',(*postpts[0],-109.241),subfrm,8.261,1.008,INV)
# Side supports share the yoke centres. Machine the pulse windows clear of the rollers.
tagblock('85C  •  FRAME   /   PULSE CAGE',ch_ref,'棘轮与线圈的固定侧板，开窗露出棘爪。上、下两个脉冲机构以固定侧架支撑。',subfrm)
maggroup=group('FR  ·  solenoid support',N,subfrm)
for sg1 in [-1,1]:
 ey=sg1*52;ez=-56+sg1*.3
 landx=94.864 if sg1<0 else 92.684
 # Rear secondary spider. A square inspection cut reveals the full actuating ratchet.
 h0=rect(42.781,64.41,2.444,55.916,sg1*38.45)
 h0-=yzslot((sg1*27.77,ez),(sg1*38.151,ez),13.276)
 h0-=rect(18.627,16.129,3.516,-ez,sg1*54.544)
 h0-=yzslot((sg1*12.02,ez+1.32),(sg1*21.474,ez-.423),6.946)
 h0-=rect(4.864,15.246,.72,37.359,sg1*12.727)
 if sg1<0:
  h0-=yzdisc(network.r['F6'].p,2.045)
  h0-=yzslot((-13.237,-42.3),(-24.115,-42.3),2.119)
 else:
  h0-=yzdisc((65.,-73.),3.738);h0-=rect(13.938,21.597,1.081,76.347,11.914)
  h0-=rect(63.,21.872,1.275,53.122,9.21)
 pfix=[]
 for k in [-1,1]:
  for u in [-1,1]:
   p=(ey+8*k,ez+11.8*u);pfix.append(p)
   h0|=yzdisc(p,2.656)
   h0-=yzdisc(p,.821)
   xring('FR  ·  yoke stand-off',p,90.477,landx-.806,1.72,.86,chalk,maggroup)
   tapping((landx+.814,*p),maggroup,landx-89.791,1.121,RX)
 day0=clean(h0,.216)
 if day0.geom_type!='Polygon':day0=max(day0.geoms,key=lambda p:p.area)
 yzplate('FR  ·  pulse cheek '+str(sg1),day0,1.541,oxide,landx,maggroup,.11)
 # Folded upper and lower returns onto the magnet yokes.
 for zsign in [-1,1]:
  p0=(ey,ez+11.8*zsign)
  xring('FR  ·  yoke shoe',p0,89.074,landx-.821,1.096,.584,dural,maggroup,.107)
# Front/rear journals of the hour-hundredth drive. Slots are functional die-cut bridges.
tagblock('90G  •  SETTING   /   TRANSFER BRIDGES',fineref,'前三根传动轴及复合轮共用轴承桥。后部小轮和输入轴的推力座。',anchor3)
upr=group('K3  ·  carrier bridges',N,anchor3)
fastA=[(96.433,22.915),(125.927,30.76),(132.316,59.942)]
hooks=unary_union([slot(p,q,2.317) for p,q in zip(pts3,pts3[1:])]+[slot(p,q,1.997) for p,q in zip([pts3[0],pts3[2],pts3[3]],fastA)])
for p in pts3:hooks-=disk(*p,1.562)
for p in fastA:hooks-=disk(*p,.701)
plank('K3  ·  front bridge',clean(hooks,.22),1.283,champ,(0,0,-7.791),upr,be=.108)
for p in pts3:
 tube('K3  ·  front bush',1.509,1.013,-8.775,-6.894,cu,upr,p,n=48)
 tube('K3  ·  front lip',1.697,1.057,-9.163,-8.817,nickel,upr,p,n=48)
for p in fastA:
 tapping((*p,-8.463),upr,2.941,.88,INV)
 tube('K3  ·  spacer',1.761,.688,-7.104,-5.16,steel,upr,p,n=48)
backstrip=unary_union([slot(p,q,2.102) for p,q in zip(pts1[:2],pts1[1:3])])
for j,p in enumerate(pts1[:3]):
 rb0=1.613 if j==0 else 1.361
 backstrip-=disk(*p,rb0+.032,64)
 tube('K3  ·  back thrust race',rb0,1.049 if j==0 else .792,-42.627,-41.238,cu,upr,p,n=48,be=.073)
 tube('K3  ·  back lip',rb0+.22,1.057 if j==0 else .773,-41.192,-40.899,nickel,upr,p,n=48,be=.064)
backstrip-=disk(*pc.cams[1].p,1.784,64)
plank('K3  ·  inboard bridge',clean(backstrip,.14),1.348,dural,(0,0,-41.933),upr,be=.08)
run('select_bridges')
# Unit drum brackets. The pressed bearing side faces have cross-tie extensions to the front casting.
tagblock('85D  •  FRAME   /   REGISTER CLIPS',ch_ref,'数字轮组横档与表板间的压板、套管和定位螺钉。',subfrm)
counter_hooks=[set() for _ in range(3)]
for j,pt in enumerate([((68.05,105.95),-32.,10.25),((76.03,105.97),-67.08,9.758),((73.47,114.53),56.,10.988)]):
 before_clip=set(O)
 xs,y0,span=pt
 for i,x0 in enumerate(xs):
  ex=1 if i else -1
  for ss in [-1,1]:
   yy=y0+ss*span
   bar=rect(4.984,4.191,.714,x0+ex*2.724,yy)-disk(x0+ex*3.279,yy,.682)
   plank('FR  ·  register foot',bar,1.958,chalk,(0,0,-6.945),subfrm,be=.176)
   tapping((x0+ex*3.279,yy,-7.959),subfrm,2.629,.891,INV)
   tube('FR  ·  blind socket',1.484,.693,-5.929,-5.146,chalk,subfrm,(x0+ex*3.279,yy),n=44,be=.081)
   tube('FR  ·  foot pad',1.617,0,-5.121,-5.034,cu,subfrm,(x0+ex*3.279,yy),n=44,be=.012)
   inset0=[7.794,7.494,8.244][j]
   foot=rect(2.444,span+.931-inset0,.392,9.24,y0+ss*(span+.931+inset0)/2)
   foot-=yzdisc((yy,-9.49),.503)
   yzplate('FR  ·  return on cheek',foot,1.309,champ,x0,subfrm,.076)
   xring('FR  ·  tie rivet',(yy,-9.49),x0-.736,x0+.736,.468,0.,nickel,subfrm,.04,40)
 counter_hooks[j]=set(O)-before_clip
