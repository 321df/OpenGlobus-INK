"""Cable routes. Physical reconstructions of the visible bundles, NOT pin assignment.
Local normal frame transported by the shortest rotation between tangents.
The separable plugs and short harnesses stay with their subassemblies in the inspection views.
"""
harnref='E04 E16 M01 M13 M14 M20 O01 O16 O24 | B/H • visible harness routes; H • terminations'
weaves=assembly('99  •  WIRING   /   LOOMS',harnref,'按实物位置分束，分支与交界点推定。线色参照照片。未建立电气网络。',pa=B)
flake=colour('A • Waxed thread',(.595,.461,.248),.056,.529)
rain=colour('A • Mint lacing',(.092,.318,.257),.101,.419)
almond=colour('A • Stoved varnish',(.638,.515,.316),.183,.282)
seafoam=colour('A • Silk green',(.193,.397,.308),.082,.332)
duck=colour('A • Grey braid',(.296,.46,.435),.115,.438)
rubber=colour('A • Rubber sheathing',(.0098,.0101,.0127),.04,.317)
pink2=colour('A • Silk peach',(.659,.426,.365),.064,.432)
spice=colour('A • Impregnated cord',(.472,.229,.076),.104,.472)
fawn=colour('A • Old ivory wire',(.655,.579,.48),.092,.399)
def clip3(pts,r=2.6,maxedge=4.75):
 # A rational fillet with a 1:cos(half-angle):1 quadratic. Trim to the available straight section.
 x=[V(t) for t in pts]
 def insert(a):
  ll=(a-q[-1]).length
  if ll<.001:return
  p=q[-1];ct=ceil(ll/maxedge)
  for i in range(1,ct+1):q.append(p.lerp(a,i/ct))
 q=[x[0]]
 for j in range(1,len(x)-1):
  p=x[j];v=p-x[j-1];w=x[j+1]-p
  a=v.normalized();b0=w.normalized();h=a.angle(b0,0.)*.5
  if h<.008:insert(p);continue
  rad=(r[j-1] if type(r) in (list,tuple) else r)
  t=min(.478*v.length,.478*w.length,rad*tan(h))
  c=cos(h);v0=p-a*t;v1=p+b0*t;insert(v0)
  ct=max(5,int(23*h))
  for k in range(1,ct+1):
   u=k/ct;d=1.-u
   insert((v0*(d*d)+p*(2*c*d*u)+v1*(u*u))/(d*d+2*c*d*u+u*u))
 insert(x[-1])
 return q
def guides(pt,n0=None):
 prev=None;reserve=[]
 for j,p in enumerate(pt):
  e=(p-pt[j-1]).normalized() if j else V(N)
  t=(e+((pt[j+1]-p).normalized() if j+1<len(pt) else V(N))).normalized()
  if prev is None:
   n=V(n0 or (Y if abs(t.y)<.87 else X));n=(n-t*t.dot(n)).normalized();s=0.
  else:
   n=prev.rotation_difference(t)@n;s+=(p-pt[j-1]).length
  l=t.cross(n).normalized();n=l.cross(t).normalized();prev=t
  reserve.append((s,p,t,n,l))
 return reserve
def pcord(name,pts,ra,ma,par,smooth=2):
 ob=cord(name,pts,ra,ma,par,False);ob.data.bevel_resolution=smooth
 return ob
def silkstrand(name,pts,ra,ma,par,r=1.221,res=2):
 return pcord(name,clip3(pts,r),ra,ma,par,res)
def tieclip(pa,frame,radius,thread,ma,twice=True,wick=0.):
 s,p,t,n,l=frame
 axes=Matrix([n,l,t]).transposed().to_quaternion()
 loop0=toroid('W  ·  waxed tie',pa,p,radius,thread,ma,axes,48,9)
 if twice:
  p2=p+t*(2.314*thread)
  toroid('W  ·  double hitch',pa,p2,radius,thread,ma,axes,48,9)
  if wick:
   q=p+n*((radius+2.12*thread)*cos(wick))+l*((radius+2.12*thread)*sin(wick))
   rodXY('W  ·  binding end',q-t*thread,q+t*(thread*3.97),thread*.937,ma,pa)
 return loop0
def braid(name,pts,par,wires,rad,spacing,rfil,twist=.004,band=None,pitch=0,tier=.158,k0=None,cover=None,n0=None,label=''):
 # spacing = radial distance to conductor centres. The whole cable is a set of independent strands.
 guided=guides(clip3(pts,rfil,.981),n0)
 rr=[rad]*len(wires) if not isinstance(rad,(list,tuple)) else rad
 N0=len(wires);full=max(rr)+spacing
 if k0:
  pcord(name+' • core',[h[1] for h in guided],k0[0],k0[1],par,3)
 for j,ma in enumerate(wires):
  path=[]
  for s,p,t,n,l in guided:
   ang=j*tau/N0+s*twist
   path.append(p+spacing*(n*cos(ang)+l*sin(ang)))
  ob=pcord(name+' • strand %02d'%(j+1),path,rr[j],ma,par,2)
  if label:ob['Function']=label
 if band:
  ties=band if type(band) in (list,tuple) else []
  if not ties and pitch:ties=np.arange(pitch*.57,guided[-1][0]-tier*3,pitch)
  for j,d in enumerate(ties):
   f0=min(guided,key=lambda tt:abs(tt[0]-d))
   tieclip(par,f0,full+tier+.066,tier,cover or flake,True,pi*.5 if j%3==1 else 0.)
 return guided
tagblock('99A  •  WIRING   /   BOARD',harnref,'端子汇接和固定绑线。背面轮廓据 E04，未核实电气端点。',deck)
board0=group('EC  ·  point to point',N,deck)
pinks=[pink2,leadpink,fawn,pink2,leadpink,leadpink,fawn,pink2,leadpink,leadpink,leadpink,pink2]
db0=braid('EC  ·  bus',[(-61.94,17.699,-3.923),(-44.,17.571,-3.77),(-23.,17.276,-3.835),(-6.,17.535,-3.72),(12.,17.542,-3.827),(37.,17.31,-4.033),(59.,17.652,-4.109),(68.45,17.67,-4.131)],board0,pinks,.219,1.007,5.,.00384,[3.88,11.43,18.05,25.,30.35,37.76,46.72,54.34,62.21,69.371,78.137,87.365,97.824,104.336,109.734,117.69,125.712],tier=.096,k0=(.717,fawn),n0=Y)
def labelpin(v):
 return st_points[v] if type(v)==tuple else contacts[v]
def rising(aa,dest,xout,h,ma=leadpink,sz=.221):
 x,y=labelpin(aa);x1=xout
 if aa in ('0F','2F','3F'):x-=.584
 z0=-1.747 if type(aa)!=tuple or aa[0]==3 else -1.998
 pts=[(x,y,z0),(x,y,h)]
 if dest:pts+=dest
 if y>15.52:
  pts+=[(x1,15.383,-3.162),(x1,15.721,-3.671)]
 else:
  pts+=[(x1,15.332,h),(x1,15.632,-2.898),(x1,15.726,-3.637)]
 return silkstrand('EC  ·  takeoff '+str(aa),pts,sz,ma,board0,1.621)
for j,xx in enumerate([-63.166,-59.316,-55.076,-47.011,-41.928]):
 rising(str(j)+'F',None,xx,-2.797,pink2 if j%2 else leadpink)
rising('4B',[(-36.21,.775,-2.34),(-34.218,5.187,-2.371)],-32.315,-2.315,fawn)
rising('PA',None,-28.413,-2.419)
for h0,xx in enumerate([-15.74,-18.95,-22.32]):
 rising((3,h0),None,xx,-2.245-.25*h0)
rising('R0A',[(-7.103,1.,-2.341),(-7.103,10.5,-2.342)],-7.977,-2.39)
rising('R0B',[(8.79,2.497,-2.276),(8.86,12.937,-2.626)],7.142,-2.391)
rising('R2A',[(13.761,-7.,-2.83),(13.18,-.71,-2.828),(10.545,3.8,-2.443),(8.61,9.961,-3.054),(7.933,14.226,-3.027)],8.429,-2.691,pink2)
for j in range(3):
 xbase=[20.736,35.2,50.048][j]
 rising((j,3),None,xbase-4.31,-2.619)
 rising((j,4),None,xbase+2.291,-2.652)
 rising((j,1),[(xbase-.61,10.06,-2.669)],xbase+.437,-2.688,fawn)
rising('R1B',[(44.567,4.334,-2.491),(44.61,10.32,-2.53)],43.591,-2.488)
rising('R2B',[(55.91,-8.046,-2.686),(56.774,-1.087,-2.937)],57.678,-2.691,fawn)
# RS connector, cut leads (as received by the researchers, E16). Sectioned free ends intentionally visible.
tagblock('99B  •  WIRING   /   RS32',harnref,'RS 后部焊杯、截短的黑色线束及两侧接线排。模拟拆下后的断头。针脚分配及使用数未知。',plug)
outsites=group('RS  ·  clipped leads',(113,-62,-116.39),plug,Q(Y,pi))
stubs=[]
for j in range(4):
 row=j+1
 for k in range(4):
  # The lowermost two cups are beneath the hard case lip, corresponding fingers omitted.
  if not j and k in [0,3]:continue
  x0=113+(k-(1. if j==0 else 1.5))*2.774;y0=62+(row-3)*2.645
  a0=(k-1.5)*.779
  z0=-103.242+(3-j)*1.207
  xx=113+a0;zz=-100.64+(1.5-j)*.782
  endy=80.025+.453*(j%3)+.188*k+cos((j+k)*1.836)*.927
  path=[(x0,y0,-106.969),(x0,y0,z0),(x0,y0+2.31,z0),(xx,71.755,zz),(xx,75.693,zz),(xx+.095*(k-1.5),endy-1.68,zz+.095*(1.5-j)),(xx+.275*(k-1.5),endy,zz+.49*(1.5-j))]
  silkstrand('RS  ·  clipped black lead',path,.302,rubber,outsites,1.217)
  d=(V(path[-1])-V(path[-2])).normalized()
  rodXY('RS  ·  cut surface',V(path[-1])+d*.017,V(path[-1])+d*.083,.177,cu,outsites)
  stubs.append(path)
for j,h0 in enumerate([73.019,73.431,73.841,74.251]):
 toroid('RS  ·  old lashing',outsites,(113,h0,-100.64),2.182,.184,spice,RY,52,10)
# Backside flag wires terminate under the varnishe​d cuffs, at the aft edge of the connector carrier.
for key,nn in [('A',7),('B',5)]:
 for j in range(nn):
  xx,yy,zz=plugsites[key,j,1]
  if key=='B' and j==4:continue
  offset=-1 if key=='A' else 1
  x0=xx+offset*(2.41+.727*j)
  zlo=(-95.164 if key=='A' else -99.863)+.158*j
  pts=[(xx,yy,zz-.87),(xx,yy,zlo-.621),(x0,yy+.148,zlo),(x0,74.14+.5*j,zlo),(xx+offset*(4.445+.617*(j-(nn-1)/2)),78.811,zlo)]
  if key=='A' and j in (2,3):
   dy0=69.092 if j==2 else 58.73
   pts=[(xx,yy,zz-.079),(xx,yy,-104.051),(xx-.77,yy,-104.064),(xx-1.167,dy0,-104.131),(x0,dy0,zlo-.379),*pts[-2:]]
  xe=xx+offset*4.445+offset*.604*(j-(nn-1)/2)
  zm=-91.439 if key=='A' else -96.661
  pts[-1]=(xe,78.715+.389*(j%2),zlo)
  pts.append((xe,78.936+.406*(j%2),zm))
  silkstrand('RS  ·  strip fan '+key+str(j+1),pts,.243,pink2 if (j%2) else fawn,outsites,1.278)
  if key=='A' and j in (2,3):continue
  ring('RS  ·  varnish',.4,.521,verd,(xx,yy,zz+.541),outsites,ri=.268,n=28,be=.064)
# Short varnished sleeves. Flexible disconnects separate the harness into replaceable branches.
def cuff(pa,a0,b0,r,h,mat,rings=2):
 d=V(b0)-V(a0);q=d.to_track_quat('Z','Y');p0=(V(a0)+V(b0))*.5
 ring('W  ·  bandage',r+h,d.length,mat,p0,pa,q,r,be=min(.124,h*.38),n=54)
 if rings:
  for al in [.187,.774]:
   toroid('W  ·  cuff edge',pa,V(a0)+d*al,r+h+.154,.128,cordlinen,q,52,10)
cuff(outsites,(132.562,79.049,-97.604),(132.563,79.064,-96.368),1.683,.36,seafoam,0)
cuff(outsites,(82.321,79.201,-92.676),(82.321,79.166,-91.256),2.487,.32,rain,0)
# Main bundle on the bottom and the right cheek. The rectangular arc behind the two bearing plates
# and the diagonal throw past the daily pulse solenoid are characteristic landmarks (M20, O16).
tagblock('99C  •  WIRING   /   PERIMETER',harnref,'由控制板沿下缘翻过齿轮支架，再转向侧壁和后插座。外观据照片，隐藏的分支和绑点按间隙重建。',weaves)
basewire=group('W  ·  perimeter bundle',N,weaves)
waxroute=[(5.67,-73.651,-112.81),(11.43,-73.67,-112.945),(20.68,-73.473,-114.55),(21.17,-73.577,-124.906),(38.09,-74.596,-125.417),(52.51,-75.532,-125.321),(68.05,-75.936,-125.373),(69.016,-76.889,-102.255),(68.223,-76.23,-82.343),(71.772,-76.091,-72.166),(97.23,-75.739,-71.639),(105.484,-75.508,-58.751),(119.23,-75.013,-58.125),(130.842,-75.181,-58.413),(132.774,-49.19,-58.531),(133.347,-24.599,-58.425),(134.569,-10.552,-58.76),(134.599,11.127,-58.52),(134.414,31.423,-58.47),(133.974,47.425,-58.52),(130.705,60.16,-57.77),(130.77,76.269,-58.32),(130.044,78.261,-74.554),(132.013,78.689,-91.496),(131.978,78.841,-96.129)]
mainwire=braid('W  ·  link',waxroute,basewire,[fawn,almond,fawn,seafoam,rain,duck,seafoam],.541,1.408,8.819,.00236,True,22.75,.121,k0=(.806,seafoam),cover=rain)
# Sleeve collar joins smaller conductors where they turn up the end of the electronics board.
cuff(basewire,(5.834,-73.651,-112.81),(8.56,-73.65,-112.883),2.326,.342,duck)
# Feeds to the two impulse coils. Slight deliberate clearance at the solder cups.
for side0 in [1,-1]:
 y1=side0*67.811
 for i,z0 in enumerate(([-51.7,-59.7] if side0==1 else [-52.3,-60.3])):
  y2=(71.843+i*.924)*side0
  if side0==1:
   pts=[(82.,y1,z0),(82.,y2,z0),(89.473,y2,z0+.767),(91.341+i*2.55,75.347,z0-1.308),(90.336+i*2.021,76.876,-70.483)]
  else:
   pts=[(82.,y1,z0),(82.,y2,z0),(88.114,y2,z0),(88.453+2.55*i,-75.113,-66.533),(88.126+i*2.823,-75.622,-69.08)]
  silkstrand('W  ·  ' + ('orbit' if side0==1 else 'earth')+' lead',pts,.353,seafoam if i else fawn,basewire,1.545)
  ring('W  ·  solder bead',.682,1.073,verd,(82.,y1+side0*.625,z0),basewire,RY,.383,be=.174)
# Top bank, K2 to the A strip. Keep the inspection gap immediately over the solder eyes free.
topwire=group('W  ·  top harness',N,weaves)
toproute=[(40.086,66.632,-18.615),(40.75,68.047,-37.583),(44.416,75.65,-42.6),(71.362,75.65,-42.6),(76.016,77.527,-55.272),(78.862,77.446,-68.213),(87.341,77.314,-71.736),(91.427,77.252,-72.432),(91.577,77.73,-84.167),(82.318,78.91,-88.411),(82.318,78.91,-91.123)]
top0=braid('W  ·  upper fan',toproute,topwire,[fawn,seafoam,seafoam,almond,seafoam,fawn],.561,1.24,5.713,-.0067,[10.14,26.37,45.6,63.97,79.115,87.92],16.7,.137,k0=(.611,seafoam),cover=rain)
# Printed lamp leads follow the upper shoulder of the longitude dial.
lamph=group('W  ·  EL',N,weaves)
for j,x0 in enumerate([-119.,-105.]):
 pts=[(x0,75,-24.337),(x0,75,-28.381),(x0,81.878,-26.195),(x0+1.986,83.235,-32.612+j*1.941),(x0+8,84.824,-32.937+j*1.742),(-68.814,84.575,-32.979+j*1.67),(-39.556,84.657,-33.361+j*1.821),(-9.722,84.688,-32.112+j*1.466),(14.,84.659,-33.669+j*1.435),(22.-j*1.529,84.731,-31.523+j*1.719),(25.665-j*1.128,84.896,-26.312+j*1.681),(36.17,84.669,-26.236+j*1.616),(37.884+j,81.534,-23.816+j*1.821),(38.03+j,79.134,-22.374+j*1.414)]
 silkstrand('W  ·  EL supply',pts,.443,pink2 if not j else fawn,lamph,3.628)
 ring('W  ·  lamp sleeve',.814,1.476,crimp,(x0,75.,-24.993),lamph,ri=.524,be=.082)
xring('W  ·  cable grommet',(75.65,-42.6),60.051,62.213,3.294,2.624,rubber,topwire,.067)
for x0 in [59.735,62.527]:xring('W  ·  grommet bead',(75.65,-42.6),x0-.246,x0+.246,3.933,2.628,rubber,topwire,.122)
cuff(basewire,(131.978,78.859,-96.277),(131.978,78.837,-93.027),2.473,.315,fawn,1)
cuff(topwire,(82.318,78.91,-91.227),(82.318,78.91,-90.138),2.264,.228,almond,0)
