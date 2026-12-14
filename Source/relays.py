"""Bottom-mounted, point to point assembly. E03 and E04 are the front/back drafting references.
Locations use a pixel fit, not a verified electrical netlist.
"""
e_ref='E03 E04 O24 M14 / electronics §overview | A/B • silhouettes, H • routing and section'
deck=O['P • Terminal deck']
remove(*list(deck.children))
mount(clear(deck),(-63.,-69.52,-95.14),O['J • Perimeter cassette'],RY)
attr(deck,'继电器与功率管组件，元件面朝球。位置参照 O24，正反面参照 E03、E04。',e_ref,'A/B')
tagblock('95  •  CONTROL   /   RELAYS',e_ref,'酚醛基板、电子元件及穿板端头。四只继电器、锗功率晶体管和分立元件。',deck)
lam0=colour('A • Brown phenolic',(.079,.0185,.0157),.158,.418)
greenres=colour('A • Resistor enamel',(.025,.142,.037),.168,.261)
scriptblue=colour('A • Component imprint',(.013,.022,.043),.046,.467)
tinned=colour('A • Tinned copper',(.541,.517,.494),.83,.356)
silk=colour('A • Silk screen',(.746,.695,.565),.082,.391)
glue=colour('A • Red seal',(.185,.022,.044),.175,.275)
leadpink=colour('A • Cable ivory rose',(.603,.422,.342),.086,.502)
cordlinen=colour('A • Linen cord',(.563,.41,.203),.04,.576)
def EC(x0,y0):return ((x0-510)*.128,(244-y0)*.126)
card=Polygon([EC(*p) for p in [(25,102),(926,102),(1056,145),(1072,169),(1061,201),(834,394),(196,384),(144,261),(20,261)]])
card=card.buffer(-1.24,quad_segs=10).buffer(1.24,quad_segs=10)
deckholes=[];posts0=[];contacts={};st_points={}
def punch(pt,r):deckholes.append((pt,r))
def eye(site,pt):
 posts0.append(pt);contacts[site]=pt
 punch(pt,.474)
 u=group('EC  ·  rivet '+site,(*pt,0),deck)
 shoulder('EC  ·  tinned core',-1.662,1.641,.436,u,tinned,.224,.031)
 for sg0 in [-1,1]:
  v=group('EC  ·  pad',N,u,I if sg0==1 else INV)
  shoulder('EC  ·  cup',.872,1.186,.702,v,tinned,.455,e=.079)
  shoulder('EC  ·  glass seal',1.224,1.565,.676,v,verd,.465,.089)
 return u
def markoval(id0,xx,yy,h=1.7,rot0=0,back=False):
 x,y=EC(xx,yy)
 op=group('EC  ·  index '+str(id0),(x,y,(-.87 if back else .87)),deck,(INV if back else I)@rz(rot0))
 shape=rect(6.767,3.119,1.538)-rect(6.486,2.846,1.383)
 plank('EC  ·  printed oval',shape,.024,silk,N,op,be=.004)
 write(str(id0),(0,0,0),h,silk,op,ratio=.859)
def wirepos(code,xx,yy,back=False):
 eye(code,EC(xx,yy));return (*EC(xx,yy),-1.787 if back else 1.804)
def rodXY(n,a,b,r,col,par):
 d=V(b)-V(a)
 return ring(n,r,d.length,col,(V(b)+V(a))*.5,par,d.to_track_quat('Z','Y'),be=.011,n=32)
for xx,yy,nm in [(128,171,13),(235,308,26),(524,289,28),(752,282,15),(720,354,6),(673,231,22),(788,223,18),(895,225,10)]:
 markoval(nm,xx,yy,1.61,pi/2 if nm in (13,26) else 0)
for xx,nm in [(54,20),(117,18),(177,12)]:markoval(nm,xx,172,1.462,pi/2,True)
for d1,(cx,cy) in enumerate([(672,162),(785,162),(901,162)]):
 x,y=EC(cx,cy)
 pa=group('EC  ·  relay '+str(d1+1),(x,y,0),deck)
 for j,(px,py) in enumerate([(-3.35,-3.13),(0,-3.13),(3.35,-3.13),(-3.35,3.13),(3.35,3.13)]):
  pt=(x+px,y+py);punch(pt,.529)
  ring('EC  ·  socket',.713,.491,burg,(px,py,1.188),pa,ri=.47,be=.06,n=32)
  tube('EC  ·  feedthrough',.404,0,-1.92,1.51,steel,pa,(px,py),be=.052,n=32)
  ring('EC  ·  back pad',.869,.605,verd,(px,py,-1.239),pa,ri=.439,be=.123,n=32)
  st_points[(d1,j)]=pt
 block('EC  ·  hermetic relay',(9.955,12.154,15.05),alu,(0,0,9.164),pa,be=.861)
 for zz in [2.632,15.485]:
  plank('EC  ·  can seam',rect(10.212,12.417,.965)-rect(10.018,12.22,.916),.303,nickel,(0,0,zz),pa,be=.031)
 write('ОТК',(0,-6.105,10.756),1.649,scriptblue,pa,Q(X,pi/2),.92)
 write('17',(0,-6.103,8.093),1.808,scriptblue,pa,Q(X,pi/2))
 dia=group('EC  ·  relay circuit',(0,0,16.715),pa,rz(pi))
 rlay=rect(2.316,2.862,.017)-rect(2.027,2.565,.016)
 plank('EC  ·  relay coil',rlay,.021,scriptblue,(0,2.338,0),dia,be=.002)
 for s0 in [-1,1]:
  block('EC  ·  coil lead',(1.583,.146,.022),scriptblue,(1.956*s0,2.36,0),dia,be=.006)
  ring('EC  ·  pad mark',.23,.029,scriptblue,(3.014*s0,2.36,0),dia,n=20,be=.006)
  write('2' if s0==1 else '1',(s0*2.921,3.761,0),1.129,scriptblue,dia)
 for hh,x0 in enumerate([-2.9,0,2.9]):
  ring('EC  ·  contact mark',.238,.026,scriptblue,(x0,-1.22,0),dia,n=20,be=.006)
  write(str(3+hh),(x0,-.208,0),1.162,scriptblue,dia)
 block('EC  ·  contact',(.142,3.026,.022),scriptblue,(0.,-2.999,0),dia,rz(-.113),be=.005)
 block('EC  ·  arm',(.148,2.22,.021),scriptblue,(2.90,-2.693,0),dia,be=.006)
 block('EC  ·  arm bend',(1.753,.148,.021),scriptblue,(1.93,-3.795,0),dia,be=.006)
cylpt=EC(355,165);roundrelay=group('EC  ·  relay 4',(*cylpt,0),deck,rz(-.288))
turn('EC  ·  cylindrical relay',[(0,1.29),(5.71,1.29),(6.011,1.441),(6.011,17.769),(5.766,17.968),(2.818,17.968),(2.706,17.832),(2.706,16.456),(0,16.456)],nickel,roundrelay,n=84)
shoulder('EC  ·  relay index',16.49,16.572,2.662,roundrelay,alu)
write('4  3',(0,0,16.611),1.341,scriptblue,roundrelay,rz(-.17))
shoe=slot((0,0),(1.022,-7.721),2.008)|disk(0,0,6.35)
shoe-=disk(1.022,-7.721,.838)
plank('EC  ·  relay lug',shoe,.294,dural,(0,0,1.074),roundrelay,be=.057)
tapping((1.022,-7.721,1.24),roundrelay,3.59,1.083)
p0=V(cylpt);p1=rz(-.288)@V((1.022,-7.721,0))
punch((p0.x+p1.x,p0.y+p1.y),.855)
for j0 in range(5):
 p1=xy(2.88,tau*j0/5)
 p2=(cylpt[0]+p1[0],cylpt[1]+p1[1]);punch(p2,.511)
 tube('EC  ·  relay terminal',.401,0,-1.64,.907,tinned,deck,p2,be=.055,n=32)
 ring('EC  ·  relay solder',.72,.574,verd,(*p2,-1.233),deck,ri=.434,be=.14,n=32)
 st_points[3,j0]=p2
