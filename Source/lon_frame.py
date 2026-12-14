"""Longitude assembly. O24 shows the uninterrupted graduations, spindle tip,
and a thin support directly below the wheel. O16 shows open space behind it.
The rim drive, retaining detail and hidden cut-outs are functional hypotheses.
"""
def lon_cage():
 st=random.getstate()
 src='O24 O16 O01 M01 | B • edge beside longitude wheel; H • riveted perimeter, bracket returns, axial capture'
 pa=O['Indicator • lon'];drum=O['lon • readout ↻']
 tagblock('97H  •  INDICATORS   /   LONGITUDE',src,'经度轮缘和背衬。齿圈、铆接和轴端止动按功能推定，可见边缘参考 O24。',pa)
 hdr='Q  ·  '
 # A compressed annulus and 12 drilled rivets, corresponding to the
 # 12 true pilot holes in the revised Q3 gear.
 holes=unary_union([disk(*xy(50.315,tau*j/12),.351,48) for j in range(12)])
 p0=disk(0.,0.,51.965,512)-disk(0.,0.,49.22,512)-holes
 old=O['Dial rim']
 ma=old.data.materials[0]
 dial=replace(old,plank('_rim',p0,12.,ma,N,drum,be=0))
 rounded(dial,.092,3)
 attr(dial,'经度刻度带的轮缘。孔位由 12 个等分铆钉确定，配合端面齿圈转动。',src,'B | 轮缘；H | 铆接数和端部座')
 p0=disk(0.,0.,51.052,384)-disk(0.,0.,49.577,384)-holes
 plank(hdr+'slotted gasket',p0,.143,cu,(0,0,6.1),drum,be=.025)
 for j in range(12):
  pt=xy(50.315,tau*j/12)
  turn(hdr+'cold rivet',[(0,-6.356),(.401,-6.356),(.483,-6.302),(.488,-6.078),(.435,-6.034),(.309,-6.033),(.307,7.238),(.263,7.245),(0,7.245)],steel,drum,(*pt,0),I,48)
 # Telescoping the spindle to the actual outside of both bushes allows
 # each spring clip to sit in a recess in the *rotor*, not on the frame.
 half=[(3.109,8.243),(3.085,8.276),(2.954,8.276),(2.954,8.619),(3.095,8.619),(3.109,8.651),(3.109,8.944),(2.991,9.073)]
 nose=[(0,-9.073)]+[(x,-z)for x,z in half[::-1]]+half+[(1.112,9.073),(1.005,8.949),(1.005,7.33),(0,7.33)]
 sh=replace('Arbor.012',turn('_stem',nose,steel,drum,n=96))
 attr(sh,'经度盘钢轴。两端台肩及卡簧槽以轴套端面为基准。',src,'H | 轴肩与止推槽')
 crown=group(hdr+'endcap',(0,0,9.073),drum)
 tube(hdr+'crown stem',.963,0,-1.571,.20,steel,crown,n=60,be=.065)
 tube(hdr+'oxide lip',1.883,1.039,.04,.171,redlac,crown,be=.033)
 top=turn(hdr+'slotted end',[(0,.227),(1.625,.227),(1.707,.301),(1.707,.664),(1.487,.777),(0,.777)],nickel,crown,n=68)
 machine(top,block('_tip slot',(4.77,.393,.585),steel,(0,0,.768),crown,rz(.947),be=0))
 rounded(top,.04,3)
 # Use two punched lugs on the outside edge of each spring clip.
 a=disk(0,0,3.803,128)|disk(3.545,.962,.777)|disk(3.545,-.962,.777)
 a=clean(a,.246)-disk(0,0,3.005,128)-rect(2.633,.476,.097,3.452,0)
 a-=disk(3.631,.933,.311,36)|disk(3.631,-.933,.311,36)
 for i,s in enumerate((-1,1)):
  t=replace('Circlip.%03d'%(2+i),plank('_clip',a,.23,blueblack,N,drum,be=0))
  t.parent=drum;t.matrix_parent_inverse=Matrix.Identity(4)
  t.location=(0,0,8.448*s);t.rotation_quaternion=rz(1.067-1.658*s)
  rounded(t,.028,3)
  attr(t,'卡簧入槽，跟随经度盘轴旋转。',src,'H | 孔耳和卡入方式')
 # No bar spanning the rear edge. O01/O16/O24 show clear sky across
 # the longitude numerals. Retain the end ears securing the actual stubs.
 end=O['Return rail']
 for j,k in enumerate((-1,1)):
  pt=k*73.
  p=rect(8.594,5.111,.725,72.541*k,0.)-disk(pt,0,1.242,64)
  if j:
   t=replace('Cross angle',plank('_east',p,1.87,champ,N,end,be=0))
   rounded(t,.084,3);attr(t,'经度轮东侧后折耳。O24 无贯穿标尺的横杆。',src,'H | 末端耳')
  else:plank(hdr+'west end',p,1.87,champ,N,end,be=.091)
  u=group(hdr+'stand nut',(pt,0,0),end)
  tube(hdr+'post seat',1.211,.871,-.911,.914,cu,u,n=60,be=.057)
  tube(hdr+'stud',.821,0,-1.14,2.953,steel,u,n=60,be=.073)
  tube(hdr+'lock shim',1.153,.869,.963,1.233,dural,u,n=56,be=.027)
  tube(hdr+'nut',1.164,1.006,1.267,2.576,nickel,u,n=6,be=.048)
 # A thin transverse carrier in the XZ plane. It lands on the stationary
 # side frames, never on the moving globe or the detachable scale cassette.
 main=O['B • Analog computer']
 tagblock('85K  •  FRAME   /   LONGITUDE SUPPORT',src,'经度轮内侧横托。可见板边和两端支点，腹板及螺接按与球面和锥轮的间隙推定。',main)
 plate0=group(hdr+'arch',N,main)
 tips=[(-106.104,82.473),(17.014,82.473)]
 a=slot(*tips,3.751)
 a|=slot((-46.,61.275),(-46.,82.53),6.037)|disk(-46.,58.25,8.076,84)
 a|=Polygon([(-82.275,82.518),(-47.731,56.194),(-44.269,56.194),(-9.48,82.518)])
 a|=slot((-110.82,82.374),(-110.82,31.44),4.352)|slot((21.64,82.374),(21.64,69.301),4.656)
 a|=rect(132.31,7.247,1.316,-44.4,82.681)
 for p,q in [((-67.411,77.577),(-56.566,69.556)),((-24.589,77.577),(-35.434,69.556))]:
  a-=slot(p,q,3.023)
 a-=disk(-46.,58.25,3.969,72)
 a-=slot((-46.,69.424),(-46.,79.104),2.505)
 mounts=[(-111.382,81.55),(-111.382,42.61),(22.163,81.55),(22.163,70.24)]
 for p in mounts:a-=disk(*p,.911,48)
 a=clean(a,.536)
 rail=plank(hdr+'globe rail',a,1.477,oxide,(0,61.782,0),plate0,RY,be=.092)
 attr(rail,'经度盘下的横托。O24 可见上缘。两端支架和中部承窝依据侧壁与轴端间隙重建。',src,'B | 开口上沿，H | 托座和轮廓')
 u=group(hdr+'thrust rest',(-46,61.782,-58.25),plate0,RY)
 turn(hdr+'supporting boss',[(3.578,-.698),(3.886,-.698),(3.886,.768),(6.481,.768),(6.578,.911),(6.578,1.417),(5.659,1.621),(5.622,4.986),(5.435,5.151),(4.652,5.151),(4.639,4.947),(4.639,1.966),(3.578,1.74)],dural,u,n=92)
 tube(hdr+'bearing rest',5.402,4.639,5.179,5.373,cu,u,n=80,be=.054)
 for j,(x,h) in enumerate(mounts):
  left=j<2;xp=-115.614 if left else 28.152
  ear=rect(abs(x-xp)+2.344,6.052,.751,(xp+x)/2+(1.172 if left else -1.172),h)-disk(x,h,.916,48)
  plank(hdr+'bearing foot',ear,2.017,dural,(0,59.971,0),plate0,RY,be=.131)
  fasten(hdr+'flank bolt',(x,62.548,-h),plate0,3.469,1.228,RY,nickel)
 random.setstate(st)
lon_cage()
