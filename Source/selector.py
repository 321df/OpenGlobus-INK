"""К2. Physical three-deck switch, two opposed moving contacts per deck.
The shape of the terminals and their assignment is not a wiring schematic."""
selref='M00 E02 | Shirriff electrical §mode | A • 3 × 2, H • dimensions, sectors and wipers'
modebody=assembly('98  •  CONTROL   /   SELECTOR',selref,'三层、每层两极的三位置开关。铜滑环、静触点、轴及双刷片。触点几何为推定。',N,O['K2 • gland'])
modeauto=motioncopy(selector,'Track  •  mode selector')
sources['selauto']=axleprop(modeauto)
bind(selector,'(.77 if Travel_deg>.0001 else 0) if Manual else selauto')
attr(selector,'МП 预报着陆点，З 对地位置，ОТКЛ. 断开。手动行程大于零时联动至 МП。',selref,'A/H')
wafrod=turn('K2  ·  switch spindle',[(0,-30.361),(1.38,-30.361),(1.497,-30.221),(1.497,-28.464),(1.776,-28.369),(1.776,-10.46),(2.414,-10.291),(2.414,-9.039),(0,-9.039)],steel,selector,n=64)
postmount=[(0,7.074),(0,-7.074)]
sideplate=unary_union([disk(0,0,4.841),slot(*postmount,1.486)])-disk(0,0,2.524)
for p0 in postmount:sideplate-=disk(*p0,.648)
plank('K2  ·  plate / front',sideplate,1.168,nickel,(0,0,-9.704),modebody,be=.097)
plank('K2  ·  plate / rear',sideplate,1.413,dural,(0,0,-29.244),modebody,be=.095)
tube('K2  ·  bearing',2.474,1.568,-30.196,-28.441,cu,modebody,n=48)
tube('K2  ·  thrust button',2.156,1.531,-30.362,-30.245,steel,selector,n=44,be=.046)
wafz=[-12.611,-18.825,-25.039]
for p0 in postmount:
 tube('K2  ·  clamp rod',.617,0,-29.947,-8.776,steel,modebody,p0,n=44)
 for zlo,zhi in [(-28.477,-25.684),(-24.401,-19.468),(-18.175,-13.247),(-11.944,-10.36)]:
  tube('K2  ·  interdeck spacer',1.083,.678,zlo,zhi,champ,modebody,p0,n=36)
 ring('K2  ·  end nut',1.328,.826,nickel,(*p0,-30.43),modebody,ri=.654,be=.06,n=6)
switchlugs={}
for j,z0 in enumerate(wafz):
 switch_wafer=group('K2  ·  deck %d'%(j+1),(0,0,z0),modebody)
 k0=disk(0,0,6.77,112)|slot(*postmount,1.13)
 for pt0 in postmount:k0-=disk(*pt0,.684,32)
 k0-=disk(0,0,2.872,76)
 plank('K2  ·  phenolic',k0,1.17,lam0,N,switch_wafer,be=.072)
 # Fixed sectors on the aft face. Contact springs leave a small inspection clearance.
 for i in range(2):
  a0=pi*i
  sleeve0=cookie(3.185,4.049,a0-1.016,a0+1.024,48)
  for h0,phi0 in enumerate([-.77,0,.77,-1.152]):
   ap=a0+phi0
   p0=xy(7.577,ap)
   su0=slot(xy(5.018 if h0!=3 else 3.536,ap),p0,.625 if h0!=3 else .544)
   if h0==3:su0=su0|sleeve0
   su0-=disk(*p0,.382,32)
   plank('K2  ·  throw' if h0<3 else 'K2  ·  common',su0,.219,cu,(0,0,-.724),switch_wafer,be=.031)
   tube('K2  ·  terminal eye',.352,.211,-1.067,-.385,tinned,switch_wafer,p0,n=28,be=.037)
   switchlugs[j,i,h0]=(39+p0[0],54+p0[1],z0-.611)
 driver0=group('K2  ·  rotor %d'%(j+1),(0,0,z0),selector)
 tube('K2  ·  spacer',2.551,1.827,-2.911,.662,burg,driver0,n=64)
 tube('K2  ·  spider',4.261,2.596,-2.483,-1.726,ivored,driver0,n=72)
 for i in range(2):
  w0=group('K2  ·  wiper '+str(2*j+i+1),N,driver0,rz(pi*i))
  plank('K2  ·  leaf',slot((3.034,0),(5.391,0),.437),.17,cu,(0,0,-1.568),w0,be=.029)
  for rd0 in [3.637,5.003]:
   turn('K2  ·  silver contact',[(0,-1.451),(.355,-1.451),(.355,-1.031),(.317,-.933),(.197,-.889),(0,-.886)],tinned,w0,(rd0,0,0),n=32)
