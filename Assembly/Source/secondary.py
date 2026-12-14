"""Second unit. Keep every collection, material, occluder and rigid assembly.
Only camera and light settings change. Writes restartable lossless PNGs."""
import sys,os,bpy,time,struct
from pathlib import Path
from mathutils import Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
from angles import *
sys.path.insert(0,str(K))
from studio import device,size
sc=bpy.context.scene
assert sc['score']==sha(S/'score.json')
args=sys.argv[sys.argv.index('--')+1:]
run=args[0]=='run'
dest=U/'Detail' if run else W/'secondary'
dest.mkdir(exist_ok=True)
todo=range(int(args[1]),int(args[2])+1) if run else [int(s)for s in args[1:]]
cam=sc.camera=sc.objects['CAM • ВИТКИ']
soft=sc.objects['08 • Lens bounce'];soft.parent=cam
for o in (sc,soft,soft.data,sc.objects['09 • Aperture bounce'].data):o.animation_data_clear()
sc.objects['09 • Aperture bounce'].data.energy=0
device(16);sc.cycles.max_bounces=7;sc.cycles.diffuse_bounces=2;sc.cycles.transmission_bounces=5;sc.cycles.sample_clamp_indirect=3.2;sc.render.use_overwrite=True;sc.render.use_persistent_data=True
log=dest/'timings.tsv'
key=sha(Path(bpy.data.filepath))+' '+sha(S/'angles.py')
ledger={}
if log.is_file():
 for l in log.read_text().splitlines():
  p=l.split()
  if len(p)==5:ledger[int(p[0])]=p
if run:
 marker=dest/'scene.sha256'
 if marker.is_file():assert marker.read_text().strip()==key
 else:marker.write_text(key,'ascii')
last=None
for f in todo:
 assert 1124<=f<=1633
 close=1382<=f<1514
 q=right(f) if close else left(f)
 spp=(24 if close else 16)if run else 6
 dst=dest/f'ASM_{f:04}.png';tmp=dest/f'ASM_{f:04}.writing.png'
 if run and f in ledger and dst.exists()and int(ledger[f][1])==spp and sha(dst)==ledger[f][-1]:continue
 w,h=((1152,648)if close else(768,576))if run else ((640,360)if close else(512,384))
 if last!=(w,h):size(w,h,0);last=w,h
 start=time.time();sc.frame_set(f)
 p,r,d,fd=camera(f,q);cam.location=p;cam.rotation_quaternion=Matrix(r.tolist()).to_quaternion()
 cam.data.lens=q['mm']/(1 if close else .75);cam.data.dof.focus_distance=fd;cam.data.dof.aperture_fstop=q['fs']/(1 if close else .75)
 soft.location.z=372-d;soft.data.energy=q['fill'];sc.view_settings.exposure=q['ev']
 bpy.context.view_layer.update()
 assert sum(not o.hide_render for o in sc.objects if o.get('Part_id'))==4434
 sc.cycles.samples=spp;sc.render.filepath=str(tmp)
 bpy.ops.render.render(write_still=True)
 with tmp.open('rb') as inp:
  x=inp.read(24);inp.seek(-12,2)
  assert struct.unpack('>II',x[16:24])==(w,h) and inp.read()==b'\0\0\0\0IEND\xaeB\x60\x82'
 os.replace(tmp,dst)
 dt=time.time()-start
 with log.open('a')as out:print(f,spp,round(dt,3),dst.stat().st_size,sha(dst),sep='\t',file=out)
 print('PAIR',f,round(dt,2),'s',flush=True)
print('COMPLETE',flush=True)
