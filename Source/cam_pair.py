"""ИНК: dimensional hypothesis for two conjugate cam pairs. Units mm, rad.
No scanned cam contours. Mode A moves the rack via pin / straight slot, B
carries the return jaw. Local h is lateral outwards, w points to the rack.
The body XY frame seen looking at an end of the orbit spindle is (-z,y).
All values are registration choices of this reconstruction.
"""
from dataclasses import dataclass
import numpy as np
from math import pi, radians
@dataclass(frozen=True)
class Pair:
 code: str
 short: str
 x: float
 s: int
 side: int
 H: float
 W: float
 rollA: float
 rollB: float
 r: float
 bore: float
 phase: float=1.0

 def dz(self,a):
  inc=radians(51.+46./60.)
  if self.code=='LAT':return 3.5*np.arcsin(np.sin(inc)*np.sin(a))
  return 4.5*np.arctan2((np.cos(inc)-1)*np.sin(a)*np.cos(a),np.cos(a)**2+np.cos(inc)*np.sin(a)**2)
 def angle(self,a,j=0):
  return -np.arcsin(self.s*self.dz(a)/self.H)*(self.phase if j else 1)
 def planar(self,a,j):
  b=self.angle(a,j)
  if j==0:return self.H*(1-np.cos(b)),self.W-self.H*np.sin(b)
  return self.H+self.W*np.sin(b), self.W*(1-np.cos(b))
 def pivot(self):
  return complex(-self.s*self.W,self.side*self.H)
 def local(self,a,j):
  h,w=self.planar(a,j)
  return -self.s*w+1j*self.side*h
 def center(self,a,j):
  return self.local(a,j)*np.exp(-1j*a)
 def roller(self,j):
  return self.rollB if j else self.rollA
 def profile(self,j,n=3072,relief=.000126):
  # Offset the smooth pitch curve along its instantaneous normal. The
  # signed curvature and winding are checked outside the builder.
  t=np.arange(n)*(2*pi/n);dt=2*pi/n
  q=self.center(t,j)
  q1=(np.roll(q,2)-8*np.roll(q,1)+8*np.roll(q,-1)-np.roll(q,-2))/(12*dt)
  q2=(-np.roll(q,2)+16*np.roll(q,1)-30*q+16*np.roll(q,-1)-np.roll(q,-2))/(12*dt**2)
  outward=1j*q1/abs(q1)
  rr=self.roller(j)
  edge=q-outward*(rr+relief)
  k=-np.imag(q1.conjugate()*q2)/abs(q1)**3
  # Pressure angle: cam normal vs instantaneous follower-arm velocity,
  # not vs a radial ray from the shaft.
  arm=self.local(t,j)-self.pivot()
  torque_cos=np.real((outward*np.exp(1j*t)).conjugate()*(1j*arm))/abs(arm)
  pressure=np.degrees(np.arccos(np.clip(abs(torque_cos),0,1)))
  spin=1.-abs(q1)/rr
  return t,q,edge,k,pressure,spin
def pairs():
 return (Pair('LAT','φ',-113.52,-1,-1,9.40,9.71,.873,.817,3.5,1.88),
         Pair('LON','λ',43.54,1,1,7.24,8.141,.934,.854,4.5,2.367))
