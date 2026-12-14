"""Period controls. O06 + M09 identify the three-position pointer, common rotary
control, sliding transmission gears, translating nuts, runout shafts and cone.
The hidden gear topology, sleeve, cam, bearing positions and all tooth numbers
are a functional fit. No claim to the historical detail of a given serial.
"""
fineref='O06 M02 M08 M09 M11 RU5 | H • selector transmission, fits and linkage'
anchor3=assembly('90F  •  SETTING   /   SELECTOR',fineref,'外翼转动带槽套筒，导销推动换挡环。内钮经六角芯轴转动滑套，每个定位点仅接入一对丝杠与读数支路。')
k3a=bind('K3 • control ↻','IndexK')
k3b=bind('Hundredth spindle ↻','WheelK-IndexK')
attr(k3a,'外翼选分、十分、百分位。此处端点角度按窗位重建。','O06 M09 | B • outer index, H • registration','B')
attr(k3b,'转一圈使所选数位改变一格。行程和传动比为等效设计。',fineref,'H')
# Bore through the entire stack with the index at zero. The axis is unchanged under rotation.
for nm in ['Arbor.008','Selector boss.001','Bakelite wing.001']:
 temp0=ring('K3  ·  centre drill',1.319,32.,steel,(0,0,2.),k3a,n=56,be=0)
 machine(O[nm],temp0)
cpt=(95.,12.)
hand3=bind(localrot('K3  ·  trimming spindle',anchor3,(*cpt,0)),'WheelK')
turn('K3  ·  finger spindle',[(0,-9.42),(1.109,-9.42),(1.199,-9.356),(1.199,11.74),(1.229,11.81),(1.229,12.467),(0,12.467)],steel,hand3)
tube('K3  ·  back journal',.846,0,-42.536,-40.798,steel,hand3,n=48)
tube('K3  ·  male hex',1.004,0,-40.769,-9.441,steel,hand3,n=6,be=.067)
sleeve3=group('K3  ·  travelling sleeve',N,hand3)
dep(sleeve3,'location',2,'SlideK',**exprvars('SlideK'))
plank('K3  ·  broached hex quill',disk(0,0,1.482,72)-Polygon([xy(1.04,j*pi/3)for j in range(6)]),28.96,nickel,(0,0,-26.124),sleeve3,be=.039)
run('selector_drum')
# Micrometer stages, viewed through M09 from below. Each branch gives -2 turns of
# the fine screw per input turn. Handedness of the threads accounts for the sign.
tagblock('90J  •  SETTING   /   THREE SCREWS',fineref,'后三只滑动小轮择一，通过等效换向列带动一根丝杠。每转两圈移动 2 mm。',anchor3)
z3=-40.31; z2=-37.53; z1=-32.427
pts1=[cpt,train.xy(cpt,12.95,-3)]
pts1+=[train.circle(pts1[-1],pc.cams[2].p,12.075,9.625,-1),pc.cams[2].p]
mpts=[cpt,train.xy(cpt,12.21,68)]
mpts+=[train.circle(mpts[-1],pc.cams[0].p,10.89,8.58),pc.cams[0].p]
tpts=[cpt,train.xy(cpt,.14*66,-82)]
tpts+=[train.circle(tpts[-1],pc.cams[1].p,.14*56,.14*50,-1),pc.cams[1].p]
for d0,label,pts0,nt,zk,zl,zh in [
 (3,'K3 · screw drive',pts1,[40,34,35,20],z3,-42.688,-39.654),
 (2,'K3 · tenth screw',tpts,[40,26,30,20],z2,-39.154,-35.933),
 (1,'K3 · minute screw',mpts,[40,34,32,20],z1,-34.244,-30.757)]:
 zrot1=[sleeve3]
 for t,num in enumerate(nt[1:-1],1):
  expr0='%d*Adj%d/%d'%((-1)**t*nt[0],d0,num)
  it=bind(localrot('K3  ·  rear %d.%d'%(d0,t),anchor3,(*pts0[t],0)),expr0)
  tube('K3  ·  rear arbour',.724,0,zl,zh,steel,it,n=48)
  zrot1.append(it)
 zrot1.append(micrometers[d0])
 zpair(label,pts0,nt,zk,zrot1,[1.524]+[.771]*(len(nt)-2)+[.806],.654,d0)
 tube('K3  ·  lead extension',.762,0,-41.243,zh,steel,micrometers[d0],n=48)
 for i,r3 in enumerate(zrot1[1:],1):
  if i<=2 and d0==3:continue
  th0=.466 if i==1 else .654
  for side in (-1,1):
   zm0=zk+side*(th0*.5+.169)
   ring('K3  ·  transfer collar',1.172,.242,cu,(0,0,zm0),r3,ri=.789 if i==len(zrot1)-1 else .748,n=44,be=.035)
# Three scale take-offs. C2/C3 primary wheels share a centre but not a shaft.
tagblock('90K  •  SETTING   /   COUNTER INPUTS',fineref,'前三只滑动小轮择一接入周期读数。两只红字轮对应的中继轴同轴，轴端各自支承。',anchor3)
pts2=[cpt,train.xy(cpt,16.,68)]
wpts=[cpt,train.xy(cpt,15.99,148)]
front1=bind(localrot('K3  ·  compound',anchor3,(*pts2[-1],0)),'-FineIn/3')
tcounter=bind(localrot('K3  ·  tenth compound',anchor3,(*pts2[-1],0)),'-Adj2/3')
wcounter=bind(localrot('K3  ·  minute compound',anchor3,(*wpts[-1],0)),'-3*Adj1/11')
zpair('K3 · preset counter',pts2,[20,60],-15.317,[sleeve3,front1],[1.527,.974],.661,3)
zpair('K3 · tenth counter',pts2,[20,60],-18.894,[sleeve3,tcounter],[1.527,.974],.661,2)
zpair('K3 · minute counter',wpts,[18,66],-22.753,[sleeve3,wcounter],[1.527,.974],.661,1)
tube('K3  ·  dual arbor',.929,0,-17.036,-6.55,steel,front1,n=48)
tube('K3  ·  sleeve over arbor',1.494,.962,-14.781,-10.657,nickel,front1,n=48)
tube('K3  ·  tenth arbor',.929,0,-29.455,-17.15,steel,tcounter,n=48)
tube('K3  ·  tenth boss',1.392,.967,-25.35,-19.27,cu,tcounter,n=48)
tube('K3  ·  minute arbor',.929,0,-37.58,-20.95,steel,wcounter,n=48)
tube('K3  ·  minute boss',1.392,.967,-33.02,-23.16,cu,wcounter,n=48)
# Right-angle scale shafts. 0.01 turns in front of the drum axis, 0.1 behind.
tagblock('90L  •  SETTING   /   DRUM TRANSFERS',fineref,'三排轮系分别向数字鼓两端引出。左轴带白字整分双鼓，右侧空心轴带百分位，内芯轴带十分位。',anchor3)
minroot=O['MIN']
pc3=(123.435,56.);pc2=(131.07,56.);pc1=(68.345,56.)
pts3=[pts2[-1],train.xy(pts2[-1],.1255*82,34)]
pts3+=[train.circle(pts3[-1],pc3,.1255*138,.1255*134,-1),pc3]
tens=[pts2[-1],train.xy(pts2[-1],.085*96,26)]
tens.append(train.xy(tens[-1],.085*152,27))
tens+=[train.circle(tens[-1],pc2,.085*146,.085*132,-1),pc2]
whls=[wpts[-1],train.xy(wpts[-1],.095*92,98)]
whls+=[train.circle(whls[-1],pc1,.095*166,.095*146),pc1]
for d0,label,chain3,numer3,root3,zk,zlo,zhi in [
 (3,'K3 · decimal train',pts3,[18,64,74,60],front1,-10.137,-11.33,-6.574),
 (2,'K3 · tenth train',tens,[18,78,74,72,60],tcounter,-27.52,-29.455,-25.585),
 (1,'K3 · minute train',whls,[18,74,92,54],wcounter,-35.753,-37.58,-33.92)]:
 zrot2=[root3]; holes3=[.981]
 for t,num in enumerate(numer3[1:],1):
  last3=bool(t==len(numer3)-1)
  expr0='%d*Adj%d/%d'%((-1)**(t+1)*6,d0,num)if d0>1 else '%d*Adj1/%d'%((-1)**(t+1)*54,11*num)
  it=bind(localrot('K3  ·  front %d.%d'%(d0,t),anchor3,(*chain3[t],0)),expr0)
  za=(-17.845 if last3 and d0==3 else zlo)
  zb=(-20.456 if last3 and d0!=3 else zhi)
  jr3=.873 if d0==3 else .748
  tube('K3  ·  counter stem',jr3,0,za,zb,steel,it,n=48)
  zrot2.append(it);holes3.append(jr3+.051)
  if d0!=3:
   for sign3 in (-1,1):
    ring('K3  ·  arbor lock ring',1.215,.274,cu,(0,0,zk+.532*sign3),it,ri=.767,n=48,be=.034)
 zpair(label,chain3,numer3,zk,zrot2,holes3,.859 if d0==3 else .618)
 # Draw each of the bevels at its true intersecting apex.
 ahead3=I if d0==3 else INV
 rec3=I if d0==1 else INV
 lx3=(3.90,4.015,6.06)[d0-1]
 sky3=['K3  ·  M','K3  ·  T','K3  · '][d0-1]
 bevel(group(sky3+' reading head',(0,0,-19.3),it,ahead3),20,lx3,pi/4,.917 if d0==3 else .792,steel,0,sky3+' mitre')
 mshaft=bind(localrot(sky3+' readout',minroot),('FineIn/10' if d0==3 else 'Adj2/10'if d0==2 else'Adj1/11'))
 bevel(group(sky3+' receiver',(0,0,chain3[-1][0]-94.),mshaft,rec3),20,lx3,pi/4,(.995,.787,1.223)[d0-1],brass,pi/20,sky3+' counter')
 if d0==3:outer3=mshaft
 if d0==2:inner3=mshaft
 if d0==1:white3=mshaft
# Replace the former fixed through spindle. Separate journals on the two end plates.
remove('Arbor.017','Sleeve.012','Sleeve.013','Bushing lip.012','Bushing lip.013','Circlip.012','Circlip.013')
turn('K3  ·  minute shaft',[(0,-24.754),(.856,-24.754),(.954,-24.675),(.954,-21.696),(1.518,-21.663),(1.535,-21.581),(1.535,-.174),(.943,-.138),(.943,2.073),(.885,2.124),(0,2.124)],steel,white3)
turn('K3  ·  tenth shaft',[(.985,.17),(1.487,.17),(1.546,.243),(1.546,9.39),(1.503,9.454),(.736,9.463),(.736,35.975),(.697,36.018),(0,36.018),(0,2.224),(.985,2.224)],nickel,inner3)
turn('K3  ·  nested quill',[(.817,9.79),(1.47,9.79),(1.531,9.88),(1.531,19.14),(2.073,19.175),(2.073,21.884),(2.247,22.004),(2.247,22.211),(2.097,22.275),(1.183,22.313),(1.183,28.219),(1.069,28.283),(.817,28.283)],steel,outer3)
tube('K3  ·  bronze ferrule',2.672,2.118,19.276,21.82,cu,minroot,n=56)
tube('K3  ·  left ferrule',2.672,1.592,-21.58,-19.248,cu,minroot,n=56)
tube('K3  ·  letter drum key',1.947,1.553,-9.708,-9.544,cu,white3,n=48,be=.032)
tube('K3  ·  wheel seat',1.764,1.217,22.402,23.407,champ,outer3,n=48)
tube('K3  ·  core thrust',1.141,.767,28.361,29.91,cu,inner3,n=48)
tube('K3  ·  tip spacer',1.05,.769,30.035,32.953,steel,inner3,n=48)
for j in range(2):
 ld=bind('MIN %d ↻'%j,'-(Whole-86)*2*pi/11',-pi-pi/11)
 attr(ld,'白字整分双鼓相连，11 个刻度。',fineref,'H | 等效')
ld=bind('MIN 2 ↻','-Tenth*pi/5',-1.1*pi)
attr(ld,'右芯轴带动十分位。',fineref,'H | 等效')
mn3=bind('MIN 3 ↻','-Range*pi/5',-1.1*pi)
attr(mn3,'右外套带动百分位。',fineref,'H | 等效')
