"""O16, M14. Clear the unobstructed view of the solder fan along the base.
Only the inclined end supports remain. Holes, return lengths and shank depths
are proposed; this is not a measured assembly drawing.
"""
def returns_cleared():
 source='O16 M14 E04 | H • hidden end brackets; B • unobstructed loom'
 root=O['Return rail.001']
 tagblock('95F  •  CONTROL   /   END TABS',source,'保留底部两端折耳，孔套与夹板是装配推定。实物照片里可直接看到跨过明暗盘的主束。',root)
 st=random.getstate()
 # Narrow ears support the end of each frame and the right board standoff.
 # Use the two original M-slot washers. The two screws now have actual shanks.
 old=O['Cross angle.001']
 for j,k in enumerate((-1,1)):
  pt=k*73.
  stock=rect(8.594,5.092,.952,72.541*k,0.)-disk(pt,0.,1.242,64)
  if j:
   gusset=Polygon([(46.631,1.281),(47.81,.079),(70.933,-1.872),(70.99,2.53),(47.71,2.53)])
   gusset|=disk(49.368,1.593,1.212)
   stock|=gusset
   stock=clean(stock,.264)-disk(49.368,1.593,.484,56)
   to=replace(old,plank('_right',stock,1.87,champ,N,root,be=.077))
   attr(to,'接线板端部承托。E04 右端可见固定眼，支架形状按空隙推定。',source,'H | 折耳和夹持方式')
   rounded(to,.066,3)
  else:
   plank('EC  ·  port ear',stock,1.87,champ,N,root,be=.072)
  p=group('EC  ·  nut plate',(pt,0,0),root)
  tube('EC  ·  ear seat',1.211,.87,-.918,.917,cu,p,n=60,be=.047)
  tube('EC  ·  captive shank',.821,0,-1.194,2.888,steel,p,n=56,be=.064)
  tube('EC  ·  foot lock',1.153,.867,.959,1.242,dural,p,n=56,be=.021)
  tube('EC  ·  foot nut',1.163,1.003,1.261,2.573,nickel,p,n=6,be=.04)
 # Slender screw runs into the angle iron under the terminal board eye.
 # The carrier belongs to the removable deck and moves with both ears.
 x=49.368;y=1.593
 cf=O['EC  ·  carrier angle']
 machine(cf,ring('_pilot',.449,4.48,alu,(x,y,2.87),root,n=56,be=0))
 tube('EC  ·  end shim',.616,.474,.951,1.159,cu,root,(x,y),be=.032,n=48)
 fasten('EC  ·  end fastener',(x,y,-.955),root,4.707,.579,INV,nickel)
 random.setstate(st)
returns_cleared()
