"""Cam shop. Working contour never approximated by a Boolean. All dimensions
and the transverse dowel arrangement in this file are reconstructions (H)."""
def honed8():
 m=colour('A • Ground steel | cams',(.569,.556,.532),.859,.381)
 nt=m.node_tree
 sh=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
 def add(s,x,y):
  k=nt.nodes.new('ShaderNode'+s);k.location=(x,y);return k
 def wire(a,x,b,y):nt.links.new(a.outputs[x],b.inputs[y])
 tc=add('TexCoord',-1160,80)
 v=add('VectorMath',-963,50);v.operation='MULTIPLY'
 v.inputs[1].default_value=(.55,14.37,2.88)
 wire(tc,'Object',v,0)
 d=add('TexNoise',-730,140);d.inputs['Scale'].default_value=1.;d.inputs['Detail'].default_value=2.71;d.inputs['Roughness'].default_value=.593
 wire(v,0,d,'Vector')
 n=add('TexNoise',-730,514);n.inputs['Scale'].default_value=.542;n.inputs['Detail'].default_value=4.04;n.inputs['Roughness'].default_value=.514
 wire(tc,'Object',n,'Vector')
 t=add('MixRGB',-317,555);t.inputs[1].default_value=(.437,.423,.418,1);t.inputs[2].default_value=(.651,.643,.623,1)
 wire(n,'Fac',t,0);wire(t,0,sh,'Base Color')
 b8=add('Bump',-232,-170);b8.inputs['Distance'].default_value=.018;b8.inputs['Strength'].default_value=.394
 wire(d,'Fac',b8,'Height');wire(b8,0,sh,'Normal')
 rm=add('MapRange',-306,178);rm.inputs[3].default_value=.239;rm.inputs[4].default_value=.569
 wire(d,'Fac',rm,0);wire(rm,0,sh,'Roughness')
 if 'Anisotropic IOR Level' in sh.inputs:sh.inputs['Anisotropic IOR Level'].default_value=.215
 return m
ground8=honed8()

def profile_slab8(key,body,t,ma,pos,axis,tools,first):
 # One ring for each station in a tool profile. Front and rear
 # triangulations are independent; the pitch-zone sidewall is straight.
 body=orient(body,1)
 vtx=[];faces=[];sf=[];low=[];high=[]
 z=t*.5
 for i,e in enumerate([body.exterior,*body.interiors]):
  a=np.asarray(e.coords)[:-1];n=len(a);p=a[:,0]+1j*a[:,1]
  w=(np.roll(p,-1)-np.roll(p,1))
  norm=1j*w/abs(w) # positive = into the solid, both loops
  step=.047 if i else (.058 if first else .041)
  # Distinguish circular inspection windows from the clamp and boss.
  ctr=np.mean(p);r=np.mean(abs(p-ctr))
  matched=next((rad for x,y,rad in tools if abs(ctr-complex(x,y))<.00001 and abs(r-rad)<.00001),None)
  if matched and first and r>.75:
   wide=.149 if r>1.12 else .103
   relief=.096 if t<.8 else .177
   stations=[(wide+.048,-z),(wide,-z+.047),(wide,-z+relief),(step,-z+relief),(0,-z+relief+.047),(0,z-step),(step,z)]
  else:
   if i and not matched:step=.024
   stations=[(step,-z),(0,-z+step),(0,z-step),(step,z)]
  prior=None
  for f,h in stations:
   ps=p+f*norm
   row=list(range(len(vtx),len(vtx)+n))
   vtx.extend([(float(x.real),float(x.imag),h) for x in ps])
   if prior:
    for j in range(n):
     k=(j+1)%n;faces.append((prior[j],prior[k],row[k],row[j]));sf.append(abs(h-last)>1e-8)
   else:low.append(row)
   prior=row;last=h
  high.append(prior)
 for branch,rev in ((low,True),(high,False)):
  verts=[k for l in branch for k in l];pts=np.array([vtx[k][:2] for k in verts])
  end=np.cumsum([len(l)for l in branch],dtype=np.uint32)
  assert Polygon(pts[:end[0]],[pts[j:k]for j,k in zip(end,end[1:])]).is_valid,key
  tri=ear.triangulate_float64(pts,end).reshape(-1,3)
  faces.extend([tuple(verts[k] for k in (h[::-1]if rev else h))for h in tri]);sf+=[False]*len(tri)
 me=data(key+' / registered',vtx,faces,sf)
 # Separate the chamfers and flat counterbore bottoms from the ground face.
 edge_set={tuple(sorted((j,k)))for d in low+high for j,k in zip(d,d[1:]+d[:1])}
 for e in me.edges:
  if e.key in edge_set:e.use_edge_sharp=True
 return obj(key,me,pos,axis,I,ma)
def lock8(g,axis,hub,boss,za,zb,top,bottom):
 nm=g.short+'  ·  ';lat=g.s<0
 ref='M16 M21 O09 M23 | H 同轴定位、横向销、止推套和螺母未由照片确定'
 q=rz(1.091 if lat else -.038)@RX
 xmid=(za+zb)*.5
 r=.201 if lat else .241
 targets=[hub,O['G • return stub']] if lat else [hub,O['G • extension sleeve'],O['G • coaxial drive']]
 for ob in targets:
  boring7(ob,axis,(0,0,xmid),-boss-.28,boss+.28,r+.028,q)
  attr(ob,ob.get('Function','')+'；与双凸轮轮毂合钻。',ob.get('Ref','')+' / '+ref,'H | 横销固定为工作假设')
 # Set below the hub rim. The cam pair rotates with its spindle, not
 # with the frame carrying the return spring or the pincer pivot.
 pin=tube(nm+'register dowel',r,0,-boss+.069,boss-.069,steel,axis,(0,0),q,be=.035,n=44)
 pin.location.z+=xmid
 attr(pin,'横向圆柱销穿入轮毂和公转轴。经度侧还穿过中间套。',ref,'H | 可拆横销，未作配合与强度校核')
 pin['Fit_diametral_gap_mm']=.056
 if lat:
  z0=-115.665-g.x
  a=turn(nm+'pilot bush',[(1.91,-4.236),(2.23,-4.236),(2.287,-4.178),(2.287,z0-.164),
         (2.23,z0-.056),(2.23,z0),(1.889,z0),(1.889,-4.11)],cu,axis,n=96)
  rin=1.883;rad=2.462
 else:
  z0=41.174-g.x
  a=turn(nm+'inner distance sleeve',[(2.402,-6.556),(2.888,-6.556),(2.97,-6.47),(2.97,-6.06),
        (2.764,-5.911),(2.764,z0-.544),(2.936,z0-.313),(2.936,z0-.063),
        (2.858,z0),(2.376,z0),(2.376,-6.477)],champ,axis,n=96)
  rin=2.374;rad=3.147
 attr(a,'内套贴靠轴肩，维持轴向位置。',ref,'H | 装配间隙推定')
 z0+=.061;z1=top-.048
 q0=.482
 profile=[(rin+.044,z0),(rad-.068,z0),(rad,z0+.065),(rad,z1-.073),(rad-.08,z1),(rin+.048,z1),(rin,z1-.045),(rin,z0+.056)]
 nut=turn(nm+'notched clamp',profile,steel,axis,n=96)
 for j in range(2):
  az=q0+j*pi
  machine(nut,block('_cap recess',(.944,.287 if lat else .401,.374),steel,(*xy(rad,az),z0),axis,rz(az),be=0))
 rounded(nut,.017)
 attr(nut,'叉形扳手槽。压紧套环作轴向定位，内螺纹按名义包络处理。',ref,'H | 止推与拆装方案推定')
 if lat:a=tube(nm+'bearing shim',2.378,1.864,bottom+.043,.871,cu,axis,be=.023,n=96)
 else:a=turn(nm+'outer distance sleeve',[(2.422,bottom+.041),(2.943,bottom+.041),(3.011,bottom+.118),
   (3.011,1.929),(2.793,2.121),(2.793,2.627),(2.925,2.811),(2.925,3.142),(2.847,3.217),(2.419,3.217),
   (2.375,3.169),(2.375,bottom+.103)],champ,axis,n=96)
 attr(a,'回程凸轮与轴肩间的止推垫。',ref,'H | 止推尺寸推定')
