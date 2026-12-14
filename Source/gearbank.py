"""M05-style symmetric bevel units; stage spacing is solved from the housing and tooth counts."""
BD='M02 M05 M17 M20 M23 | H • axes, stage ratios and supports'
tags={1:'周期分钟合成',2:'周期小数合成',3:'轨道脉冲汇合',4:'轨道校准',5:'落点进角',6:'日转校准',7:'落点日转补偿',8:'外套合成',9:'经度线性项',10:'经度凸轮修正'}
bank=assembly('83  •  NAVIGATION   /   BANK',BD,'主计算夹板间的差速机构。A、B 为端轮，C 为行星架。')
rotors={'IN':fr,'OUT':rr[0],'T':cross}
gearobj={'IN@56':O['Orbital coupling • 36T'],'OUT@34':O['Daily coupling • 36T']}
for st,ob in gearobj.items():ob['Station']=st
frames={};rot_axis={};hubs={};dbs={};gearD={};cachepin=None
def profileAx(nm,z0,z1,r,par,ri=0,ma=steel,rt=.025):
 return shoulder(nm,z0,z1,r,par,ma,ri,rt)
def bevelunit(key,p,Xm,a1,a2,xc):
 global cachepin
 sec=int(key[1:]);fun=tags[sec]
 tagblock('83.%02d  •  %s   /   %s'%(sec,key,fun),BD,key+' '+fun+'。两端锥齿轮分别空套，行星架固定在中心轴。',bank)
 pa=group(key+'  ·  cassette',(Xm,*p),bank,RX);frames[key]=pa
 pa['Station_mm']=f'A {a1} B {a2} C {xc}';pa['Closure']='A+B=2*C'
 ca=bind(localrot(key+'  ·  carrier',pa),terms[key+'C']);rotors[key+'C']=ca
 # The cross drilling is real. A single shaft with an integral flange carries the transverse pivot.
 dx=35.7 if sec<4 else 0
 z0=28.16+dx-Xm;z1=62.27+dx-Xm;r1=1.03
 profile0=[(0,z0),(.894,z0),(r1,z0+.122),(r1,-1.66),(1.957,-1.66),(2.137,-1.48),(2.137,1.48),(1.957,1.66),(r1,1.66),(r1,z1-.122),(.894,z1),(0,z1)]
 sh=turn(key+'  ·  cross-drilled arbor',profile0,steel,ca,n=64)
 hkey=('bore',Xm)
 if hkey not in meshes:
  tool=ring('Mill',.815,6,steel,N,ca,RY,be=0,n=52)
  machine(sh,tool);meshes[hkey]=sh.data
 else:sh.data=meshes[hkey]
 rounded(sh,.022)
 turn(key+'  ·  crosspin',[(0,-8.062),(.934,-8.062),(1.165,-7.966),(1.165,-7.619),(.795,-7.619),(.795,7.618),(1.165,7.618),(1.165,7.945),(.962,8.062),(0,8.062)],iron,ca,N,RY,64)
 la='('+terms[key+'B']+')-('+terms[key+'C']+')'
 units=[]
 for side,letter,xend in [(1,'B',a2),(-1,'A',a1)]:
  # End gears use an independent +X parent frame for gear attachment. The spider's local Z is ±Y.
  q0=I if side==1 else INV
  end=bind(localrot(key+'  ·  '+letter+' end',ca,N,q0),la)
  sat=bind(localrot(key+'  ·  pinion '+str(side),ca,N,Q(X,-side*pi/2)),'-('+la+')')
  eb=bevel(end,24,7.6,pi/4,1.075,steel,0,key+' '+letter+' bevel')
  sb=bevel(sat,24,7.6,pi/4,.831,nickel,pi/24,key+' '+letter+' planet')
  units.append((eb,sb))
  # Positive clearance conical backs. Bearing-land recess faces follow the 7.6 mm outer cone distance.
  ext=abs(xend-Xm)
  bridge=[(1.074,7.562),(1.59,7.562),(1.782,7.61),(1.812,7.67),(1.812,ext+.807),(1.725,ext+.91),(1.074,ext+.91)]
  turn(key+'  ·  '+letter+' quill',bridge,cu,end,n=72)
  # Use right-handed gear attachment on both sides; the mesh phase is always taken from rear (-Z).
  gp=group(key+'  ·  '+letter+' gear',(0,0,0),end,q0)
  rotors[key+letter]=gp;rot_axis[key+letter]=end
  profileAx(key+'  ·  '+letter+' cone seat',2.418,5.28,1.464,sat,.84,cu)
  profileAx(key+'  ·  '+letter+' thrust',2.201,2.378,1.622,sat,.847,champ)
  profileAx(key+'  ·  '+letter+' end seat',2.232,5.17,1.67,end,1.073,brass)
  profileAx(key+'  ·  '+letter+' shim',1.806,2.112,1.94,end,1.073,blueblack)
  if ext>9.8:
   profileAx(key+'  ·  '+letter+' dog collar',7.94,ext-1.17,1.971,end,1.827,champ)
 dbs[key]=units
 gearD[key+'A']=gearD[key+'B']=gearD[key+'C']=Xm
def through(k,rot,typ):
 n=k+'  ·  '
 if k in ('J5','J8'):
  if k=='J5':
   profileAx(n+'stationary stud',28.28,62.19,.902,rot.parent)
   for lo,hi in [(30.99,49.63),(52.343,57.14)]:profileAx(n+'distance sleeve',lo,hi,1.306,rot.parent,.952,champ)
  x=58.5 if k=='J5' else 51.
  profileAx(n+'free bush',x-1.19,x+1.16,1.355,rot,.944,cu)
  for zz in [x-1.329,x+1.19]:profileAx(n+'oil shim',zz,zz+.116,1.53,rot,.938,nickel,.019)
  return
 r=network.r[k].r
 lo,hi=network.r[k].span
 turn(n+'spindle',[(0,lo),(r-.148,lo),(r,lo+.146),(r,hi-.14),(r-.12,hi),(0,hi)],steel,rot,n=56)
 if k=='S':
  shoulder(n+'retainer',41.128,41.507,1.55,rot,champ,1.115)
  shoulder(n+'thrust ring',44.27,44.547,1.743,rot,cu,1.117)
  shoulder(n+'lower step',48.379,48.835,1.514,rot,steel,1.118)
  turn(n+'stepped collar',[(1.125,51.391),(1.528,51.391),(1.629,51.506),(1.629,53.491),(1.86,53.581),(2.149,53.69),(2.149,55.182),(2.036,55.259),(1.125,55.259)],steel,rot,n=80)
  shoulder(n+'back land',56.855,58.851,1.797,rot,oxide,1.113)
 if k=='K':
  for u,v in [(35.068,37.97),(40.146,49.107)]:
   shoulder(n+'turned bush',u,v,1.38,rot,champ,1.064)
   shoulder(n+'oil groove',v-.26,v-.08,1.43,rot,iron,1.397)
for key,params in network.diff.items():
 bevelunit(key,network.r[key+'A'].p,*params)
rotors['OR']=O['Orbit • reducer ↻'];gearD['OR']=79.
rotors['E4']=O['E4 • day output ↻'];gearD['E4']=79.
rot_axis['OUT']=rr[0];rot_axis['IN']=fr
tagblock('84  •  INTERMEDIATE GEARS',BD,'按实际工作中心距布置的中继及换向轴。',bank)
for key,r0 in network.r.items():
 if key in rotors:continue
 if r0.typ=='diff':raise ValueError(key)
 pa=bank if key not in ('S','K','L5','L7') else housing
 tagblock('84  •  INTERMEDIATE GEARS',BD,r0.desc,pa)
 rot0=bind(localrot(key+'  ·  '+r0.desc,pa,(0,*r0.p),RX),terms[key])
 rotors[key]=rot0
 if r0.typ!='custom':through(key,rot0,r0.typ)
def makegears():
 for g0 in network.gears.values():
  k=g0.rotor
  if g0.name in gearobj:continue
  r0=network.r[k];r1=r0.r+.026
  ax=rotors[k];z=g0.x-gearD.get(k,0.)
  col={'brass':brass,'steel':steel,'silver':nickel,'amber':champ}[g0.mat]
  if r0.typ=='diff':
   tagblock(frames[k[:-1]]['Stage'],BD,tags[int(k[1:3])]+'。'+{'A':'负 X 端轮','B':'正 X 端轮','C':'行星架轮'}[k[-1]],ax)
   if k[-1]!='C':r1=1.83
   if k[-1]=='C':col=champ
  else:tagblock('84  •  INTERMEDIATE GEARS',BD,r0.desc,ax)
  if k in ('J5','J8'):r1=1.382
  if k in ('T','S'):
   tagblock('81  •  WORM   /   CROSS SHAFT','O24 M13 | H',r0.desc,ax)
  sp=6 if k=='T' else 0 if k=='S' else None
  ob=spurgear(k,ax,g0,z,r1,col,r0.typ=='diff',sp)
  if k in ('T','S'):
   ob['Rim_fit']='M13 O24 | T ≈40 S ≈40，近似等径；小轮弧段短，20 齿为传动等效。'
   ob['Ref']='M13 O24 | H • see Checks/Rims.json'
  ob['Connection']=' / '.join(bb.name if aa is g0 else aa.name for aa,bb in network.pairs if g0 in (aa,bb))
  gearobj[g0.name]=ob
 for k,o in rotors.items():
  if k not in ('IN','OUT'):o['Station_code']=k
makegears()
