"""The tan sleeve crossing the back of the period cover is visible in O16 / O24.
It bends into the shadow of the RS carrier. The interpretation of six conductors
and their route to the lateral loom is hypothetical. No pin number is assigned.
"""
loomref='O16 O24 M11 M13 E09 | B • tan sleeve & folded clip, H • contents and concealed routing'
tagblock('99D  •  WIRING   /   CLIPPED SLEEVE',loomref,'穿过后盖板与接线座之间的护套。外形有多角度照片，内部六芯排列、接头和隐藏走向为拟合路线。',tails)
loombase=group('W  ·  saddle loom',N,tails)
loom_screw=(129.058,7.943)
maple=colour('A • Aged amber rubber',(.507,.302,.158),.041,.443)
tracer=colour('A • Extrusion witness',(.437,.246,.125),.046,.468)
route=[[124.16,-12.763,-116.85],[124.16,-9.491,-116.85],[122.41,-5.13,-115.72],[124.23,3.31,-114.2],[124.23,14.21,-114.2],[126.45,21.96,-114.15],[126.21,30.88,-114.04],[124.912,34.547,-110.682],[124.052,36.781,-105.825],[123.787,45.718,-105.44],[123.745,56.176,-101.093],[123.824,61.43,-94.05],[122.338,67.94,-93.28],[130.724,66.149,-85.494],[130.724,66.149,-60.888]]
def build_loom():
 # Physical tube, open at both ends. Narrow neck through the slot between the PC
 # reduction cover and the mounting lip of the RS connector. No ghost lead through a solid core.
 fence=guides(clip3(route,6.78,.692),X)
 arms=[];xyt=[(.799,.452),(.799,-.452),(0.,.452),(0.,-.452),(-.797,.452),(-.797,-.452)]
 for j,(u,v) in enumerate(xyt):
  rs=.238 if j<2 else .257 if j<4 else .346
  wire=[]
  for s,p,t,n,l in fence:
   ang=max(0,s-4.)*.0017
   wire.append(p+n*(u*cos(ang)-v*sin(ang))+l*(v*cos(ang)+u*sin(ang)))
  curo=pcord('W  ·  rear core %d'%(j+1),wire,rs,[jade,jade,seafoam,seafoam,fawn,pink2][j],loombase,3)
  curo['Incoming']=('W  ·  stop feed '+str(j+1) if j<4 else 'W  ·  motor feed '+str(j-3))
  curo['Installed_length_mm']=sum((p-q).length for p,q in zip(wire,wire[1:]))
  curo['Lead_radius_mm']=rs
  arms.append(curo)
 # A thin rolled extrusion seam. Outer and inner surfaces share the curved centreline,
 # with opposite winding and flat annular ends.
 rows=[a for a in fence if a[0]>=6.052 and a[0]<fence[-1][0]-.134]
 vs=[];fs=[];smooth=[];nc=64;ns=len(rows);stride=ns*nc
 def rad(p):
  y=p[1]
  a=min(1,max(0,(y-27.)/6.55),max(0,(56.-y)/6.25))
  a=a*a*(3.-2*a)
  return 1.866-.289*a
 for side in (0,1):
  for j,(s,p,t,n,l) in enumerate(rows):
   r=rad(p) if side==0 else 1.347
   if not side and j in (0,ns-1):r-=.047
   for i in range(nc):
    a=i*tau/nc+.385
    rr=r+(.017 if not side and i in (0,1,19,20) else 0)
    vs.append(tuple(p+n*(rr*cos(a))+l*(rr*sin(a))))
 for j in range(ns-1):
  for i in range(nc):
   a,b=j*nc+i,j*nc+(i+1)%nc
   fs.extend([[a,b,b+nc,a+nc],[a+stride,a+nc+stride,b+nc+stride,b+stride]])
   smooth.extend((True,True))
 for i in range(nc):
  a=i;b=(i+1)%nc
  x=(ns-1)*nc
  fs.extend([[b,a,a+stride,b+stride],[x+a,x+b,x+b+stride,x+a+stride]])
  smooth.extend([False,False])
 me=data('Flexible 6 core sheath',vs,fs,smooth)
 coat=obj('W  ·  hollow sheath',me,N,loombase,I,maple)
 me.materials.append(tracer)
 for j in range(ns-1):
  for i in (0,19):me.polygons[2*(j*nc+i)].material_index=1
 coat['Bore_mm']=2*1.347;coat['Maximum_OD_mm']=2*1.883;coat['Minimum_OD_mm']=2*1.577
 coat['Conductors']=6;coat['Neutral_length_mm']=rows[-1][0]-rows[0][0]
 # A true local inspection pocket. Its through-thickness caps reuse the two
 # skins exactly, and the unsliced sheath remains the only physical part.
 tags=[j for j,(_,pt,*_)in enumerate(rows) if pt[1]>=12.31 and pt[1]<=29.494]
 probe=rows[tags[len(tags)//2]]
 face=V((.376,.217,-1.)).normalized()
 a=atan2(probe[4].dot(face),probe[3].dot(face))-.385
 ix=round(a*nc/tau)
 side0={(ix+r)%nc for r in range(-13,13)}
 cutfaces=[];cidx=[];edges=set()
 for j in range(ns-1):
  for i in range(nc):
   k=2*(j*nc+i)
   if j in tags and i in side0:
    face0=fs[k]
    for v0,v1 in zip(face0,face0[1:]+face0[:1]):
     if (v1,v0) in edges:edges.remove((v1,v0))
     else:edges.add((v0,v1))
   else:cutfaces+=fs[k:k+2]
 smooth0=[True]*len(cutfaces);cutfaces+=fs[2*nc*(ns-1):]
 for v0,v1 in sorted(edges):
  cidx.append(len(cutfaces));cutfaces.append([v0,v1,v1+stride,v0+stride])
 smooth0+=[False]*(len(cutfaces)-len(smooth0))
 use=sorted({i for face1 in cutfaces for i in face1})
 lookup={ix:j for j,ix in enumerate(use)}
 me2=data('Sleeve section',[vs[i]for i in use],[[lookup[i] for i in indices]for indices in cutfaces],smooth0)
 # Shared coordinates across the cut make it possible to audit the skin in all poses.
 alt=obj('CUT  /  '+coat.name,me2,N,loombase,I,maple)
 alt['Alternate']=coat.name;alt['Purpose']='Section display only, not an additional component'
 me2.materials.append(fawn)
 for i in cidx:me2.polygons[i].material_index=1
 # Folded strap, fastening screw and turned spacer. The axial lug shares a drilled
 # opening with the plate. These parts belong to the cover in a stationary housing.
 pa=O['PA  ·  rear carriage']
 x0,y0=loom_screw
 arc=[(124.23+2.182*cos(a),-114.2+2.182*sin(a))for a in np.linspace(pi*.5,2*pi+.421,105)]
 arc=[(130.559,arc[0][1])]+arc
 band=LineString(arc).buffer(.245,cap_style=2,quad_segs=6)
 strap=plank('PA  ·  cable cleat',band,3.827,champ,(0,y0,0),pa,Q(X,pi/2),be=0)
 machine(strap,ring('_eye',.758,1.994,alu,(x0,y0,-112.051),pa,n=64,be=0))
 rounded(strap,.069,2)
 tube('PA  ·  cleat spacer',1.421,.728,-111.742,-109.575,champ,pa,loom_screw,n=64)
 tube('PA  ·  cleat locknut',1.262,.767,-108.563,-107.687,cu,pa,loom_screw,n=6)
 st=random.getstate();tapping((x0,y0,-112.29),pa,4.399,.912,INV);random.setstate(st)
 # Lacquered sleeve, reinforcement on the straight trunk and an exposed end.
 ring('W  ·  junction cuff',2.726,4.393,rain,(130.724,66.149,-57.978),loombase,Q(X,-pi/2-.0342),ri=2.382,be=.169,n=68)
 for zz in (-82.748,-79.419,-72.325,-65.563,-62.139):
  toroid('W  ·  tape tie',loombase,(130.724,66.149,zz),2.083,.143,flake,I,68,12)
 tube('W  ·  loom neck',2.155,1.951,-65.22,-62.55,seafoam,loombase,(130.724,66.149),n=64)
 return coat,alt
sleeve_ob,loom_section_ob=build_loom()
