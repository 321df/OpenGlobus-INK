"""Positive, continuous transmission pairs. Each tooth count belongs to an actual gear.
Interrupted sectors, rack/cam motion, pawls and clutches have separate test protocols.
B/A is the local axial ratio in the common moving frame. It does not imply power direction."""
from math import copysign
import train
def contacts(objects):
 items=list(objects);by_name={p.name:p for p in items}
 stations={p.get('Station'):p for p in items if p.get('Station')}
 gears=[p for p in items if p.get('z_teeth')]
 def one(k):
  if type(k)!=str:return k
  if k in by_name:return by_name[k]
  found=[p for p in gears if p.name.startswith(k)]
  assert len(found)==1,(k,[p.name for p in found])
  return found[0]
 pairs=[]
 def add(a,b,kind='spur'):
  a=one(a);b=one(b)
  z1=1 if kind=='worm' else int(a['z_teeth'])
  z2=int(b['z_teeth']);module=float(b['module_mm'])
  if kind!='worm':assert abs(a['module_mm']-module)<.000005,(a.name,b.name)
  d=a.matrix_world.col[2].xyz.dot(b.matrix_world.col[2].xyz)
  ratio=-z1/z2
  if kind in ('spur','train','spline','carry'):
   assert abs(abs(d)-1)<.00001,(a.name,d)
   ratio*=copysign(1.,d)
  elif kind!='arc':assert abs(d)<.00001,(a.name,b.name,d)
  pairs.append((kind,a,b,z1,z2,module,ratio))
 for a,b in train.Gearset().pairs:add(stations[a.name],stations[b.name],'train')
 for i in range(1,11):
  key='D%02d '%i
  for letter in 'AB':
   for sat in 'AB':add(key+letter+' bevel',key+sat+' planet','bevel')
 add('LM0  ·  pinion','LM1  ·  reduction')
 add('LM1  ·  pinion','LM2  ·  worm wheel input')
 add('TR  ·  power worm 1S','TR  ·  driven 40T','worm')
 add('Drive worm','Sector • 36 teeth · Z96','worm')
 add('R1 • spherical','R2 • spherical','arc');add('R2 • spherical','R3 • spherical','arc')
 add('G · radial •','G · polar •','bevel')
 add('Impulse pinion','First reduction')
 for key in ['E1','E2','E3','E4']:
  c=[p for p in gears if p.name.startswith(key+' •')]
  c.sort(key=lambda p:p['z_teeth']);assert len(c)==2,c
  add(*c)
 for k in ['M4','M6']:
  add(k+' · hand input',k+' · transfer wheel')
  add(k+' · take-off',k+' · hand mitre','bevel')
 for k in ['Q3','N4']:
  add(k+' · output',k+' · display ring')
  add(k+' · dial',k+' · head','bevel')
 for k in ['S0','S1']:
  add(k+'  ·  roller',k+'  ·  set ring')
  add(k+'  ·  bevel Y',k+'  ·  bevel Z','bevel')
 for k in ['D01C','D02C','D02B','D03C']:
  add('PC  ·  '+k+' feed','PC  ·  '+k+' descent','bevel')
 for k in ['C1','C2','C3']:add(k+'  ·  sector pinion',k+'  ·  flute','spline')
 for k in ['PC · return I','PC · return II','PC · return III','C1.1','C1.2','C1.3','C2.1','C2.2','C2.3','C3.1','C3.2','C3.3','C3.4','K3 · screw drive','K3 · preset counter','K3 · decimal train','K3 · tenth screw','K3 · minute screw','K3 · tenth train','K3 · minute train','K3 · tenth counter','K3 · minute counter','PA · tenth','PA · hundredth']:
  group=sorted([p.name for p in gears if p.name.startswith(k+' / ')])
  assert len(group)>1
  for a,b in zip(group,group[1:]):add(a,b)
 for letter in 'MT':add('K3  ·  '+letter+' mitre','K3  ·  '+letter+' counter','bevel')
 add('PC · return I / 0','V0  ·  direct take-off')
 for a,b in [('V0  ·  driver','V0  ·  mitre'),('V3  ·  adjustment','V3  ·  crown'),('K3  ·  mitre','K3  ·  counter'),('LA  ·  driver','LA  ·  follower')]:add(a,b,'bevel')
 for k in ('','LA  ·  '):
  for p in [p for p in gears if p.name.startswith(k+'Receiving rim')]:
   q=min((v for v in gears if v.name.startswith(k+'Carry pinion')),key=lambda w:(w.matrix_world.translation-p.matrix_world.translation).length)
   add(q,p,'carry')
 return pairs
