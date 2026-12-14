"""M13, O16, O24. Refine the web in its own plane, leaving the meshing centres untouched.
The viewing holes are oblique sight lines, not concentric bearing bores.
New mounting geometry is an offered assembly, not historical metrology.
"""
def recut_m13():
 mref='M13 O16 O24 | B/H • proportioned ports, bosses and reverse features'
 bracket=O['LM • upper web']
 tagblock('86A  •  SUPPORTS   /   M13',mref,'双窗梁、支架翻边和电机左侧的拉片。支点按背照调位，附着方式为推定。',bracket)
 brush=colour('A • Drawfile aluminium',(.451,.439,.414),.779,.395)
 # All dimensions of this particular face are addressed from the front datum, X and -Y.
 # A 1.60 mm plate. Local normal points to -Z. Radius transitions at the service window.
 cut=rect(55.598,19.46,.41,88.315,53.792)
 cut|=rect(3.163,38.337,1.39,62.1075,35.3185)
 cut|=rect(10.821,7.955,1.658,110.699,61.782)
 cut|=rect(4.417,15.71,.185,113.897,43.018)
 cut|=rect(8.904,10.814,.598,116.145,39.715)
 cut=clean(cut,2.326)
 windows=[(69.942,52.788,5.397),(107.272,52.784,5.696)]
 for xx,sy,r in windows:cut-=disk(xx,sy,r,144)
 cut-=slot((79.729,47.699),(93.747,47.699),2.429)
 seats=[(99.275,59.371),(112.32,61.936)]
 for xx,sy in seats:cut-=disk(xx,sy,.851,64)
 # Clearance scallop behind the left corner for the end of a bridge screw.
 web=plank('_web',cut,1.60,brush,(-MX,-7.04,MY),bracket,Q(X,pi/2),0)
 o=O['LM • twin sight ports']
 replace(o,web);mount(o,(-MX,-7.04,MY),bracket,Q(X,pi/2))
 machine(o,ring('_slot',1.93,.49,steel,(69.39,-61.204,-120.823),mounts,RY,n=80,be=0))
 rounded(o,.178,3,.487)
 attr(o,'两个观察孔和一道长槽。左孔斜向见动力蜗杆，孔心偏离蜗杆轴。',mref,'B | 重建观察面，非原厂孔距')
 o['Face_centres_x_y_mm']='69.942, -52.788   |   107.272, -52.784'
 # Seat the back strip on the return; the strip straddles the upper lip of the second hole.
 strip=rect(18.39,5.28,.846,105.762,59.239)|rect(7.471,5.673,.96,111.595,61.411)
 strip-=rect(6.997,7.55,.36,116.705,57.652)
 strip=clean(strip,.368)
 for xx,sy in seats:strip-=disk(xx,sy,.821,64)
 mat=O['LM • inner nut strip']
 replace(mat,plank('_strap',strip,2.52,champ,(-MX,-4.964,MY),bracket,Q(X,pi/2),0))
 mount(mat,(-MX,-4.964,MY),bracket,Q(X,pi/2))
 rounded(mat,.084,2)
 for i,(xx,sy)in enumerate(seats):
  nam='LM • top web bolt'+('.001' if i else '')
  o=O[nam];o.location=(xx-MX,-7.86,sy+MY)
  o.rotation_quaternion=Q(X,pi/2)@rz(1.845-.19*i)
  # Only a narrow wipe of locking varnish at the junction of seat and head.
  head=next(v for v in o.children if v.name.startswith('Slotted cap'))
  rad=max(hypot(*v.co[:2])for v in head.data.vertices)
  zz=min(v.co.z for v in head.data.vertices)
  tag=plank('LM • witness',disk(0,0,rad+.074,80)-disk(0,0,rad+.0068,80),.034,redlac,(0,0,zz+.069),o,be=.009)
  attr(tag,'两只梁螺钉根部的红色痕迹。是否为防松漆尚不确定。',mref,'H | 锁漆解释')
 # A low fillet fills the joint at the triangular return beside the lower jaw.
 webwall=rect(20.322,19.66,1.46,111.953,-25.204)
 webwall-=yzdisc((-27.994,-109.971),5.746)
 webwall-=rect(6.06,5.791,1.187,101.698,-16.757)
 yzplate('LM • lower folded tang',clean(webwall,.245),1.392,oxide,62.881,mounts,.079)
 return brush
beam_alloy=recut_m13()
def recan():
 ref='M13 O01 O16 | B/H • turned body, mark and retaining strap'
 ka=O['LM • split collar']
 tagblock('86B  •  SUPPORTS   /   CLAMP',ref,'电机分体抱箍，经带孔拉片连接侧框。螺纹、垫圈和支座背面按装配关系推定。',ka)
 # M13 shows one milled recess on the visible half of the upper can and a short top step.
 upper=O['LM • case']
 prof=[(0,-19.97),(7.53,-19.97),(7.94,-19.91),(8.14,-19.803),(8.38,-19.632),(8.447,-19.49),(8.447,-19.33),
 (10.29,-19.33),(10.49,-19.31),(10.691,-19.178),(10.878,-18.981),(10.88,-18.59),(10.684,-18.52),(10.684,-18.37),(10.893,-18.29),
 (10.893,-15.62),(10.695,-15.57),(10.695,-15.42),(10.89,-15.34),(10.89,-11.49),(10.69,-11.44),(10.69,-11.29),(10.89,-11.21),
 (10.89,.511),(10.75,.589),(10.75,.73),(11.839,.73),(11.973,.869),(11.973,12.484),(11.904,12.57),(11.904,12.883),
 (12.118,12.883),(12.246,13.037),(12.246,15.993),(12.179,16.11),(11.82,16.19),(7.927,16.19),(7.927,17.76),(7.72,17.92),(2.58,17.92),(2.58,17.67),(0,17.67)]
 can=O['Magnetic case']
 replace(can,turn('_can',prof,alu,upper,n=192))
 cutter=ring('_cut',5.041,9.2,iron,(-.51,-16.298,9.603),upper,RX,n=168,be=.275)
 machine(can,cutter)
 for f in can.data.polygons:f.use_smooth=True
 edge_mark(can.data,.41);rounded(can,.047,3,.46)
 attr(can,'可见面上的浅铣槽、端部台阶与两条接缝。内部线圈和电枢未见，以外包络表示。',ref,'B | 可见外圆。U | 电机内部')
 # Curve the recovered fragment more towards the photographed side. No invented prefix or suffix.
 glyph=O['LM • stencil fragment']
 glyph.rotation_quaternion=rz(-.532)
 attr(glyph,'M13 可辨的 02-1235 字段。未补写遮住的前缀，也未据此指定电机型号。',ref,'B | 部分喷印描摹')
 # Cantilever lug and asymmetrical strap on the front of the drive collar, in world coordinates.
 # The left end is keyed against the new return, the right end shares the split clamp bolt.
 x0=65.701;x1=MX-15.47;y0=MY+4.97
 foot=rect(6.881,5.528,.883,x0,-y0)-disk(x0,-y0,1.018,64)
 plank('LM • cinch support',foot,4.72,oxide,(0,0,-116.906),mounts,INV,.11)
 block('LM • cinch shim',(.077,3.014,3.8),nickel,(62.215,y0,-116.906),mounts,be=.024)
 seat=slot((x0,-y0),(x1,-y0),2.023)|disk(x0,-y0,2.936)|disk(x1,-y0,2.588)
 seat=clean(seat,.752)-disk(x0,-y0,1.041,64)-disk(x1,-y0,.893,64)
 plank('LM • cinch arm',seat,1.779,nickel,(0,0,-121.368),mounts,INV,.097)
 # Spring washers lead to the screw heads. Both shanks run through the matching holes.
 ring('LM • arm support spacer',2.414,1.15,champ,(x0,y0,-119.872),mounts,INV,ri=1.064,be=.065,n=64)
 ring('LM • arm saddle spacer',2.24,2.033,alu,(x1,y0,-119.426),mounts,INV,ri=.906,be=.078,n=64)
 ring('LM • annular pad',2.693,.581,champ,(x0,y0,-122.572),mounts,INV,ri=1.048,be=.051,n=80)
 ring('LM • lock seat',2.243,.737,alu,(x1,y0,-122.65),mounts,INV,ri=.865,be=.038,n=80)
 st=random.getstate()
 remove('LM • clamp stud')
 screw=fasten('LM • clamp stud',(x1,y0,-123.043),mounts,9.205,1.164,INV)
 screw.rotation_quaternion=INV@rz(1.152)
 fasten('LM • saddle anchor',(x0,y0,-122.887),mounts,7.493,1.263,INV,champ)
 random.setstate(st)
 # Rounded face on the orange insulating boot, leaving the side wall around the screw.
 boot=O['LM • orange boot']
 pp=[(0,-2.479),(1.489,-2.479),(1.864,-2.382),(2.065,-2.134),(2.21,-1.667),(2.243,-.323),(2.141,.056),(1.979,.212),(1.731,.212),(1.731,-1.844),(1.558,-2.069),(0,-2.069)]
 replace(boot,turn('_cap',pp,orange,ka,n=80))
 boot.location.y=-3.82
 # The stamping may not intersect the lacquers or the turned section.
 for ob in [can,boot]:ob['Closed_profile']='Outside surfaces only'
recan()
def web_cleat():
 # Captive lug. Threaded post on the other side of the large slot in M13.
 # No dimensions are taken from the photo. Retain the bearing axis of the compound.
 ref='M13 | H • post behind slot; shape of return and fixing are conjectural'
 tagblock('86C  •  SUPPORTS   /   CLEAT',ref,'梁与上轴承板之间的垂直紧固件。长槽内可见台阶状凸起，螺纹与藏在梁后的连接脚推定。',mounts)
 u0,v0=88.217,-119.508
 # Below the slot. Flat end rests on the upper surface of the drilled bearing plate.
 lug=rect(3.811,3.992,.457,u0,-120.258)-disk(u0,v0,.785,60)
 # The earlier flat lip is replaced by the full cleat.
 remove('LM • lip')
 plank('LM • cleat lug',lug,1.162,dural,(0,-44.499,0),mounts,Q(X,pi/2),.069)
 pl=O['LM  ·  upper plate']
 machine(pl,ring('_tap',.756,2.47,steel,(u0,-43.399,v0),mounts,RY,n=64,be=0))
 base=group('LM • slot seat',(u0,-45.105,v0),mounts,Q(X,pi/2))
 turn('LM • window boss',[(.764,0),(1.861,0),(1.926,.106),(1.926,.61),(1.808,.698),(1.49,.698),(1.412,.861),(1.412,3.151),(1.461,3.211),(1.461,3.351),(1.401,3.412),(.764,3.412)],champ,base,n=80)
 st=random.getstate()
 fasten('LM • window stud',(0,0,3.439),base,5.468,1.036,I,steel)
 random.setstate(st)
 # Clearance around the fine sector. This aligned inspection cut is inferred, not visible in isolation.
 plate=O['Stop base']
 machine(plate,ring('_light',3.007,4.167,steel,(120.597,-55.362,-109.993),mounts,RX,n=80,be=0))
 attr(plate,'角度开关与蜗杆的共同支板。背面减重孔以 M13 右窗视线为参考。',ref,'H | 支点据 E09，孔形推定')
web_cleat()
