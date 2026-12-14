"""M01 & M08: Three keeper tabs, paired slotted screws. M19 punched day wheel.
The nested screw and lock-wire construction is a functional interpretation, not a measured detail."""
def keepers(em):
 tagblock('96E  •  MAGNET   /   KEEPER','M01, M08 | B/H','压板、止退头与保险丝。按成对螺钉和深绿漆重建。',em)
 shoe=O['Magnet keeper']
 rivet_silver=colour('A • Annealed steel',(.386,.349,.286),.828,.244)
 oil=colour('A • Turquoise lock dye',(.006,.114,.099),.165,.173)
 def roundcorners(path):
  path=[V(e) for e in path];out=[path[0]]
  for a,c,d in zip(path,path[1:],path[2:]):
   p=c+(a-c).normalized()*min(.46*(a-c).length,.223)
   q=c+(d-c).normalized()*min(.46*(d-c).length,.223)
   for u in range(8):
    t=u/7;out.append(p*(1-t)**2+2*t*(1-t)*c+q*t*t)
  return [*out,path[-1]]
 for j0,x0 in enumerate((7.165,1.381,-7.539)):
  tag='EM1.'+str(j0+1)+'  ·  '
  pa=group(tag+'anti-rotation strap',(x0,11.57,0),em)
  z0=2.329;th=.63;sw=.944
  # The upper notch retains a gap to the return bracket.
  steel_blank=rect(3.984,11.174 if j0!=2 else 12.775,.43,0,.031)
  if j0!=2:steel_blank=steel_blank-rect(2.205,1.255,.233,.08,5.721)
  for s0 in [-1,1]:
   steel_blank-=disk(0,z0*s0,.704)
   machine(shoe,ring('Through',.68,3.24,steel,(0,-.52,s0*z0),pa,RY,be=0))
  plank(tag+'folded retainer',steel_blank,th,nickel,(0,.009+th*.5,0),pa,RY,be=.069)
  yp=.009+th
  hh=yp+.376
  for j1,s0 in enumerate([-1,1]):
   z1=z0*s0
   u=fasten(tag+'wire-locked screw',(0,yp,z1),pa,1.876,sw,RY,nickel)
   u.rotation_quaternion=RY@rz([[.312,-.151],[-.113,.145],[.165,-.289]][j0][j1]+pi/2)
   cap=next(o for o in u.children if o.name.startswith('Slotted cap'))
   machine(cap,ring('Lock drill',.11,4.24,steel,(0,hh,z1),pa,RX,be=0,n=26))
   # Conservative dab on the outer rim of the washer, clear of the drilled bore.
   tab=plank(tag+'lacquer',Polygon([(1.384,-.231),(1.536,-.257),(1.638,-.041),(1.539,.157),(1.361,.22)]).buffer(.065,quad_segs=5)-disk(0,0,1.454),.084,redlac,(0,yp+.061,z1),pa,RY,be=.009)
  # One continuous piece of annealed wire, fed through two holes and twisted at its free ends.
  def route(side):
   p=[]
   for k in range(91):
    a=k*pi/15
    p.append((side*.107*cos(a),hh+side*.107*sin(a),-6.411+1.575*k/90))
   return p
  path=[(-.107,hh,-4.836),(-1.521,hh,-3.312),(-1.521,hh,-z0),(1.521,hh,-z0),(1.521,hh,-1.711),
        (-1.433,hh,1.752),(-1.433,hh,z0),(1.433,hh,z0),(1.651,hh,1.674),(1.717,hh,-.647),
        (1.799,hh,-3.159),(.107,hh,-4.836)]
  base=route(-1)[:-1]+roundcorners(path)+route(1)[-2::-1]
  ob=cord(tag+'threaded lockwire',base,.0697,rivet_silver,pa,False)
  ob.data.bevel_resolution=1
  tube(tag+'witness enamel',.231,.185,-6.246,-5.471,oil,pa,(0,hh),be=.017,n=40)
keepers(orbit_coil)
