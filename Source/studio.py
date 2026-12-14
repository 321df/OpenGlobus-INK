import bpy
from mathutils import Vector as V, Quaternion as Q, Matrix
from math import *
b=bpy.data;sc=bpy.context.scene
def device(samples):
 sc.render.engine='CYCLES'
 p=bpy.context.preferences.addons['cycles'].preferences
 ok=False
 try:
  p.compute_device_type='OPTIX';p.refresh_devices()
  ok=any(d.type=='OPTIX' for d in p.devices)
  for d in p.devices:d.use=d.type==('OPTIX' if ok else 'CPU')
 except Exception:pass
 sc.cycles.device='GPU' if ok else 'CPU';sc.cycles.samples=samples
 sc.cycles.use_denoising=True;sc.cycles.denoiser='OPTIX' if ok else 'OPENIMAGEDENOISE'
 sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=3;sc.cycles.transparent_max_bounces=8
 sc.cycles.use_adaptive_sampling=False;sc.cycles.sample_clamp_indirect=3.5
 sc.render.use_persistent_data=True
def size(w,h,jpg=96):
 sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
 sc.render.image_settings.file_format='JPEG' if jpg else 'PNG'
 sc.render.image_settings.color_mode='RGB';sc.render.image_settings.quality=jpg or 97
def aimed(v):
 z=V(v).normalized();x=V((0,1,0)).cross(z).normalized();y=z.cross(x)
 return Matrix([x,y,z]).transposed().to_quaternion()
def view(aim,az,el,width,lens=72,ortho=False):
 a=radians(az);h=radians(el);u=V((sin(a)*cos(h),sin(h),cos(a)*cos(h)))
 c=sc.camera;c.rotation_mode='QUATERNION';c.rotation_quaternion=aimed(u)
 c.location=V(aim)+u*width*lens/36
 c.data.type='ORTHO' if ortho else 'PERSP'
 c.data.lens=lens;c.data.ortho_scale=width;c.data.sensor_fit='HORIZONTAL';c.data.sensor_width=36
 c.data.clip_end=6000
