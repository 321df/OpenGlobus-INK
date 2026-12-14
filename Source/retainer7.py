"""Pulse bridges. E06, M19 show the upper member and locknut. The rear
tie-in and mirrored orbit mounting are reversible engineering hypotheses."""
def boring7(ob,par,xy,z1,z2,r,q=I):
 return machine(ob,ring('_boring',r,z2-z1,steel,V(xy)+q@V((0,0,.5*(z1+z2))),par,q,n=48,be=0))
def post7(n,pa,p,z0,z1,r,ri,ma=None):
 ma=ma or dural
 c=min(.36,(z1-z0)*.15)
 d=min((r-ri)*.37,.24)
 return turn(n,[(ri+.049,z0),(r-.085,z0),(r,z0+.085),(r,z0+c),(r-d,z0+c+d),
                (r-d,z1-c-d),(r,z1-c),(r,z1-.08),(r-.08,z1),(ri+.038,z1),
                (ri,z1-.05),(ri,z0+.05)],ma,pa,(*p,0),n=48)
def reaction7():
 state=random.getstate();random.seed(73)
 for d in (1,-1):
  a=O['Earth' if d==1 else 'Orbit'];suffix='' if d==1 else '.001'
  source='E06 M19 | H 背面柱座、紧固尺寸、限程位置推定' if d==1 else 'M08 E06 | H 轨道通道类推，内侧连接推定'
  tagblock('96G  •  Pulse abutments',source,'止退爪的固定导座与轴承板均通过桥架连至机架，摆臂自由转动',a)
  br=group('EM  ·  anchor '+a.name,N,a)
  ck=O['FR  ·  pulse cheek '+str(-d)];wc=15.864 if d==1 else 13.684
  guide=O['Retaining guide'+suffix]
  keeper=O['Keeper.001' if d==1 else 'Keeper'];receiver=O['Receiver'+suffix]
  # Drilled in a common local datum to avoid inferring the hole from the head.
  heels=[(1.5,-5.75),(1.5,-10.28)]
  toes=[(u*cos(18*D),-u*sin(18*D))for u in [12.91,14.89]]
  studs=[(17.62,-6.20),(17.62,5.90)]
  rear=clean(unary_union([slot(*heels,1.94),slot(heels[0],toes[0],1.90),
                 slot(heels[1],studs[0],1.69),slot(*studs,1.86),
                 slot(toes[0],studs[0],1.67),slot(toes[1],(17.62,-2.64),1.57)]),.55)
  rear-=disk(9.37,-6.66,.71)
  for u,v in heels+studs:rear-=disk(u,v,.665)
  for u,v in toes:rear-=disk(u,v,.425)
  rear-=slot((17.62,-1.87),(17.62,2.30),.79)
  plank('EM  ·  reaction link',rear,1.415,dural,(0,0,-5.0875),br,be=.067)
  for p in heels:
   boring7(keeper,br,(*p,0),-8,-5.2,.664)
   fasten('EM  ·  journal stay',(*p,-7.196),br,2.63,.839,INV)
  shoe=slot(*toes,1.031)
  for p in toes:
   shoe-=disk(*p,.425)
   boring7(receiver,br,(*p,0),-3.26,-.32,.426)
   fasten('EM  ·  guide stud',(*p,-5.813),br,5.25,.541,INV)
  plank('EM  ·  drilled spacer',shoe,1.63,nickel,(0,0,-3.535),br,be=.055)
  for o in (ck,keeper,receiver):
   attr(o,o.get('Function','')+'；新增止退桥架安装孔 H',o.get('Ref','')+' / '+source,'H | 桥架安装孔推定')
  top=rect(3.35,15.62,1.35,17.62,-.15)
  for p in studs:top-=disk(*p,.69)
  top-=disk(17.62,-2.85,.864);top-=disk(17.62,-.64,.598)
  bar=plank('EM  ·  travel abutment',top,2.57,alu,(0,0,6.095),br,be=.083)
  for p in studs:
   boring7(ck,br,(*p,0),wc-1.7,wc+1.7,.695)
   post7('EM  ·  inner spacer',br,p,-4.35,4.778,1.395,.691)
   post7('EM  ·  outer spacer',br,p,7.406,wc-.795,1.507,.691)
   # A single clamping bolt engages the rear bridge. Formed smooth shank
   # avoids tens of thousands of triangles along each deep grip.
   z0=wc+.79
   fasten('EM  ·  frame clamp',(*p,z0),br,z0+5.62,.895,thread=3.14)
  # The locknut resembles the E06/M19 adjustment. The chosen backup stop
  # clears the measured rocker path; it is not an additional solver constraint.
  v=1.72;w=6.095
  boring7(bar,br,(0,v,w),15.2,20,.766,RX)
  for i in range(2):
   nut=ring('EM  ·  jam nut',1.51,.664,nickel,(19.656+.711*i,v,w),br,RX@rz((12+16*i)*D),.886,.079,n=6)
   attr(nut,'锁定备用限程螺钉，非驱动件',source,'H | 止挡螺母外形据 E06 M19，位置与功能推定')
  ring('EM  ·  lock paint',1.171,.023,redlac,(20.012,v,w),br,RX,.79,.006,n=48)
  fasten('EM  ·  limit adjuster',(20.729,v,w),br,7.377,1.018,RX,nickel)
  if d==1:
   attr(write('18',(17.62,2.13,wc+.798),1.66,black,br,rz(pi/2),.84),'原件支架可见 18，印字位置随等效支架调整','E06 M19 | H 位置','H | 字样可见，位置推定')
 random.setstate(state)
reaction7()
