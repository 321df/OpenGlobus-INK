import sys,os,bpy,time,struct
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from timing import *
sys.path.insert(0,str(K))
from studio import device,size
sc=bpy.context.scene
assert sc['score']==sha(S/'score.json')
args=sys.argv[sys.argv.index('--')+1:]
mode=args[0];test=mode.startswith('proof');run=mode in ('run','detail');detail=mode.endswith('detail')
dest=U/('Detail' if detail else 'Frames') if run else W/mode
if detail:
 q=score['counter'];sc.camera=sc.objects['CAM • ВИТКИ']
 soft=sc.objects['08 • Lens bounce'];soft.parent=sc.camera
 for o in (sc,soft,soft.data,sc.objects['09 • Aperture bounce'].data):o.animation_data_clear()
 sc.objects['09 • Aperture bounce'].data.energy=0
 soft.location.z=372-camera(q['first'],q)[2];soft.data.energy=q['fill']
 sc.view_settings.exposure=q['ev']
dest.mkdir(exist_ok=True)
w,h=(704,396)if test else (768,432) if detail else (1920,1080)
if run:
 todo=range(int(args[1])if len(args)>1 else 1,1+(int(args[2])if len(args)>2 else frames))
else:todo=[int(i)for i in args[1:]]or sorted({round((q['end']-q['first'])*k+q['first'])for q in shots for k in (.08,.55,.95)})
device(32);size(w,h,0)
sc.cycles.max_bounces=7;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=3;sc.cycles.transmission_bounces=5;sc.cycles.sample_clamp_indirect=3.2
sc.render.use_overwrite=True;sc.render.use_persistent_data=True
key=sha(Path(bpy.data.filepath))
log=dest/'timings.tsv'
ledger={}
if log.is_file():
 for l in log.read_text().splitlines():
  p=l.split()
  if len(p)==5:ledger[int(p[0])]=p
if run:
 marker=dest/'scene.sha256'
 if marker.is_file():assert marker.read_text().strip()==key
 else:marker.write_text(key,'ascii')
print('START',mode,len(todo),w,h,sc.cycles.device,sc.cycles.denoiser,flush=True)
for f in todo:
 s=shot(f);dst=dest/f'ASM_{f:04}.png';tmp=dest/f'ASM_{f:04}.writing.png'
 spp=7 if test else 28 if detail else 48 if s['id'] in [3,5,7,10,13,14,15,17,18,19,21,23,24,25] else 40
 if run and dst.exists() and f in ledger and int(ledger[f][1])==spp and sha(dst)==ledger[f][-1]:continue
 start=time.time();sc.frame_set(f);bpy.context.view_layer.update()
 sc.cycles.samples=spp;sc.render.filepath=str(tmp)
 bpy.ops.render.render(write_still=True)
 with tmp.open('rb') as inp:
  x=inp.read(24);inp.seek(-12,2)
  assert x[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',x[16:24])==(w,h)and inp.read()==b'\0\0\0\0IEND\xaeB\x60\x82'
 os.replace(tmp,dst)
 dt=time.time()-start
 with log.open('a')as out:print(f,spp,round(dt,3),dst.stat().st_size,sha(dst),sep='\t',file=out)
 print('FRAME',f,'shot',s['id'],'time',round(dt,2),'sec',flush=True)
print('COMPLETE',mode,flush=True)
