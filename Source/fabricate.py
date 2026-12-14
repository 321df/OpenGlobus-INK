"""Library of millimetre details used by each rotor assembly."""
qty=collections.Counter()
def ingr(name,ma,par,z,n,m,w,bore,phase=0,lighten=0,pressure=20,layer=True,fixings=()):
 # Independent involute rim. Datum: centre of tooth 0 on local X. Backlash recessed on both pinions.
 radius=n*m*.5;root=radius-1.25*m;rb=radius*cos(radians(pressure));tip=radius+m
 assert root>bore+.045,(name,root,bore)
 key=('hobbing',n,round(m,7),bore,lighten,pressure,fixings,round(phase,8) if fixings else None)
 if key not in store:
  def inv(v):
   a=acos(min(1.,rb/v));return tan(a)-a
  def flank(v):return (pi/2-.049)/n+inv(radius)-inv(v)
  start=max(root,rb)
  # Radial relief below base circle. Sampling denser near base tangency.
  steps=9 if n<=45 else 7
  left=[(-pi/n,root)]
  if start-root>.00025:
   dr=min(.11*m,(start-root)*.45)
   da=min(.153/n,(pi/n-flank(start))*.5)
   for j in range(4):
    a=j*pi/8
    left.append((-flank(start)-da*(1-sin(a)),root+dr*(1-cos(a))))
  for j in range(steps+1):
   v=start+(tip-start)*(j/steps)**1.57
   left.append((-flank(v),v))
  poly=left+[(0,tip)]+[(-a,r) for a,r in left[:0:-1]]
  p=Polygon([xy(r,i*T/n+a) for i in range(n) for a,r in poly])-disk(0,0,bore,384 if bore>35.0 else 64)
  # Hole angles are relative to the driven drum, not to gear datum zero.
  for rho,angle,rad in fixings:
   p-=disk(*xy(rho,angle-phase),rad,48)
  if lighten and root-bore>3.02:
   rr0=root-max(.82,2.26*m);rr1=bore+.56
   if rr0>rr1+.62:
    if lighten>0:
     for i in range(lighten):
      pos=xy((rr0+rr1)/2,i*T/lighten)
      p-=disk(*pos,min((rr0-rr1)*.455,(rr0+rr1)*.5*sin(pi/lighten)*.77),44)
    else:
     nsp=-lighten
     arm=(rr0-rr1)*.14+.37
     def boundary(r):return pi/nsp-asin(min(.89,arm/r))
     if boundary(rr1)>.04:
      pts=[]
      for rv,sgn in [(rr0,1),(rr1,-1)]:
       h=boundary(rv);pts.extend(xy(rv,sgn*h*(j/18-1)) for j in range(37))
      way=Polygon(pts);way=way.buffer(-.31,quad_segs=6).buffer(.31,quad_segs=6)
      for i in range(nsp):p-=rot(way,i*T/nsp)
  assert p.is_valid and p.geom_type=='Polygon',(name,p.geom_type)
  store[key]=p
 ob=plate('%s  ·  %dT'%(name,n),store[key],w,ma,(0,0,z),par,rz(phase),min(.029,m*.063) if layer else 0,key)
 ob['z_teeth']=n;ob['module_mm']=m;ob['pitch_mm']=n*m;ob['axis_bore_mm']=bore*2;ob['flank']='involute %.2f°'%pressure
 ob['phase_rad']=phase;ob['face_width_mm']=w;ob['Evidence']='H | 等效齿数、模数、相位'
 qty['spur']+=1
 return ob
def flanged(name,par,z,h,r,bore,ma,base=.17,top=.17,edge=.115):
 # One-piece pressed-in shouldered hub, no overlapping cylinder through the rim.
 lo=z-h/2;hi=z+h/2;under=min(.27,(r-bore)*.42)
 assert r>bore+.05 and edge>0
 a=min(edge,.38*(r-bore),h*.18);c=min(top*.38,base*.38,under*.39,.062)
 pr=[(bore,lo-base),(r-under-c,lo-base),(r-under,lo-base+c),(r-under,lo-a),(r,lo-a),(r,hi+a),(r-under,hi+a),(r-under,hi+top-c),(r-under-c,hi+top),(bore,hi+top)]
 return turn(name,pr,ma,par,n=72)
def shoulder(name,z0,z1,r,par,mat=steel,ri=0,e=.052):
 return tube(name,r,ri,z0,z1,mat,par,be=e,n=64)
def snap(name,pa,z,r,ma=blueblack,t=.21,a=.3):
 # Open spring retainer with paired plier eyes.
 ext=r+max(.47,r*.34)
 cap=min(.335,(ext-r)*.48)
 h=disk(0,0,ext,76)-disk(0,0,r,76)-box(0,-.125,ext+.15,.125)
 for sy in (-1,1):
  xy0=(ext-.095,sy*(cap+.13))
  h=(h|disk(*xy0,cap,32))-disk(*xy0,.096,24)
 return plank(name,h,t,ma,(0,0,z),pa,rz(a),.021)
def knurledband(name,par,z,r,h,ma,n=64,depth=.096,ri=0):
 pts=[]
 for j in range(n):
  for a0,d0 in [(0,-depth),(.26,0),(.74,0)]:pts.append(xy(r+d0,(j+a0)*T/n))
 p=Polygon(pts)
 if ri>0:p-=disk(0,0,ri,60)
 return plank(name,p,h,ma,(0,0,z),par,be=.019)
def axhole(name,par,pa,z,n,r,fl=.075):
 return ring(name,r,n,pa,(0,0,z),par,be=fl)
def spurgear(nm,pa,g,zz,bore,ma,split=False,spokes=None):
 rr0=(g.n/2-1.25)*g.m
 r0=min(rr0-.31,bore+(.68 if split else .93))
 if spokes==None:spokes=-5 if rr0>11.4 else 6 if rr0>7.0 else 0
 if split:
  # Sleeve runs all the way through the hub on the end bevel.
  r0=min(rr0-.36,bore+.64)
 mat=steel if ma in (steel,blueblack) else champ if split else nickel
 if r0>bore+.3:
  ob=ingr(nm,ma,pa,zz,g.n,g.m,g.w,r0+.012,g.a,spokes)
  flanged(nm+'  ·  boss',pa,zz,g.w,r0,bore,mat,.208,.244)
 else:ob=ingr(nm,ma,pa,zz,g.n,g.m,g.w,bore,g.a,spokes)
 ob['Station']=g.name
 return ob
def tapping(pt,pr,length,s,q=I,cap=steel):
 return fasten('A · screw',pt,pr,length,s,q,cap)
def profile(axis,pairs,material,parent,n=72,centre=N,q=I):
 return turn(axis,pairs,material,parent,centre,q,n)
def locate(axes,pt):
 return axes@V(pt)
def clone_keep(ob0,n,position,parent,q=I):
 o0=dup(ob0,n,position,parent,q)
 for k,v in ob0.items():
  if k not in ('Stage','Function','Ref','Motion','System_channel'):o0[k]=v
 return o0
def YZ(p):
 return -p[1],p[0]
def yzdisc(p,r,n=56):
 return disk(*YZ(p),r,n)
def yzslot(u,v,r):
 return slot(YZ(u),YZ(v),r)
def yzplate(n,poly,th,ma,x0,par,be=.075):
 return plank(n,poly,th,ma,(x0,0,0),par,RX,be)
def xring(n,p,lo,hi,r,ri,ma,pa,be=.04,nv=64):
 return ring(n,r,hi-lo,ma,((lo+hi)/2,*p),pa,RX,ri,be,nv)
def toroid(n,pa,at0,Rm,r,ma,q=I,nn=80,m=14):
 return turn(n,[(Rm+r*cos(j*T/m),r*sin(j*T/m)) for j in range(m)],ma,pa,at0,q,n=nn)
def cordrun(name,points,r,ma,pa):
 return cord(name,points,r,ma,pa)
