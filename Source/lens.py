"""Reduce close-up glare at thin gauge windows. The transmitted branch uses
identical indices on entry and exit. This deliberately softens the studio
reflections, without claiming a specific historical coating.
"""
def gauge_glass(flat,ratio=.114):
 nt=flat.node_tree
 m=next(n for n in nt.nodes if n.type=='MIX_SHADER' and n.inputs[2].is_linked and n.inputs[2].links[0].from_node.type=='BSDF_GLASS')
 gl=m.inputs[2].links[0].from_node
 rg=nt.nodes.new('ShaderNodeBsdfRefraction');rg.location=(-26,-472)
 for t in ('IOR','Roughness','Color'):rg.inputs[t].default_value=gl.inputs[t].default_value
 out=nt.nodes.new('ShaderNodeMixShader');out.location=(161,-198)
 out.inputs[0].default_value=ratio
 out.label='Optical window • common n, studio reflection trim'
 nt.links.new(rg.outputs[0],out.inputs[1]);nt.links.new(gl.outputs[0],out.inputs[2])
 nt.links.new(out.outputs[0],m.inputs[2])
 m.location=(451,64);next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').location=(681,46)
