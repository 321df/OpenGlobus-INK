"""Three effective, single-turn corrections. Drive clutch slips on the steep return.
The anti-reverse click profile was derived from the tip of a pivoted detent.
"""
tagblock('91  •  PERIOD   /   REAR TRAIN',camref,'止逆输出、逐级换算、D1 与 D2 输入。等效传动，不作原厂齿数主张。',cmp)
gearing=group('PC  ·  rear transmission',N,cmp)
escpost={};escgo={};clutches={}
comp_u={'D01C':1,'D02B':2,'D02C':3}
for idx,(a1,stages,key) in enumerate(zip(pc.cams,pc.chains,comp_u),1):
 pre1='C%d  ·  '%idx
 pocket=group(pre1+'reductions',N,gearing)
 src=bind(localrot(pre1+'ratchet shaft',pocket,(*a1.f,0)),'Hold%d'%idx)
 escgo[idx]=src
 # The central output shaft floats inside the reversing toothed sleeve.
 shoulder(pre1+'inner output',{1:-109.76,2:-106.412,3:-109.88}[idx],-79.11,.764,src,steel)
 shoulder(pre1+'cap washer',-102.718,-102.54,1.513,src,champ,.786)
 shoulder(pre1+'thrust ring',-94.94,-94.62,1.312,src,iron,.787)
 rs={a1.f:src,a1.e:ports[key]};rx={a1.f:.789,a1.e:.879}
 inert=0
 for j,(pts,ts,zcycle) in enumerate(stages):
  for q,pt in enumerate(pts):
   if q:
    inert+=1
   if pt in rs:continue
   if q==0:raise RuntimeError('sequence')
   ratio=1
   for ps0,ts0,z0 in stages[:j]:
    ratio*=(-1)**(len(ts0)-1)*ts0[0]/ts0[-1]
   ratio*=(-1)**q*ts[0]/ts[q]
   rotor0=bind(localrot(pre1+'intermediate %d'%inert,pocket,(*pt,0)),f'Hold{idx}*({ratio:.12g})')
   rs[pt]=rotor0;rx[pt]=.633
   shoulder(pre1+'bobbin shaft',-104.221,(-97.47 if pt==pc.p23 else -92.54),.609,rotor0)
   escpost[pt]=rotor0
  label='C%d.%d'%(idx,j+1)
  bores=[rx[x]+(.477 if h>44 else 0) for x,h in zip(pts,ts)]
  zpair(label,pts,ts,zcycle,[rs[p1] for p1 in pts],bores,.784)
  for h,(p1,n0,rr1) in enumerate(zip(pts,ts,bores)):
   if n0>44:flanged(pre1+'reduction boss',rs[p1],zcycle,.784,rr1-.019,rr1-.477,cu,.165,.203)
   elif h==0:shoulder(pre1+'drive collet',zcycle-.701,zcycle-.435,rr1+.386,rs[p1],nickel,rr1,e=.038)
 # Spring-loaded friction faces; the click holds the index wheel at the end of the stroke.
 tags0='91.'+str(idx)+'  •  HOLDING PAWL'
 tagblock(tags0,camref,'周期补偿的止逆机构。升程端通过摩擦面，回落时由止动爪保持。行程由凸轮几何规定。',cmp)
 clutch=group(pre1+'slip clutch',(*a1.f,0),cmp)
 clutches[idx]=clutch
 inp=caminputs[idx]
 shoulder(pre1+'inner driving plate',-89.299,-88.553,3.04,inp,nickel,1.182)
 shoulder(pre1+'adjustable washer',-88.42,-88.03,1.717,inp,iron,1.184)
 shoulder(pre1+'friction facing',-89.801,-89.311,2.759,inp,lam,1.203)
 shoulder(pre1+'clutch plate',-90.353,-89.816,2.859,src,champ,.804)
 shoulder(pre1+'spacing bush',-91.374,-90.392,1.967,src,cu,.796)
 # The inner edge bears on the retaining washer, the outer lip on the shouldered spacer.
 turn(pre1+'Belleville',[(.814,-92.874),(.987,-92.874),(1.677,-92.782),(1.819,-92.782),(1.846,-92.758),(1.846,-92.649),(1.819,-92.624),(1.657,-92.624),(.966,-92.721),(.815,-92.721),(.798,-92.745),(.798,-92.846)],blueblack,src,n=84)
 shoulder(pre1+'retainer ring',-93.387,-92.931,1.223,src,nickel,.796)
 # Retain the friction stack but bring its three positive locks out to the visible
 # back. A bronze sleeve replaces the ratchet on the former trial axis.
 turn(pre1+'pack spacer',[(.797,-92.591),(1.857,-92.591),(1.889,-92.557),(1.889,-92.362),(1.79,-92.313),(1.541,-92.313),(1.541,-91.437),(1.507,-91.411),(.797,-91.411)],cu,src,n=72)
 tagblock('91  •  PERIOD   /   REAR TRAIN',camref,'周期校正与换向减速夹板。',gearing)
tagblock('91A  •  PERIOD   /   BEARINGS',camref,'螺旋锥、三根长齿轴及减速器的前后支板、油杯、轴向垫圈。板孔按轴心加工。',cmp)
timeplates=group('PC  ·  three bridges',N,cmp)
# The two punched timing cheeks have matching through holes, but the cartridge sleeves differ on the rear side.
stays=[(102.19,28.92),(130.714,27.22),(115.44,-1.435)]
pinanchor=[(99.6112,24.3838),(115.561,24.327),(134.218,8.227),(106.32,39.58)]
rearpin_3=(120.635,32.145)
def timplate(z,back):
 label='PC  ·  '+('rear web' if back else 'front web')
 nom=[(pc.C,1.222)]+[(a.p,1.031 if back else .829) for a in pc.cams]+[(a.f,1.204 if back else .945) for a in pc.cams]
 if back:nom+=[(p,.753)for p in pc.feedaxes[1:3]]
 holes=nom+[(p,.662) for p in stays]
 shape=unary_union([disk(*p,3.021) for p,ri in holes]).convex_hull
 if back:
  shape=unary_union([shape]+[disk(*p,1.948) for p in pinanchor]).convex_hull
  shape&=rect(37.803,51.8,.4,117.114,16)
 else:shape&=rect(36.21,51.8,.4,117.851,16)
 for a in pc.cams:
  p=train.xy(pc.C,8.22,degrees(a.az)+32);q=train.xy(pc.C,11.2,degrees(a.az)-5)
  hole=slot(p,q,2.034)-unary_union([disk(*pt,2.981) for pt,r0 in holes])
  shape-=hole.buffer(-.38).buffer(.38)
 if back:
  for p in pinanchor:shape-=disk(*p,.616)
 for p,ri in holes:shape-=disk(*p,ri+(.511 if ri>.7 else 0),56)
 plank(label,shape,1.154,oxide,(0,0,z),timeplates,be=.078)
 for pt,r0 in nom:
  u0=group('PC  ·  pivot bushing',(*pt,z),timeplates,INV if back else I)
  turn('PC  ·  bronze oil cup',[(r0,-.795),(r0+.376,-.795),(r0+.482,-.736),(r0+.482,.61),(r0+.78,.61),(r0+.809,.719),(r0+.771,.912),(r0+.191,.912),(r0,.774)],cu,u0,n=56)
  shoulder('PC  ·  retainer',.934,1.125,r0+.49,u0,steel,r0+.01,.034)
 return shape
timplate(-79.351,True);timplate(-43.285,False)
for j,pt in enumerate(stays):
 pe=group('PC  ·  stay %d'%j,(*pt,0),timeplates)
 turn('PC  ·  stand-off',[(.708,-78.742),(1.846,-78.742),(1.874,-78.171),(1.423,-77.943),(1.422,-44.74),(1.867,-44.545),(1.867,-43.914),(.708,-43.914)],dural,pe)
 tapping((0,0,-42.684),pe,4.11,.926)
 tapping((0,0,-79.95),pe,3.44,.926,INV)
# Rear cover and counter bearings. Keep the motor and the connector pocket clear.
t0=pc.cams[0].e
through90=[(a.f,.799) for a in pc.cams]+[(a.e,.885) for a in pc.cams]+[(p,.645) for p in escpost]

def rearbridge():
 thick=.904;z=-103.375
 shape=unary_union([disk(*p,2.38) for p,ri in through90]+[disk(*p,2.23) for p in pinanchor]).convex_hull
 shape&=rect(38.015,64.,1.164,117.216,25.)
 # Fork undercut leaves access to the orbit-rate setting.
 shape-=slot((115.533,-10.),(115.533,6.5),6.044)
 shape-=slot((130.688,38.444),(128.454,46.178),5.773)|disk(132.45,43.46,3.314)
 for pin in pinanchor:
  shape|=disk(*pin,1.686)
 for p,r1 in [((115.7,16.),5.23),((107.,10.),2.275),((122.61,35.8),2.608),((103.292,35.517),2.15),((115.7,46.865),3.462),((131.79,26.353),2.187),((122.3,10.3),2.04),((129.766,16.793),1.985)]:
  safe=unary_union([disk(*q,2.376) for q,ri in through90]+[disk(*q,2.134) for q in pinanchor])
  hole=disk(*p,r1,64)&shape.buffer(-1.753)
  hole=(hole-safe).buffer(-.435).buffer(.435)
  if hole.area>4:shape-=hole
 shape=clean(shape,.245)
 for p,ri in through90:
  assert shape.contains(disk(*p,ri+.503)),p
  shape-=disk(*p,ri+.507)
 shape|=disk(*rearpin_3,1.488)
 shape-=disk(*rearpin_3,.67,52)
 for p in pinanchor:shape-=disk(*p,.625)
 plank('PC  ·  perforated transmission lid',shape,thick,oxide,(0,0,z),timeplates,be=.061)
 for p,ri in through90:
  ring('PC  ·  bearing',ri+.479,1.235,cu,(*p,z),timeplates,ri=ri,n=52,be=.08)
  if p!=t0 and p not in {a.f for a in pc.cams}:
   ring('PC  ·  collar',ri+.695,.202,nickel,(*p,z-.748),timeplates,ri=ri,n=52,be=.038)
   # Concentric oil cup: the centre cap bridges the arbor ends. The oil ring is
   # fixed in the outside face, clear of the protruding D02C shaft below it.
   turn('PC  ·  end cup',[(ri+.063,-104.27),(ri+.521,-104.27),(ri+.521,-104.618),(ri+.419,-104.738),(ri*.618,-104.738),(ri*.618,-104.612),(ri*.329,-104.612),(ri*.329,-104.436),(ri+.063,-104.436)][::-1],cu,timeplates,(*p,0),n=52)
   ring('PC  ·  oil well',ri*.594,.067,blueblack,(*p,-104.674),timeplates,ri=ri*.384,n=40,be=.021)
 for p in pinanchor:
  if p!=pinanchor[1]:tapping((*p,-103.861),timeplates,3.527,.894,INV)
rearbridge()
tagblock('91A  •  PERIOD   /   BEARINGS',camref,'周期减速列中板与止逆爪支点。',cmp)
# Middle bridge between the return gear and the rear reduction stages.
cross90=[(a.f,.797) for a in pc.cams]+[(a.e,.885) for a in pc.cams]+[(p,.645) for p in escpost if p!=pc.p23]+[((115.7,6.),.882)]
cross90+=[(p,.753)for p in pc.feedaxes[1:]]
zb=-94.096
shape=unary_union([disk(*p,2.228) for p,ri in cross90]+[disk(*p,1.876) for p in pinanchor]).convex_hull
shape&=rect(37.61,65.,.775,117.41,24.)
shape-=slot((115.7,21.242),(115.7,11.54),4.835)-disk(*pinanchor[1],2.15)-disk(115.7,6.,2.153)
shape|=slot((115.7,15.6),(115.7,23.),1.884)
for p,ri in cross90:
 shape-=disk(*p,ri+.377,44)
 ring('PC  ·  intermediate pivot bush',ri+.349,.838,cu,(*p,zb),timeplates,ri=ri,n=44,be=.064)
for p in pinanchor:shape-=disk(*p,.662)
# O16 / E16 show a hexagonal spacer under the visible corner. The far anchor is inferred.
shape|=slot((132.45,43.46),(119.81,35.985),3.097)-unary_union([disk(*p,ri+.377,44)for p,ri in cross90]+[disk(*p,.662) for p in pinanchor])
shape-=disk(132.45,43.46,1.139)
plank('PC  ·  counter bearing frame',shape,.762,champ,(0,0,zb),timeplates,be=.056)
for p in pinanchor:
 for z1,z2 in [(-102.904,-94.497),(-93.683,-79.948)]:
  ring('PC  ·  support pillar',1.119,z2-z1,dural,(*p,(z1+z2)/2),timeplates,ri=.636,n=52,be=.086)
 ring('PC  ·  core rod',.588,16.274,steel,(*p,-92.113),timeplates,n=44,be=.085)
 tapping((*p,-78.743),timeplates,3.566,.86)
run('rear_lock')
