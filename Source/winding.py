"""M08. One editable centreline. Only the outer layer is meshed inside a closed assembly.
M19. Keep the second bobbin independent. No turn count transferred from M08.
"""
import coil_path
def copper_lay(em,ma):
 p,proxy,cut,i,j=coil_path.winding()
 n=len(p)
 geom=b.meshes.new('4300 вит  |  连续中心线  •  始端至末端')
 geom.vertices.add(n)
 geom.vertices.foreach_set('co',np.ascontiguousarray(p.ravel(),np.float32))
 geom.edges.add(n-1)
 indices=np.arange(n-1,dtype=np.int32)
 geom.edges.foreach_set('vertices',np.column_stack((indices,indices+1)).reshape(-1))
 geom.update()
 for k,bit in [('outside',proxy),('cut',cut)]:
  geom.attributes.new(name=k,type='BOOLEAN',domain='EDGE').data.foreach_set('value',np.asarray(bit,dtype='bool'))
 wire=obj('EM1  ·  4300 вит   /   continuous winding',geom,N,em,I,ma)
 wire['Turns']=coil_path.turns;wire['Layers_H']=coil_path.layers;wire['Wire_OD_mm_H']=coil_path.R*2
 wire['Start index']=i;wire['End index']=j
 wire['Path_m']=float(np.linalg.norm(np.diff(p,axis=0),axis=1).sum()/1000.)
 attr(wire,'轨道线圈。单根中心线由负端绕至正端。View 46 开窗，47 全匝，其余视图取最外一层。','M08 • 4300 вит | H • wire gauge, polarity not established','A/H | 圈数见标记，其余推定')
 tree=b.node_groups.new('4300 вит  •  витки  /  envelope + section + full','GeometryNodeTree')
 tree.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 tree.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 md=wire.modifiers.new('漆包线  ·  35 层  /  4300 匝','NODES');md.node_group=tree
 def node(typ,x,y,label=''):
  u=tree.nodes.new(typ);u.location=x,y;u.label=label
  return u
 join=tree.links.new
 src=node('NodeGroupInput',-590,384)
 sel0=node('GeometryNodeInputNamedAttribute',-800,92,'合盖  /  最外层')
 sel1=node('GeometryNodeInputNamedAttribute',-800,-112,'切去四分之一')
 for key,each in [('outside',sel0),('cut',sel1)]:each.data_type='BOOLEAN';each.inputs['Name'].default_value=key
 sw=node('GeometryNodeSwitch',-571,82,'46  /  切开');sw.input_type='BOOLEAN'
 join(sel0.outputs['Attribute'],sw.inputs['False']);join(sel1.outputs['Attribute'],sw.inputs['True'])
 dep(sw.inputs['Switch'],'default_value',-1,'m==46 or m==48',m=val(cfg,'View'))
 sw2=node('GeometryNodeSwitch',-360,112,'47  /  全部导线');sw2.input_type='BOOLEAN'
 join(sw.outputs[0],sw2.inputs['False']);sw2.inputs['True'].default_value=True
 dep(sw2.inputs['Switch'],'default_value',-1,'m==47',m=val(cfg,'View'))
 spline=node('GeometryNodeMeshToCurve',-122,296)
 join(src.outputs[0],spline.inputs['Mesh']);join(sw2.outputs[0],spline.inputs['Selection'])
 section0=node('GeometryNodeCurvePrimitiveCircle',-114,92,'含漆层 • 推定外径');section0.mode='RADIUS'
 section0.inputs['Resolution'].default_value=8;section0.inputs['Radius'].default_value=coil_path.R
 sweep0=node('GeometryNodeCurveToMesh',124,296);sweep0.inputs['Fill Caps'].default_value=True
 join(spline.outputs[0],sweep0.inputs['Curve']);join(section0.outputs[0],sweep0.inputs['Profile Curve'])
 smooth=node('GeometryNodeSetShadeSmooth',356,296);smooth.domain='FACE'
 join(sweep0.outputs[0],smooth.inputs['Geometry'])
 finish0=node('GeometryNodeSetMaterial',575,296);finish0.inputs['Material'].default_value=ma
 join(smooth.outputs[0],finish0.inputs['Geometry'])
 outn=node('NodeGroupOutput',778,296);join(finish0.outputs[0],outn.inputs[0])
 return wire
def cloth(em,key,ma,ri,ro,length):
 # Slightly uneven ridges of impregnated tape. Faces stitched radially to form one closed sleeve.
 pp=[(ri,-length),(ro-.089,-length),(ro-.028,-length+.049)]
 for k in range(142):
  z=-length+.091+2*(length-.091)*k/141
  pp.append((ro+.012*sin(.47*z)+.016*cos(7.635*z)+.006*cos(11.*z),z))
 pp.extend([(ro-.028,length-.049),(ro-.089,length),(ri,length)])
 ob=turn(key+'  ·  lacquered linen',pp,ma,em,n=154)
 me=ob.data
 for v in me.vertices:
  x,y,z=v.co;az=atan2(y,x)
  if hypot(x,y)>ro-.061 and abs(z)<length-.099:
   v.co.z+=.024*sin(3*az+.36*z)+.014*cos(az+.18*z)
   k=1.+.0014*sin(4*az+.38*z)-.00068*cos(7*az-.63*z)
   v.co.x*=k;v.co.y*=k
 me.update();return ob
def enamel_marks(em,ma):
 # Stroke transcriptions of the visible characters, not a projected photograph.
 scripts={
 'R':[[(.01,.0),(.05,.965),(.283,1.),(.525,.968),(.646,.821),(.55,.654),(.225,.565),(.066,.58)],[(.23,.565),(.611,-.011)]],
 '0':[[(.313,1.),(.534,.923),(.619,.634),(.572,.267),(.465,.067),(.29,-.012),(.088,.067),(.019,.247),(.014,.638),(.079,.889),(.192,.99),(.313,1.)]],
 '1':[[(.012,.73),(.255,.984),(.243,.054)]],
 '2':[[(.02,.862),(.158,.995),(.42,.969),(.523,.801),(.456,.647),(.187,.32),(.033,.007),(.167,.079),(.4,.061),(.593,.113)]],
 '3':[[(.075,.86),(.214,.99),(.426,.953),(.506,.829),(.465,.665),(.257,.515),(.144,.496),(.444,.531),(.581,.426),(.604,.231),(.424,.054),(.188,.016),(.018,.074)]],
 '4':[[(.077,1.),(.031,.46),(.01,.338),(.258,.382),(.644,.348)],[(.463,.746),(.476,-.079)]],
 '5':[[(.49,.966),(.126,.972),(.077,.539),(.267,.598),(.488,.545),(.541,.341),(.472,.113),(.292,.022),(.038,.094)]],
 '+':[[(.008,.506),(.714,.516)],[(.356,.916),(.34,.13)]],
 '-':[[(.048,.473),(.582,.485)]],
 '%':[[(.105,.011),(.841,1.)],[(.087,.971),(.249,.937),(.263,.744),(.189,.662),(.04,.703),(.015,.91),(.087,.971)],[(.69,.294),(.85,.26),(.838,.058),(.733,.021),(.572,.093),(.61,.272),(.69,.294)]],
 'в':[[(.107,.388),(.435,.749),(.495,.943),(.362,.989),(.227,.934),(.118,.665),(.057,.348),(.048,.126),(.178,.012),(.349,.046),(.458,.289),(.415,.405),(.317,.49),(.134,.449)]],
 'и':[[(.09,.521),(.026,.166),(.057,.011),(.166,.036),(.392,.204),(.443,.516),(.404,.036),(.538,.053)]],
 'т':[[(.017,.052),(.076,.594),(.103,.358),(.208,.537),(.334,.532),(.415,.446),(.383,.027),(.433,.374),(.519,.516),(.659,.479),(.704,.322),(.674,.061)]]}
 strokes=[];rn=random.Random(8589)
 def line(st,x,z,h,w):
  for c in st:
   if c==' ':x+=h*.238;continue
   parts=scripts[c];k=h*rn.uniform(.944,1.061);shift=rn.uniform(-.078,.069);lean=rn.uniform(.028,.145)
   for pts in parts:
    xy0=[(x+w*h*(a+lean*v),z+shift+k*v)for a,v in pts]
    strokes.append(LineString(xy0).buffer(.066*h,quad_segs=5))
   x+=w*h*(max(v for pts in parts for v,u in pts)+.295)
 line('R 200',-8.472,1.01,2.71,.945)
 line('+ 15%',1.897,2.278,1.734,.85)
 line('- 5%',2.055,.088,1.748,.928)
 line('4300 вит',-8.346,-4.351,2.618,.932)
 ob=plate('EM1  ·  R 200 +15 −5%  /  4300 вит',unary_union(strokes).simplify(.002),.018,ma,N,em,be=0)
 for v in ob.data.vertices:
  s,z,t=v.co
  a=3.019+s/9.
  r=9.049+t
  v.co=(r*cos(a),r*sin(a),z)
 ob.data.update()
 return attr(ob,'轨道电磁铁手写标签。按照片重描字形。','M08 • R 200 +15% −5%, 4300 вит','A/B | 字样可见，笔迹位置按比例')
def electromagnets():
 em=O['Electromagnet'];earth_coil=O['Electromagnet.001']
 tagblock('96D  •  ORBIT   /   4300 вит','M08 | A/H','轨道电磁铁，漆包线、绝缘及引出。绕法按可用容积重建。',em)
 enamel=colour('A • Varnished magnet wire',(.559,.169,.049),.853,.25)
 moss=colour('A • Sage varnish',(.144,.308,.156),.061,.337)
 carbon=colour('A • Marking ink',(.009,.0068,.009),.045,.351)
 for ma in [enamel,moss]:
  sh=ma.node_tree.nodes.get('Principled BSDF')
  sh.inputs['Coat Weight'].default_value=.371;sh.inputs['Coat Roughness'].default_value=.243
 remove(*[o for o in em.children if o.name.startswith('Winding')],O['Waxed cotton'],O['Waxed cotton.001'])
 machine(O['Bakelite flange'],block('EM1  ·  channel',(.558,6.49,.867),iron,(.414,6.759,-9.103),em,be=.083))
 tube('EM1  ·  core sleeve',3.618,3.558,-8.821,8.823,lam,em,be=.015,n=108)
 proxy=tube('EM1  ·  inner pack envelope',8.47,3.63,-8.798,8.791,enamel,em,be=.047,n=108)
 proxy['Proxy']='View 0..45 | 34 inner layers on demand'
 wire=copper_lay(em,enamel)
 wrap=cloth(em,'EM1',moss,8.706,8.899,8.151)
 inscription=enamel_marks(em,carbon)
 def fer(nm,ro,ri,lo,hi,ma,par,xyz,q,be,n):return ring(nm,ro,hi-lo,ma,V(xyz)+V((0,(lo+hi)*.5,0)),par,q,ri,be,n)
 for s0 in [-1,1]:
  fer('EM1  ·  terminal sleeve',1.095,.264,10.298,11.474,lam,em,(-3.,0.,4.*s0),RY,be=.045,n=54)
  fer('EM1  ·  ferrule',.249,.078,10.172,11.477,cu,em,(-3.,0.,4.*s0),RY,be=.027,n=40)
 tagblock('96F  •  EARTH   /   BOBBIN','M19 | B/H','日转电磁铁。保留独立线包，匝数和线规未知。',earth_coil)
 cloth(earth_coil,'EM2',moss,8.231,8.55,7.904)
 for s0 in (-1,1):
  fer('EM2  ·  terminal sleeve',1.094,.257,10.32,11.478,lam,earth_coil,(-3.,0.,4.*s0),RY,be=.044,n=52)
  fer('EM2  ·  ferrule',.238,.135,9.878,11.489,cu,earth_coil,(-3.,0.,4.*s0),RY,be=.021,n=40)
  cord('EM2  ·  tinned lead',[(-3.,11.483,4*s0),(-3.,10.248,4*s0),(-3.,9.788,4*s0),(-3.,9.495,4.078*s0),(-3.,9.125,5.22*s0),(-3.,8.749,7.241*s0),(-3.,8.165,8.322*s0),(-3.,7.646,8.423*s0)],.072,enamel,earth_coil)
 return em,wire,{proxy,wrap,inscription}
orbit_coil,copper_wire,coil_skin=electromagnets()
