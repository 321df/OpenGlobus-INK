"""Service arc between the two stop clips. All coordinates in the pivot frame.
Set a common length; solve the radius on the guide as the selector turns.
Same tessellation for every pose. This is geometry, not a cable FEA model.
"""
from math import sin,cos,pi,acos,atan2,hypot
import numpy as np
gx,gy,gz=15.95,20.,10.731
z0=7.965
def bez(a,b,c,d,n=45):
 t=np.arange(n)[:,None]/n
 return (1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*d
def path(p,r):
 h=p*pi/180.
 def end(s):
  a=h if s<0 else 0
  v=np.array([cos(a),sin(a),0.])
  w=np.array([-sin(a),cos(a),0.])
  p=v*gx*s+w*gy+[0.,0.,gz]
  b=atan2(gy,gx*s)+a-s*acos(r/hypot(gx,gy))
  if s<0:b-=2*pi
  q=np.array([cos(b)*r,sin(b)*r,z0])
  t=np.array([-sin(b),cos(b),0.])
  return p,p-(10.5+(h*180./pi-36)*.357)*w,q+8.492*s*t,q,b
 a,b,c,d,start=end(-1)
 k,j,i,f,last=end(1)
 e=np.linspace(start,last,54,endpoint=False)
 arc=np.array([r*np.cos(e),r*np.sin(e),e*0.+z0]).T
 return np.r_[bez(a,b,c,d),arc,bez(f,i,j,k),k[None,:]]
def length(q):
 return np.linalg.norm(np.diff(q,axis=0),axis=1).sum()
def radius(p,L,lo=5.88,hi=9.82):
 for _ in range(22):
  r=(lo+hi)*.5
  if length(path(p,r))<L:lo=r
  else:hi=r
 return (lo+hi)*.5
if __name__=='__main__':
 L=length(path(36,6.523))
 for k in range(36,75,2):
  a=radius(k,L)
  pr=path(k,a)
  print(k, round(a,4), round(length(pr),5),np.round(pr[20],2),np.round(pr[-20],2))
