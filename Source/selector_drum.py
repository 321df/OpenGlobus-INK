"""Split controls. A single, two-window barrel made by enveloping a fitted
cylindrical pin swept by the measured pointer arc. The reverse side of O06
cannot be seen. This is explicitly a local reconstruction."""
tagblock('90H  •  SETTING   /   SHIFT CAM',fineref,'外翼带动双槽鼓。两只销沿导板直线移动，止推环推动六角滑套，内轴可独立旋转。',anchor3)
barrelshaft=bind(localrot('K3  ·  indexing socket',anchor3,(*cpt,0)),'IndexK')
# Both blind couplings release along Z while the panel is being withdrawn.
# The two followers never have to pass through the solid walls of the cam.
for sgp in (1,-1):
 tooth3=plank('K3  ·  register tenon',rect(1.157,.862,.124),1.135,steel,(2.83*sgp,0,-8.452),barrelshaft,be=.069)
 machine(O['Arbor.008'],plank('K3  ·  mortise',rect(1.221,.922,.134),1.624,steel,(2.83*sgp,0,-8.61),k3a,be=0))
tube('K3  ·  knob square',1.18,0,12.482,13.887,nickel,hand3,n=4,be=.05)
# A blind broach in ordered rings. No radial T junctions on the open end.
def square_socket():
 stem=O['Stem.002']
 prof=[(0,.185),(1.229,.185),(1.229,-1.289),(1.34,-1.375),(5.115,-1.375),(5.324,-1.236),(5.38,.787),(5.46,.914),(0,.914)]
 n=96
 part=turn('K3  ·  broached knob',prof,stem.data.materials[0],k3b,n=n)
 for v in part.data.vertices:
  x,y,z=v.co;r=hypot(x,y)
  if .1<r<2:
   k=r/(abs(x)+abs(y));v.co.x*=k;v.co.y*=k
 for f in part.data.polygons:
  if f.index<4*n:f.use_smooth=False
 part.data.update()
 replace(stem,part);mount(stem,(0,0,13.651),k3b)
square_socket()
def indexing_barrel():
 # Local circumferential coordinate is the negative of the outer pointer angle.
 # Grid is periodic. Front and back rims are continuous at the two slot ends.
 r0,r1=4.664,5.768
 z0,z1=-13.62,-9.467
 pitch=-12.583
 def path(t):
  return radians(4+16*t-2*t*t),pitch+.936*(1-t)
 th,zz=np.array([path(t) for t in np.linspace(-1.045,1.045,1001)]).T
 radius=.36
 a0=th[0]-asin(radius/r0);a1=th[-1]+asin(radius/r0)
 angles=[*np.linspace(a0,a1,193),*np.linspace(a1,a0+pi,75)[1:-1]]
 rows=[];ve=[];fc=[];smooth=[]
 for side in (0,1):
  for i,a in enumerate(angles):
   if i<=192:
    dh=radius**2-(r0*np.sin(th-a))**2
    ok=dh>=-1e-10
    span=np.sqrt(np.maximum(dh[ok],0))
    low=float(np.min(zz[ok]-span));high=float(np.max(zz[ok]+span))
    if i in (0,192):low=high=.5*(low+high)
   else:low=high=-11.635
   aa=a+side*pi
   ring0=[]
   for r in (r0,r1):
    nodes0=[]
    for k,z in enumerate([z0,low,high,z1]):
     if k==2 and abs(low-high)<1e-6:
      nodes0.append(nodes0[-1]);continue
     nodes0.append(len(ve));ve.append((r*cos(aa),r*sin(aa),z))
    ring0.append(nodes0)
   rows.append(ring0)
 def face(a,b,c,d,s=0):
  fc.append(tuple(dict.fromkeys([a,b,c,d])));smooth.append(s)
 for k,(row,after) in enumerate(zip(rows,rows[1:]+rows[:1])):
  j=k%len(angles);A,Dd=row;B,E=after
  for s,t in ((0,1),(2,3)):
   face(Dd[s],E[s],E[t],Dd[t],1)
   face(A[t],B[t],B[s],A[s],1)
  face(A[0],B[0],E[0],Dd[0])
  face(Dd[3],E[3],B[3],A[3])
  if j<192:
   face(Dd[1],E[1],B[1],A[1])
   face(A[2],B[2],E[2],Dd[2])
 cam3=obj('K3  ·  two-start slotted barrel',data('K3 • 2 opposed index ramps',ve,fc,smooth),N,barrelshaft,I,champ)
 cam3['Travel_mm']=1.872
 turn('K3  ·  cam flange',[(1.334,-9.424),(5.675,-9.424),(5.767,-9.377),(5.767,-9.192),(5.606,-9.034),(1.334,-9.034)],nickel,barrelshaft,n=106)
 # Two thrust shoulders on the revolving quill, separated by a free fork.
 slide=group('K3  ·  non-turning yoke',(*cpt,0),anchor3)
 dep(slide,'location',2,'SlideK',**exprvars('SlideK'))
 ring('K3  ·  shift fork',2.985,.694,cu,(0,0,pitch),slide,ri=1.554,n=64,be=.056)
 for side in (1,-1):
  ring('K3  ·  thrust flange',2.448,.33,steel,(0,0,pitch+side*.569),sleeve3,ri=1.522,n=64,be=.066)
  q=RX if side>0 else RX@INV
  tube('K3  ·  opposed trunnion',.314,0,3.012,7.858,steel,slide,(0,0),q=q,be=.052,n=48).location.z=pitch
  for a,b2,rr in [(3.042,3.288,.632),(7.559,7.796,.432)]:
   tube('K3  ·  fork retainer',rr,.328,a,b2,cu,slide,q=q,be=.033,n=48).location.z=pitch
  # Axial guide. Local X points towards the rear for both orientations.
  q2=RX
  shape=rect(7.66,2.598,.372,9.58,0)-slot((-pitch,0),(-pitch-1.872,0),.352)
  plank('K3  ·  guide ear',shape,1.183,dural,(95+side*6.727,12.,0),anchor3,q2,be=.047)
  # The post meets the shoulder on the inside of the front plate.
  plank('K3  ·  guide foot',rect(3.254,3.511,.544)-disk(0,0,.566),.436,champ,(95+side*6.727,12.,-5.493),anchor3,be=.072)
indexing_barrel()
