"""Render the actual saved assembly. Never changes the saved .blend.
-- proof [view ids]   or   -- photos [view ids]   or   -- wire
-- bench CYCLES|EEVEE [view]    (one process per renderer)
"""
import bpy,sys,os,time,json,platform,threading,subprocess,shutil
from pathlib import Path
from math import *
from mathutils import Vector as V
S=Path(__file__).resolve().parent;ROOT=S.parent
sys.path.insert(0,str(S))
from atlas_views import VIEWS
from studio import device,size,view
work=Path(os.environ.get('ASCRATCH',ROOT/'Checks'))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['proof']
mode=args[0]
sc=bpy.context.scene;b=bpy.data;O=sc.objects
cam=sc.camera
cfg=next(o for o in O if o.name.startswith('VIEW  •'))
res=ROOT/'Views' if mode in ('photos','wire','art','ortho','comparison','matches') else work/'proof'
res.mkdir(exist_ok=True,parents=True)
timings=[]
def quality(samples=10):
 device(samples)
 sc.cycles.max_bounces=7;sc.cycles.diffuse_bounces=2 if samples>=28 else 1;sc.cycles.transmission_bounces=5
 sc.cycles.use_adaptive_sampling=samples>=28;sc.cycles.adaptive_threshold=.019;sc.cycles.adaptive_min_samples=9
 sc.cycles.sample_clamp_indirect=4.;sc.cycles.glossy_bounces=3
 sc.render.use_persistent_data=False
def init(i,frame=None):
 cfg['View']=i;cfg['Auto_strip']=False;cfg['Explode']=0.
 if frame is None:
  frame={0:185,1:385,2:160,3:180,4:242,5:339,6:190,7:371,8:160,9:385,12:433,13:338,15:425,16:393,17:380,18:157,19:144,22:372,23:372,25:185,28:357,29:358,30:406,31:388,34:50,36:710,40:185,42:438,43:1,44:389,54:186,55:1384,56:1384,57:1,58:1,59:1,60:324,61:141,62:154,63:184,64:200,65:142,66:361,67:386,68:411,69:348,75:185,76:1,77:1,78:1,79:1}.get(i,185)
 cfg.update_tag();sc.frame_set(frame);bpy.context.view_layer.update()
def capture(path,skip=False):
 if skip and path.is_file() and path.stat().st_size>4096:
  print('EXISTS',path.name,flush=True);return
 sc.render.filepath=str(path)
 t=time.perf_counter();bpy.ops.render.render(write_still=True);duration=time.perf_counter()-t
 print('VIEW',path.stem,round(duration,3),flush=True)
 timings.append([path.name,duration])
quality(48)
size(1800,1200,96)
sc.render.use_persistent_data=True
res=ROOT/'assets'
res.mkdir(exist_ok=True)
for i in (list(map(int,args[1:])) or [0,1,15,4,6,12,45,2,13,24]):
 init(i)
 capture(res/f'{i:02d}.jpg')
