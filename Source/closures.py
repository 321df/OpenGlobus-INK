"""Structural rear ties, keeper flanges and support for the indicator.
The precise concealed interfaces are a fit to the carrier envelope."""
gdetail='M01 M08 M19 M23 O01 O16 O24 | H • tabs, locating returns, pads and fasteners'
tagblock('85E  •  FRAME   /   RETURNS',gdetail,'边框后横梁左右搭接片与着陆指示灯座。支承关系按零件包络推定。',subfrm)
for ix,sy in enumerate([1,-1]):
 rail=O['Return rail' if sy==1 else 'Return rail.001']
 block('FR  ·  west elbow',(2.205,2.094,6.519),dural,(-77.969,-1.092*sy,6.571),rail,be=.211)
 block('FR  ·  east elbow',(2.106,2.107,6.519),dural,(77.909,-1.066*sy,6.571),rail,be=.184)
 # The relay is clamped to the upper return bar, withdrawn with its loom.
 if sy==1:
  box0=rect(6.273,8.819,.57,5.242,44.662)-disk(5.24,44.973,.85)
  plank('FR  ·  indicator clip',box0,1.879,champ,(0,-1.392,0),O['Longitudinal beam.002'],RY@INV,be=.109)
  fasten('FR  ·  indicator rivet',(5.24,-2.391,44.973),O['Longitudinal beam.002'],1.849,.994,RY@INV)
# Terminal shielding shoe across the 0.7 mm gap between keeper and laminated return.
tagblock('85F  •  FRAME   /   YOKE CLIPS',gdetail,'线圈骨架的两个压片和跨接到磁轭的支脚。轮廓和位置推定。',subfrm)
for sy,zz0 in ((1,-55.7),(-1,-56.3)):
 for sg in (-1,1):
  p0=(62.779*sy,zz0+10.252*sg)
  for xx0 in (72.46,85.49):
   block('FR  ·  keeper return',(4.823,1.094,.628),blueblack,(xx0,*p0),maggroup,be=.089)
   block('FR  ·  gasket lip',(4.765,.274,3.886),nickel,(xx0,sy*63.746,zz0+10.041*sg),maggroup,be=.096)
   ring('FR  ·  button rivet',.876,.336,nickel,(xx0,sy*64.095,zz0+10.115*sg),maggroup,RY,be=.134)
O['LM • orange boot'].location.y+=.793
O['LM • orange boot']['Function']='电机夹箍螺钉头上的绝缘帽。'
O['LM • orange boot']['Evidence']='B | M13 可见橙色端部，形状由螺钉座推定'
