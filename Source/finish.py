"""Cycles studio for millimetre-scale enamel, plated parts, printed paper and glass.
No emissive specular cards. The old schematic colours are retired."""
def studio_finish():
 import bpy,math
 from pathlib import Path
 b=bpy.data;sc=bpy.context.scene;O=sc.objects
 def get(k):return next(a for a in b.materials if a.name.startswith('%02d •'%k))
 def surf(m):return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 def node(m,t,x,y):
  n=m.node_tree.nodes.new('ShaderNode'+t);n.location=(x,y);return n
 # New plate is packed, preserving UV lobes on the reversed hemisphere.
 old=b.images.get('atlas.jpg')
 src=Path(S)/'Ink/Globus_relief.jpg'
 im=b.images.get(src.name)
 if not im or not im.packed_file or im.packed_file.data!=src.read_bytes():
  prev=im
  im=b.images.load(str(src),check_existing=False)
  im.filepath_raw='//Source/Ink/'+src.name
  data=src.read_bytes()
  im.pack(data=data,data_len=len(data))
  if prev:
   prev.user_remap(im);b.images.remove(prev)
  im.name=src.name
 paper=get(22)
 tex=next(n for n in paper.node_tree.nodes if n.type=='TEX_IMAGE')
 tex.image=im;tex.extension='REPEAT';tex.interpolation='Linear'
 tex.label='OpenGlobus • NOAA ETOPO2v2 / Natural Earth'
 if old and not old.users:b.images.remove(old)
 # Retain alternate brass, nickel and hard steel on the intermittent drive.
 for m in list(b.materials):
  swap=None
  if m.name.startswith('Hold / green'):swap=get(5) if '.001' in m.name else get(8)
  if m.name.startswith('Input / blue'):swap=get(7)
  if m.name.startswith('Output / amber'):swap=get(6)
  if swap:m.user_remap(swap)
 p0=get(1)
 def palette(m,rgb,metal=None,coat=None):
  sh=surf(m);sh.inputs['Base Color'].default_value=(*rgb,1.)
  if metal is not None:sh.inputs['Metallic'].default_value=metal;m.metallic=metal
  if coat is not None:sh.inputs['Coat Weight'].default_value=coat;sh.inputs['Coat Roughness'].default_value=.272
  m.diffuse_color=(*rgb,1.)
 palette(p0,(.194,.22,.208),.196,.147)
 palette(get(9),(.0089,.0091,.0108),.09,.24)
 palette(get(10),(.0122,.0137,.0178),.151,.172)
 palette(get(4),(.371,.271,.154),.766)
 palette(get(5),(.544,.273,.084),.839)
 palette(get(6),(.662,.403,.172),.864)
 palette(get(7),(.489,.509,.541),.912)
 palette(get(8),(.0711,.0808,.0881),.865)
 palette(get(11),(.0067,.0078,.0097),.03)
 palette(get(3),(.546,.539,.509),.808)
 palette(b.materials['A • Chrome conversion'],(.405,.283,.162),.788)
 palette(b.materials['A • Nickel silver'],(.513,.478,.404),.867)
 palette(b.materials['A • Phosphor bronze'],(.488,.21,.095),.839)
 # Low-frequency metal/paint variation independent from the micrometre-scale relief.
 def tonal(m,step,strength):
  sh=surf(m);nt=m.node_tree
  if sh.inputs['Base Color'].is_linked:return
  xy=node(m,'TexCoord',-1330,681);noise=node(m,'TexNoise',-998,692);mx=node(m,'MixRGB',-494,685)
  noise.inputs['Scale'].default_value=step;noise.inputs['Detail'].default_value=3.72;noise.inputs['Roughness'].default_value=.587
  nt.links.new(xy.outputs['Object'],noise.inputs['Vector']);nt.links.new(noise.outputs['Fac'],mx.inputs[0])
  col=sh.inputs['Base Color'].default_value[:3]
  mx.inputs[1].default_value=(*(x*(1-strength)for x in col),1)
  mx.inputs[2].default_value=(*(x*(1+strength)for x in col),1)
  mx.label='Baked enamel' if m==p0 else 'Plating variation'
  nt.links.new(mx.outputs[0],sh.inputs['Base Color'])
 def aniso_amount(sh,v):
  for k in sh.inputs:
   if k.name.startswith('Anisotrop') and k.type=='VALUE' and 'Rotation' not in k.name:k.default_value=v;return
 def grit(m,scale,h,aniso=0.,axis=(1,1,1),spread=.092):
  sh=surf(m);nt=m.node_tree
  coord=node(m,'TexCoord',-1353,-321)
  noise=node(m,'TexNoise',-831,-205)
  nv=node(m,'VectorMath',-1091,-254);nv.operation='MULTIPLY';nv.inputs[1].default_value=axis
  nt.links.new(coord.outputs['Object'],nv.inputs[0]);nt.links.new(nv.outputs[0],noise.inputs['Vector'])
  noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=1.621
  bump=node(m,'Bump',-263,-226);bump.inputs['Strength'].default_value=.31;bump.inputs['Distance'].default_value=h
  nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],sh.inputs['Normal'])
  rn=node(m,'MapRange',-494,12);r=sh.inputs['Roughness'].default_value
  rn.inputs['To Min'].default_value=r-spread;rn.inputs['To Max'].default_value=r+spread
  nt.links.new(noise.outputs['Fac'],rn.inputs[0]);nt.links.new(rn.outputs[0],sh.inputs['Roughness'])
  if aniso:aniso_amount(sh,aniso)
 def base(m,lo,hi,amp):
  for n in m.node_tree.nodes:
   if n.type=='MAP_RANGE':n.inputs['To Min'].default_value=lo;n.inputs['To Max'].default_value=hi
   if n.type=='BUMP':n.inputs['Distance'].default_value=amp
  m.roughness=(lo+hi)/2
 base(p0,.302,.536,.058)
 # A coarse hammered finish is visible on E15. Its pitch and pigment are estimates.
 cover=p0.copy();cover.name='A • Grey hammered enamel'
 palette(cover,(.128,.139,.138),.384,.068)
 base(cover,.34,.535,.021)
 for nm in ('H  ·  drawn cover','H  ·  hem'):O[nm].data.materials[0]=cover
 sh=surf(cover);nt=cover.node_tree;links=nt.links
 vo=node(cover,'TexVoronoi',-1121,657);vo.feature='SMOOTH_F1'
 vo.inputs['Scale'].default_value=1.077;vo.inputs['Smoothness'].default_value=.352;vo.label='1 mm stipple • E15'
 xy=node(cover,'TexCoord',-1447,674);links.new(xy.outputs['Object'],vo.inputs['Vector'])
 mx=node(cover,'MixRGB',-368,650);mx.inputs[1].default_value=(.064,.072,.072,1)
 mx.inputs[2].default_value=(.191,.201,.188,1)
 links.new(vo.outputs['Distance'],mx.inputs[0]);links.new(mx.outputs[0],sh.inputs['Base Color'])
 mt=node(cover,'Bump',-283,-586);mt.inputs['Strength'].default_value=.431;mt.inputs['Distance'].default_value=.073
 links.new(vo.outputs['Distance'],mt.inputs['Height'])
 if sh.inputs['Normal'].is_linked:links.new(sh.inputs['Normal'].links[0].from_socket,mt.inputs['Normal'])
 links.new(mt.outputs[0],sh.inputs['Normal'])
 base(get(3),.218,.432,.013)
 base(paper,.341,.632,.0064)
 surf(paper).inputs['Coat Weight'].default_value=.085
 surf(paper).inputs['Coat Roughness'].default_value=.36
 for num0 in (3,5,6,7,8):
  sh=surf(get(num0));aniso_amount(sh,.19 if num0==7 else .105)
  if num0 in (3,7):
   mm=get(num0);nt=mm.node_tree;target=next(n for n in nt.nodes if n.type=='TEX_NOISE')
   src=target.inputs['Vector'].links[0].from_socket
   nv=node(mm,'VectorMath',-1146,-316);nv.operation='MULTIPLY';nv.inputs[1].default_value=(.082,.092,1.453)if num0==7 else (.061,.984,.966)
   nt.links.new(src,nv.inputs[0]);nt.links.new(nv.outputs[0],target.inputs['Vector'])
 for n0 in (1,3,4,5,6,7,8,9,10):
  tonal(get(n0),.143 if n0==1 else .41,.17 if n0==1 else .14)
 for n0 in ['Anodised spacer','Chrome conversion','Nickel silver','Phosphor bronze','Black oxide steel','Tinned copper','Contact gold','White cellulose lacquer','Brown phenolic','Rubber sheathing','Resistor enamel','Phenolic strip']:
  mm=b.materials.get('A • '+n0)
  if not mm:continue
  steel=surf(mm).inputs['Metallic'].default_value>.48
  grit(mm,4.2 if steel else 8.3,.0087 if steel else .0154,.193 if steel else 0.,(.098,.152,1.212) if n0 in ('Nickel silver','Phosphor bronze')else (1,1,1))
  if steel:tonal(mm,.517,.19)
 beam=b.materials.get('A • Drawfile aluminium')
 if beam:
  grit(beam,6.714,.022,.16,(.051,1.127,.944),.153);tonal(beam,.336,.182)
 for key in ('Sage varnish','Varnished magnet wire'):
  mat=b.materials['A • '+key]
  grit(mat,9.918,.004 if 'magnet' in key else .022,.077,(1.,1.,1.76))
  if key=='Sage varnish':tonal(mat,.899,.22)
 # The 0.401 mm sight-window plates also use real transmission.
 clear=b.materials['A • Cast PMMA | 1.491']
 flat=clear.copy();flat.name='A • Cast PMMA | windows'
 next(n for n in flat.node_tree.nodes if n.type=='BSDF_GLASS').inputs['Roughness'].default_value=.008
 # Treat both sides as the same dielectric. A stochastic mix with air on
 # each surface independently created displaced ghost digits in oblique views.
 from lens import gauge_glass
 gauge_glass(flat)
 get(23).user_remap(flat)
 for o in O:
  if o.name.startswith(('F  ·  flat glazing','F  ·  PMMA dome')):
   o.display_type='WIRE';o.visible_shadow=False
 # Narrow upper book-light reflected near the corner of the dome. Two large flags control its lower glare.
 for l0 in [o for o in O if o.type=='LIGHT']:
  i=int(l0.name[:2]);L=l0.data
  L.energy*=dict(enumerate((0,.938,.427,.963,.765,.671,.83,.821)))[i]
  if i in (5,6):l0.visible_glossy=False
  if i==1:
   L.size=184.;L.size_y=243.
  if i==2:
   L.size=95.;L.size_y=350.
  if i==7:
   L.size=255.;L.size_y=320.
 sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=-.315
 sc.cycles.max_bounces=7;sc.cycles.transmission_bounces=5;sc.cycles.transparent_max_bounces=8
 for mat in b.materials:
  if mat.node_tree:
   txt=next((t for t in mat.node_tree.nodes if t.type=='TEX_IMAGE'),None)
   if txt:mat.node_tree.nodes.active=txt
   sh=next((t for t in mat.node_tree.nodes if t.type=='BSDF_PRINCIPLED'),None)
   if sh:
    mat.metallic=sh.inputs['Metallic'].default_value
    if not sh.inputs['Roughness'].is_linked:mat.roughness=sh.inputs['Roughness'].default_value
studio_finish()
