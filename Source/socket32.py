"""RS32TV, after Shirriff, electronics article lines 68–73; face layout traced from O24/E15.
No assignments to the 32 positions are implied. A and B are the author's workshop labels.
"""
ref32='E15 E16 O16 O24 / electronics §external connector | A/B • RS32TV, 7/5, H • routing'
plug=O['Connector']
for wo in list(plug.children):
 if wo and wo.name in O:remove(wo)
remove('Terminal strip','Terminal strip.001')
tagblock('94  •  RS32TV   /   PLUG',ref32,'后插座。32 根凸针、瓷芯、外螺纹、安装平台、5 位与 7 位接线排。功能分配未知。',plug)
attr(plug,'RS32TV，插座与 A、B 两条接线排。',ref32,'A | 32 pins, 5 + 7')
phosphor=colour('A • Contact gold',(.765,.422,.123),.89,.263)
ivored=colour('A • Pressed insulator',(.633,.555,.434),.089,.493)
burg=colour('A • Phenolic strip',(.209,.046,.016),.013,.422)
verd=colour('A • Blue varnish',(.016,.175,.153),.521,.232)
crimp=colour('A • Canvas sleeve',(.394,.22,.074),.085,.538)
darkjack=colour('A • Black rubber',(.011,.013,.016),.106,.448)
def jacket():
 n=120;nt=9*16;vs=[];fs=[];sf=[]
 for k in range(nt+1):
  z=1.833+6.915*k/nt
  for j in range(n):
   f1=((z-1.833)/1.238-j/n)%1
   val=min(1,max(0,1.43-3.9*abs(f1-.5)))
   r=11.69+.75*val*min(1,(nt-k)/12,k/9)
   vs.append((*xy(r,j*T/n),z))
 for r,z in [(11.43,8.946),(10.286,8.946),(10.075,8.698),(10.075,-8.377),(10.211,-8.691),(11.889,-8.691),(12.021,-8.526),(12.021,1.571),(11.984,1.749)]:
  vs.extend([(*xy(r,j*T/n),z) for j in range(n)])
 for kk in range(len(vs)//n):
  a=kk*n;c0=((kk+1)*n)%len(vs)
  for jj in range(n):
   j1=(jj+1)%n
   fs.append((a+jj,a+j1,c0+j1,c0+jj));sf.append(kk not in (nt+1,nt+5))
 case0=obj('RS  ·  turned connector shell',data('RS  ·  outer thread',vs,fs,sf),N,plug,I,nickel)
 edge_mark(case0.data,.72)
 return case0
jacket()
# Orientation marks refer to physical rows in the photo, not to electrical pin numbers.
ins_pins=[];rows=[2,5,6,6,6,5,2]
for i,nr in enumerate(rows):
 for j in range(nr):ins_pins.append(((j-(nr-1)/2)*2.774,(i-3)*2.645))
assert len(ins_pins)==32
pcut=disk(0,0,9.986,160)-unary_union([disk(x,y,.76,28) for x,y in ins_pins])
pcut-=rect(1.815,2.039,.41,0,-10.182)
plank('RS  ·  ceramic insert 32',pcut,10.894,ivored,(0,0,-1.789),plug,be=.062)
plank('RS  ·  polarising key',rect(1.662,.723,.144),14.21,steel,(0,-9.684,.48),plug,be=.053)
# A turned pin with a solder bore and a visible head chamfer. One mesh shared 32 ways.
pr=[(.401,-11.44),(.675,-11.44),(.728,-11.331),(.728,3.796),(.671,3.838),(.497,3.86),(.497,7.435),(.49,7.555),(.42,7.627),(.30,7.68),(0,7.68),(0,-8.004),(.368,-8.215),(.401,-8.337)]
for i,pt in enumerate(ins_pins):
 g=group('RS  ·  contact site %02d'%(i+1),(*pt,0),plug)
 pn=turn('RS  ·  pin • solder cup',pr,phosphor,g,n=44)
 pn['Evidence']='A | 32 位凸针。截面与孔距 B。';pn['Code']='index only %02d'%(i+1)
 shoulder('RS  ·  foot insulator',-8.232,-7.33,.874,g,crimp,.747,.064)
 shoulder('RS  ·  locating ring',3.677,3.796,.913,g,ivored,.747,.037)
ppill=[(x,y) for x in [-13.3,13.3] for y in [-13.3,13.3]]
stages0=rect(34.38,34.38,4.07)-disk(0,0,12.086,128)-unary_union([disk(*p,1.033) for p in ppill])
plank('RS  ·  socket flange',stages0,3.789,nickel,(0,0,-5.001),plug,be=.186)
pinwall=rect(36.59,36.33,3.81)-disk(0,0,12.166,128)-unary_union([disk(*p,1.071) for p in ppill])
pinwall-=disk(-11.088,18.865,1.714,56)
pinwall-=disk(-19.45,-18.54,3.173)
for tmp in [-1,1]:pinwall-=disk(-18.65,tmp*13.095,1.225)
plank('RS  ·  rubber gasket',pinwall,.246,darkjack,(0,0,-7.045),plug,be=.087)
for pp in ppill:tapping((*pp,-3.084),plug,6.939,1.43)
# E16: insulated distribution strips at either side of the solder cups.
# Their visual screw and lug spacing is a reconstruction. No speculative pin names.
tagblock('94A  •  RS32TV   /   TERMINAL STRIPS',ref32,'接线排、铜眼与端子封漆。末端线色和去向只有部分影像依据。',plug)
plugsites={};earpts=[(-18.65,-13.091),(-18.65,13.095),(22.69,-14.61),(22.69,14.616)]
seatpts=[(-19.45,-18.54),(44.158,12.711)]
# Mounting ears visible in O24. A corner of the rectangular flange is sheared clear of the case step.
st0=Polygon([(-23.421,-22.64),(-16.737,-22.64),(-12.868,-18.829),(27.389,-18.829),(48.71,2.156),(48.71,14.483),(45.79,18.825),(-18.962,21.976),(-23.421,-6.041)])
st0=st0.buffer(-1.836).buffer(1.836)-disk(0,0,12.136,136)
for pt in ppill:st0-=disk(*pt,1.013)
for pt in earpts:st0-=disk(*pt,.812)
assert all(st0.contains(disk(*pt,3.106)) for pt in seatpts)
st0-=disk(-11.088,18.865,1.139)
mount32=plank('RS  ·  terminal carrier',st0,1.567,alu,(0,0,-7.978),plug,be=0)
mount32['Evidence']='B | O24 O16 E16 可见斜边和两个对角沉孔，伸出长度按投影比例复原。'
for i0,pt in enumerate(seatpts):
 mcut=turn('RScut',[(0,-9.8),(1.41,-9.8),(1.41,-8.479),(3.254,-7.039),(3.254,-6.641),(0,-6.641)],alu,plug,(*pt,0),n=76)
 machine(mount32,mcut)
md0=mount32.modifiers.new('Machined arris','BEVEL');md0.segments=3;md0.width=.061;md0.limit_method='ANGLE';md0.harden_normals=True
mount32.modifiers.new('Plate normals','WEIGHTED_NORMAL')
# Two flush, slotted mounting screws. The head sits in a turned taper in the plate.
for ii,pt in enumerate(seatpts):
 sink=fasten('RS  ·  bracket screw',(*pt,-8.7615),plug,6.572 if ii==0 else 2.764,1.731,I,nickel)
 for ob in list(sink.children):
  if not ob.name.startswith('Stud'):remove(ob)
 sink.rotation_quaternion=rz((1.051,1.487)[ii])
 hs=turn('RS  ·  slotted flat head',[(0,.298),(1.216,.298),(2.889,1.604),(2.899,1.641),(2.858,1.681),(0,1.681)],nickel,sink,n=80)
 machine(hs,block('Slot', (7,.514,.884),steel,(0,0,1.575),sink,be=0))
 ed=hs.modifiers.new('Broken kerf edges','BEVEL');ed.width=.021;ed.segments=3;ed.limit_method='ANGLE';ed.harden_normals=True
 hs.modifiers.new('Burnish','WEIGHTED_NORMAL')
# Black corner boot visible at the heel of the connector in O16, O24. 
boot=(rect(40.052,11.66,2.733,0,15.443)|rect(6.396,23.042,2.631,-16.828,9.75))-rect(36.827,36.57,3.862)
boot-=disk(-11.088,18.865,1.864,56)
boot=clean(((boot&st0.buffer(-.19))-disk(*earpts[1],1.423)).buffer(-.28).buffer(.28),.21)
if boot.geom_type=='MultiPolygon':boot=max(boot.geoms,key=lambda g:g.area)
plank('RS  ·  corner insulator',boot,3.886,darkjack,(0,0,-5.198),plug,be=.362)
for j0,pt in enumerate(earpts):
 # Insulating varnish over the two screwed terminals, positions inferred from E16 solder strips.
 p0=turn('RS  ·  sealed end',[(0,-7.171),(.776,-7.171),(.969,-7.098),(.927,-6.867),(.742,-6.733),(.526,-6.701),(0,-6.685)],redlac,plug,(*pt,0),n=32)
 p0['Evidence']='B | O24 红漆位置，E16 端子排背面，遮挡部分定位按孔对应推定。'
for pt in ppill:
 ring('RS  ·  retaining nut',1.99,1.032,steel,(*pt,-9.378),plug,ri=1.177,n=6,be=.154)
for key,x0,h0,count in [('B',-18.65,13.09,5),('A',22.69,14.61,7)]:
 pa=group('RS  ·  strip '+key,(x0,0,-12.174),plug,INV)
 holes=[(0,i*h0) for i in [-1,1]]
 def stripcenter(n,j):
  return (j-(n-1)*.5)*(3.567 if n==5 else 3.392)
 ys=[stripcenter(count,t) for t in range(count)]
 shape=rect(5.403,h0*2+4.05,1.59)-unary_union([disk(*p,.785) for p in holes])-unary_union([disk(0,y,.669) for y in ys])
 for yy in ys:
  for sx in (-1,1):shape-=disk(2.96*sx,yy,1.131)
 pl=plank('RS  ·  '+key+' phenolic board',shape,1.517,burg,N,pa,be=.128)
 pl['Evidence']='A | 5 + 7 端位。B/H | 孔距、厚度、方向。'
 for pt in holes:
  ring('RS  ·  stand off',1.95,2.493,crimp,(*pt,-2.088),pa,ri=.818,be=.124)
  tapping((*pt,.795),pa,5.385,1.051)
 for j,y in enumerate(ys):
  pin=group('RS  ·  tab '+key+str(j+1),(0,y,0),pa)
  shoulder('RS  ·  eyelet',-1.917,1.786,.634,pin,nickel,.261)
  for ii in [-1,1]:
   pt0=(ii*3.533,0)
   strip0=slot((0,0),pt0,.908)-disk(0,0,.672)-disk(*pt0,.707)
   plank('RS  ·  flag',strip0,.422,phosphor,(0,0,ii*1.091),pin,be=.049)
   ring('RS  ·  tinned eye',.682,.904,verd,(*pt0,ii*1.091),pin,ri=.446,be=.17,n=44)
   plugsites[(key,j,ii)]=(113-x0-pt0[0],62-y,-116.39+12.174+ii*1.091)
  shoulder('RS  ·  eye cap',1.369,1.617,.869,pin,verd,.674)
