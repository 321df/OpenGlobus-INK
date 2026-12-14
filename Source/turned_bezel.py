"""Form the non-circular outer rim, shoulders, lens seat and stepped counterbores
as one surface. No tiny Boolean bridges at the three arc-to-chord transitions."""
import math, numpy as np
def surface(centres):
 import mapbox_earcut as ear
 from shapely.geometry import Point,box
 from shapely.geometry.polygon import orient
 vs=[];fs=[];sm=[]
 def face(idx,smooth):
  fs.append(tuple(map(int,idx)));sm.append(smooth)
 def wire(q,z):
  start=len(vs)
  vs.extend([(float(x),float(y),float(z))for x,y in q])
  return list(range(start,len(vs)))
 def connect(a,b,smooth=True):
  assert len(a)==len(b)
  for i in range(len(a)):
   face((a[i-1],a[i],b[i],b[i-1]),smooth)
 def series(rows):
  prev=None
  for q,z in rows:
   here=wire(q,z)
   if prev is None:first=here
   else:connect(prev,here,abs(z-oldz)>1.e-5)
   prev=here;oldz=z
  return first,prev
 def turn(xy,count,profile):
  t=np.arange(count)*math.tau/count
  c=np.stack([np.cos(t),np.sin(t)],axis=1)
  return series([(np.asarray(xy)+r*c,z)for r,z in profile])
 def plate(out,holes,up):
  loops=[out]+[h[::-1]for h in holes]
  ix=np.concatenate(loops)
  pos=np.array(vs)[ix,:2].copy()
  end=np.cumsum(list(map(len,loops))).astype('uint32')
  faces=ear.triangulate_float64(pos,end).reshape(-1,3)
  assert len(faces)==len(ix)+2*len(holes)-2,'Incomplete face'
  for i,j,k in faces:
   d=pos[j]-pos[i];g=pos[k]-pos[i]
   cross=d[0]*g[1]-d[1]*g[0]
   assert abs(cross)>.00000001
   face((ix[i],ix[j],ix[k]) if (cross>0)==up else (ix[i],ix[k],ix[j]),False)
 # M00 / O16. Three short flats let the body clear the hoods. Round each
 # corner before insetting the cross-section. Preserve vertex correspondence.
 blank=Point(0,0).buffer(72.984,quad_segs=116)&box(-71.598,-69.46,79,71.613)
 g=orient(blank.buffer(-2.7).buffer(2.7,quad_segs=93).simplify(.00131),1)
 p=np.array(g.exterior.coords[:-1]);d=p-np.roll(p,1,axis=0)
 d=d/np.linalg.norm(d,axis=1)[:,None];n=np.c_[-d[:,1],d[:,0]]
 n2=n+np.roll(n,-1,axis=0)
 v=n2/np.sum(n*n2,axis=1)[:,None]
 lo,hi=series([(p+s*v,z)for s,z in [(.397,.03),(.279,.056),(.115,.191),(.027,.315),(0,.42),(0,2.436),(.028,2.594),(.096,2.715),(.241,2.868),(.398,2.93)]])
 top,base=turn((0,0),448,[(67.145,2.93),(66.82,3.11),(66.526,3.69),(66.21,4.58),(65.59,5.65),(64.84,6.52),(63.776,7.225),(62.538,7.701),(61.44,7.9),(58.85,7.9),(58.63,7.842),(58.32,7.578),(58.16,7.398),(58.1,7.28),(58.1,5.90),(59.57,4.36),(60.15,2.94),(62.55,2.94),(62.55,-4.84),(62.61,-4.9),(62.834,-4.9),(62.89,-4.836),(62.89,.03)])
 a=[base];b=[top]
 for c in centres:
  upper,lower=turn(c,92,[(2.112,2.93),(2.064,2.908),(2.036,2.866),(2.036,2.062),(2.02,2.033),(1.994,2.025),(1.001,2.025),(.941,1.954),(.941,.118),(1.026,.03)])
  a.append(lower);b.append(upper)
 plate(lo,a,False);plate(hi,b,True)
 return vs,fs,sm
