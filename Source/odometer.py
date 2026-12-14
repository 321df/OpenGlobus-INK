"""ВИТКИ. Shaft is downstream of D3 and upstream of D4. Manual preset slips at the friction face."""
revref='M00 M02 M08 M09 M11 | H • transfer from the corrected channel to the 4-digit counter'
effort=assembly('92  •  REVOLUTION COUNTER   /   DRIVE',revref,'圈数累计。图 M02 的 012.3 与 M00 的 004,8 共同支持末位 0.1 圈。D3 通道经转向和 40/60 × 45/50 × 50/30 传至十分位，等效总速比为 −1。摩擦盘可在装订时相对转过。')
out0=rotors['V0'];out3=rotors['V3']
# Split before the multiplier. The central core turns once per orbit, while
# the hollow quill carrying the spiral cone turns ten times faster.
meter=bind(localrot('V0  ·  one turn quill',pcbridge,(*pc.C,0)),'-V')
g0=ingr('V0  ·  direct take-off',brass,meter,-91.46,20,.32,1.18,.758,1.5*pi-pi/20)
attr(g0,'D03 的第二个 20 齿从动轮直连圈数芯轴，每轨转一圈，避开增速段。',camref,'H')
shoulder('V0  ·  core',-94.462,-41.172,.719,meter,steel)
shoulder('V0  ·  core head',-92.907,-92.115,1.166,meter,champ,.75)
shoulder('V0  ·  core bearing',-90.81,-90.375,1.146,meter,cu,.752)
shoulder('V0  ·  lead',-41.15,-33.021,.892,meter,steel)
shoulder('V0  ·  collar',-41.113,-39.35,1.413,meter,cu,.914)
bevel(group('V0  ·  front pinion',(0,0,-32.),meter,INV),20,5.08,pi/4,.927,steel,0,'V0  ·  driver')
bevel(group('V0  ·  receiver',(0,0,115.7),out0,INV),20,5.08,pi/4,.917,brass,pi/20,'V0  ·  mitre')
# Slip pair. The axis through the right-hand cheek goes directly to the units drum.
remove('Sleeve.009','Circlip.009','Bushing lip.009')
qr=network.r['V3'].p
shaft=bind(localrot('V3  ·  setting hub',effort,(0,*qr),RX),'Revs')
turn('V3  ·  tube over counter spindle',[(1.546,104.573),(2.038,104.573),(2.108,104.681),(2.108,107.762),(2.19,107.834),(2.25,107.946),(2.25,108.45),(1.368,108.593),(1.368,118.17),(1.232,118.249),(1.232,124.055),(1.074,124.221),(0,124.221),(0,107.218),(1.546,107.218)],steel,shaft,n=84)
turn('V3  ·  drive pulley',[(1.41,110.027),(1.678,110.027),(1.73,110.09),(1.73,115.697),(3.553,115.697),(3.671,115.799),(3.671,116.109),(3.564,116.202),(1.41,116.202)],cu,out3)
shoulder('V3  ·  friction washer',116.219,116.539,3.437,out3,lam,1.409)
shoulder('V3  ·  pressure flange',116.559,117.026,3.726,shaft,champ,1.391)
shoulder('V3  ·  pressure spring',117.123,117.73,2.117,shaft,nickel,1.401,.128)
shoulder('V3  ·  pressure nut',117.762,118.14,1.837,shaft,iron,1.39)
xring('V3  ·  cheek bearing',qr,104.673,107.182,2.538,2.142,cu,effort)
xring('V3  ·  bronze lip',qr,107.207,107.754,3.173,2.142,cu,effort)
bevel(group('V3  ·  count bevel',(0,0,126),shaft,INV),20,6.091,pi/4,1.268,nickel,0,'V3  ·  adjustment')
k4=O['K4 • control ↻']
bevel(group('V3  ·  thumb bevel',(0,0,-18.4),k4),20,6.091,pi/4,1.157,brass,pi/20,'V3  ·  crown')
shoulder('V3  ·  stem',-16.982,-9.021,1.114,k4)
shoulder('V3  ·  band',-11.356,-10.838,1.515,k4,iron,1.159)
# Following the actual bearing seats, not a free-standing idler train.
vpts=[network.r['V'+str(j)].p for j in range(4)]
def revbracket(name,keys,pts,rails,x):
 v=unary_union([yzslot(p1,p2,r0) for p1,p2,r0 in rails])
 for k0,rb in keys:
  p=vpts[k0]
  v=(v|yzdisc(p,rb+1.133))-yzdisc(p,rb+.038)
  ri=(.928,.972,.957,1.266)[k0]
  xring('V  ·  journal',p,x-.85,x+.858,rb,ri,cu,effort)
 for p in pts:v-=yzdisc(p,.641)
 yzplate(name,clean(v,.05),1.163,oxide,x,effort,.09)
vb0=(20.63,-24.11);vb1=(1.44,-8.64);vb2=(-27.33,-36.367)
v0,v1,v2,v3=vpts
revbracket('V0  ·  timing arm',[(0,1.524),(1,1.537)],[vb0,vb1],[(v0,v1,3.418),(vb0,v0,2.242),(v1,vb1,2.413)],106.887)
revbracket('V1  ·  intermediate eye',[(2,1.538)],[vb2],[(v2,vb2,2.256)],111.368)
revbracket('V  ·  counter bridge',[(1,1.538),(2,1.538),(3,1.838)],[vb1,vb2],[(v1,v2,2.72),(v2,v3,2.741),(vb1,v1,2.324),(vb2,v2,2.241)],119.122)
for p,x0 in [(vb1,106.887),(vb2,111.368)]:
 xring('V  ·  stay',p,x0+.618,118.505,1.438,.653,alu,effort)
 for x,q in [(x0-.618,RX@INV),(119.731,RX)]:tapping((x,*p),effort,3.752,.911,q)
