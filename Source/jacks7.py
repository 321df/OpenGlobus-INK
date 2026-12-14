"""Fixed seats and clamp rods. Coordinates in millimetres. The rear of
the fascia and the screw seats are mechanically inferred, not maker dimensions."""
def sockets7():
 st=random.getstate();random.seed(13091)
 face=O['Face casting']
 par=O['K2  ·  plate / front'].parent
 src='M00 M11 E02 | H 背面盲孔及压杆固定推定'
 fn='将三层选择开关的静片及两端板压紧在面板盲孔柱上，主轴和动触点独立旋转。'
 tagblock('98G  •  Selector posts',src,fn,par)
 for suf,s in (('',1),('.001',-1)):
  p=(0,7.074*s)
  boring7(face,par,(*p,0),-5.88,-3.057,.681)
  post7('K2  ·  threaded standoff',par,p,-9.094,-5.026,1.431,.682,dural)
  rod=O['K2  ·  clamp rod'+suf];nut=O['K2  ·  end nut'+suf]
  sh=tube('_long',.612,0,-31.189,-3.307,steel,par,p,be=.086,n=56)
  z=sh.location.copy();replace(rod,sh);mount(rod,z,par)
  shape=Polygon([xy(1.335,i*pi/3+.18*s)for i in range(6)])-disk(0,0,.656)
  replace(nut,plank('_hex',shape,.819,nickel,N,par,be=0));mount(nut,(*p,-30.385),par);rounded(nut,.073,2)
  attr(rod,fn,src,'H | 盲孔及延长杆推定');attr(nut,fn,src,'H | 锁紧六角套')
 par=O['K6  ·  floating bridge'].parent
 fn='双调节轴的止推板定位于面板背面两短柱。纵向拆开前视为已松开螺钉。'
 src2='M00 M02 | H 双调节轴支架定位推定'
 tagblock('98H  •  Trim plate distance pieces',src2,fn,par)
 br=O['K6  ·  floating bridge']
 for p in [(43.,-65.5),(45.,-43.75)]:
  boring7(face,par,(*p,0),-5.87,-3.121,.582)
  boring7(br,par,(*p,0),-9.1,-6.2,.592)
  post7('K6  ·  front stay',par,p,-7.247,-5.026,1.258,.584,nickel)
  fasten('K6  ·  bridge-to-casting',(*p,-8.407),par,5.029,.741,INV,thread=2.105)
 attr(br,fn,src2,'H | 隐藏固定推定')
 attr(face,face.get('Function','')+'；K2、K6 背面盲孔推定',face.get('Ref','')+' / '+src)
 random.setstate(st)
sockets7()
