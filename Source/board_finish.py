"""O16 / E04 / M14. Ends of the board are hidden by the frame when installed.
Render the visible harness, soldering and trim as distinct parts. No net list.
"""
def board_revision():
 board=O['P • Terminal deck'];lo=O['EC  ·  point to point']
 src='E04 O16 M14 E03 | B • solder-side details; H • hidden joints and fastening'
 tagblock('95E  •  CONTROL   /   TERMINAL SIDE',src,'电路板焊接面。整理电源管绝缘套、分线及布带缠绕。端点依据可见的束线位置，不推断电路网表。',board)
 st=random.getstate()
 amber=colour('A • Solder amber',(.21,.098,.024),.17,.384)
 mint=colour('A • Mint tubing',(.138,.511,.322),.086,.357)
 bluewire=colour('A • Light blue PTFE',(.354,.545,.609),.054,.423)
 green0=colour('A • Cargo sleeve',(.046,.217,.132),.142,.428)
 # Insulating sleeves: the outer end is hollow. Stop short of the spherical
 # indication mechanism, inside the radial envelope of the setting pinion.
 tp=O['EC  ·  П217']
 for i in (-1,1):
  eye=group('EC  ·  green tube seat',(i*2.874,0.,0.),tp)
  obj0=turn('EC  ·  transistor insulation',[(.698,-3.202),(1.149,-3.202),(1.286,-3.151),(1.368,-3.024),(1.365,-1.442),(1.429,-1.379),(1.429,-1.221),(1.361,-1.118),(.907,-1.118),(.867,-1.189),(.867,-2.789),(.658,-2.908),(.658,-3.158)],mint,eye,n=64)
  attr(obj0,'功率管引出端可见的浅绿色套管。没有读出管材牌号。',src,'B | 位置及颜色，H | 长度受明暗盘约束')
  tube('EC  ·  meniscus',.609,.327,-3.143,-2.826,verd,eye,n=48,be=.079)
  tube('EC  ·  flux ring',1.609,.939,-1.082,-.891,amber,eye,be=.059,n=48)
 # A sleeve along a bent line, adapted to the observed E04 PTFE-insulated crosslinks.
 def conduit(name,curve,ra,rb,material,par=lo,n=18,guide=X):
  frame=guides(curve,guide);vs=[];fs=[]
  for p in frame:
   for r in (ra,rb):
    vs.extend(p[1]+(p[3]*cos(tau*i/n)+p[4]*sin(tau*i/n))*r for i in range(n))
  for i in range(n):
   k=(i+1)%n;last=(len(frame)-1)*2*n
   fs.extend([(last+i,last+k,last+n+k,last+n+i),(i,i+n,k+n,k)])
   for j in range(len(frame)-1):
    a=j*2*n
    fs.extend([(a+i,a+k,a+k+2*n,a+i+2*n),(a+i+n,a+i+3*n,a+k+3*n,a+k+n)])
  return obj(name,data(name,vs,fs,True),N,par,I,material)
 # Old bus centre curve; all other leads remain independent physical wires.
 centre=[V(p.co[:3])for p in O['EC  ·  bus • core'].data.splines[0].points]
 D0=guides(centre,Y)
 def station(x):
  for i,g in enumerate(D0[1:],1):
   if g[1].x>=x:
    v=D0[i-1];m=(x-v[1].x)/(g[1].x-v[1].x)
    return (v[0]+(g[0]-v[0])*m,v[1].lerp(g[1],m),g[2],g[3],g[4])
  return D0[-1]
 # Rear bundle enters a slit, rolled green wrap at the right. The underside is
 # open so individual pale strands can be seen and emerge beneath the stitches.
 def cladding():
  layers=[station(x)for x in np.linspace(38.634,68.391,78)]
  ss=54;vs=[];fs=[];nn=(ss+1)*2
  for j,(s,p,t,n,l) in enumerate(layers):
   sa=.061*sin(j*.108);arc=np.linspace(-.786+sa,2.592+sa,ss+1)
   for anglelist,r in [(arc,1.5),(arc[::-1],1.271)]:
    vs.extend(p+(n*cos(a)+l*sin(a))*r for a in anglelist)
  for j in range(1,len(layers)):
   for k in range(nn):
    a=(j-1)*nn+k;c=(j-1)*nn+(k+1)%nn
    fs.append((a,c,c+nn,a+nn))
  tail=(len(layers)-1)*nn
  for k in range(ss):
   fs.append((k,nn-1-k,nn-2-k,k+1));fs.append((tail+k,tail+k+1,tail+nn-2-k,tail+nn-1-k))
  ob=obj('EC  ·  split braid boot',data('EC  ·  slit sleeve',vs,fs,True),N,lo,I,green0)
  edge_mark(ob.data,.5);rounded(ob,.038,2)
  attr(ob,'E04 板端绿色包覆层。开口位置及嵌套按分线和绑扎空间推定。',src,'B | 可见束套。H | 截面')
 cladding()
 # Extend the previously short take-offs to the accessible upper edge of the bus.
 # Tangency follows the actual local core normal. No fictitious pin numbering.
 ends=[]
 for q in list(lo.children):
  if not q.name.startswith('EC  ·  takeoff '):continue
  sp=q.data.splines[0]
  wc=[V(p.co[:3]) for p in sp.points];end=wc[-1];xx=end.x
  if xx<-62.5:
   wc.extend(clip3([end,(-64.358,18.411,-4.034),(-63.22,19.988,-4.55),(-60.619,19.45,-4.278),(-59.339,19.093,-4.035)],1.376,.428)[1:])
   near=-60.25
  else:
   near=xx+.697;g=station(xx);close=g[1];w=V((xx,close.y-1.649,close.z-.493))
   # Continue around the pink conductors and turn to lie parallel to the bundle.
   wc.append(w)
   for a in np.linspace(.44,1.467,11):
    wc.append(close+V((.299*(a-.44)**2,-1.546*cos(a),-1.546*sin(a))))
   wc.extend([station(xx+.585)[1]+V((0,-.097,-1.538)),station(xx+.814)[1]+V((0,-.087,-1.518))])
  ends.append((xx,near))
  new=pcord('_longer',wc,q.data.bevel_depth,q.active_material,lo,3)
  replace(q,new)
 # Three small translucent relief sleeves on runs from the relay pins.
 for j,key in enumerate(['R0A','(2, 1)','R2B','(1, 1)']):
  obj0=O['EC  ·  takeoff '+key]
  pts=[V(p.co[:3])for p in obj0.data.splines[0].points]
  a0,b0=max(zip(pts[:max(2,len(pts)-15)],pts[1:]),key=lambda ab:(ab[1]-ab[0]).length)
  if (b0-a0).length<.83:continue
  e=(b0-a0).normalized();mid=(a0+b0)*.5;d=min(2.174,(a0-b0).length*.359)
  g=group('EC  ·  sleeved splice',mid,lo,e.to_track_quat('Z','Y'))
  r=.561 if j==0 else .404
  tube('EC  ·  sleeve',r,.275,-d,d,mint if not j else bluewire,g,be=.073,n=40)
 # Solder fan on the diode side. Two turns share one visible eye, then part.
 # Their unseen electrical termination remains unknown.
 vx,vy=EC(69,236)
 eye=group('EC  ·  forked eye',(vx,vy,0.),lo)
 tube('EC  ·  flux fillet',.869,.698,-1.677,-1.248,verd,eye,be=.076,n=52)
 for j in range(2):
  x,y=[(-37.381,16.254),(-35.031,16.32)][j]
  end=station(x)[1]
  route=[(vx-.315+.63*j,vy,-1.814),(vx-.315+.63*j,vy,-2.98-j*.826),(vx-1.541+3.812*j,vy-1.541+j*1.916,-3.35-j*.774),
   (-50.483,-3.686+j*4.56,-3.492-j*.478),(-45.804,-2.076+j*3.77,-3.445-j*.922),(-39.343+1.227*j,4.73,-3.591-j*.721),
   (-39.219+j*.877,6.628,-3.724),(-39.016+j*.748,9.487,-3.538),(x,13.716,-3.702),
   (x,end.y-1.925,end.z-.105),(x,end.y-1.54,end.z-.195)]
  silkstrand('EC  ·  looped pair',route,.216,pink2 if j else fawn,lo,2.895,3)
 for yt in [6.941,7.551,8.006]:
  toroid('EC  ·  fork lacing',lo,(-38.762,yt,-3.692),.849,.108,flake,RY,48,10)
 # Individual stitches sit between takeoff legs. This replaces the even-spacing proxy.
 remove(*[o for o in list(lo.children) if o.name.startswith(('W  ·  waxed tie','W  ·  double hitch','W  ·  binding end'))])
 for j,x in enumerate([-57.393,-53.816,-49.784,-44.823,-39.451,-33.721,-30.404,-25.696,-20.804,-17.424,-12.54,-6.381,-.829,4.417,10.048,14.656,19.32,25.163,28.401,32.862,39.388,42.16,48.363,54.596,60.173,64.227]):
  r0=1.412 if x<38.62 else 1.678
  tieclip(lo,station(x),r0,.102,flake if x<38.62 else rain,j%5!=1,pi*.5 if j%4==1 else 0)
 # A small anchoring tag ties the fork and the supported bundle.
 for x in [11.594,11.987]:
  tieclip(lo,station(x),1.402,.094,cordlinen,False)
 random.setstate(st)
board_revision()
