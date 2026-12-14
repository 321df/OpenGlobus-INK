# П217. Cast flange, insulator, seam with rolled rim, two bolted feet and leg sleeves.
p217=EC(513,163);tilt=.327
can0=group('EC  ·  П217',(*p217,0),deck,rz(tilt))
def panelpt(cx,cy):
 return (p217[0]+cos(tilt)*cx-sin(tilt)*cy,p217[1]+cos(tilt)*cy+sin(tilt)*cx)
foot0=unary_union([disk(0,0,9.047,80),disk(-11.,0,2.57),disk(11.,0,2.57)]).convex_hull
for s0 in [-1,1]:
 foot0-=disk(11*s0,0,1.014)
 punch(panelpt(11*s0,0),1.014)
 punch(panelpt(s0*2.874,0),.843)
plank('EC  ·  isolation pad',foot0,.353,burg,(0,0,1.073),can0,be=.086)
plank('EC  ·  power transistor flange',foot0,1.182,nickel,(0,0,1.863),can0,be=.14)
turn('EC  ·  transistor',[(0,2.477),(7.63,2.477),(7.725,2.57),(7.725,2.998),(7.389,3.161),(7.19,3.289),(7.19,6.88),(6.976,7.251),(6.713,7.499),(6.316,7.598),(0,7.598)],alu,can0,n=96)
tor0=toroid('EC  ·  rolled bead',can0,(0,0,3.433),7.441,.212,steel)
for s0 in [-1,1]:
 tapping((11.*s0,0,2.48),can0,5.727,1.346,cap=iron)
 ring('EC  ·  transistor nut',2.014,1.614,nickel,(11*s0,0,-1.762),can0,n=6,ri=1.107,be=.152)
 tube('EC  ·  glass bushing',.814,.315,-2.681,.86,ivored,can0,(s0*2.874,0),be=.086,n=36)
 tube('EC  ·  collector lead',.277,0,-3.073,.847,tinned,can0,(s0*2.874,0),be=.053,n=32)
stamp=group('EC  ·  маркировка',(0,0,7.635),can0,rz(-.705))
write('П217',(0,1.422,0),1.883,scriptblue,stamp,ratio=.78)
write('I-72',(0,-.841,0),1.69,scriptblue,stamp,ratio=.83)
write('ОС',(0,-2.89,0),1.542,scriptblue,stamp,ratio=.899)
plank('EC  ·  factory mark',rect(1.984,1.984,.056)-rect(1.703,1.703,.066),.023,scriptblue,(0,4.069,0),stamp,rz(.776),.006)
# Terminals, resistors and small-signal diodes.
def inlinepart(a,b0,d,kind,tag0,back=False):
 v0=V(a);v1=V(b0);dir0=(v1-v0).normalized();g=(v0+v1)*.5;g.z=d
 zsign=-1 if back else 1
 rad0,le={'r':(1.61,4.588),'s':(1.02,3.417),'d':(.46,1.497),'a':(2.911,3.494),'b':(1.754,2.413)}[kind]
 prefab=group('EC  ·  '+tag0,g,deck,dir0.to_track_quat('Z','Y'))
 if kind in ['r','s','d']:
  fill=greenres if kind!='d' else iron
  turn('EC  ·  '+('axial diode' if kind=='d' else 'resistor'),[(0,-le),(rad0*.721,-le),(rad0*.949,-le+.107),(rad0,-le+.21),(rad0,-le+.728),(rad0*.906,-le+.847),(rad0*.906,le-.847),(rad0,le-.728),(rad0,le-.16),(rad0*.848,le),(0,le)],fill,prefab,n=44)
  coating=dural if kind=='d' else ivory
  zz=le-.89
  shoulder('EC  ·  band',zz-.31,zz,rad0*.913+.064,prefab,coating,rad0*.913+.012,e=.014)
 else:
  turn('EC  ·  can diode',[(0,-le),(rad0-.24,-le),(rad0,-le+.23),(rad0,le-.27),(1.39*rad0,le-.27),(1.39*rad0,le+.224),(1.12*rad0,le+.35),(.81*rad0,le+.38),(.713*rad0,le+1.173),(.46*rad0,le+1.332),(0,le+1.332)],alu,prefab,n=56)
  shoulder('EC  ·  lead seal',-le-.841,-le-.044,.769,prefab,iron,e=.077)
  if kind=='a':
   mark0=group('EC  ·  diode legend',(0,.0,0),prefab)
   for sg in [1,-1]:
    mark1=turn('EC  ·  blue band',[(rad0+.019,sg*1.582-.066),(rad0+.043,sg*1.582-.066),(rad0+.043,sg*1.582+.066),(rad0+.019,sg*1.582+.066)],scriptblue,mark0,n=56)
 for sign0,p3 in [(-1,v0),(1,v1)]:
  a0=le+.024
  if kind in ('a','b'):a0=le+(1.358 if sign0==1 else .87)
  tip=g+dir0*(sign0*a0)
  if (p3.xy-tip.xy).length>.565:
   q0=tip+dir0*sign0*.455
   q1=p3+V((0,0,zsign*.497))
   wire=cord('EC  ·  formed wire',[tip,q0,q1,p3],.164 if kind!='a' else .202,tinned,deck,True)
  else:rodXY('EC  ·  lead',tip,p3,.163,tinned,deck)
for k,x0 in enumerate([37,69,103,163,195]):
 for suffix,yy in [('F',116),('B',236)]:wirepos(str(k)+suffix,x0,yy)
 a0=(*EC(x0,116),1.804);b0=(*EC(x0,236),1.804)
 if k<4:inlinepart(a0,b0,2.415,'d','VD'+str(k+1))
for k,x0 in enumerate([37,103,163]):
 inlinepart((*EC(x0,116),-1.812),(*EC(x0,236),-1.812),-2.26,'d','VD0'+str(k+1),True)
for j,(u,v,w0,kind) in enumerate([(439,597,260,'s'),(661,887,249,'r'),(607,827,311,'r')]):
 a0=wirepos('R%dA'%j,u,w0)
 b0=wirepos('R%dB'%j,v,w0)
 inlinepart(a0,b0,3.071 if j else 2.75,kind,'R'+str(j+1))
for j,(x0,y0,x1,y1) in enumerate([(197,116,218,346),(302,117,261,347)]):
 a0=(*EC(195,116),1.885) if not j else wirepos('PA',x0,y0)
 b0=wirepos('P%d'%j,x1,y1)
 inlinepart(a0,b0,5.455 if not j else 5.207,'a','Д237А · '+str(1+j))
inlinepart(wirepos('N1',614,191,True),wirepos('N2',825,215,True),-3.526,'b','back diode',True)
for j,(x0,y0) in enumerate([(991,172),(249,192),(381,175)]):
 pt=EC(x0,y0)
 if j:continue
 punch(pt,1.45)
 ring('EC  ·  grounded eye',1.405,1.982,nickel,(*pt,0),deck,ri=1.173,be=.068)
 for s0 in [-1,1]:ring('EC  ·  ring flange',1.933,.233,champ,(*pt,s0*1.128),deck,ri=1.172,n=48,be=.054)
card0=card-unary_union([disk(*p,r,32) for p,r in deckholes])
substrate=plank('EC  ·  pierced phenolic',card0,1.692,lam0,N,deck,be=.071)
substrate['Ref']='E03 E04 O24'
