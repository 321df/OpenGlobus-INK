"""Assembled fits in section. Cut evaluated production meshes, never substitute diagrams.
In these optional inspection views, the rotor cut follows the rotor. The plate does not."""
def drive_sections():
 tagblock('00C  •  SECTION   /   DRIVE FITS','Atlas | A/H','切开用于观察配合。原件装配位置不变。',cfg)
 refresh()
 holder=group('CUT  ·  indexed cassette',N,B)
 moving=bind(localrot('CUT  ·  transverse',holder,(0,*Ls),RX),'L')
 static=group('CUT  ·  bearing datum',(0,*Ls),holder,RX)
 rot_mat=colour('A • Section | rotating metal',(.493,.255,.085),.548,.308)
 post_mat=colour('A • Section | stationary support',(.38,.442,.449),.613,.306)
 shaft_mat=colour('A • Section | steel shaft',(.278,.354,.402),.573,.299)
 hub_mat=colour('A • Section | nickel hub',(.535,.469,.333),.556,.313)
 bushing_mat=colour('A • Section | sintered bronze',(.424,.158,.048),.687,.314)
 def hatch(mat,sg):
  nd=mat.node_tree.nodes;con=mat.node_tree.links.new
  coord=nd.new('ShaderNodeTexCoord');coord.location=(-1020.,-138.)
  geo=nd.new('ShaderNodeVectorMath');geo.operation='DOT_PRODUCT';geo.location=(-797.,-98.)
  geo.inputs[1].default_value=(9.36,4.15*sg,8.71*sg)
  con(coord.outputs['Object'],geo.inputs[0])
  arr=nd.new('ShaderNodeMath');arr.operation='SINE';arr.location=(-575.,-89.)
  con(geo.outputs['Value'],arr.inputs[0])
  ramp=nd.new('ShaderNodeValToRGB');ramp.location=(-350.,-46.)
  ramp.color_ramp.elements[0].position=.805;ramp.color_ramp.elements[0].color=mat.diffuse_color
  ramp.color_ramp.elements[1].position=.958;ramp.color_ramp.elements[1].color=tuple(v*.58 for v in mat.diffuse_color[:3])+(1.,)
  con(arr.outputs[0],ramp.inputs[0]);con(ramp.outputs['Color'],nd.get('Principled BSDF').inputs['Base Color'])
 friction_mat=colour('A • Section | friction lining',(.164,.057,.032),.099,.451)
 hatch(friction_mat,-1)
 hatch(rot_mat,1);hatch(post_mat,-1);hatch(shaft_mat,-1);hatch(hub_mat,1);hatch(bushing_mat,-1)
 def sector(ids,lo,hi,shafts,offset,stop=None,axis=None):
  mount0=axis or (moving if shafts else static)
  refresh()
  target=set()
  origin0=mount0.matrix_world.inverted()
  depth=stop or (30.,145.)
  for entry in ids:
   src=O[entry] if isinstance(entry,str)else entry
   if src.type!='MESH':continue
   pose=origin0@src.matrix_world
   me=b.meshes.new_from_object(src.evaluated_get(bpy.context.evaluated_depsgraph_get()))
   me.transform(pose)
   ob=obj('CUT %02d  /  '%offset+src.name,me,N,mount0)
   ob['Alternate']=src.name
   ob['Purpose']='Inspection only. Rotor cuts travel with the rotating part. Fixed cuts stay with the frame.'
   # Do not cut the full height of the mounting plate. This station shows its T bearing only.
   if src.name=='P1  ·  drilled sideplate':
    machine(ob,block('_local plate',(19.163,18.767,7.612),nickel,(0.,0.,61.),static,be=0),'INTERSECT')
   if offset>=104:shape=Polygon([(0.,0.)]+[xy(68.,a)for a in np.linspace(lo,hi,7)])
   else:shape=Polygon([(0.,0.),xy(68.,lo),xy(68.,hi)])
   machine(ob,plank('_section tool',shape,depth[1]-depth[0],nickel,(0,0,sum(depth)*.5),mount0,be=0))
   section_color=rot_mat if shafts else post_mat
   if offset>=104 and 'envelope cam' in src.name:section_color=post_mat
   elif offset>=104 and 'return cam' in src.name:section_color=bushing_mat
   elif offset>=104 and src.name.startswith('G •') and 'sleeve' not in src.name:section_color=shaft_mat
   elif offset>=104 and 'bush' in src.name:section_color=bushing_mat
   elif 'tube over' in src.name or 'power spindle' in src.name or 'steel arbor' in src.name or 'clamp band' in src.name or 'star washer' in src.name:section_color=shaft_mat
   elif 'nut' in src.name or 'sleeve' in src.name or 'boss' in src.name or 'end collar' in src.name:section_color=hub_mat
   elif 'friction washer' in src.name or 'friction facing' in src.name:section_color=friction_mat
   elif 'pressure spring' in src.name or 'Belleville'in src.name:section_color=shaft_mat
   elif 'pressure flange' in src.name:section_color=hub_mat
   elif 'cup' in src.name or 'inner bearing' in src.name:section_color=bushing_mat
   m=ob.data;mi=len(m.materials);m.materials.append(section_color)
   bm=bmesh.new();bm.from_mesh(m)
   bmesh.ops.triangulate(bm,faces=list(bm.faces),ngon_method='EAR_CLIP')
   flags=sum(not e.is_manifold for e in bm.edges);bm.normal_update()
   if flags:
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000015)
    bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.000015)
   count=0
   tangents=[V((-sin(a),cos(a),0.))for a in [lo,hi]]
   for face in bm.faces:
    if any(all(abs(v.co.dot(t))<.000158 for v in face.verts)for t in tangents):
     face.material_index=mi;face.smooth=False;count+=1
   bm.normal_update()
   bad0=sum(not e.is_manifold or not e.is_contiguous for e in bm.edges)
   vl=bm.calc_volume(signed=True)
   print('REVEAL',offset,src.name,count,bad0,round(vl,2),flush=True)
   assert count and vl>0 and not bad0,src.name
   bm.to_mesh(m);bm.free();m.update()
   target.add(ob);slices.add(ob)
  return target
 main=sector([long_shaft,*hub_pairs[0][:2],'TR  ·  end collar'],.395,1.684,True,57)
 main|=sector(['P1  ·  T / backing shoulder','P1  ·  T / drawn seat','P1  ·  T / bronze cup','TR • inner bearing','TR • outer bearing ring','P1  ·  drilled sideplate'],.395,1.684,False,57)
 main.update([*hub_pairs[0][2:4],O['TR  ·  open keeper']])
 slow=sector([long_shaft,*hub_pairs[1][:2],'TR  ·  star washer'],-.424,1.991,True,58)
 slow.update([*hub_pairs[1][2:4],O['TR  ·  drive retainer']])
 coupler=sector(['TR  ·  split collet','TR  ·  clamp band'],-1.139,.781,True,59)
 coupler.update([long_shaft,O['Arbor.081'],*[a[0]for a in coupling_pins]])
 # The cut on each clutch half belongs to its own angular frame, so changing
 # Count_start turns the quill cut, but not the incoming shaft or the fixed axle.
 vh=O['V3  ·  setting hub ↻']
 pins=sector(['Drum sleeve.003','V3  ·  tube over counter spindle'],.701,3.041,True,76,(90.,130.),vh)
 pins.update([O['V3  ·  end drive pin'],O['V3  ·  end drive pin.001'],O['Arbor.015']])
 pack=sector(['V3  ·  tube over counter spindle','V3  ·  pressure flange','V3  ·  pressure spring','V3  ·  pressure nut'],.244,2.764,True,77,(90.,130.),vh)
 pack|=sector(['V3  ·  drive pulley','V3  ·  friction washer'],.244,2.764,True,77,(90.,130.),rotors['V3'])
 hub0=sector(['LM2  ·  press boss','LM2  ·  power spindle','LM2  ·  backing flange'],-pi/2-.173,.631,True,79,(12.,51.),ls2)
 hub0.update(O['LM2  ·  radial screw'].children)
 right=sector(['K3  ·  nested quill','K3  ·  wheel seat','Drum sleeve.010'],-3.535,-1.179,True,85,(0.,42.),outer3)
 right|=sector(['K3  ·  bronze ferrule'],-3.535,-1.179,False,85,(0.,42.),minroot)
 right.update([O['K3  ·  tenth shaft'],O['K3  ·  tip spacer'],O['K3  ·  core thrust'],O['Drum sleeve.009']])
 center=sector(['PC  ·  cam spindle','PC  ·  adjusting collar','PC  ·  adjusting collar.001','PC  ·  variable spiral cone'],-.1947,2.343,True,87,(-99.,-31.),cone)
 # The advancing and retaining shafts slip relative to one another at reset.
 # Separate cuts follow each of the two actual rotor frames.
 k0='C1  ·  '
 layer0=sector([k0+n for n in ['inner driving plate','adjustable washer','friction facing','input quill']],-1.167,1.535,True,97,(-94.,-76.31),caminputs[1])
 layer1=sector([k0+n for n in ['clutch plate','spacing bush','pack spacer','Belleville','retainer ring']],-1.167,1.535,True,97,(-94.,-76.31),escgo[1])
 # Expose the actual transverse dowel rather than a drawn section.
 fixture=[]
 for e,(tag,angle) in enumerate([('φ',1.091),('λ',-.038)]):
  n=tag+'  ·  '
  keys=[n+'register hub',n+'notched clamp',n+'envelope cam',n+'return cam']
  keys+=([n+'bearing shim',n+'pilot bush','G • return stub']if not e else [n+'inner distance sleeve',n+'outer distance sleeve','G • extension sleeve','G • coaxial drive'])
  station=sector(keys,angle-.017,angle+pi+.016,True,104+e,(-31.,22.),O[n+'cam pair'])
  station.add(O[n+'register dowel'])
  fixture.append(station)
 return main,slow,coupler,pins,pack,hub0,right,center,layer0|layer1,*fixture
globe_slices=slices.copy()
section_t,section_w,section_link,section_count,section_pack,section_lm,section_k3,section_core,section_esc,section_phi,section_lam=drive_sections()
