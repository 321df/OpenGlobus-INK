"""RU5 nominal calibration. M09 confirms a common cone and three screw-adjusted followers.
This is an engineering equivalent. Every stroke, phase, gear count and hidden wheel
belongs to this design, without claims as to the unknown original dimensions.
The input makes one turn in 60 s. The uncorrected train gives one turn in 96 min.
Corrections consume two, one and one retained ratchet teeth per selected division.
"""
from math import pi,tau,cos,sin,atan2,acos,degrees,radians,sqrt,hypot,floor
import numpy as np
import copy
from train import xy,circle,D,arg
C=(115.7,15.6)
RROLL=1.535
RARM=16.1
REACH=11.74
RISE=266/360
BRK=.052
STROKE=-tau/189
PITCH=2.
MULTIPLE=10
Z0=-72.74
MID=(6,1,1)
def ordinate(j):return Z0+j*PITCH
def offset(j):return 7.045+.146*j
def start(j):return acos((offset(j)**2-RARM**2-REACH**2)/(2*REACH*RARM))
def smooth(a,span):
 # Accelerate, constant velocity, decelerate. Maximum slope 1/(span-BRK).
 return (min(a,BRK)**2*.5/BRK+max(a-BRK,0)-max(a-span+BRK,0)**2*.5/BRK)/(span-BRK)
def prof(a,span):
 a=np.maximum(0,np.minimum(a,span))
 return (np.minimum(a,BRK)**2*.5/BRK+np.maximum(a-BRK,0)-np.maximum(a-span+BRK,0)**2*.5/BRK)/(span-BRK)
class Arm:
 def __init__(self,i,alpha,f,end,level):
  R=RARM;self.level=level
  self.i=i;self.z=ordinate(level);self.zr=self.z+.421
  self.sign=1;self.p=xy(C,R,alpha)
  self.f=xy(C,f,alpha);self.e=end
  self.l=REACH;self.teeth=((63,21) if i==1 else (33,22));self.wheel=126
  self.strokes=2 if i==1 else 1
  self.az=radians(alpha);self.zero=start(level)+self.az
  self.unit=-tau*self.strokes*self.teeth[1]/(self.wheel*self.teeth[0])
  assert abs(self.unit-STROKE)<1e-10
  self.sweep=self.unit*level
  # One common phase is used for every track. At v=0 channel 1 is at
  # exactly half rise, channel 2 on the return, and channel 3 at the foot.
  self.phase=((alpha+43)/360)%1
 def input(self,u):
  x=u+self.phase;a=x%1
  return floor(x)+smooth(min(a,RISE),RISE)-smooth(min(self.phase,RISE),RISE)
 def pts(self,v):
  x=v/tau+self.phase
  r=x%1
  theta=self.zero+self.sweep*(prof(r,RISE)-prof(r-RISE,1-RISE))
  return (complex(self.p[0]-C[0],self.p[1]-C[1])+self.l*np.exp(1j*theta))*np.exp(1j*v)
 def cutter(self,n=1152):
  # Polar radial minimum of an analytic roller envelope, solved independently at every ray.
  a=np.arange(n)*tau/n;rot=np.exp(-1j*a)
  beta=atan2((self.p[1]-C[1]+self.l*sin(self.zero)),(self.p[0]-C[0]+self.l*cos(self.zero)))
  tar=a-beta
  for j in range(6):
   w=.30*(.135**j)
   v=tar+np.linspace(-w,w,25)[:,None]
   t=self.pts(v)*rot;d=t.real-np.sqrt(np.maximum(0,RROLL**2-t.imag**2))
   d[abs(t.imag)>=RROLL]=1e6
   h=d.argmin(axis=0)
   tar=v[h,np.arange(n)]
   rd=d[h,np.arange(n)]
  assert max(rd)<20
  return rd
GEOMETRY=[(1,90,22.15,(115.7,54.)),(2,233,21.02,(107.5,30.)),(3,-43,20.3,(126.,30.))]
def cam(i,d):return Arm(*GEOMETRY[i-1],d)
cams=[cam(i+1,t) for i,t in enumerate(MID)]
# Each list: gear centres, wheels at an axial level, axial centre of face.
# A three-centre group uses the intermediate gear twice (one idler).
p11,p12=(119.682,45.97),(111.12,46.76)
p2=(107.6213,18.49);p22=(107.659,8.3251)
feedaxes=[(115.7,6.),xy((115.7,6.),9.6,143.3565),(109.956,17.27),C]
e2=cams[1].e;p23=None
p31=xy(cams[2].f,7.65,151);p32=xy(p31,7.65,66);p33=circle(p32,cams[2].e,8.925,9.18,1)
chains=[
 [([cams[0].f,p11],[20,80],-99.64),([p11,p12],[20,80],-97.51),([p12,cams[0].e],[21,40],-95.42)],
 [([cams[1].f,p22],[18,120],-95.94),([p22,p2],[18,84],-97.84),([p2,e2],[49,120],-99.79)],
 [([cams[2].f,p31],[18,108],-95.94),([p31,p32],[21,112],-97.84),([p32,p33],[18,120],-99.74),([p33,cams[2].e],[21,150],-101.64)]
]
rate=[]
for a,c in zip(cams,chains):
 k=a.sign*a.strokes/a.wheel
 for ps,ts,z in c:
  m=2*D(ps[0],ps[1])/(ts[0]+ts[1])
  for h in range(1,len(ps)):
   assert abs(2*D(ps[h-1],ps[h])-m*(ts[h-1]+ts[h]))<1.e-7
   k*=-ts[h-1]/ts[h]
 rate.append(-k*MULTIPLE)
assert max(abs(a-b) for a,b in zip(rate,(1/192,1/960,-1/19200)))<1.e-14,rate
def cam3(index):return cam(3,index)
def minute(index=1,whole=90,tenth=1):return 96*(1-2*(96-whole)*rate[0]+tenth*rate[1]-2*index*rate[2])
period=minute()
def solve_rev(orbit,index=1,whole=90,tenth=1):
 # Implicit differential feedback, in turns. Extend the iteration independently of Blender.
 v=orbit/minute(index,whole,tenth)
 for j in range(22):
  c1,b2,c2=[r*a.input(v*MULTIPLE)*k/MULTIPLE for a,r,k in zip(cams,rate,(96-whole,tenth,index))]
  v=orbit/96+2*c1-b2+2*c2
 return v,c1,b2,c2
if __name__=='__main__':
 print('minute',period,'gain',rate)
 old=None;ang=np.linspace(0,tau,1441)
 for opt in range(11):
  a=cam(1,opt);rr=a.cutter(1440)
  z=rr*np.exp(1j*np.arange(len(rr))*tau/len(rr))
  t=a.pts(ang);g=np.min(abs(t[:,None]-z[None,:]),axis=1)-RROLL
  print(opt,round(rr.min(),3),round(rr.max(),3), 'gap',round(g.min(),6),round(g.max(),6),'slope',round(np.degrees(np.arctan(np.abs(np.gradient(rr))*len(rr)/tau/rr)).max(),2),'raise',round((rr-old).min(),3)if old is not None else 0, round((rr-old).max(),3)if old is not None else 0)
  old=rr
 for a in cams:print(a.i,a.p,a.f,a.teeth,a.phase, smooth(min(a.phase,RISE),RISE)*a.strokes, max(abs(a.cutter()-cam(1,a.level).cutter())))
