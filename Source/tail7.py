"""Mount counter pickup, decimal train and cam returns. The dry-fit offsets
are explicit; they do not define press-fit classes or historical tolerances."""
def anchors7():
 saved=random.getstate();random.seed(4007)
 def swapbolt(pa,source,tip,depth,sz,q=I):
  c=[o for o in pa.children if o.name.startswith('A · screw') and (o.location-V(source)).length<.072]
  assert len(c)==1,(pa,source,c)
  z=c[0];old=z.rotation_quaternion.copy()
  old_stud=next(ob for ob in z.children if ob.name.startswith('Stud •'))
  temp=fasten('fixture',tip,pa,depth,sz,q,thread=2.31)
  new_stud=next(ob for ob in temp.children if ob.name.startswith('Stud •'))
  replace(old_stud,new_stud);remove(temp);mount(z,tip,pa,old)
  for ob in [z,*z.children]:attr(ob,'桥架贯穿螺钉；沿原孔加长至承力板',R,'H | 隐藏紧固关系推定')
 deck=O['BD  ·  dial bearer']
 # For intermediate builds on already saved masters too, clear the *entire*
 # K3 stroke by boring the finished deck (after the window fillets).
 # 40 teeth, module .33, addendum 6.930 mm, axial travel 1.872 mm.
 tagblock('85M  •  Minute wheel window','O06 M09 M20 | H','K3 分位选轮通口，给全周齿顶和轴向行程让位。',deck.parent)
 machine(deck,ring('_clearance',7.282,4.1,steel,(95.,12.,-32.1),deck.parent,n=144,be=0))
 deck['K3_radius_mm']=7.282;deck['K3_sweep_mm']=1.872
 pa=O['K3  ·  carrier bridges']
 src='M02 M08 M09 M11 | H K3 与圈数支架定位由原轴距及孔位推定'
 tagblock('90P  •  Decimal carrier feet',src,'K3 的十分位支座：原有对穿孔接到显示层底板，以隔柱让开两面惰轮。',pa)
 for p in [(90.931,.833),(100.873,-9.197)]:
  boring7(deck,pa,(*p,0),-33.5,-30.5,.571)
  post7('K3  ·  rear stay',pa,p,-35.997,-32.858,1.284,.562,dural)
  swapbolt(pa,(*p,-35.987),(*p,-31.344),6.131,.711)
 pa=O['V0  ·  timing arm'].parent
 tagblock('92G  •  Orbit counter stays',src,'圈数累计的输入支架和最后一级双板分别经铣削角座抵至显示承板。',pa)
 # A stepped bracket cut back behind the shoulder of the V0 gear.
 p=(20.63,-24.11)
 a=clean(yzslot(p,(5.85,-29.36),1.786)|rect(4.011,4.109,.226,29.3315,5.85),.46)
 a-=yzdisc(p,.627)
 a-=yzslot((12.94,-27.27),(16.73,-25.72),.683)
 ob=yzplate('V0  ·  timing bracket',a,6.61,alu,102.968,pa,.061)
 machine(ob,block('Mill',(5.322,15.75,16),steel,(100.1,18.181,-27),pa,be=0))
 for x0 in (102.314,):
  q=(x0,5.812)
  boring7(deck,pa,(*q,0),-33.4,-31.,.607)
  boring7(ob,pa,(*q,0),-32.,-26.9,.606)
  fasten('V0  ·  deck stay',(*q,-32.856),pa,5.238,.785,INV)
 fasten('V0  ·  axial screw',(107.497,*p),pa,4.331,.805,RX)
 # Reuse the second of the existing shoulder holes. Do not place a
 # loose fastener behind a simulated post.
 xend=129.051;anchor=(-27.33,-36.367)
 low=rect(9.31,4.547,.78,xend-4.655,anchor[0])
 ob=plank('V  ·  cross-drilled angle',low,5.371,dural,(0,0,-35.5485),pa,be=.173)
 boring7(ob,pa,(0,*anchor),119.12,129.92,.662,RX)
 swapbolt(pa,(119.731,*anchor),(129.073,*anchor),12.974,.89,RX)
 q=(126.688,-27.33)
 boring7(deck,pa,(*q,0),-33.4,-31.,.681)
 boring7(ob,pa,(*q,0),-35.238,-32.6,.682)
 fasten('V  ·  corner lock',(*q,-31.343),pa,3.701,.869)
 # Corner drilled for the cross pin and relieved below its inner seat.
 boring7(ob,pa,(122.788,-27.33,0),-35.194,-32.5,.71)
 attr(deck,deck.get('Function','')+'；K3 全行程选轮开口 r=7.282 mm 及圈数支架孔 H',deck.get('Ref','')+' / '+src)
 # Thin retainer plate fixed to the latitude trunnion. Bronze sleeve and
 # sliding pilot are distinct surfaces; the spring can compress freely.
 src='M16 M21 M23 O16 | H 凸轮、齿条、弹簧导座功能及位置推定'
 role='支承凸轮从动齿条的回位弹簧，导杆可在青铜衬套中沿 Z 滑动。'
 pa=O['LAT  ·  linear guide'].parent
 tagblock('89G  •  Latitude return saddle',src,role,pa)
 base=O['Trunnion frame']
 xs,ys=O['LAT  ·  linear guide'].location[:2]
 # Angle stock, plate along X/Y. Use one radial locating screw at each end.
 f=rect(4.192,10.533,.486,-113.556,ys)-disk(xs,ys,1.307,64)
 bar=plank('φ  ·  return rail',f,.912,dural,(0,0,-78.26),pa,be=.064)
 for dy in [-3.578,3.578]:
  pt=(0,ys+dy,-78.26)
  for o in (bar,base):boring7(o,pa,pt,-118.733,-110.994,.305,RX)
  fasten('φ  ·  guide stay',(-111.437,*pt[1:]),pa,6.348,.37,RX,thread=1.72)
 attr(base,base.get('Function','')+'；纬度弹簧座孔 H',base.get('Ref','')+' / '+src)
 # Fold toward the solid material below the longitude sideplate's fork.
 pa=O['LON  ·  linear guide'].parent
 tagblock('89H  •  Longitude return saddle',src,role,pa)
 base=O['P1  ·  drilled sideplate']
 xs,ys=O['LON  ·  linear guide'].location[:2]
 # The long web and mounting flange share one folded profile.
 path=Polygon([(41.378,8.006),(60.105,8.006),(60.105,17.877),
    (58.917,17.877),(58.917,9.653),(58.218,8.974),(41.378,8.974)])
 bar=plank('λ  ·  return angle',path,9.816,dural,(0,ys,0),pa,RY,be=.072)
 boring7(bar,pa,(xs,ys,0),-9.72,-7.23,1.314)
 for dy in (-2.807,2.807):
  pt=(0,ys+dy,-15.42)
  for o in (bar,base):boring7(o,pa,pt,58.2,62.68,.589,RX)
  fasten('λ  ·  guide stay',(58.892,*pt[1:]),pa,3.04,.747,RX@INV)
 machine(bar,plank('_lighten',slot((48.47,ys),(54.976,ys),2.091),3.,steel,(0,0,-8.5),pa,be=0))
 attr(base,base.get('Function','')+'；经度回位桥座孔 H',base.get('Ref','')+' / '+src)
 random.setstate(saved)
anchors7()
