"""M09 equivalent spiral cone and the three micrometers. Dimensions in world millimetres.
One continuously machined envelope is read at up to 11 different heights. The
end radius increases toward the setting side as in the M09 view.
"""
camref='M02 M08 M09 M11 O24 RU5 | H • 86.85 – 96.85 min, functional equivalent'
cone=O['Cone • period ↻']
remove(*[o for o in cmp.children if o!=cone.parent],*list(cone.children))
mount(cmp,N,B);cmp.scale=(1,1,1)
mount(cone.parent,(*pc.C,0),cmp)
attr(cmp,'周期螺旋锥与三路校正。整分、十分位和百分位三路共用同一锥面。',camref,'B/H')
tagblock('90  •  PERIOD   /   SPIRAL',camref,'以滚子运动反求的螺旋锥。沿轴三组读出，按分位选择工作带。',cmp)
def makeCone(n=1440):
 k=.000621
 pr=[]
 for j in range(61):
  a=pc.cam(3,j/6);r=a.cutter(n)-k
  if j==0:pr.extend([(-77.03,2.246),(-77.03,r-.388),(-76.962,r-.232),(-76.886,r-.213)])
  pr.append((a.zr,r))
 pr.extend([(-47.18,r+.127),(-47.012,r+.055),(-46.948,r-.042),(-46.948,2.246),(-47.145,2.067),(-76.89,2.067)])
 theta=np.arange(n)*tau/n
 def pos(z,r):return np.column_stack((r*np.cos(theta),r*np.sin(theta),np.full(n,z)))
 vs=np.vstack([pos(z,r) for z,r in pr])
 fs=[];smooth=[]
 for j in range(len(pr)):
  a=j*n;c0=(j+1)%len(pr)*n
  for i in range(n):
   j1=(i+1)%n
   fs.append((a+i,a+j1,c0+j1,c0+i));smooth.append(j not in (0,len(pr)-4))
 o=obj('PC  ·  variable spiral cone',data('PC spiral',vs.tolist(),fs,smooth),N,cone,I,nickel)
 edge_mark(o.data,.58);o['Track_Z_mm']=[pc.cam(1,h).zr for h in range(11)];o['Fitted_to']='RU5 nominal 86.85–96.85, continuous cone, 0.01 min per final digit'
 return o
makeCone()
turn('PC  ·  cam spindle',[(.786,-90.28),(1.068,-90.28),(1.178,-90.132),(1.178,-77.56),(1.941,-77.56),(2.043,-77.413),(2.043,-46.017),(1.921,-45.89),(1.179,-45.89),(1.179,-41.32),(1.061,-41.17),(.786,-41.17)],steel,cone)
for z,sg in [(-77.05,-1),(-46.93,1)]:
 u=group('PC  ·  end flange',(0,0,z),cone,I if sg>0 else INV)
 turn('PC  ·  adjusting collar',[(2.073,0),(5.91,0),(6.07,.105),(6.07,.298),(5.98,.376),(2.073,.376)],champ,u)
 for h in range(3):
  aa=h*T/3+.27;pt=xy(4.58,aa)
  ring('PC  ·  flush rivet',.493,.196,steel,(*pt,.485),u,n=36,be=.068)
# Input is D03C, not the sun wheel. Four pairs of bevel gears turn the axes to +Z.
tagblock('90A  •  PERIOD   /   TURNS',camref,'D1、D2、D3 右侧取力。D2 端轮用套轴围住行星架的芯轴，二者各自转动。',cmp)
pcbridge=group('PC  ·  right-angle ports',N,cmp)
ports={}
for key,xx0,expr0,isQuill in [('D01C',115.7,'(Base-Min)/2',False),('D02C',126.,'(Ten-V)/2',False),('D02B',107.5,'Ten-Min',True),('D03C',115.7,'V/2',False)]:
 yc,zc=network.r[key].p
 xrot=rotors[key];pa=group(key+'  ·  output angle',(0,0,xx0-80.7),xrot,INV)
 arbor0=bind(localrot('PC  ·  '+key+' transfer',pcbridge,(xx0,yc,0)),expr0)
 ports[key]=arbor0
 rp=1.755 if isQuill else 1.03
 h0=5.284 if isQuill else 4.776
 bevel(pa,20,h0,pi/4,rp+.041,steel,0,'PC  ·  '+key+' feed')
 bevel(group(key+'  ·  descending shaft',(0,0,zc),arbor0,INV),20,h0,pi/4,.894,brass,pi/20,'PC  ·  '+key+' descent')
 if isQuill:
  turn('PC  ·  nested quill extension',[(1.071,9.44),(1.807,9.44),(1.807,17.7),(1.755,17.878),(1.755,25.09),(1.669,25.233),(1.071,25.233)],cu,xrot)
  shoulder('PC  ·  oil seal',17.73,18.20,2.26,xrot,nickel,1.82)
 else:
  shoulder('PC  ·  '+key+' extension',17.293,xx0-81.431,rp,xrot,steel)
  if key!='D02C':
   shoulder('PC  ·  '+key+' seal',17.642,18.631,1.634,xrot,cu,1.06)
   shoulder('PC  ·  '+key+' seal ring',18.694,19.061,1.466,xrot,blueblack,1.06)
 if key=='D02B':start=-85.87
 else:start=-85.157
 stop0={'D01C':-103.718,'D02B':-103.844,'D02C':-104.34,'D03C':-94.512}[key]
 shoulder('PC  ·  '+key+' arbor',stop0,start,.849,arbor0)
 shoulder('PC  ·  '+key+' collar',-90.326,zc-h0-.06,1.169,arbor0,champ,.869)
def zpair(label,stops,teeth,z,par,ri=None,th=.88,band=0):
 # All gear objects are true independent rotors even under the correction gear cover.
 u,v=stops[0:2];m=2*train.D(u,v)/(teeth[0]+teeth[1]);theta=0.
 for h,(pt,n0,p0) in enumerate(zip(stops,teeth,par)):
  if h:
   a=train.arg(stops[h-1],pt);theta=(a+pi+(teeth[h-1]*(a-theta)-pi)/n0+pi/n0)%(tau/n0)-pi/n0
   assert abs(train.D(stops[h-1],pt)-(n0+teeth[h-1])*m*.5)<1e-6
  hole=ri[h] if ri else 1.03
  kshift=(3-band)*.936 if band and h==0 else 0.
  kwidth=(.396 if h==0 else .466 if h==1 else th) if band else th
  w=ingr(label+' / %d'%h,steel if h==0 else brass if h==len(stops)-1 else nickel,p0,z-kshift,n0,m,kwidth,hole,theta,5 if n0>49 else 0)
  w['Vertical_set']=label;w['Member']=h
  if band and h==0:w['Selector_band']=band;w['Engaged_at_mm']=z
# D03C → 40:20 → 80:20 → 50:20. The shoulder on each new pivot bears
# against the clamped plate, not the teeth of an adjacent stage.
boost=[]
for j,p0 in enumerate(pc.feedaxes[1:3]):
 rotB=bind(localrot('PC  ·  multiplier %d'%(j+1),pcbridge,(*p0,0)),'-V'if j==0 else'4*V')
 shoulder('PC  ·  multiplier shaft',-94.465,-78.613,.722,rotB)
 for za,zb in [(-93.531,-93.198),(-80.957,-80.589)]:shoulder('PC  ·  multiplier retainer',za,zb,1.087,rotB,cu,.744,e=.041)
 if j==0:shoulder('PC  ·  first step',-90.801,-90.285,1.13,rotB,nickel,.742,e=.043)
 else:shoulder('PC  ·  second step',-89.229,-88.513,1.197,rotB,champ,.748,e=.062)
 boost.append(rotB)
zpair('PC · return I',pc.feedaxes[:2],[40,20],-91.46,[ports['D03C'],boost[0]],[1.494,.75],1.18)
flanged('PC  ·  input bushing',ports['D03C'],-91.46,1.18,1.476,.882,cu,.389,.244)
zpair('PC · return II',pc.feedaxes[1:3],[80,20],-89.764,boost,[.75,.75],.865)
zpair('PC · return III',pc.feedaxes[2:],[50,20],-87.942,[boost[1],cone],[.751,1.21],.92)
shoulder('PC  ·  shaft retainer',-88.88,-88.49,1.686,cone,blueblack,1.208)
def leadform(frac):
 return .805+.19*max(0.,min(1.,(abs((frac%1.)-.5)-.115)/.243))
def conescrew(n,pa,hand):
 # One-start thread. The directions alternate across the whole-minutes correction.
 nn=48;turns=35;L=24*turns;vv=[];ff=[]
 for j in range(L+1):
  t=j/24;z=t-79.5
  for k in range(nn):
   rad=.805+(leadform(t-hand*k/nn)-.805)*min(1,j/12,(L-j)/12)
   vv.append((*xy(rad,k*tau/nn),z))
   if j:
    a=(j-1)*nn+k;b0=(j-1)*nn+(k+1)%nn
    ff.append((a,b0,b0+nn,a+nn))
 h=len(vv);ff.append(tuple(reversed(range(nn))));ff.append(tuple(range(h-nn,h)))
 ob=obj(n,data('PC · spindle',vv,ff,[True]*(len(ff)-2)+[False,False]),N,pa,I,iron)
 ob['Lead_mm']=hand*1.
 return ob
def conenut(n,pa,z,hand):
 # Complementary helix, including entry chamfers and an outer bearing land.
 nn=48;vv=[];ff=[];A=z-2.298;B0=z+2.346
 stations=[(A+.082,1.311),(B0-.082,1.311),(B0,1.229),(B0,1.126)]
 stations.extend([(t,0)for t in np.linspace(B0-.109,A+.109,123)])
 stations.extend([(A,1.126),(A,1.229)])
 for j,(h,r) in enumerate(stations):
  for k in range(nn):
   rad=r or leadform(h+79.5-hand*k/nn)+.049
   vv.append((*xy(rad,k*tau/nn),h))
   a=j*nn+k;b0=j*nn+(k+1)%nn;c0=((j+1)%len(stations))*nn
   ff.append((a,b0,c0+(k+1)%nn,c0+k))
 ob=obj(n,data('PC · thread nut',vv,ff,[True]*len(ff)),N,pa,I,cu)
 ob['Lead_mm']=hand*1.;ob['Running_clearance_r']=.049
 edge_mark(ob.data,.58)
 return ob
caminputs={}
pivots={}
micrometers={}
for a1 in pc.cams:
 id1=a1.i;k1=str(id1);y0=a1.z;pre1='C'+k1+'  ·  ';n,k=a1.teeth
 tagblock('90.'+k1+'  •  MICROMETER   /   '+['MIN','TENTH','HUNDREDTH'][id1-1],camref,'三量程的第 '+k1+' 路。丝杠调轴向位置，摇臂推动长齿轴。每档沿轴向移动 2 mm，螺母由叉架限转。',cmp)
 g0=group(pre1+'micrometer',N,cmp);pivots[id1]=g0
 arm0=bind(localrot(pre1+'rocker',g0,(*a1.p,0)),'Swing'+k1)
 leadscrew=group(pre1+'screw head',(*a1.p,0),g0)
 hand=1 if id1==1 else -1
 if id1!=3:helix0=conescrew(pre1+'lead screw',leadscrew,hand)
 else:dup(helix0,pre1+'lead screw',N,leadscrew)['Lead_mm']=-1.
 for sa0 in [-1,1]:
  zlo,zhi=sorted((-62+sa0*17.516,-62+sa0*20.744))
  shoulder(pre1+'end journal',zlo,zhi,.788,leadscrew,steel)
 # The outer carrier rotates on the captive internally threaded nut.
 conenut(pre1+'nut',leadscrew,y0,hand)
 for za in [y0-2.532,y0+2.373]:
  shoulder(pre1+'lock nut',za,za+.147,1.708,leadscrew,champ,1.047,e=.023)
 shoulder(pre1+'rocker bearing',y0-2.20,y0+2.226,1.583,arm0,nickel,1.338)
 shoulder(pre1+'spring shoulder',y0-1.52,y0-1.163,1.907,arm0,iron,1.605)
 # A bronze roller carried between two open forks. The lower rim follows the true cam track.
 a2=group(pre1+'fork axis',(0,0,y0),arm0,rz(a1.zero))
 bearing=bind(localrot(pre1+'roller',a2,(a1.l,0,0)),'Race'+k1)
 ring(pre1+'roller tyre',pc.RROLL,.932,steel,N,bearing,ri=.727,be=.045,n=192)
 tube(pre1+'inner race',.704,.46,-.564,.576,cu,bearing,be=.044)
 tube(pre1+'roller pin',.438,0,-1.566,1.566,nickel,a2,(a1.l,0),be=.061)
 for sign0 in [1,-1]:
  # Slot leaves a web each side of the roller. Its tip is relieved beside the cam.
  geom=slot((0.,0),(a1.l,0),1.118)|disk(0,0,1.923)
  geom-=disk(0,0,1.613)|disk(a1.l,0,.459)
  geom-=slot((2.671,0),(a1.l-2.412,0),.392)
  if sign0>0:
   # Leading edge relief for the expanding side of the machined surface.
   geom=geom&Polygon([(-4,-4),(13,-4),(13,.708),(9,.744),(7.5,.866),(6.46,.944),(5.117,1.246),(3.17,2.378),(-4,2.378)])
  plank(pre1+'swing fork',geom,.459,champ,(0,0,sign0*.901),a2,be=.05)
  ring(pre1+'headed pin',.602 if id1==3 else .699,.253,steel,(a1.l,0,sign0*1.292),a2,ri=.45,be=.051)
 ring(pre1+'locking pin',.355,1.333,steel,(3.233,.674,0),a2,be=.045)
 tagblock('90.'+k1+'  •  MICROMETER   /   '+['MIN','TENTH','HUNDREDTH'][id1-1],camref,'摇臂上的输入轮与沿整个读出长度滚切的长齿轴。',g0)
 meet=y0+1.708
 phase1=train.arg(a1.p,a1.f)
 mod0=2*train.D(a1.p,a1.f)/(n+k)
 u1=ingr(pre1+'sector pinion',nickel,arm0,meet,n,mod0,.876,1.613,phase1)
 armshaft=bind(localrot(pre1+'fluted spindle',g0,(*a1.f,0)),'Pillar'+k1)
 u2=ingr(pre1+'flute',champ,armshaft,-61.121,k,mod0,30.15,1.209,phase1+pi-pi/k)
 for j0,u0 in enumerate((u1,u2)):u0['Vertical_set']=pre1+'lift';u0['Member']=j0
 # The external screw rotates. The nut slides along it. The rocker is a third independent axis.
 moving3=group(pre1+'axial slide',N,g0)
 dep(moving3,'location',2,'Pitch'+k1,**exprvars('Pitch'+k1))
 arm0.parent.parent=moving3
 spin0=bind(localrot(pre1+'fine setting screw',g0,(*a1.p,0)),'-2*Adj'+k1)
 micrometers[id1]=spin0
 if id1==3:ksp=spin0
 for old0 in list(leadscrew.children):
  if 'nut' in old0.name:continue
  old0.parent=spin0
 leadscrew.parent=moving3
 caminputs[id1]=armshaft
 turn(pre1+'input quill',[(.799,-89.69),(1.061,-89.69),(1.16,-89.58),(1.16,-76.7),(1.182,-76.45),(1.182,-45.167),(1.039,-45.012),(.904,-44.905),(.904,-41.331),(0,-41.331),(0,-78.78),(.799,-78.78)],steel,armshaft)
 for zz0 in [-76.911,-45.995]:
  shoulder(pre1+'pressed ring',zz0,zz0+.56,1.78,armshaft,cu,1.218)
