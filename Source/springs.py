"""Finite pitch steel helices. Preserve wire diameter and length as plunger stroke changes.
Two shape keys per spring reproduce a quadratic interpolation through the exact extremal
and mid-stroke helices. The coil rate is taken separately from the archived dynamic model.
"""
def helix_pack():
 tagblock('96H  •  INDEX   /   COMPRESSION','M08 M19 E06 | H','两只衔铁回簧和四只棘爪预压簧。线径、圈数、支承和位置按装配空间推定。')
 sgref='Direct / M08 M19 E06 | H • compression and captured guide'
 springsteel=colour('A • Spring tempered',(.356,.298,.201),.861,.289)
 for pre in [False,True]:
  if pre:
   label='Preload coil';nr=9;rad=.34;wire=.081
   length0=3.213;span=.763;end=-.054
  else:
   label='Spring';nr=5;rad=.78;wire=.054
   length0=1.331;span=.667;start=.055
  n=nr*76;m=12
  def geom(f):
   length=length0-f*span
   r=sqrt(rad**2+(length0**2-length**2)/(tau*nr)**2)
   x0=end-length if pre else start
   a=np.arange(n+1)*tau*nr/n
   c,s0=np.cos(a),np.sin(a);z=np.zeros_like(c)
   center=np.column_stack((x0+np.arange(n+1)*length/n,r*c,r*s0))
   tang=np.column_stack((z+length/(tau*nr),-r*s0,r*c))
   tang/=np.linalg.norm(tang,axis=1)[:,None]
   norm=np.column_stack((z,c,s0));bin0=np.cross(tang,norm)
   angles=np.arange(m)*tau/m
   v=center[:,None,:]+wire*(np.cos(angles)[None,:,None]*norm[:,None,:]+np.sin(angles)[None,:,None]*bin0[:,None,:])
   return v.reshape(-1,3)
  a0,am,a1=[geom(f) for f in (0.,.5,1.)]
  amid=a0+(am-(a0+a1)*.5)
  fs=[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j)for i in range(n)for j in range(m)]
  fs.extend([tuple(reversed(range(m))),tuple(range(n*m,n*m+m))])
  style=[True]*(len(fs)-2)+[False,False]
  for j in range(4 if pre else 2):
   key=label+('.%03d'%j if j else '')
   old=O[key];pa=old.parent;remove(old)
   me=data(key+'  /  helix',a0.tolist(),fs,style)
   spring=obj(key,me,N,pa,I,springsteel)
   attr(spring,'棘爪压簧，约束在导向销之间' if pre else '衔铁回位弹簧，在磁轭与衔铁之间受压。',sgref,'H | 线径、支承、圈数推定')
   spring['Turns_H']=nr;spring['OD_wire_mm_H']=wire*2
   spring['Coil_radius_mm_H']=rad;spring['Working_span_mm']=length0;spring['Compression_mm']=span
   spring.shape_key_add(name='Free')
   fk=spring.shape_key_add(name='Stroke');fk.data.foreach_set('co',a1.astype(np.float32).ravel())
   gk=spring.shape_key_add(name='Pitch compensation');gk.data.foreach_set('co',amid.astype(np.float32).ravel())
   source=val(pa,'Stroke_mm')
   dep(fk,'value',-1,'max(0,min(1,s/%.9g))'%span,s=source)
   dep(gk,'value',-1,'4*max(0,min(1,s/%.9g))*(1-max(0,min(1,s/%.9g)))'%(span,span),s=source)
   if pre:
    blockend=O['Stop'+('.%03d'%j if j else '')]
    machine(blockend,ring('_seat',.178,.962,steel,(.355,0,0),pa,RX,be=0,n=32))
    turn('EM  ·  guide spigot',[(0,-.578),(.113,-.578),(.153,-.488),(.153,.569),(.14,.592),(0,.592)],steel,pa,N,RX,n=32)
   else:
    yoke=O['Yoke.003' if j==0 else 'Yoke.001']
    machine(yoke,ring('_post',.425,3.,steel,(-1.231,0,0),pa,RX,be=0,n=44))
    turn('EM  ·  return spigot',[(0,-2.388),(.366,-2.388),(.411,-2.322),(.411,.015),(.521,.032),(.521,.41),(.436,.545),(0,.545)],iron,pa,N,RX,n=52)
helix_pack()
