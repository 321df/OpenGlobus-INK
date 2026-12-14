"""Keep the physically transmitted Cycles surface. Eevee & material-preview use a
separate, low-opacity reflective lobe and angular transparency for legible gauges."""
def use_preview_glass():
 for suffix,opacity in [('1.491',.139),('windows',.064)]:
  mat=b.materials['A • Cast PMMA | '+suffix]
  tree=mat.node_tree;nn=tree.nodes;connect=tree.links.new
  primary=next(v for v in nn if v.type=='OUTPUT_MATERIAL')
  primary.target='CYCLES';primary.label='Cycles  •  PMMA n = 1.491'
  out=nn.new('ShaderNodeOutputMaterial');out.target='EEVEE';out.location=(564,-427)
  out.label='Eevee  •  preview only'
  fres=nn.new('ShaderNodeFresnel');fres.location=(-425,-370);fres.inputs[0].default_value=1.491
  weight=nn.new('ShaderNodeMath');weight.operation='MULTIPLY_ADD';weight.location=(-125,-370)
  weight.inputs[1].default_value=.232;weight.inputs[2].default_value=opacity
  clear=nn.new('ShaderNodeBsdfTransparent');clear.location=(-85,-572)
  spec=nn.new('ShaderNodeBsdfPrincipled');spec.location=(-150,-776)
  spec.inputs['Base Color'].default_value=(.068,.086,.095,1.)
  spec.inputs['Metallic'].default_value=.24;spec.inputs['Roughness'].default_value=.154
  mix=nn.new('ShaderNodeMixShader');mix.location=(279,-436)
  connect(fres.outputs[0],weight.inputs[0]);connect(weight.outputs[0],mix.inputs[0])
  connect(clear.outputs[0],mix.inputs[1]);connect(spec.outputs[0],mix.inputs[2])
  connect(mix.outputs[0],out.inputs[0])
  mat.surface_render_method='BLENDED'
  mat.use_transparency_overlap=False;mat.use_transparent_shadow=True
  mat.use_raytrace_refraction=False
  mat.diffuse_color=(.728,.823,.883,.067 if suffix=='1.491' else .032)
  assert tree.get_output_node('EEVEE')==out and tree.get_output_node('CYCLES')==primary
use_preview_glass()
