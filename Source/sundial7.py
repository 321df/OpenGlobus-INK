"""Upper sun-drum bearing. O16 shows the lower bridge, not this concealed
upper tie. Use the pre-existing two shouldered seats and the stationary bearing."""
def sunbridge7():
 rack=O['Indicator • sun']
 src='M14 O16 | H 上侧约束位置仅据两端座、轴及手轮避让推定'
 role='固定明暗盘上衬套；借两个原有止口定位，避开百分盘、调节齿圈和交轴。无新增传动。'
 tagblock('97F  •  Sun drum inner journal',src,role,rack)
 # No stack of plates at the heel. Two sleeves exchange a portion of their
 # length for the bored tie plate and retain their lower register.
 ends=[(-51.125,-35.282),(51.125,-35.282)]
 p=disk(0,0,6.726,128)
 for xy0,name in zip(ends,['N  ·  seating sleeve.001','N  ·  seating sleeve.003']):
  original=O[name]
  sleeve=tube('_shoulder',2.49,.925,5.488,5.775,original.data.materials[0],rack,xy0,n=56,be=.055)
  loc=sleeve.location.copy()
  replace(original,sleeve);mount(original,loc,rack)
  attr(original,role,src,'H | 缩短后定位肩')
  tube('N  ·  bridge register',2.354,.947,6.613,6.683,nickel,rack,xy0,n=56,be=.016)
  p|=slot((0,0),xy0,2.447)|disk(*xy0,2.787)
 p=clean(p,3.45)-disk(0,0,4.201,112)
 for xy0 in ends:
  p-=disk(*xy0,.941)
  for lo,hi in ((.212,.423),(.549,.809)):
   p-=slot(tuple(v*lo for v in xy0),tuple(v*hi for v in xy0),.928)
 plank('N  ·  two-arm bearing tie',p,.788,champ,(0,0,6.196),rack,be=.069)
sunbridge7()
