"""Run in Blender on either the baseline or the Atlas assembly. Meshes in mm, contact candidates are triangle-surface intersections, not volumes."""
import os,sys,math,json,time,csv,bpy,bmesh,collections,numpy as np
from math import radians,sin,cos
from mathutils.bvhtree import BVHTree
from pathlib import Path
S=Path(__file__).resolve().parent;ROOT=S.parent;WORK=Path(os.environ.get('ASCRATCH',ROOT/'Checks'));WORK.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene;O=sc.objects;b=bpy.data
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['final','1']
outdir=ROOT/'Checks' if args[0]=='final' else WORK
cfg=next(o for o in O if o.name.startswith('VIEW  •'));cfg['View']=0
for k in ('Explode','Manual','Cutaway','Xray'):
 if k in cfg:cfg[k]=0. if k!='Manual' else False
cfg.update_tag();sc.frame_set(1);bpy.context.view_layer.update()
nodes=sorted((o for o in O if o.type in ('MESH','CURVE','FONT') and not o.hide_render),key=lambda o:o.name)
cnt=len(nodes);tree={};geo={};stats=[];prior={};calls=0
def mode(o):return o.get('Stage','')[:3].strip()
def role(o):
 s=o.name if not o.parent else o.parent.name
 p=o
 while p:
  if '↻' in p.name or p.get('Drive',''):return p.name
  p=p.parent
 return '-'
def pgeom(i):
 if i not in geo:
  o=nodes[i];ob=o.evaluated_get(dg)
  me=ob.to_mesh()
  xyz=np.empty((len(me.vertices),3),dtype=np.float32);me.vertices.foreach_get('co',xyz.ravel())
  me.calc_loop_triangles();fs=np.empty((len(me.loop_triangles),3),dtype=np.int32);me.loop_triangles.foreach_get('vertices',fs.ravel())
  geo[i]=(xyz,fs)
  if audit_geometry and o.type=='MESH':
   bm=bmesh.new();bm.from_mesh(me)
   nm=sum(not e.is_manifold for e in bm.edges);bad=sum(not e.is_contiguous for e in bm.edges if e.is_manifold);v=bm.calc_volume(signed=True)
   bm.free()
   stats.append((o.name,mode(o),len(xyz),len(fs),round(v,8),nm,bad))
  ob.to_mesh_clear()
 return geo[i]
def cached(i):
 global calls
 if i not in tree or not np.array_equal(mat[i],tree[i][0]):
  v,f=pgeom(i);m=mat[i];p=v@m[:,:3].T+m[:,3]
  tree[i]=(m.copy(),BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True))
  calls+=1
 return tree[i][1]
def mat_delta(i,j):
 a=mat[i];bb=mat[j]
 return np.column_stack((a[:,:3].T@bb[:,:3],a[:,:3].T@(bb[:,3]-a[:,3])))
start=time.perf_counter()
frames=list(range(*map(int,args[1].split(':')))) if ':' in args[1] else [int(a) for a in args[1].split(',')]
audit_geometry=('geo' in args) or (args[0]=='final')
track=collections.defaultdict(list);moving=[];last=None;total=0;fresh=0
dyn=set(i for i,o in enumerate(nodes) if o.name.startswith('L • sweep lead') or getattr(o.data,'shape_keys',None))
if 'landtrace' in args:
 sys.path.insert(0,str(S))
 from bench_pose import Bench
 playback=Bench(WORK if 'trial' in args else ROOT/'Checks')
for f in frames:
 if 'fine0' in args:cfg['Fine']=0
 if 'fine2' in args:cfg['Fine']=2
 if 'landtrace' in args:playback.apply(f)
 elif 'explode' in args:
  cfg['Explode']=f*.001;cfg.update_tag();sc.frame_set(1)
 elif any(y in args for y in ('spin','orbit','manual','steps','shadow','composite','phase','trim','benchmarks','slide12','pick','trim1','trim2','trim3')):
  cfg['Manual']=True
  if 'steps' in args:cfg['Add_steps']=f
  cfg['Orbit_deg']=float(f) if 'orbit' in args else 0.
  cfg['Earth_deg']=float(f) if 'spin' in args else 0.
  cfg['Set_deg']=36+38*sin(radians(f*.5))**2 if 'manual' in args else 74.
  cfg['Travel_deg']=cfg['Set_deg']*abs(sin(radians(f))) if 'manual' in args else 0.
  if 'modes' in args:cfg['Fine']=f%10
  if 'shadow' in args:
   cfg['Shadow_pct']=float(f);cfg['Light_phase_deg']=float(7*f-175)
  if 'phase' in args:
   cfg['Light_phase_deg']=float(f);cfg['Shadow_pct']=35.
  if 'pick' in args:
   cfg['Band']=float(1+f*.01);cfg['Add_steps']=0
  for channel,k in enumerate(('Minutes','Tenths','Fine'),1):
   if 'trim%d'%channel in args:
    cfg['Band']=float(channel);cfg[k]=float(96.-.01*f if channel==1 else .009*f);cfg['Add_steps']=0
  if 'trim'in args:
   cfg['Fine']=f*.01
   cfg['Add_steps']=0
  if 'slide12' in args:
   cfg['Minutes']=96.-f*.01;cfg['Tenths']=f*.009;cfg['Fine']=9.-f*.009;cfg['Add_steps']=0
  if 'benchmarks' in args:
   v=(8685,8699,8700,9011,9110,9509,9600,9685,9699,8600)[f%10]
   cfg['Minutes']=float(v//100);cfg['Tenths']=float(v//10%10);cfg['Fine']=float(v%10);cfg['Band']=1+f%3
   cfg['Add_steps']=(f//10*937)%5812
  if 'composite' in args:
   cfg['Minutes']=86.+(f%11);cfg['Tenths']=float((f*7+f//8)%10);cfg['Fine']=float(f%10);cfg['Band']=1+f%3
   cfg['Add_steps']=(2311*f)%5812
   cfg['Set_deg']=36+38*sin(radians(13*f))**2
   cfg['Travel_deg']=min(74.,cfg['Set_deg']*(1.04*abs(sin(radians(21*f)))))
   cfg['Earth_deg']=float((131*f)%361-180)
   cfg['Orbit_deg']=float((173*f)%721-360)
   cfg['Light_phase_deg']=float((71*f)%361-180)
   cfg['Shadow_pct']=float((23*f)%51)
   cfg['Count_start']=(13*f*7)%10000
  cfg.update_tag();sc.frame_set(1)
 else:sc.frame_set(f)
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 if last is None:
  box=np.array([o.evaluated_get(dg).bound_box[:] for o in nodes],dtype='f')
  if audit_geometry:
   for i in range(cnt):pgeom(i)
   audit_geometry=False
 else:
  for i in dyn:
   tree.pop(i,None);geo.pop(i,None);box[i]=nodes[i].evaluated_get(dg).bound_box[:]
 mat=np.array([o.matrix_world for o in nodes],dtype='f')[:,:3,:]
 xyz=box@mat[:,:,:3].transpose(0,2,1)+mat[:,None,:,3];lo=xyz.min(axis=1);hi=xyz.max(axis=1)
 # Broad test sweep on X; vector slice on Y,Z. Caches retain only most recent relative pose.
 ix=np.argsort(lo[:,0]);band=lo[ix,0];upto=np.searchsorted(band,hi[ix,0]+.00006)
 pairs=[]
 for k,i in enumerate(ix):
  z=ix[k+1:upto[k]]
  good=z[(hi[z,1]>=lo[i,1]-.00006)&(hi[z,2]>=lo[i,2]-.00006)&(lo[z,1]<=hi[i,1]+.00006)&(lo[z,2]<=hi[i,2]+.00006)]
  pairs.extend((min(i,j),max(i,j)) for j in good)
 probe=0;total+=len(pairs)
 changed=None if last is None else set(np.where(np.any(mat!=last,axis=(1,2)))[0])|dyn
 for i,j in pairs:
  if changed is not None and i not in changed and j not in changed:continue
  if 'explode' in args and last is not None and (np.abs((mat[i,:,3]-last[i,:,3])-(mat[j,:,3]-last[j,:,3]))<.000056).all():continue
  if len(frames)>1 and i not in dyn and j not in dyn:
   z=mat_delta(i,j);key=(i,j)
   if key in prior and np.max(np.abs(prior[key]-z))<.000026:continue
   prior[key]=z
  probe+=1
  hits=cached(i).overlap(cached(j))
  if hits:
   if (i,j) not in track:print('PAIR',f,nodes[i].name,nodes[j].name,len(hits),flush=True)
   track[i,j].append((f,len(hits)))
 last=mat.copy()
 fresh+=probe
 if len(frames)<25 or f==frames[-1] or f==frames[0] or frames.index(f)%15==0:
  print('AUDIT',cnt,f,len(pairs),probe,calls,len(track),round(time.perf_counter()-start,1),flush=True)
where=outdir/args[0]
def write(tag,fields,rows):
 with open(str(where)+tag+'.csv','w',encoding='utf-8-sig',newline='') as fil:
  w=csv.writer(fil);w.writerow(fields);w.writerows(rows)
write('_hits',['A','B','sa','sb','ma','mb','count','first','last','max_N'],[(nodes[i].name,nodes[j].name,mode(nodes[i]),mode(nodes[j]),role(nodes[i]),role(nodes[j]),len(a),a[0][0],a[-1][0],max(v[1] for v in a)) for (i,j),a in sorted(track.items())])
if stats:write('_mesh',['part','group','vertices','triangles','signed_volume','non_manifold','flips'],sorted(stats))
where.with_suffix('.json').write_text(json.dumps(dict(frames=frames,n=cnt,broad=total,different=fresh,hits=len(track),elapsed=round(time.perf_counter()-start,1)),indent=1),'utf8')
