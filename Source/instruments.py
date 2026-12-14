"""Indicator drives. Radii are reconstructed from the desired motion law, not historical survey data."""
camroot=assembly('89  •  DISPLAYS   /   FOLLOWERS','M16 M21 M23 | H','按球面坐标函数反求滚子包络，轮廓与输出变比为等效几何。')
def toothed_bar(nm,m,k,base,pinY,pa,face):
 # Local +Z is rack motion. The pitch point lies at the centre of a tooth space.
 pitch=pi*m
 sy=1 if base>pinY else -1
 reach=.815-.048
 lim=pitch*k;h=pi*.25*m-.031*m
 xroot=1.236*m;xtip=-m
 w0=h+xroot*tan(radians(20));w1=h+xtip*tan(radians(20))
 pts=[(base+sy*xroot,-lim)]
 for i0 in range(-k,k):
  z=(i0+.5)*pitch
  pts.extend([(base+sy*r,z+dx) for dx,r in [(-w0,xroot),(-w1,xtip),(w1,xtip),(w0,xroot)]])
 pts.extend([(base+sy*xroot,lim),(base+sy*(xroot+reach),lim),(base+sy*(xroot+reach),-lim)])
 p=Polygon([YZ(pt) for pt in pts])
 return yzplate(nm+'  ·  hobbed rack',p,1.01,steel,face,pa,.021)
def coilSpring(n,pa,y,x,za,zb,offset,R,r,nt=13,ma=iron):
 count=nt*28;nr=10;vs=[];fs=[];slope=[];length=zb-za
 for j0 in range(count+1):
  al=j0*tau*nt/count;w=j0/count
  for k0 in range(nr):
   t=k0*tau/nr;rad0=R+r*cos(t)
   vs.append((x+rad0*cos(al),y+rad0*sin(al),(za+w*length)+r*sin(t)))
   slope.append(w)
   if j0>0:
    a=(j0-1)*nr+k0;c=(j0-1)*nr+(k0+1)%nr;fs.append((a,a+nr,c+nr,c))
 fs.extend([tuple(range(nr)),tuple(reversed(range(count*nr,(count+1)*nr)))])
 me=data(n,vs,fs,True)
 bm=bmesh.new();bm.from_mesh(me)
 if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
 bm.to_mesh(me);bm.free()
 p=obj(n,me,N,pa,I,ma)
 key0=p.shape_key_add(name='Reference');key1=p.shape_key_add(name='Axial travel')
 for t,w in zip(key1.data,slope):t.co.z+=4*w
 key1.slider_min=-1;key1.slider_max=1
 dep(key1,'value',-1,'('+offset+')/4',**exprvars(offset))
 return p
def roller_rack(code,face,z0,r0,sg,k,piny,rad,slider):
 co='Phi' if code=='LAT' else 'Corr'
 n='λ' if code=='LON' else 'φ'
 tagblock('89  •  DISPLAYS   /   FOLLOWERS','M16 M21 M23 | H',('经度非线性修正' if code=='LON' else '纬度读数')+'，按滚动包络拟合。',camroot)
 ob=group(code+'  ·  fixed seat',N,camroot)
 # The pin follows a circular arc. Only its Z component moves this rack.
 sl=group(n+'  ·  spring carriage',(0,0,z0),ob);dr=repr(rad)+'*'+co
 dep(sl,'location',2,str(z0)+'+'+dr,**exprvars(dr))
 sl['Drive']=dr
 rr0=-40+sg*r0-z0
 m=rad/10;sy=1 if code=='LAT' else -1
 yy=piny+sy*rad;barh=(1.236*m+.389)*sy
 edge0=k*pi*m
 toothed_bar(n,m,k,yy,piny,sl,face)
 # Longitude uses an offset connecting link; latitude has a direct lug.
 if code=='LON':
  stem=(yy+barh-1.002,rr0)
  end0=copysign(edge0+.029,rr0)
  end1=rr0-copysign(.716,rr0)
  arm_poly=yzslot((stem[0],end1+.369),(yy+barh,end0-.39),.365)
  yzplate(n+'  ·  rod',arm_poly,1.043,nickel,face,sl,.062)
 # Race wheel with 20-degree pressure flanks. Pinion initial datum is tooth at upper / lower pitch tangent.
 pinion=ingr(n+'  ·  instrument pinion',brass,slider,face-(-127.1 if code=='LAT' else 0.),20,m,1.279,1.066 if code=='LON' else 1.071,0)
 if code=='LAT':
  shoulder(n+'  ·  drive extension',8.772,14.745,1.032,slider,nickel)
  shoulder(n+'  ·  land',11.57,12.472,1.521,slider,cu,1.056)
  shoulder(n+'  ·  cap',14.295,14.692,1.57,slider,steel,1.087)
 else:
  shoulder(n+'  ·  spacer',38.57,42.569,1.522,slider,champ,1.052)
  shoulder(n+'  ·  cap',44.384,45.22,1.515,slider,nickel,1.052)
 # Spring pushes away from the guide, towards the cam, compressing by delta z.
 osign=-1 if code=='LAT' else 1
 zp=(edge0+.329)*osign;zseat=z0+zp
 anch=-78.26 if code=='LAT' else -8.49
 yr=yy+barh
 ppa=group(code+'  ·  linear guide',(face,yr,0),ob)
 railhi=-82.678 if code=='LAT' else -6.01
 zbound=railhi-z0
 if code=='LON':zbound-=1.092
 lo,hi=sorted([zp+osign*.303,zbound])
 tube(n+'  ·  spring pilot',.392,0,lo,hi,steel,sl,(face,yr),be=.066)
 ring(n+'  ·  spring washer',1.046,.449,nickel,(face,yr,zp),sl,be=.048)
 ring(n+'  ·  spring seat',1.263,1.004,cu,(0,0,anch),ppa,ri=.434,be=.143)
 coilSpring(n+'  ·  preloaded spring',ob,yr,face,anch-osign*.762,zseat+osign*.418,dr,.823,.102,13 if code=='LAT' else 7,blueblack)
roller_rack('LAT',-113.52,-58.25,9.71,-1,5,-4.,3.5,O['lat • readout ↻'])
roller_rack('LON',43.54,-20.7,8.141,1,4,.5,4.5,rotors['C10'])
tagblock('89B  •  INDICATOR   /   RING DRIVES','M02 M14 M23 O24 | H','端面齿圈、转向轴和末级表盘传动。安装方式、齿数为推定。',camroot)
for key,nm,sy,mult,alpha,dgexp in [('Q3','lon',1,6.,1.5*pi-100*pi/180,'12*Lam'),('N4','sun',-1,4.875,1.5*pi-.12,'-6*Normal')]:
 drum=O[nm+' • readout ↻']
 xyme=network.r[key].p;axis=rotors[key]
 za=sy*(mult+.69);yr=drum.parent.location.y
 yr=75.5 if sy>0 else -78.35
 pz=yr+za;pinY=pz-xyme[0]
 xx=10.16
 pblock=group(key+'  ·  head',N,camroot)
 pivot=bind(localrot(key+'  ·  dial arbor',pblock,(xx,*xyme),RY),dgexp)
 har=group(key+'  ·  horn',(0,0,xx),axis)
 vk=group(key+'  ·  pivot',N,pivot,I if sy>0 else INV)
 bv0=bevel(har,20,5.34,pi/4,1.061,nickel,0,key+' · dial')
 bv1=bevel(vk,20,5.34,pi/4,.91,brass,pi/20,key+' · head')
 fixings=tuple((50.315,tau*j/12,.351)for j in range(12)) if key=='Q3' else ()
 rg=ingr(key+' · display ring',champ,drum,za,216,.48,.983,49.453,-alpha,fixings=fixings)
 pg=ingr(key+' · output',steel,pivot,pinY,18,.48,1.217,1.734,pi/18)
 flanged(key+'  ·  sleeve',pivot,pinY,1.217,1.718,.919,cu,.321,.261)
 shoulder(key+'  ·  journal',min(sy*.601,pinY+sy*1.448),max(sy*.601,pinY+sy*1.448),.872,pivot,steel)
 shoulder(key+'  ·  axial bush',15.61,20.71,1.416,axis,champ,1.061)
 # Q3 uses registered through-rivets. N4 is replaced with the slip interface in eclipse_cup.
 for j in range(12):
  pt0=xy(50.315,T*j/12)
  tube(key+'  ·  ring washer',.616,.329 if key=='Q3' else 0,za+.524*sy-.027,za+.524*sy+.027,iron,drum,pt0,be=.009,n=28)
  ring(key+'  ·  upset head',.475,.229,steel,(*pt0,za+.686*sy),drum,be=.097,n=40)
 yd=pz-sy*2.861
 z0=xyme[1]
 tie=rect(20.454,7.804,1.273,17.855,-z0)-disk(xx,-z0,1.683,56)-slot((15.22,-z0),(22.63,-z0),1.702)
 tie-=disk(25.77,-z0,.767)
 plank(key+'  ·  angle foot',tie,1.379,oxide,(0,yd,0),pblock,RY,.096)
 ring(key+'  ·  vertical bearing',1.646,2.735,cu,(xx,yd,z0),pblock,RY,.914,.126)
 ring(key+'  ·  thrust race',1.908,.186,steel,(xx,yd+1.483*sy,z0),pblock,RY,.919,.05)
 tapping((25.77,yd+sy*.704,z0),pblock,2.745,1.014,RY if sy>0 else RY@INV)
 heel=rect(2.975,6.61,.64,25.77,-z0)-disk(25.77,-z0,.767)
 plank(key+'  ·  heel',heel,2.524,nickel,(0,yd-1.98*sy,0),pblock,RY,.103)
 # Crosshead bearing just on the outside of the main frame.
 xring(key+'  ·  line bush',xyme,22.451,27.68,1.723,1.068,cu,pblock)
 xring(key+'  ·  anchor ring',xyme,23.865,24.678,2.127,1.749,nickel,pblock)
 support=(xyme[0]+sy*3.473,xyme[1])
 foot=(yzslot(xyme,(yd-sy*3.355,z0),2.356)&rect(9.15,20,.01,-z0,yd-sy*13.274))-yzdisc(xyme,1.766)
 yzplate(key+'  ·  strut',foot,1.901,dural,26.322,pblock,.105)
# The thin film on the dial faces must be a closed sleeve.
for surf in [o for o in O if o.name.startswith('Vernier •')]:
 md=surf.modifiers.new('Printed band','SOLIDIFY');md.thickness=.013;md.offset=-1;md.use_rim=True
# Lower chassis crosspiece joggles outwards to clear the sun band.
tagblock('50  •  FRAME   /   LOWER RAIL',PR,'底横档为明暗盘让位，沿母件保留固定点。',O['L • Chassis'])
railform=Polygon([(-131,-84.9),(-86,-84.9),(-80,-85.903),(-12,-85.903),(-6,-84.9),(-1,-84.9),(-1,-83.4),(-6,-83.4),(-80+68,-84.92),(-80,-84.92),(-86,-83.4),(-131,-83.4)])
railform=railform.buffer(-.231).buffer(.231)
remove('Mounting bar')
plank('Mounting bar • joggle',railform,5.2,dural,(0,0,-9),O['L • Chassis'],be=.091)
