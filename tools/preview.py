"""Render assembly and powered sweep from the PUBLIC blend. The macro cut is omitted."""
import sys,os,bpy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Source'))
from studio import size,device
out=root/'build/preview'
out.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene
size(1080,720,0);device(18)
sc.render.image_settings.color_depth='8';sc.render.use_persistent_data=True
sc.render.use_overwrite=True;sc.cycles.sample_clamp_indirect=3.2
sc.cycles.max_bounces=7;sc.cycles.diffuse_bounces=2;sc.cycles.transmission_bounces=5
assert sc.frame_end==1920
for i,f in enumerate([*range(1687,1753,2),*range(1791,1921,2)]):
 sc.frame_set(f);bpy.context.view_layer.update()
 path=out/f'{i:03}.png'
 sc.render.filepath=str(path)
 bpy.ops.render.render(write_still=True)
