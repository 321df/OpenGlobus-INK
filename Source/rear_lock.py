"""O24 x M11 rear seating study. Visible arms, wire tails and access windows follow
the two photographs. The five hidden meshes, inside pivots, springs and positive
locks are H. The white arms are working levers on the three detent spindles.
The ratios of two setting branches are exactly 1 and -1 and the third is direct.
"""
rear_source='M09 M11 O24 | H • restrained output via fitted back train, not a factory drawing'
def build_back():
 tagblock('91B  •  PERIOD   /   REAR TRANSFERS',rear_source,'补偿输出的机械止逆支路。整分轮直接固定。十分位经一只过轮，百分位经两只过轮引到后侧。均为 1∶1，百分位反向。',gearing)
 support=group('PA  ·  rear carriage',N,gearing)
 park={1:escgo[1]}
 x2=pc.cams[1].f;x3=pc.cams[2].f
 end=[pc.cams[0].f,(119.574,-.78),(92.66,9.38)]
 P2=[x2,train.circle(x2,end[1],.192*49,.192*49,1),end[1]]
 P3=[x3,train.xy(x3,.164*80,124)]
 P3+=[train.circle(P3[-1],end[2],.164*120,.164*80,-1),end[2]]
 brassplate=colour('A • Passivated bearing stock',(.362,.238,.149),.751,.354)
 cream=colour('A • Ivorex arm',(.746,.712,.584),.097,.372)
 phosphor=colour('A • Drawn spring brass',(.477,.298,.145),.88,.278)
 anchoring=[(99.67,39.892),(127.28,-6.53),(80.662,-5.501)]
 springpts=[(113.173,41.021),(131.55,6.899),(68.746,4.57)]
 directions=[212.791,135.,3.01]
 headsize=[16.776,13.722,13.535]
 boreholes=[(end[0],.811),(x3,.811)]
 def p_flange(tag,rot,z,r,dr,sign):
  ring(tag,r,.261,cu,(0,0,z+sign*dr),rot,ri=.784,n=48,be=.043)
 for j,label,pts0,ts0,zk,h0 in [(2,'PA · tenth',P2,[22,76,22],-105.554,.566),(3,'PA · hundredth',P3,[40,120,120,40],-106.348,.648)]:
  train0=[escgo[j]]
  for k,(point,number) in enumerate(zip(pts0[1:],ts0[1:]),1):
   key='PA  ·  %d.%d'%(j,k)
   rr=bind(localrot(key+' retaining spindle',support,(*point,0)),f'{ts0[0]*(-1)**k}*Hold{j}/{number}')
   train0.append(rr)
   # The centre of the large service aperture carries a separate thin oil bridge.
   if j==3 and k==3:
    tube(key+' journal',.749,0,-108.494,-105.334,steel,rr,n=52)
   else:
    tube(key+' journal',.749,0,-109.874,zk+h0*.5+.215,steel,rr,n=52)
    boreholes.append((point,.793))
   if k!=len(ts0)-1:
    p_flange(key+' boss',rr,zk,1.359,h0*.5+.182,-1)
    if j==2:tube(key+' extended bush',1.166,.778,-108.395,-106.211,nickel,rr,n=52)
    else:tube(key+' extended bush',1.166,.778,-108.395,-107.054,nickel,rr,n=52)
  park[j]=train0[-1]
  zpair(label,pts0,ts0,zk,train0,[.795]*len(ts0),h0)
 p_flange('PA  ·  inboard ring',escgo[3],-106.348,1.149,.506,1)
 p_flange('PA  ·  press ring',escgo[2],-105.554,1.076,.489,-1)
 # From both views. Covers C1 and C2 spindles, leaves access to C3 through a round port.
 wall=-109.074;th=.944
 tagblock('91C  •  PERIOD   /   BACK PLATE','M11 O24 | B/H • aperture pattern, thickness reconstructed','后端承力盖板。冲压减重轮廓和观察孔参照实物。位置避开落点电机、插座和分速轮列。',support)
 # This narrow underlying arm is in front of the 0.01 retaining wheel and is
 # attached at two genuine bosses. Visible through the large inspection port.
 poles=[(64.95,8.368),(74.08,22.441),(74.702,47.108),(118.86,36.058),pinanchor[1]]
 # Machined return edge of P2, shared with both detachable blocks. The
 # transverse screw apertures continue through the timing frame itself.
 web=rect(2.763,42.79,.981,67.395,26.937)
 for pp in poles[1:3]:
  web|=slot((67.665,pp[1]),pp,2.026)&box(66.014,0,93,60)
 web=clean(web,1.15)
 for pp in poles[1:3]:web-=disk(*pp,.678,52)
 machine(O['P2  ·  drilled sideplate'],ring('_seat',.66,4.318,alu,(*poles[0],-104.345),support,n=56,be=0))
 a3=plank('PA  ·  seat angle',web,3.917,dural,(0,0,-103.36),support,be=.069)
 for yt in PAfeet:
  machine(a3,ring('_heel',.694,7.526,alu,(67.511,yt,-103.084),support,RX,n=56,be=0))
  tapping((68.816,yt,-103.084),support,4.716,.906,RX,steel)
 # The horizontal axis bridges are bolted to both upper and lower timing plates.
 bar0=slot(poles[0],end[2],2.228)|slot(poles[1],(81.63,8.56),2.071)
 bar0=clean(bar0,1.039)-disk(*end[2],1.214)
 for p2 in poles[:2]:bar0-=disk(*p2,.711,48)
 plank('PA  ·  front journal arm',bar0,.496,champ,(0,0,-105.615),support,be=.048)
 tube('PA  ·  0.01 bush',1.192,.782,-105.954,-105.286,cu,support,end[2],n=56)
 boundary=[(63.721,7.937),(65.235,4.91),(74.59,-5.495),(78.01,-8.31),(82.819,-8.31),(83.263,-6.67),(83.263,3.322),(107.644,3.322),(107.644,-7.484),(109.71,-9.005),(116.558,-9.005),(118.926,-11.633),(126.911,-11.633),(130.286,-10.197),(135.565,-.84),(134.331,8.74),(128.72,11.156),(123.894,13.56),(119.679,31.41),(122.51,34.417),(121.95,37.336),(118.861,42.932),(100.5,42.932),(86.726,42.815),(79.25,49.98),(76.348,53.611),(73.21,53.334),(71.497,46.218),(70.298,31.71),(68.561,27.022),(63.421,26.954)]
 shape=clean(Polygon(boundary),1.267).buffer(-.886).buffer(.886)
 shape-=disk(127.709,21.658,9.487,112)
 shape-=slot((64.722,13.185),(64.722,21.53),3.764)
 shape-=disk(76.271,6.32,3.62,80)
 shape-=disk(106.674,36.432,3.697,92)
 shape-=disk(94.693,12.36,10.866,148)-disk(*P3[2],2.564,52)
 shape-=disk(79.87,42.174,2.741,68)
 shape-=slot((84.361,38.112),(91.495,45.738),2.972)
 for pos0,rr0 in [*boreholes,*zip(anchoring,[1.246]*3),*zip(springpts,[.855]*3),*zip(poles,[.827]*5)]:
  shape|=disk(*pos0,rr0+1.034)
 # Immediately above this edge sits the mitred RS32 base.
 shape-=Polygon([(85.11,42.946),(137,42.946),(137,67.),(60.718,67.)])
 shape=clean(shape,.39).buffer(-.478).buffer(.478).simplify(.003)
# Bearings in the plate.
 for p,r in boreholes:
  shape-=disk(*p,r+.372,56)
  tube('PA  ·  shoulder bearing',r+.337,r,-109.628,-108.464,cu,support,p,n=52)
  tube('PA  ·  oil rim',r+.572,r+.016,-109.877,-109.656,nickel,support,p,n=52,be=.043)
  tube('PA  ·  surface seal',r+.031,.386,-109.959,-109.919,blueblack,support,p,n=52,be=.014)
 for p in anchoring:
  shape-=disk(*p,1.382,64)
  tube('PA  ·  release bush',1.349,1.001,-109.727,-108.487,cu,support,p,n=52)
  tube('PA  ·  fulcrum seat',1.792,1.028,-109.923,-109.762,nickel,support,p,n=52,be=.039)
 for p in springpts:shape-=disk(*p,.786,52)
 assert shape.contains(disk(129.058,7.943,1.139))
 shape-=disk(129.058,7.943,.722,56)
 for i,p in enumerate(poles):
  shape-=disk(*p,.714,48)
  if i==3:
   # Offset tab between the bearing cover and the older timing lid. The
   # shallow head is over C1. A long through stud there would cut the rim.
   strap3=slot(p,rearpin_3,1.661)-disk(*p,.701,52)-disk(*rearpin_3,.689,52)
   tab3=plank('PA  ·  offset saddle',strap3,.946,champ,(0,0,-107.852),support,be=.056)
   tube('PA  ·  offset ferrule',1.256,.687,-107.341,-103.864,champ,support,rearpin_3,n=52)
   u3=group('PA  ·  swaged peg',(*rearpin_3,0),support)
   turn('PA  ·  offset dowel',[(0,-108.552),(.887,-108.552),(1.007,-108.516),(1.102,-108.459),(1.102,-108.359),(.603,-108.359),(.603,-102.959),(.531,-102.91),(0,-102.91)],steel,u3,n=56)
   tube('PA  ·  seat ring',1.326,.677,-108.558,-108.363,cu,support,p,n=52,be=.045)
   tapping((*p,-109.582),support,2.426,.905,INV)
   continue
  stop=(-105.914 if i<2 else -105.368 if i==2 else -103.859)
  tube('PA  ·  cover stud',1.42,.682,-108.562,stop,champ,support,p,n=56)
  tapping((*p,-109.582),support,7.055 if i<3 else 8.84,.855 if i==4 else .902,INV)
 for p in [(72.073,7.03),(113.339,33.172),(73.177,33.57)]:
  shape-=disk(*p,.667)
  tapping((*p,-109.586),support,1.984,.824,INV)
  tube('PA  ·  plate retainer',1.147,.692,-108.565,-107.37,cu,support,p,n=6)
 for p in [(90.64,28.65),(107.9,23.55),(83.85,22.492),(110.344,28.461),(93.464,33.132),(114.674,11.7)]:
  if shape.contains(disk(*p,.771)):shape-=disk(*p,.248,24)
 assert shape.geom_type=='Polygon' and shape.is_valid,'rear aperture'
 plank('PA  ·  relieved bearing cover',shape,th,brassplate,(0,0,wall),support,be=.102)
 # One positive lock per output. No visual duplicate inside the transmission plate.
 for j,center in enumerate(end,1):
  key='C%d  ·  '%j
  tagblock('91.'+str(j)+'  •  HOLDING PAWL',rear_source,'补偿棘轮 '+str(j)+'。拨片、爪尖与穿板枢轴刚性连接。回簧尾端固定，活动端进入拨片长孔。',support)
  base=anchoring[j-1];src=park[j];driven=pc.cams[j-1]
  sense=1 if j!=3 else -1
  rroot=(5.441,4.862,5.51)[j-1];lift=.176;duty=.958;d=driven.wheel
  length=sqrt(train.D(base,center)**2-rroot**2)
  az=train.arg(center,base)-atan2(-sense*length,rroot)
  zz=-106.401 if j==1 else -107.659
  def point(u):
   t=u%1.;phi=-sense*u*tau/d
   h=(1-abs((t-duty)/(1-duty if t>duty else duty)))*lift
   y=-sense*(length-sqrt(length*length-h*h))
   a=complex(rroot+h,y)*complex(cos(phi),sin(phi))
   return a.real,a.imag
  pts=[point(i+k)for i in range(d)for k in [*[duty*t/9 for t in range(10)],*[duty+(1-duty)*t/6 for t in range(1,6)]]]
  rat=Polygon(pts)-disk(0,0,1.115,64)
  for h in range(6):rat-=disk(*xy(.674*rroot,pi*h/3),.183*rroot,44)
  rat0=plank(key+'ratchet '+str(d)+'T',rat,1.002,champ,(0,0,zz),src,rz(az),.012)
  rat0['teeth']=d;rat0['Lock_gain']=sense;rat0['Rise_fraction']=duty;rat0['Root_mm']=rroot
  tube(key+'ratchet arbor bush',1.083,.798,zz-.556,zz+.556,cu,src,n=56)
  tube(key+'ratchet heel',1.814,.807,zz+.573,zz+.754,nickel,src,n=56,be=.036)
  if j==1:
   tube(key+'rear spacer',1.336,.808,-108.386,-106.998,cu,src,n=56)
   tube(key+'front spacer',1.42,.808,-105.587,-104.289,cu,src,n=56)
  else:
   tube(key+'rear spacer',1.257,.798,-108.397,zz-.591,cu,src,n=56,be=.042)
  phi0=pc.smooth(min(driven.phase,pc.RISE),pc.RISE)
  assert abs(phi0*driven.strokes-round(phi0*driven.strokes))<1.e-8
  prop('click%d'%j,f'(Hold{j}*126/(2*pi))%1')
  prop('tooth%d'%j,f'min(click{j}/{duty},(1-click{j})/{1-duty:.14g})')
  prop('detent%d'%j,f'{-sense}*asin({lift/length:.14g}*tooth{j})')
  seat=group(key+'click assembly',(*base,0),support,rz(az))
  active=bind(localrot(key+'check pawl',seat),'detent%d'%j)
  tip=Polygon([(.008,sense*length),(1.015,sense*(length-.603)),(1.237,sense*(length-.049))])
  shape0=tip|slot((.954,sense*(length-.309)),(1.222,sense*(length*.624)),.381)
  shape0|=slot((1.222,sense*(length*.624)),(0,0),.488)|disk(0,0,1.578)
  shape0=clean(shape0,.116)-disk(0,0,.96)
  # Keep the sharp working point; the inside corners are relieved only behind the nose.
  shape0|=tip
  plank(key+'detent',shape0,.732,nickel,(0,0,zz),active,be=.013)
  offsetZ=6.047 if j==3 else 0.
  zcap=(-103.493 if j==3 else zz+.566)
  turn(key+'pawl spindle',[(0,-113.195),(.764,-113.195),(.916,-113.07),(.916,zcap),(.804,zcap+.075),(0,zcap+.075)],steel,active,n=60)
  tube(key+'pawl gudgeon',1.274,.959,zz+.408,zz+.558,cu,active,n=52,be=.026)
  if j==1:tube(key+'pivot collar',1.276,.951,-108.429,zz-.406,cu,active,n=52)
  # Exterior slotted arm. Spring is anchored in the plate at the stationary end only.
  yaw=radians(directions[j-1])
  start=group(key+'release lever',(0,0,0),active,rz(yaw-az))
  L=headsize[j-1]
  blade=unary_union([disk(0,0,2.551,72),disk(L,0,1.417,64)]).convex_hull
  blade-=slot((L-2.88,0),(L-.302,0),.296)|disk(0,0,1.006,56)
  plank(key+'slotted blade',blade, .693,cream,(0,0,-110.374+offsetZ),start,be=.113)
  tube(key+'arm collet',.98,.933,-110.757+offsetZ,-109.978+offsetZ,cu,active,n=52,be=.012)
  if j==3:
   tube(key+'arm extension',1.289,.949,-107.058,-104.762,cu,active,n=60)
   tube(key+'arm button',1.545,.94,-103.897,-103.53,steel,active,n=52)
   tube(key+'shoulder over spring',1.392,.96,-110.697,-109.975,champ,active,n=60)
  tube(key+'spring core',1.385,.946,-112.625,-110.765,cu,active,n=64)
  tube(key+'pawl cap',2.749,.938,-113.091,-112.662,champ,active,n=68)
  tube(key+'waisted head',2.252,.947,-113.414,-113.127,brassplate,active,n=64)
  # The light centre of each cap is visible. Slot size and orientation H.
  stud=turn(key+'headed stud',[(0,-113.739),(.706,-113.739),(.803,-113.711),(.884,-113.642),(.884,-113.397),(.809,-113.351),(.756,-113.227),(0,-113.227)],steel,active,n=48)
  machine(stud,block('_cut',(2.23,.249,.713),steel,(0,0,-113.817),active,q=rz(.724*j),be=0))
  fd=stud.modifiers.new('Slot chamfer','BEVEL');fd.width=.015;fd.segments=2;fd.harden_normals=True
  stud.modifiers.new('Burnish','WEIGHTED_NORMAL')
  pa_spring(j,base,yaw,L,springpts[j-1],-sense*asin(lift/length),support,phosphor)
def pa_spring(j,base,phi,L,anc,delta,parent,ma):
 name='C%d  ·  '%j
 post=group(name+'wire root',(*anc,0),parent)
 tube(name+'spring seat',.715,.208,-111.39,-108.407,nickel,post,n=48)
 tube(name+'seat flange',1.109,.742,-109.813,-109.592,cu,post,n=48,be=.047)
 tube(name+'spring rivet',.963,.742,-111.331,-111.118,brass,post,n=48,be=.033)
 # Lines tangent to a helix connect the stationary and moving arms. Both ends
 # pass through the respective holes; the radius is solved for constant wire length.
 free=np.array(anc)-base
 target=L-1.375
 Z1,Z2=-112.382,-110.963
 count=192;nv=12;wire=.119;rb=.523
 rad=1.822;span=2.581
 a0=atan2(*free[::-1]);a1=phi
 turns=ceil((a0+acos(rad/np.linalg.norm(free))-a1+acos(rad/target)+tau*1.72)/tau)
 def spring_table(r,yaw):
  th1=a0+acos(r/np.linalg.norm(free));th2=yaw-acos(r/target)+turns*tau
  a=np.linspace(th1,th2,count+1);u=np.arange(count+1)/count
  hel=np.column_stack((r*np.cos(a),r*np.sin(a),Z1+(Z2-Z1)*u))
  # A rounded quarter bend at each tail leaves a straight vertical seat.
  def tip(pt,theta,z,finish):
   forward=np.array([-sin(theta),cos(theta)])*(-1 if finish else 1)
   arc=np.linspace(0,pi/2,11)
   m=np.column_stack((pt+rb*(1-np.sin(arc[:,None]))*forward,z+rb*(1-np.cos(arc))))
   def offset(el):
    h=pt+el*forward
    return [float(h[0]),float(h[1])]
   if finish and j==3:
    # The white lever projects toward the motor in the inverted rear view.
    # The wire passes the edge of the short cover tongue, then dives below
    # the barrel using two opposed 90 degree bends. Both are on the free side.
    assert abs(z-Z2)<.0001
    rise=6.047
    m[:,2]+=rise
    Lh=np.sqrt(target*target-r*r)
    positions=[]
    U=.895
    e=Lh-3.656
    for v in arc:
     positions.append([*offset(e-U*sin(v)),Z2+U*(1-cos(v))])
    for v in arc:
     positions.append([*offset(e-U*(2-cos(v))),Z2+rise-U*(1-sin(v))])
    return np.vstack((np.array(positions),m,[*pt,-109.851+rise]))
   return np.vstack((m,[*pt,-109.851 if finish else -108.32]))
  pts=np.vstack((tip(free,th1,Z1,False)[::-1],hel,tip(np.array(xy(target,yaw)),th2,Z2,True)))
  return pts
 def length(p):return np.linalg.norm(np.diff(p,axis=0),axis=1).sum()
 length0=length(spring_table(rad,phi))
 def surface(f):
  angle=phi+delta*f;r=rad
  for q in range(4):
   x=length(spring_table(r,angle));k=(length(spring_table(r+.0001,angle))-x)*10000
   r+=(length0-x)/k
  C=spring_table(r,angle)
  tang=np.gradient(C,axis=0);tang/=np.linalg.norm(tang,axis=1)[:,None]
  # Rotation-minimising frames give true circular wire near the bends.
  n0=np.array([1.,0.,0.]);N=[]
  for v in tang:
   n0-=np.dot(n0,v)*v;n0/=np.linalg.norm(n0);N.append(n0.copy())
  N=np.asarray(N);b=np.cross(tang,N)
  a=np.arange(nv)*tau/nv
  vs=C[:,None]+wire*(N[:,None]*np.cos(a)[None,:,None]+b[:,None]*np.sin(a)[None,:,None])
  return vs.reshape(-1,3)
 vr,vm,ve=[surface(f)for f in (0.,.5,1.)];last=len(vr)//nv-1
 ff=[(i*nv+k,i*nv+(k+1)%nv,(i+1)*nv+(k+1)%nv,(i+1)*nv+k)for i in range(last)for k in range(nv)]
 ff.extend([tuple(reversed(range(nv))),tuple(range(last*nv,(last+1)*nv))])
 me=data(name+'spring helix',vr.tolist(),ff,[True]*(len(ff)-2)+[False,False])
 sp=obj(name+'return wire',me,(*base,0),parent,I,ma)
 sp['Length_mm']=length0;sp['Wire_radius']=wire;sp['Detent_peak']=delta;sp['Bent_in_model']=True
 sp.shape_key_add(name='Zero')
 fk=sp.shape_key_add(name='Throw');fk.data.foreach_set('co',ve.astype('f').ravel())
 wk=sp.shape_key_add(name='Mid arc');wk.data.foreach_set('co',(vr+vm-(vr+ve)*.5).astype('f').ravel())
 dep(fk,'value',-1,'x',x=sources['tooth%d'%j])
 dep(wk,'value',-1,'4*x*(1-x)',x=sources['tooth%d'%j])
build_back()
