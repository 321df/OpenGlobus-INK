"""ИНК-2С • Chart of the reconstructed shafting. No Blender required.
Coordinates in mm. p=(world Y, world Z). All entries observed along +X.
Numerical gear data are design assumptions, not historical tooth counts.
"""
from math import pi,tau,sin,cos,sqrt,hypot,atan2,radians
from dataclasses import dataclass
def delta(p,q):return q[0]-p[0],q[1]-p[1]
def D(p,q):return hypot(*delta(p,q))
def add(p,u):return p[0]+u[0],p[1]+u[1]
def scale(a,t):return t*a[0],t*a[1]
def polar(d,a):return (d*cos(a),d*sin(a))
def xy(p,d,a):return add(p,polar(d,radians(a)))
def circle(p,q,r,s,sign=1):
 t=D(p,q);ex=scale(delta(p,q),1/t);ey=(-ex[1],ex[0])
 a=(r*r+t*t-s*s)/(2*t)
 assert r*r>a*a,(p,q,r,s,t)
 return add(add(p,scale(ex,a)),scale(ey,sign*sqrt(r*r-a*a)))
def arg(p,q):
 v=delta(p,q);return atan2(v[1],v[0])
def phase(p,q,n,k,a):
 # Wheel centres live in YZ. Local polar zero after Rot(Y,90°) is world -Z.
 b=arg(p,q)+pi/2
 return (b+pi+(n*(b-a)-pi)/k+pi/k)%(tau/k)-pi/k
@dataclass
class Rotor:
 key:str
 p:tuple
 span:tuple=(28.25,62.15)
 r:float=1.03
 typ:str='stub'
 desc:str=''
@dataclass
class Gear:
 rotor:str
 x:float
 n:int
 m:float
 a:float=0.
 w:float=1.08
 mat:str='brass'
 @property
 def R(self):return self.n*self.m*.5
 @property
 def name(self):return self.rotor+'@%g'%self.x
@dataclass
class Envelope:
 key:str
 p:tuple
 lo:float
 hi:float
 r:float
 part:str
 def __repr__(self):return '%s.%s (%.2f–%.2f, r%.2f)'%(self.key,self.part,self.lo,self.hi,self.r)
class Gearset:
 def __init__(self):
  self.r={};self.gears={};self.pairs=[];self.hulls=[];self.diff={};self.axes={};self.define()
 def node(self,name,p,span=(28.25,62.15),r=1.03,tag='stub',desc=''):
  assert name not in self.r,name
  self.r[name]=Rotor(name,p,span,r,tag,desc)
  if tag not in ('nest','diff','inner','outer','custom'):
   self.env(name,*span,r,'axle')
   for x in span:
    if tag=='bridge':continue
    if 27<x<30 or 60<x<63:self.env(name,x-.1,x+3.08 if x<40 else x+.1,r+1.2,'seat') if x<40 else self.env(name,x-2.15,x+.1,r+1.2,'seat')
  return p
 def env(self,k,a,b,r,part):
  self.hulls.append(Envelope(k,self.r[k].p,a,b,r,part))
 def cassette(self,i,p,center,xa,xb,xc):
  off=35.7 if i<4 else 0.
  t='D%02d'%i
  assert center-xa>=8.4 and xb-center>=8.4
  self.diff[t]=(center,xa,xb,xc)
  for key,f in zip('ABC',(xa,xb,xc)):
   self.node(t+key,p,(28.25+off,62.15+off),1.035,'diff')
   self.axes[t+key]=f
  self.env(t+'C',28.25+off,62.15+off,1.045,'through')
  self.env(t+'C',28.1+off,31.4+off,2.38,'bush L')
  self.env(t+'C',59.86+off,62.3+off,2.38,'bush R')
  self.env(t+'C',center-5.83,center+5.83,8.13,'spider')
  self.env(t+'C',center-7.56,center+7.56,5.74,'mitres')
  self.env(t+'A',xa-.81,center-6.3,1.895,'quill')
  self.env(t+'B',center+6.3,xb+.81,1.895,'quill')
  return p
 def spur(self,k,n,m,x=None,a=0.,w=1.08,mat='brass'):
  if x==None:x=self.axes[k]
  g=Gear(k,x,n,m,a,w,mat)
  assert g.name not in self.gears,g.name
  self.gears[g.name]=g;self.env(k,x-w/2,x+w/2,g.R+m,g.name)
  self.env(k,x-w/2-.27,x+w/2+.27,self.r[k].r+(.49 if k=='OR' else 1.42 if self.r[k].typ=='diff' else .94),'hub')
  return g
 def mate(self,g,k,n,mat='brass',w=1.08):
  if k in self.axes and abs(g.x-self.axes[k])>.001:raise RuntimeError(str(g)+k)
  p,q=self.r[g.rotor].p,self.r[k].p
  b=self.spur(k,n,g.m,g.x,phase(p,q,g.n,n,g.a),w,mat)
  assert abs(D(p,q)-(g.R+b.R))<.00001,(k,D(p,q),g.R+b.R)
  self.pairs.append((g,b))
  return b
 def via(self,g,key,k,n0,n,side=1,mat='steel',span=(28.25,62.15),r=1.03,tag='stub',desc='换向惰轮'):
  p,q=self.r[g.rotor].p,self.r[k].p
  self.node(key,circle(p,q,(g.n+n0)*g.m/2,(n+n0)*g.m/2,side),span,r,tag,desc)
  return self.mate(self.mate(g,key,n0,mat),k,n)
 def collisions(self,tol=.08):
  pairs={frozenset((a.name,b.name)) for a,b in self.pairs};r=[]
  for i,a in enumerate(self.hulls):
   for b in self.hulls[:i]:
    if min(a.hi,b.hi)<max(a.lo,b.lo)-tol:continue
    if a.key==b.key or a.p==b.p:continue
    if frozenset((a.part,b.part)) in pairs:continue
    gap=D(a.p,b.p)-a.r-b.r
    if gap<tol:r.append((round(gap,3),a,b))
  return r
 def define(self):
  L=self.node('T',(-51.937,-106.),(51.28,130.85),1.46,'tube','穿板端齿轮、横轴与摆臂共轴，刚性通轴为推定')
  S=self.node('S',xy(L,12.6,24.2),(40.884,62.15),1.09,'short','钢色复合轮与取力小轮')
  K=self.node('K',xy(S,9.450000000000001,15.0),desc='落点动力的两路分配轴，位置与级数为推定')
  G=self.node('IN',(-4.,-40.),(18.09,59.),1.76,'inner','轨道内轴')
  U=self.node('OUT',G,(18.13,36.872),3.22,'outer','日转外管')
  self.env('IN',36.94,59.,2.91,'stem')
  self.env('IN',46.83,53.05,3.75,'collar')
  self.env('OUT',27.75,32.9,6.7,'datum')
  self.env('OUT',32.94,36.88,3.78,'boss')
  d4=self.cassette(4,(-54.,-24.),49.,39.,58.5,36.5)
  d5=self.cassette(5,(-4.,-58.),47.5,39.,56.,58.5)
  d6=self.cassette(6,(-59.,-53.),45.,32.,53.5,56.)
  d7=self.cassette(7,(-34.,-76.),42.5,34.,51.,32.)
  d8=self.cassette(8,(-22.,-40.),42.5,34.,51.,58.5)
  d9=self.cassette(9,(14.,-40.),45.,34.,56.,58.5)
  d10=self.cassette(10,(38.,-40.),46.,36.5,56.,58.5)
  self.mate(self.spur('T',40,0.315,56.036,w=2.92),'S',40,'steel',1.064)
  self.mate(self.spur('S',20,0.315,50.09,w=2.037,mat='steel'),'K',40,w=1.42)
  self.via(self.spur('K',52,.5,39.),'L5','D05A',64,26,-1)
  self.via(self.spur('K',42,.4,34.),'L7','D07A',32,24,1)
  gi=self.spur('IN',36,.5,56.,pi/36,1.32)
  go=self.spur('OUT',36,.5,34.,pi/36,1.32)
  for a,z in [(gi,'D05B'),(go,'D08A'),(gi,'D09B'),(go,'D09A')]:
   self.mate(a,z,36)
  # Independently compensated Earth branch
  c8=self.via(self.spur('D04B',32,.5),'J4','D08C',40,32,1)
  self.via(c8,'J5','D05C',27,32,-1)
  # Free idlers run on separate bushes on the same stationary pin.
  jp=self.node('J8',self.r['J5'].p,tag='nest',desc='与 J5 共用定心销，转动互不约束')
  jg=self.via(self.spur('D07B',36,.5),'J7','J8',30,23,1)
  self.mate(jg,'D08B',36)
  self.via(self.spur('D06A',34,.5),'J6','D07C',37,34,-1)
  self.mate(self.spur('D09C',32,.5),'D10C',64)
  self.timing()
  self.hand()
  self.source()
  self.pot()
  self.longitude()
  self.dial()
  self.odometer()
 def odometer(self):
  # Return of corrected orbital angle via the free end of the spiral cam.
  a=self.node('V0',(15.60,-32.),(105.92,114.38),.885,'drive','圈数输入伞轮')
  b=self.node('V1',xy(a,16.50,155.),(105.94,119.44),.93,'drive','圈数第一级 40:60')
  self.node('V3',(-32.,-18.4),(109.45,116.21),1.74,'custom','圈数终传动与手调摩擦盘')
  self.mate(self.spur('V0',40,.33,109.24,mat='steel'),'V1',60)
  self.via(self.spur('V1',45,.4,113.77,mat='steel'),'V2','V3',50,30,1,span=(110.45,119.44),r=.91,tag='drive',desc='圈数读出过桥轮')
 def dial(self):
  q=self.node('Q1',xy(self.r['D10B'].p,18.24,-19),(28.26,62.17),1.03,'signal','经度表升速主动轮')
  self.mate(self.spur('D10B',72,.38),'Q1',24,'steel')
  self.node('Q3',(64.75,-58.25),(11.59,62.17),1.03,'signal','经度指示盘换向输出')
  self.via(self.spur('Q1',72,.32,53.5),'Q2','Q3',24,18,-1,span=(28.35,62.15),tag='signal',desc='经度表换向中继')
  g0=self.gears['D04B@58.5'];cp=self.node('N1',xy(self.r['D04B'].p,14.,-112),(28.15,62.18),1.03,'signal','明暗盘升速第一轴')
  self.mate(g0,'N1',24,'steel')
  cp2=self.node('N2',xy(cp,15.36,-150),(28.15,39.1),1.03,'signal','明暗盘升速第二轴')
  self.mate(self.spur('N1',72,.32,34.),'N2',24,'steel')
  self.node('N4',(-70.75,-58.25),(11.59,39.02),1.03,'signal','明暗盘换向输出')
  self.via(self.spur('N2',54,.32,36.5),'N3','N4',22,18,-1,span=(28.215,39.19),tag='signal',desc='明暗盘换向惰轮')
 def longitude(self):
  self.node('C10',(.5,-20.7),(28.16,47.7),1.024,'signal','经度修正齿条输入')
  self.via(self.spur('C10',34,.5,36.5),'I10','D10A',54,34,1,span=(28.16,39.1),tag='signal',desc='经度修正换向惰轮')
 def source(self):
  # 20/80 × 20/40 × 20/48 × 20/40 × 20/50 = 1/96.
  self.node('OR',(17.25,-55.7),(68.,83.5),1.4,'custom','轨道电磁铁初级 20:50 输出')
  q1=self.node('R01',(27.061224542896035,-64.22876737687659),(63.3,69.89),.943,'input','轨道一级 20:80')
  q2=self.node('R02',xy(q1,12.9,-48),(63.31,71.46),.943,'input','轨道二级 20:40')
  q3=self.node('R03',circle(q2,self.r['D01A'].p,11.22,9.9,1),(63.31,73.21),.943,'input','轨道三级 20:48')
  self.mate(self.spur('OR',20,.26,68.88,mat='steel',w=.85),'R01',80,w=.89)
  self.mate(self.spur('R01',20,.43,67.12,mat='steel',w=.89),'R02',40,w=.89)
  self.mate(self.spur('R02',20,.33,70.57,mat='steel',w=.88),'R03',48,w=.89)
  self.mate(self.spur('R03',20,.33,72.2,mat='steel',w=.84),'D01A',40,w=.91)
 def pot(self):
  p=self.r['D05B'].p
  g=self.gears['D05B@56']
  v1=self.node('P1',xy(p,16.,-63),(54.55,62.18),1.03,'short','轨道电位器输入传递')
  v3=self.node('P3',(-.4,-105.6),(21.02,62.18),1.03,'drive','轨道电位器输入轴')
  g2=self.mate(g,'P1',28,'steel')
  self.via(g2,'P2','P3',38,36,1,span=(54.52,62.18),tag='short',desc='轨道电位器复位轮')
 def hand(self):
  self.node('M4',(-67.,-24.),(28.23,44.764),1.03,'manual','公转手调，输入伞轮')
  self.mate(self.spur('D04C',30,.5),'M4',22,'silver')
  self.node('M6',(-42.,-53+sqrt(19**2-17**2)),(49.808,62.18),1.03,'manual','地球手调，输入伞轮')
  self.mate(self.spur('D06C',54,.5),'M6',22,'silver')
 def timing(self):
  # pulse corrections, behind the solenoids
  d1=self.cassette(1,(54.,-84.),80.7,72.2,89.2,94.2)
  d2=self.cassette(2,(30.,-84.),80.7,72.2,89.2,94.2)
  d3=self.cassette(3,(6.,-84.),80.7,72.2,89.2,67.7)
  self.mate(self.spur('D02A',48,.5),'D03A',48)
  self.node('I1',(38.,-96.),(64.,97.9),1.03,'drive','分钟级传递')
  self.node('I3',(22.,-96.),(64.,97.9),1.03,'drive','与小数级同向输入')
  y0=self.mate(self.spur('D01B',48,.5),'I1',32,'steel')
  self.mate(self.mate(y0,'I3',32),'D03B',48)
  # Through transfer to D4 outside the main side frame.
  s4=self.node('F4',xy(self.r['D04A'].p,16,-60),(28.25,69.1),1.03,'drive','轨道合成跨板回传')
  self.mate(self.spur('D04A',32,.5),'F4',32)
  p1=self.node('U1',xy(d3,17.5,136),(60.9,69.1),1.03,'bridge','公转转接轴 1')
  p2=self.node('U2',xy(p1,18.,139),(60.9,69.1),1.03,'bridge','公转转接轴 2')
  g1=self.mate(self.spur('D03C',34,.5),'U1',36,'steel')
  g2=self.mate(g1,'U2',36)
  self.via(g2,'U3','F4',36,34,1,span=(60.9,69.1),tag='bridge',desc='公转转接轴 3')
  # E4 is the sleeve sitting over the half-hour output.
  pe=self.node('E4',(-1.5,-56.3),(86.3,94.),1.49,'custom','日转末级空心轴')
  qe=self.node('F6',xy(pe,24.,228),(51.92,93.45),1.03,'drive','日转跨板回传')
  self.mate(self.spur('E4',48,.5,92.),'F6',48)
  j1=self.node('I61',xy(qe,12,117),(52.,62.18),1.03,'short','绕过 D7 端套')
  j2=self.node('I62',xy(j1,13.5,109),(52.,62.18),1.03,'short','绕过 D8 托架')
  f=self.mate(self.spur('F6',24,.5,53.5),'I61',24,'steel')
  f=self.mate(f,'I62',30)
  self.via(f,'I63','D06B',40,24,1,span=(52.,62.18),tag='short')
if __name__=='__main__':
 a=Gearset()
 for k,r in a.r.items():
  if not k.startswith('D') or k[-1]=='C':print(k,tuple(round(t,3) for t in r.p))
 for x in a.collisions():print(*x)
