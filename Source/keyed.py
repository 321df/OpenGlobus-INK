"""Hidden parts of the return drive, explicit hypothesis H.
Mechanical scheme: two parallel keys, two rim pins and an axial sleeve with two dowels.
These retain a common angular law. Installation paths are checked in the service views.
"""
def indexed_parts():
 tagblock('81K  •  CROSS   /   DRIVE FITS (H)','M13 O16 O24 M20 | H','左端铜轮与反馈轴共轴。键、销及连接套为本重建方案，不可视作已证实的实物结构。',cross)
 # All positions are in the shaft frame. Remove a trapped integral shoulder on the worm side;
 # the worm boss must be able to leave in the +X direction once its open retainer comes off.
 shaft=O['TR  ·  long steel arbor']
 trguide=O['TR  ·  split collet']
 remove('TR  ·  arm coupling')
 replace(shaft,turn('_tr',[(0,51.28),(1.18,51.28),(1.39,51.44),(1.39,52.41),(1.235,52.41),(1.235,52.72),(1.46,52.72),(1.46,64.02),(1.732,64.02),(1.83,64.13),(1.83,65.1),(1.465,65.218),(1.465,73.81),(1.76,73.81),(1.84,73.95),(1.84,74.68),(1.46,74.68),(1.46,78.441),(1.227,78.441),(1.227,78.795),(1.46,78.795),(1.46,111.4),(1.18,111.54),(1.18,115.778),(1.052,115.929),(0,115.929)],steel,cross,n=96))
 snap('TR  ·  drive retainer',cross,78.619,1.254,steel,.304,-1.13)
 attr(shaft,'整根阶梯轴。左端穿板轮从小端装入，右侧蜗轮从大端开口挡圈处装入。两处实切键座。','O16 M13 O24 | H','H | 轴线按照片推定，连接为等效')
 # A short sunk key mates each sleeve to the shaft. A separate axial peg transfers
 # torque between that sleeve and the rim. The visible faces are through-cut.
 keys=[]
 def slotter(part,c,h,w,pos,q):
  return machine(part,block('_bore',(h,w,c),nickel,pos,cross,q,0))
 def dowel(n,z,ri,diam,a,length,h0,r0,items):
  xy0=xy(ri,a);q=(*xy0,z)
  for ob in items:
   machine(ob,ring('_dowel',diam*.5,length+2.22,steel,q,cross,n=48,be=0))
  pin=tube(n,diam*.5-r0,0.,z-length*.5,z+length*.5,blueblack,cross,xy0,be=h0,n=48)
  pin['Fit']=f'Ø{diam:.3f} bore. Ø{diam-2*r0:.3f} pin. Relief for non-interfering graphics.'
  return pin
 for nm,gear0,bos,z,ri,a0,ak,g,h in [
  ('T40',O['T  ·  40T'],O['T  ·  boss'],56.036,2.422,.396,.11+pi*.50,2.996,3.219),
  ('W40',O['TR  ·  driven 40T'],O['TR  ·  worm boss'],WAX,2.558,-.424,.418+pi*.50,1.569,2.144)]:
  q=rz(ak);label='KY  ·  '+nm+' / '
  # Rectangular key with broken corners. The hub keyway goes through both end faces.
  slotter(shaft,h+.047,.891,.69,q@V((1.5775,0,z)),q)
  slotter(bos,4.622,.965,.69,q@V((1.3555,0,z)),q)
  key=block(label+'parallel key',(.672,.658,h),steel,q@V((1.485,0,z)),cross,q,be=.047)
  key['Seat']='r=1.132…1.838  |  b=0.690 mm'
  pin=dowel(label+'rim dowel',z,ri,.554,a0,g,.046,.012,[bos,gear0])
  key['Torque route']='  →  '.join([shaft.name,key.name,bos.name,pin.name,gear0.name])
  for ob in [gear0,bos,key,pin]:ob['Fit_H']=key['Torque route']
  keys.append((gear0,bos,pin,key,ak))
 # Replace the segmented lever spindle with a single machined part. Its blind end receives
 # the slotted screw, the parallel peg at radius 1.588 carries the cam arm.
 fulcrum=O['Arbor.081']
 profile_end=[(0,-7.917),(1.405,-7.917),(1.568,-7.806),(1.568,6.82),(1.468,6.92),(.734,6.92),(.689,6.862),(.689,4.438),(0,4.101)]
 replace(fulcrum,turn('_end',profile_end,steel,arm,n=96))
 mount(fulcrum,N,arm)
 attr(fulcrum,'摆臂枢轴连插舌，一体车削，盲孔接端面压紧螺钉。','O16 | H','H | 摆臂端部可见，内部配合为推定')
 refresh()
 keeper=O['M • slot.178']
 clone=fasten('_stud holder',(0,0,7.016),arm,2.367,.925,I,steel)
 st=next(o for o in clone.children if o.name.startswith('Stud •'))
 st.parent=arm;st.location=(0,0,7.056);st.name='KY  ·  pivot stud'
 remove(clone)
 stop=O['Stop lever']
 peg=dowel('KY  ·  lever pin',128.316,1.587,.607,1.768,1.889,.046,.014,[fulcrum,stop])
 peg.parent=arm;peg.location.z-=123.937
 for ob in (trguide,stop,fulcrum,shaft):
  ob['Fit_H']='TR / two radial pins + KY lever pin | H'
 pins=[]
 for idx,(item,z,a,r)in enumerate([(shaft,113.377,.186,.364),(fulcrum,116.665,-.589,.317)]):
  qr=rz(a)@RX
  for ob in [trguide,item]:
   machine(ob,ring('_pin drill',r,6.83,iron,(0,0,z),cross,qr,n=48,be=0))
  pin=ring('KY  ·  radial pin '+str(idx+1),r-.013,4.617,iron,(0,0,z),cross,qr,n=48,be=.047)
  pin['Bore diameter']=2*r;pin['Plane']=z
  pins.append((pin,a))
 # A short longitudinal relief in the fork, plus a break in the clamp spring.
 q=rz(1.17)
 slotter(trguide,2.998,1.749,.216,q@V((2.035,0,117.751)),q)
 band=O['TR  ·  clamp band']
 q=rz(-.719)
 slotter(band,.864,1.013,.281,q@V((2.272,0,112.054)),q)
 return shaft,keys,pins
long_shaft,hub_pairs,coupling_pins=indexed_parts()
