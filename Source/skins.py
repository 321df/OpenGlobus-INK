"""Thin shells, rotating dial centres, control stack-ups and head seats."""
def selectprefix(st):
 return [o for o in O if o.name.startswith(st) and (o.name==st or o.name[len(st)]=='.') and re.fullmatch(re.escape(st)+r'(?:\.\d+)?',o.name)]
def radius_edit(o,fn):
 me=o.data.copy();o.data=me
 for v in me.vertices:
  p=v.co;r=hypot(p.x,p.y)
  if r>.00001:
   s=fn(r)/r;v.co.x*=s;v.co.y*=s
 me.update()
def zdims(o,zmin,zmax):
 # Local stack; rotate and preserve bevels. Only change axial coordinates, not the radial profile.
 me=o.data
 if me.users>1:me=me.copy();o.data=me
 z=o.location.z
 lo=min(v.co.z for v in me.vertices);hi=max(v.co.z for v in me.vertices)
 w=hi-lo;d=zmax-zmin
 for v in me.vertices:
  p=v.co.z
  v.co.z=(p-lo+zmin if p<(lo+hi)/2 else p-hi+zmax)-z
 me.update()
def rim_limit(o,inner=0,outer=1e6):
 # Nonconvex faces need retriangulation after changing the bore. Reconstruct the XY outline from the axial walls.
 from shapely.ops import polygonize
 co=[v.co[:] for v in o.data.vertices];lo=min(v[2] for v in co);hi=max(v[2] for v in co);lines=[]
 for f in o.data.polygons:
  if len(f.vertices)!=4:continue
  aa=[co[i][:2] for i in f.vertices if abs(co[i][2]-lo)<.0001]
  if len(aa)==2:lines.append(LineString(aa))
 p0=max(polygonize(lines),key=lambda pol:pol.area)
 shape=(p0&disk(0,0,outer,168 if outer>20 else 96))-disk(0,0,inner,96 if outer>20 else 64)
 assert shape.is_valid and shape.geom_type=='Polygon' and len(shape.interiors)==len(p0.interiors)
 pl=plank('Blank',shape,hi-lo,o.data.materials[0],N,B,be=0)
 o.data=pl.data;remove(pl)
for o0 in selectprefix('Printed strip'):
 md=o0.modifiers.new('Paper • 14 µm','SOLIDIFY');md.thickness=.014;md.offset=-1.;md.use_rim=True
for o0 in selectprefix('Counter spider'):
 if o0.parent.name.startswith('LAND'):continue
 rim_limit(o0,2.553,10.456 if o0.parent.name.startswith('VITKI') else 11.35)
for o0 in selectprefix('Slotted drum web'):rim_limit(o0,8.066,49.159)
for o0 in selectprefix('Sleeve'):
 h=int(o0.name[-3:])
 if h in range(2,14) or h in range(62,67) or h==74:
  # Axial staggering of the thrust face and flanged bushing.
  o0.scale.z=.897
  if h<8:radius_edit(o0,lambda x:x-.067 if x>3.99 else x)
for o0 in selectprefix('Socket'):
 # Turn nut down to the recess so the spring retainer sits on top.
 zdims(o0,.03,1.475)
for o0 in selectprefix('Pointer inlay'):o0.location.z+=.051
for nm0 in ['Arbor.005','Arbor.006','Arbor.007','Arbor.008','Arbor.009']:
 o0=O[nm0];zdims(o0,-9,2.953 if nm0 in ('Arbor.007','Arbor.008') else 3.015)
for o0 in selectprefix('Stem'):
 if not o0.parent or o0.parent.name not in ['K0 • control ↻','K1 • control ↻','Hundredth spindle ↻','K4 • control ↻','Daily correction ↻']:continue
 zdims(o0,o0.location.z-1.375,o0.location.z+.914)
for o0 in selectprefix('Ferrule'):
 if not o0.parent or o0.parent.name not in ['K0 • control ↻','K1 • control ↻','Hundredth spindle ↻','K4 • control ↻','Daily correction ↻']:continue
 zdims(o0,o0.location.z-.668,o0.location.z+.563)
o0=O['Orbital clutch'];zdims(o0,3.075,13.291)
O['Polished inlay'].location.z+=.046
O['Enamel inset.005'].location.z-=.017
O['Inlay'].location.z+=.105
O['Inlay'].data.bevel_depth=.103
O['Stem.002'].location.z+=.021
tagblock('93  •  HARDWARE   /   PANEL','M00 M07 O01 O24 | B/H','重建拨片装配槽及螺钉开槽。',panel)
for t0 in ('','.001'):
 top0=O['Selector boss'+t0];p0=O['Bakelite wing'+t0]
 tool=block('Pocket',(9.105,26.,9.431),iron,(0,0,10.334),p0.parent,be=0)
 # Mill to the actual non-rectangular footprint of the wing, with relief.
 remove(tool)
 tool=obj('Mill',p0.data,p0.location,p0.parent,p0.rotation_quaternion)
 tool.scale=tuple(v*1.018 for v in p0.scale);machine(top0,tool)
# All legacy screw heads are replaced by single-piece turned and milled parts; leave driver slots unobstructed.
def headstock(ob):
 slot0=next((n for n in ob.children if n.name.startswith('Slotted crown')),None)
 seat0=next((n for n in ob.children if n.name.startswith('Head seat')),None)
 if not slot0 or not seat0:return
 washer0=next((n for n in ob.children if n.name.startswith('Lock washer')),None)
 rr1=max(hypot(v.co.x,v.co.y) for v in seat0.data.vertices)
 zlo=.011
 if washer0:
  zlo=washer0.location.z+max(v.co.z for v in washer0.data.vertices)+.019
  washer0.location.z+=.008
 zhi=slot0.location.z+max(v.co.z for v in slot0.data.vertices);h=zhi-zlo
 ma=seat0.data.materials[0]
 cache=('slotted',round(rr1,4),round(zlo,4),round(zhi,4),ma.name)
 if cache not in meshes:
  aa=min(h*.158,rr1*.115)
  temp=turn('Blank',[(0,zlo),(rr1-aa,zlo),(rr1,zlo+aa),(rr1,zhi-aa*1.43),(rr1-.425*aa,zhi-aa*.59),(rr1-1.549*aa,zhi),(0,zhi)],ma,ob,n=64)
  tool=block('Mill',(2.6*rr1,.324*rr1,1.23*h),ma,(0,0,zhi+.18*h),ob,be=0)
  machine(temp,tool);meshes[cache]=temp.data;remove(temp)
 seat0.data=meshes[cache];remove(slot0)
 seat0.location=N;seat0.rotation_mode='QUATERNION';seat0.rotation_quaternion=I
 for md in list(seat0.modifiers):seat0.modifiers.remove(md)
 rounded(seat0,min(rr1*.018,h*.045),2,.461)
 seat0.name='M  ·  slotted screw'
for ob in [o for o in O if o.name.startswith('M • slot') and o.parent!=panel and o.parent!=shell]:headstock(ob)
# Counterbore around the snap ring, with a 0.05 mm axial space and a 0.085 mm radial space.
stop_stock=O['End stop']
stop_cap=turn('Stop stock',[(1.694,-.575),(3.706,-.575),(3.897,-.409),(3.897,.493),(3.815,.575),(3.204,.575),(3.161,.529),(3.161,.244),(1.769,.244),(1.694,.179)],stop_stock.data.materials[0],stop_stock.parent,n=72)
replace(stop_stock,stop_cap);stop_stock.scale=(1,1,1)
stop_stock.location.z=-2.305
stop_stock['Function']='西侧支轴止盖，内侧开环形沉孔容纳卡簧。'
stop_stock['Evidence']='H | 沉孔按卡簧配合包络'
for ob in ['M • slot.146','M • slot.147']:O[ob].location.y*=1.095
