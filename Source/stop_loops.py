"""Two clip points, flexible twin wire over the pivot and a return loom.
O01, E09 show a pale section and a green end. Inaccessible core number,
length, material and assignment of the solder eyes are hypotheses.
All dimensions in the local frame of the stop, millimetres.
"""
def stop_wires():
 import lead_path as lp
 src='E09 O01 O16 M20 | B • over-pivot loop and clips; H • conductors, terminal use, section and flex law'
 tagblock('75D  •  RETURN   /   SERVICE LOOP',src,'两端由簧片卡在螺钉下，预设端随轮转，随角度变化调整过轴的线弧。',mod)
 # Anchor co-ordinates, clip and jackets. Cores touch neither the
 # insulating sleeve nor the hub. The local tangent enters along +Y.
 gx,gy,gz=lp.gx,lp.gy,lp.gz
 inset=.337
 # Shared wire length. Solve in the tangent plane, then move the strands
 # to the local normal plane of the sleeve. The small length change of
 # the inner strands is independently reported by the test script.
 angles=list(range(36,75,2))
 target=lp.length(lp.path(36,6.523))
 def form(p):
  r=lp.radius(p,target)
  a=lp.path(p,r)
  # Local Z projected onto the normal plane tracks the two wire centres
  # without twisting. Analytic tangents at the endpoints.
  t=np.gradient(a,axis=0)
  t[0]=[sin(p*D),-cos(p*D),0];t[-1]=[0.,1.,0.]
  t/=np.linalg.norm(t,axis=1)[:,None]
  nx=np.array([[0.,0.,1.]])-t*t[:,2:3]
  nx/=np.linalg.norm(nx,axis=1)[:,None]
  ny=np.cross(t,nx)
  return a,nx,ny,r
 poses=[form(p) for p in angles]
 def animate(o,way):
  o.shape_key_add(name='036°',from_mix=False)
  for p,form0 in zip(angles[1:],poses[1:]):
   k=o.shape_key_add(name='%03d°'%p,from_mix=False)
   q=way(form0)
   assert len(q)==len(k.data)
   k.data.foreach_set('co',np.ravel(q).astype('f'))
   dep(k,'value',-1,f'max(0,1-abs(p-{p})/2)',p=val(mod,'Preset_deg'))
  o['Flex']='K5'
  o['Neutral_length_mm']=float(target)
  o['Fit_radius_mm']=[float(w[-1]) for w in poses]
 # Solid conductors as separate editable sweeps.
 for j in (0,1):
  def core_path(rec):return rec[0]+rec[1]*(1-2*j)*inset
  ob=pcord('L • sweep lead '+str(j+1),core_path(poses[0]),.257,seafoam,mod,3)
  attr(ob,'活动限位开关双线的第 %d 芯，随预设摆转。通过护套内腔，固定侧接后部束线。'%(j+1),src,'H | 不分配电路针号。')
  animate(ob,core_path)
 # Annular mesh: the white/green transition is applied to the faces of
 # one hollow sleeve. Caps are rings with a bore, not solid pipe ends.
 ns=36;L=len(poses[0][0]);off=ns*L
 def skin(rec):
  a,n1,n2,_=rec
  phi=np.arange(ns)*tau/ns
  dif=n1[:,None,:]*np.cos(phi)[None,:,None]+n2[:,None,:]*np.sin(phi)[None,:,None]
  out=np.full((len(a),1,1),.846);out[[0,-1],:,:]=.817
  return np.concatenate((a[:,None,:]+dif*out,a[:,None,:]+dif*.668)).reshape(-1,3)
 faces=[];smooth=[];zones=[]
 for j in range(L-1):
  for i in range(ns):
   x=j*ns+i;y=j*ns+(i+1)%ns
   faces.extend([[x,y,y+ns,x+ns],[x+off,x+off+ns,y+off+ns,y+off]])
   smooth.extend((True,True))
   zones.extend((j,j))
 for i in range(ns):
  x=i;y=(i+1)%ns;k=off-ns
  faces.extend([[x,x+off,y+off,y],[k+x,k+y,k+y+off,k+x+off]])
  smooth.extend((False,False));zones.extend((0,L))
 jacket=colour('A • Mint sleeving',(.053,.333,.299),.077,.369)
 worn=colour('A • Sleeve bloom',(.624,.608,.477),.061,.441)
 me=data('L / articulated jacket',skin(poses[0]).tolist(),faces,smooth)
 casing=obj('L • sweep lead sleeve',me,N,mod,I,jacket)
 tints=[colour('A • Faded sleeve %d'%i,tuple((1-i/9)*a+(i/9)*d for a,d in zip((.053,.333,.299),(.624,.608,.477))),.067,.382+.006*i)for i in range(1,9)]+[worn]
 for m in tints:me.materials.append(m)
 for pol,j in zip(me.polygons,zones):pol.material_index=int(max(0,min(9,j-10,L-9-j)))
 casing['Bore_mm']=1.336;casing['Maximum_OD_mm']=1.692
 attr(casing,'跨过枢轴的柔性双芯套管。两侧卡紧时保持中心线弧长。','E09 O01 | B • visible sleeve','H | 弯曲半径由长度反解，未模拟内部摩擦及线材刚度。')
 animate(casing,skin)
 # Insulating washers replaced by two folded U clips under the lower
 # screw of each cover, in the orientation seen in E09.
 for sg,holder in [(-1,shift),(1,mod)]:
  washer=min((q for q in holder.children if q.name.startswith('L • insulating cup')),key=lambda q:q.location.y)
  remove(washer)
  cx=sg*13.134;vy=22.158
  ear=disk(cx,vy,1.905,72)|rect(1.99,2.931,.04,sg*14.087,vy)
  ear-=disk(cx,vy,1.013,64)
  plank('L • formed lug',ear,.232,nickel,(0.,0.,9.853),holder,be=.035)
  # Tangent strip to the bent-over end; the free tip clears the screw.
  angles0=np.linspace(-pi/2,pi*.703,82)
  bend=[(sg*15.126,9.853)]+[(sg*(gx+.996*cos(f)),gz+.996*sin(f)) for f in angles0]
  bow=LineString(bend).buffer(.11,quad_segs=6,cap_style='flat')
  plank('L • fairlead',bow,2.931,nickel,(0,vy,0),holder,Q(X,pi/2),.033)
  tube('L • sleeve ferrule',.846,.668,20.049,28.19 if sg<0 else 31.111,jacket,group('L • ferrule reference',(sg*gx,0,gz),holder,RY),n=60,be=.044)
  for j in (0,1):
   t0=26.144+j*7.146
   # Annular solder and a formed wire in two eyes. Third eye deliberately vacant.
   for s in (-1,1):
    q=RY if s==1 else Q(X,pi/2)
    turn('L • solder meniscus',[(.321,.258),(.754,.258),(.718,.335),(.623,.384),(.469,.398),(.393,.484),(.344,.571),(.321,.601)],tinned,holder,(sg*17.51,t0,5.756),q,n=48)
 # Short rigid tails attached to the moving case, split at the end
 # of the sleeve in the same plane as the terminal fingers.
 for j in (0,1):
  z=gz+(1-2*j)*inset
  y=26.144+7.146*j
  mid=29.226+1.168*j
  a=[(-gx,20.051,z),(-gx,28.255,z),(-gx,mid,z),(-17.51-1.013*j,mid,z),
   (-17.51,mid,5.756),(-17.51,y+(2*j-1)*.897,5.756)]
  tail=pcord('L • fixed lead '+str(j+1),clip3(a,.943,.53),.257,seafoam,shift,3)
  attr(tail,'可动开关外壳上的短引线和焊接端，随预设轮一同调整。',src,'H | 两焊片作示意，公共端与常闭、常开未判读。')
 # The four transitions to the rear braid. Common end plane normal +Y.
 for j in (0,1):
  y=26.144+7.146*j;v=11.302-.904*j
  z=gz+(1-2*j)*inset
  # Two stationary leads on the fixed side of the pivot, routed inside
  # the other pair. Keep the copper fold clear of the plate edge.
  track=37.529+.024*j
  a=[(gx,20.051,z),(gx,31.229,z),(gx,33.319-.993*j,z),(v,35.55-.99*j,z),(v,track,z-.655),(v,track,.223),(v,39.123,.223)]
  pcord('W  ·  stop feed '+str(3+j),clip3(a,1.324,.512),.257,seafoam,mod,3)
  outer=18.87-1.36*j
  a=[(17.51,y-.913,5.756),(17.51,y+.976,5.756),(outer,y+1.811,5.131+1.977*j),
     (outer,35.76+.613*j,5.148+1.977*j),(17.08,38.39,4.037+2.381*j),
     (v,38.39,3.515+2.773*j),(v,38.39,1.022),(v,39.123,1.022)]
  pcord('W  ·  stop feed '+str(1+j),clip3(a,.977,.474),.238,jade,mod,3)
stop_wires()
