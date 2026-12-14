"""O16 / O01 / M20. Horizontal decks in the starboard module.
M20 shows a front counter bearer and a second deck with a long row of posts.
The undercuts, bushes, bores and apertures that clear the surrogate
timing module are expressly conjectural. See deck_survey.py for the offsets.
"""
def right_unit():
 state0=random.getstate()
 pa=O['FR  ·  pillar south'].parent
 src='M20 O01 O16 M01 | B • two deck edges, stay positions and 18; H • profile inside, section and hardware'
 tagblock('85J  •  FRAME   /   TRANSVERSE DECKS',src,'右侧计数架与下层承板。M20、O01、O16 定外缘，托座、孔型与柱接头按装配留空。无原始尺寸。',pa)
 root=group('BD  ·  deck frames',N,pa)
 hdr='BD  ·  '
 # Shell clearance is surveyed separately. A stepped bore runs directly
 # over the existing two columns and the K5 rotary extension.
 rear=-63.50;front=-32.10;tr=1.604;tf=1.466
 rb=rear-tr*.5;rt=rear+tr*.5;fb=front-tf*.5;ft=front+tf*.5
 seats=[(124.411,-81.355),(124.088,80.865)]
 k5=(123.,-67.08)
 posts=[(68.695,-78.889),(108.867,-79.965),(103.84,71.954),(101.84,-13.62),(129.318,-20.153)]
 # Cut a dogleg around the dial followers. Their vertical 1/100 rev,
 # 1/10 rev, unit adjustments sweep the ENTIRE long window.
 outline=Polygon([(63.182,-82.64),(67.41,-84.953),(128.515,-84.953),(135.942,-78.988),(135.942,58.936),(133.784,73.586),(128.04,84.55),(96.419,84.55),(96.419,-71.783),(63.182,-71.783)])
 a=outline.buffer(-1.519,quad_segs=8).buffer(1.519,quad_segs=8)
 a-=rect(33.296,34.405,4.33,116.59,11.262)
 a-=slot((115.7,23.611),(115.7,37.22),6.486)
 a-=disk(102.19,28.92,2.681,64)
 a-=disk(130.714,27.22,2.065,72)
 # Vertical branch to the timing saddle, end loom turn and lower wire pass-through.
 a-=disk(130.724,66.149,2.269,72)
 a-=slot((130.239,74.241),(130.577,82.867),3.31)
 a-=slot((88.28,-74.687),(90.505,-73.626),1.128)
 a-=slot((97.068,-75.807),(106.,-74.617),3.705)
 a-=disk(123.,-67.08,1.949,64)
 # Apertures on the O16 side. The two small access holes appear next to
 # the tilted contact plate and the spring stem. Their depths are unknown.
 for x,y,r in [(126.405,-54.413,3.38),(126.733,-34.916,3.325),(104.25,-31.72,4.41),(114.747,-43.77,7.138),(105.692,-58.445,5.392),(115.51,-68.341,4.531),(114.747,-22.476,5.151),(112.32,-6.847,3.172),(104.945,41.82,4.805),(117.188,54.003,8.187),(107.317,62.013,3.196),(120.324,70.137,4.796)]:
  a-=disk(x,y,r,72)
 # The forward deck lines up with the counter backs. K3 already has its own
 # thin, multi-height bridge, hence the open upper window for select travel.
 p=Polygon([(63.165,-82.737),(68.25,-84.12),(111.381,-84.12),(115.242,-78.831),(115.242,-71.26),(126.335,-69.891),(128.282,-60.832),(128.282,-34.341),(133.164,-28.624),(133.164,69.452),(109.43,76.11),(92.91,76.11),(92.91,43.555),(63.165,15.52)])
 q=p.buffer(-1.421,quad_segs=8).buffer(1.421,quad_segs=8)
 q-=rect(13.436,22.49,3.243,65.953,-46.383)
 q-=slot((85.,-13.46),(85.,12.433),2.734)
 q-=rect(17.181,61.286,4.224,112.757,-5.85)
 q-=rect(45.955,33.113,4.653,101.725,27.179)
 q-=rect(77.566,35.948,4.746,82.217,54.05)
 q-=disk(95.,12.,2.351,64)
 q-=disk(123.,-67.08,2.204,64)
 for x,y,r in [(80.731,-69.08,6.604),(95.725,-68.122,5.987),(106.217,-54.521,4.161),(116.023,-52.611,4.109),(95.176,-42.977,7.48),(86.127,-24.946,6.113),(74.827,-9.12,4.122),(97.633,-2.287,5.347),(73.313,6.717,5.312),(83.578,-49.333,2.866)]:
  q-=disk(x,y,r,64)
 # Web -> bosses -> drill, in that order, preserving minimum ligaments on both sides.
 def resolve(p,fix):
  p=p|unary_union([disk(*pt,rad+2.506,60)for pt,rad in fix])
  p&=rect(200,170.674,.55,80.,0.)
  p=clean(p,.957)
  assert p.geom_type=='Polygon',[(g.area,g.bounds) for g in p.geoms]
  p=Polygon(p.exterior,[i for i in p.interiors if Polygon(i).area>2.])
  for pt,rad in fix:p-=disk(*pt,rad,72)
  return p
 a=resolve(a,[(pt,2.703) for pt in seats]+[(pt,.891) for pt in posts])
 q=resolve(q,[(pt,.891) for pt in posts])
 # A six-flat support below the connector corresponds to the long
 # spacer with the 18 mark on O01 and O16. Enclose the recessed tie head.
 pt=(132.45,43.46)
 a-=disk(*pt,.947,60)
 nose=turn(hdr+'connector stand',[(2.431,-93.696),(2.963,-93.696),(3.097,-93.518),(3.097,-93.132),(2.985,-93.015),(2.985,rb-1.265),(3.096,rb-1.133),(3.096,rb-.678),(1.131,rb-.678),(1.131,-91.713),(2.431,-91.713)],nickel,root,(*pt,0),rz(.5236),6)
 rounded(nose,.066,3)
 tube(hdr+'red seat',2.798,1.012,rb-.629,rb-.346,redlac,root,pt,n=60,be=.044)
 tube(hdr+'connector foot',2.866,1.073,rb-.31,rb-.035,steel,root,pt,n=60,be=.051)
 fasten(hdr+'socket tie',(*pt,rt+.038),root,5.936,1.237,I,dural)
 # The cord passes through the plate, around the edge and over the cable,
 # not through the wire. Two small perforations and the existing centre cut.
 for j,(yy,ix) in enumerate([(-56.673,129.785),(-33.178,130.594),(8.63,132.304)]):
  if j!=2:a-=disk(ix,yy,.586,48)
  h=min((f for f in mainwire if f[1].x>125 and abs(f[1].z+58.5)<2.6),key=lambda f:abs(f[1].y-yy))
  cp=h[1]+h[2]*((yy-h[1].y)/h[2].y)
  for dy in (-.153,.153):
   y=yy+dy
   x=cp.x;z=cp.z
   radius=2.113
   path=[(ix,y,rb-.455),(136.391,y,rb-.455),(136.391,y,rt+.437),(x+radius,y,z-.488)]
   path.extend([(x+radius*cos(D*i),y,z+radius*sin(D*i))for i in range(0,181,10)])
   path.extend([(x-radius,y,z-.526),(ix,y,rt+.652),(ix,y,rb-.455)])
   # Periodic, fully capped linen with no duplicate seam points.
   ringpath=clip3(path,.368,.933)[:-1]
   tie=pcord(hdr+'edge stitch',ringpath,.116,rain,root,3)
   tie.data.splines[0].use_cyclic_u=True
   attr(tie,'主束绕到承板前面。O01 可见三处绑扎。穿孔位置、线径及走向推定。',src,'B | 绑线位置，H | 穿线方式。')
 for name,p,t,z in [('transverse support',a,tr,rear),('dial bearer',q,tf,front)]:
  m0=plank(hdr+name,p,t,oxide,(0,0,z),root,be=.086)
  attr(m0,'M20 侧边确定两层板的前后次序。前承板避开字轮和选档桥，后板留足三个滚子的全行程。',src,'B | 两层板及柱距次序。H | 为重建的轮系调整过深度和内开口')
  m0['Datum_mm']=z
 # Keep the compression sleeves on the fixed parent. They do not follow the input shaft.
 for i,pt in enumerate(seats):
  for z0,z1 in [(rb-.81,rb-.036),(rt+.036,rt+.791)]:
   tube(hdr+'pillar collet',3.459,2.69,z0,z1,nickel,root,pt,be=.091)
  tube(hdr+'red witness',3.19,2.71,rb-1.08,rb-.863,redlac,root,pt,n=64,be=.05)
 # The stem is entered from the back: a stepped bronze insert chases its
 # bare shoulder at the rear and the insulated spindle at the front.
 for z,t,r0,r1,ro in [(rear,tr,1.227,1.893,2.303),(front,tf,1.651,2.151,2.611)]:
  v=t/2
  turn(hdr+'K5 guide sleeve',[(r0+.08,-v-.574),(ro-.14,-v-.574),(ro,-v-.446),(ro,-v-.052),(r1,-v-.052),(r1,v-.076),(r1-.075,v+.036),(r0+.065,v+.036),(r0,v-.065),(r0,-v-.48)],cu,root,(*k5,z))
 for j,(x,y) in enumerate(posts):
  u=group(hdr+'stand %02d'%(j+1),(x,y,0),root)
  r0=2.231 if j<2 else 1.871;r1=r0+.507
  shaft=turn(hdr+'crimped standoff',[(.878,rt+.042),(r1-.105,rt+.042),(r1,rt+.192),(r1,rt+1.635),(r0,rt+1.808),(r0,fb-1.81),(r1,fb-1.639),(r1,fb-.191),(r1-.121,fb-.044),(.878,fb-.044)],dural,u)
  if j==1:
   machine(shaft,ring('_spanner',.766,6.714,alu,(0,0,rt+10.608),u,RY,be=0,n=52));rounded(shaft,.049,3)
  for sig,z,q0 in [(-1,rb,INV),(1,ft,I)]:
   fasten(hdr+'tie screw',(0,0,z+sig*.037),u,5.314,1.193,q0,nickel)
 # Visible stencil by the connector. Serial, plant and paint code are unknown.
 s18=write('18',(130.254,48.366,rb-.052),2.94,ivory,root,Q(Y,pi),.836)
 attr(s18,'O01 与 O16 插座支柱旁的 18。字符可辨，含义不明。',src,'A | 18 可见，字体比例推定')
 random.setstate(state0)
right_unit()
