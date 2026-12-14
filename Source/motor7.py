"""Fixed interface details: insulating cap, locating feet, four angle
interfaces. These are local mechanical design decisions, explicitly H."""
def cap_seats7():
 rng=random.getstate();random.seed(7331)
 head=O['LM • orange boot']
 src='M13 | B 橙色端部；H 压边、螺钉和内部型面'
 tagblock('80P  •  Clip-on insulation',src,'橙色护帽包住夹箍螺钉外圆。',head.parent)
 # Retain the visible end and the local datum of the cap. Give it a
 # return all the way around the radial land of the slotted head.
 p=[(0,-2.479),(1.489,-2.479),(1.864,-2.382),(2.065,-2.134),(2.21,-1.667),
     (2.243,-.323),(2.175,.73),(2.105,1.055),(1.987,1.119),(1.636,1.119),
     (1.591,1.048),(1.591,.696),(1.681,.574),(1.731,.532),(1.731,-1.844),(1.558,-2.069),(0,-2.069)]
 replace(head,turn('_cap7',p,head.data.materials[0],head.parent,n=80))
 attr(head,F,src,'B | 橙色端面，H | 夹持唇、绝缘性质及用途')
 tagblock('90Q  •  Keyed selector guides','O06 M09 | H 滑叉导耳与装配定位销推定','使两侧导耳能在盲孔中定位。面板轴向取下时销留在叉座。')
 anchor=O['K3  ·  guide ear'].parent;casting=O['Face casting']
 for suf in ('','.001'):
  foot=O['K3  ·  guide foot'+suf];ear=O['K3  ·  guide ear'+suf]
  p=tuple(foot.location[:2])
  tube('K3  ·  foot shim',1.473,.558,-5.253,-5.022,nickel,anchor,p,be=.038)
  boring7(casting,anchor,(*p,0),-5.42,-3.09,.451)
  boring7(ear,anchor,(*p,0),-6.781,-5.28,.397)
  turn('K3  ·  fork dowel',[(0,-6.623),(.301,-6.623),(.352,-6.555),(.352,-5.724),
       (.483,-5.696),(.513,-5.648),(.513,-5.063),(.413,-5.039),(.413,-3.381),(.311,-3.269),(0,-3.269)],steel,anchor,(*p,0),n=56)
  attr(ear,ear.get('Function','')+'；新增导耳定位孔 H',ear.get('Ref','')+' / '+R)
 attr(casting,casting.get('Function','')+'；K3 叉座盲孔 H',casting.get('Ref','')+' / O06 H')
 for sign in (-1,1):
  beam=O['Longitudinal beam'+('.002' if sign>0 else '')]
  rail=O['Mounting bar.002' if sign>0 else 'Mounting bar • joggle']
  s='O16 M14 M20 | H 西端框角座及交叉孔推定'
  tagblock('85M  •  Cassette seats',s,'通过两正交孔把边梁定位到明暗盘或经度盘一侧的横档，随边框整体拆下。',beam)
  datum=group('FR  ·  corner fixture',(132.,-sign*80.,58.),beam)
  yi=79.817;yo=83.347
  poly=rect(4.139,yo-yi,.416,-127.823,sign*(yi+yo)*.5)
  part=plank('FR  ·  corner shoe',poly,4.164,dural,(0,0,-9.014),datum,be=.085)
  for o in (part,beam):boring7(o,datum,(0,80.99*sign,-8.127),-132.915,-124.519,.534,RX)
  for o in (part,rail):boring7(o,datum,(-127.625,0,-9.935),*(sorted((80.871*sign,85.525*sign))),.54,RY)
  fasten('FR  ·  frame joint',(-125.723,80.99*sign,-8.127),datum,6.997,.663,RX,thread=2.663)
  fasten('FR  ·  rail joint',(-127.625,84.958*sign,-9.935),datum,3.893,.697,RY if sign>0 else RY@INV,thread=2.132)
  for o in (beam,rail):attr(o,o.get('Function','')+'；新增小角座孔 H',o.get('Ref','')+' / '+s)
 # Sleeve ID changes only. Match existing UV-free elastic tube materials.
 tagblock('99G  •  Harness seating','M20 O16 E15 | H 束线护套壁厚','收拢绑扎套内径，位置与线束既有路径不变。')
 for suf,ro,ri,l in [('.002',2.668,2.025,2.72698),('.004',2.492,2.062,1.089)]:
  a=O['W  ·  bandage'+suf]
  replace(a,ring('_inside',ro,l,a.data.materials[0],N,a.parent,ri=ri,be=.095,n=54))
  attr(a,F,R,'H | 护套截面推定')
 tagblock('93M  •  End reflector return','M00 O24 | H 纬度窗内反光片端部','纬度观察窗的反光片压边，靠近透明窗的背面。')
 for suf,sign in (('.002',-1),('.003',1)):
  a=O['F  ·  end reflector'+suf]
  t=31.242
  profile=Polygon([(sign*x,z)for x,z in [(t,-.749),(t,-4.914),(t-.44,-12.261),
                   (t-1.321,-12.152),(t-2.856,-11.066),(t-.647,-1.061),(t-.417,-.749)]])
  replace(a,plank('_folded',profile,11.25,a.data.materials[0],N,a.parent))
  rounded(a,.087,2);attr(a,F,R,'H | 反光片上折边')
 random.setstate(rng)
cap_seats7()
