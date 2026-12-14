"""The pulse channels cannot hang from their wiring. Structural connection
to a sideplate (P3) and the transverse deck is checked with wire paths removed."""
def pulse_feet7():
 st=random.getstate();random.seed(1904)
 pa=O['FR  ·  solenoid support']
 src='M08 M19 M20 E06 | H 两处机架搭接及孔位均由当前通道几何推定'
 fn='轨道棘轮支架在 P3 板上以两支短柱定位。反力由刚性侧板承担，不经线束或工作齿轮。'
 tagblock('85K  •  Pulse support / orbital',src,fn,pa)
 oc=O['FR  ·  pulse cheek 1']
 base=O['P3  ·  drilled sideplate']
 for y,z in [(32.68,-73.871),(54.665,-73.245)]:
  for ob in [oc,base]:boring7(ob,pa,(0,y,z),91.62,98.42,.773,RX)
  xring('FR  ·  pulse support spacer',(y,z),93.482,95.805,1.906,.781,champ,pa,.097)
  fasten('FR  ·  orbital cheek screw',(91.889,y,z),pa,5.753,1.014,RX@INV,thread=2.936)
 attr(base,base.get('Function','')+'；轨道侧板定位孔 H',base.get('Ref','')+' / '+src)
 attr(oc,oc.get('Function','')+'；至 P3 的双孔 H',oc.get('Ref','')+' / '+src)
 fn='日轮侧板以两个折角座连接横承板。双孔铝梁、圈数支架及地球通道传动独立。'
 tagblock('85L  •  Pulse support / diurnal',src,fn,pa)
 ec=O['FR  ·  pulse cheek -1']
 base=O['BD  ·  transverse support']
 for y,z in [(-34.463,-73.646),(-54.027,-73.497)]:
  f=Polygon([(95.663,64.331),(103.058,64.331),(103.058,65.973),(98.246,65.973),
             (97.279,66.931),(97.279,-z+2.336),(95.663,-z+2.336)])
  bar=plank('FR  ·  earth return angle',f,5.196,alu,(0,y,0),pa,RY,be=.121)
  for ob in [bar,ec]:boring7(ob,pa,(0,y,z),93.917,98.592,.728,RX)
  for ob in [bar,base]:boring7(ob,pa,(100.591,y,0),-66.786,-62.297,.759)
  fasten('FR  ·  earth cheek screw',(97.306,y,z),pa,3.051,.931,RX)
  fasten('FR  ·  transverse deck screw',(100.591,y,-65.998),pa,3.118,.983,INV)
 attr(ec,ec.get('Function','')+'；至横承板的角座孔 H',ec.get('Ref','')+' / '+src)
 attr(base,base.get('Function','')+'；地球侧板角座孔 H',base.get('Ref','')+' / '+src)
 random.setstate(st)
pulse_feet7()
