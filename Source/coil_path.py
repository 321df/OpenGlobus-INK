"""Upper winding M08, in the bobbin's local frame (millimetres).
The visible 4300-turn inscription is evidence. Wire gauge, routing and lay are reconstructed.
One continuous line. The rotor is a solenoid, the wire itself does not spin.
"""
from math import pi
import numpy as np
DEG=2*pi
samples=88
turns=4300
layers=35
turns_per_course=123
crossing=14/samples
r_start=3.714
radial=.143
pitch=.142
R=.0683
height=(turns_per_course-crossing)*pitch
def pack():
 # At each reversal the conductor climbs one layer while remaining at the end position.
 k=np.arange(turns*samples+1);t=k/samples
 j=k//(turns_per_course*samples)
 d=t-j*turns_per_course
 z=((j%2)*2-1)*(height*.5-pitch*np.minimum(d,turns_per_course-crossing))
 r=r_start+radial*(j+np.maximum(0.,(d+crossing-turns_per_course)/crossing))
 a=t*DEG+pi/2
 return np.column_stack((r*np.cos(a),r*np.sin(a),z))
def winding():
 core=pack();edge0=height/2
 def lead(sign):
  a=sign
  # C1 fillets. Carry the start wire radially through a keyway in the lower flange.
  p=[(-3.,11.49,a*4.)]
  def line(q,sub=1):
   p.extend(np.linspace(p[-1],q,sub+1)[1:])
  def cubic(q,r,h,sub=17):
   g=np.asarray(p[-1]);l=np.asarray(q);m=np.asarray(r);n=np.asarray(h)
   for t in np.linspace(0.,1.,sub+1)[1:]:
    u=1.-t;p.append(u**3*g+3*t*u*u*l+3*u*t*t*m+t**3*n)
  line((-3.,9.769,4.*a),5)
  cubic((-3.,9.54,4.*a),(-3.,9.344,4.194*a),(-3.,9.344,4.424*a))
  line((-3.,9.344,8.674*a),11)
  cubic((-3.,9.344,8.96*a),(-2.777,9.411,9.193*a),(-2.496,9.491,9.193*a))
  if a<0:
   cubic((-1.67,9.733,-9.193),(-.82,9.81,-9.193),(-.096,9.81,-9.193))
   cubic((.182,9.81,-9.193),(.414,9.588,-9.193),(.414,9.31,-9.193))
   line((.414,r_start+.313,-9.193),15)
   cubic((.414,r_start+.14,-9.193),(.414,r_start,-9.078),(.414,r_start,-8.92))
   cubic((.414,r_start,-8.768),(.219,r_start+.004,-edge0-.001),core[0])
  else:
   cubic((-1.965,9.641,9.193),(-1.629,9.737,9.193),(-1.214,9.74,9.193))
   cubic((-.796,9.747,9.193),(-.616,9.77,8.953),(-.616,9.77,8.673))
   cubic((-.616,9.77,8.503),(-.616,9.571,8.376),(-.616,9.357,8.376))
   line((-.616,8.92,8.376),2)
   cubic((-.616,8.714,8.376),(-.563,8.577,8.324),(-.486,8.577,8.233))
   cubic((-.401,8.577,8.133),(-.187,8.576,8.036),core[-1])
  return np.array(p)
 before=lead(-1)[:-1];after=lead(1)[-2::-1]
 pts=np.vstack((before,core,after))
 angles=np.arctan2(pts[:,1],pts[:,0])
 # 90° opening facing the inspection camera, centred at 150°.
 mask=np.mod(angles,2*pi)<np.deg2rad(105.)
 mask|=np.mod(angles,2*pi)>np.deg2rad(195.)
 id0=len(before);id1=id0+len(core)-1
 mask[:id0+1]=True;mask[id1:]=True
 cut=mask[:-1]&mask[1:]
 proxy=(np.arange(len(pts)-1)>=id0+(layers-1)*turns_per_course*samples)
 proxy[:np.argmax((pts[:,2]<-8.9)&(pts[:,1]<4.1))+2]=True
 return pts,proxy,cut,id0,id1
