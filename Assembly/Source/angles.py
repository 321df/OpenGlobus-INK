"""The second optical path stays on the same depsgraph, at the same exposure time.
All coordinates below are in Atlas millimetres. Optics are defined on a 16:9 gate."""
from timing import *
def left(f):
 if 1382<=f<1514:return shot(f)
 if f<1382:
  a=float(smooth((f-1124)/164))
  b=float(smooth((f-1292)/90))
  def blend(x,y):return tuple(np.array(x)*(1-b)+np.array(y)*b)
  p=blend((28,0,-53),(12,0,-49))
  z=blend((3.24+.43*a,.16-.05*a,1),(.56,.21,1))
  w=410*(1-b)+467*b;focus=-34+20*b
  return dict(id=31,first=1124,end=1381,origin=p,endpt=p,v0=z,v1=z,width=(w,w),mm=105,up=(0,1,0),ev=-.15,fill=315000,fs=.017,focus=(focus,focus))
 return dict(id=32,first=1514,end=1633,origin=(17,0,-54),endpt=(3,-6,-50),v0=(.12,.12,1),v1=(.26,.13,1),width=(440,411),mm=105,up=(0,1,0),ev=-.15,fill=312000,fs=.016,focus=(-22,-22))
def right(f):
 if not (1382<=f<1514):return shot(f)
 return dict(id=33,first=1382,end=1513,origin=(84,-32,-18),endpt=(83,-32,-18),v0=(.24,.17,1),v1=(.145,.10,1),width=(125,108),mm=111,up=(0,1,0),ev=-.15,fill=187000,fs=.023,focus=(-12.4,-12.4))
def track(f):
 q=left(f)
 loc,ax,d,fd=camera(f,q)
 tag=np.array((82,-42,-55)if f<1196 else (82,35,-62)if f<1292 else (82,42,-55)if f<1382 else (87,-32,-5))
 v=(tag-loc)@ax
 return .5+v[0]*q['mm']/(-36*v[2]),.5-v[1]*q['mm']/(-20.25*v[2])
