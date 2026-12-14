"""On the saved model, extract evaluated triangles and physical axes for both flanks.
Rigid gear surfaces only. Use the C++ program flanks[.exe] to run the actual contacts."""
import bpy,struct,sys,os,numpy as np,collections
from pathlib import Path
S=Path(__file__).resolve().parent;sys.path.insert(0,str(S))
from pairs import contacts
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
key=args[0] if args else 'flanks'
sc=bpy.context.scene;O=sc.objects;cfg=next(o for o in O if o.name.startswith('VIEW  •'))
cfg['View']=0;cfg['Explode']=0.;cfg['Auto_strip']=False;cfg['Manual']=False;cfg.update_tag();sc.frame_set(1);bpy.context.view_layer.update()
E=contacts(O);print('MESHES',len(E),collections.Counter(x[0] for x in E),flush=True)
Q=sorted({o for e in E for o in e[1:3]},key=lambda p:p.name)
print('REMAINING',[(o.name,o.get('z_teeth')) for o in O if o.get('z_teeth') and o not in Q])
out=Path(os.environ['ASCRATCH'])/(key+'.bin')
dg=bpy.context.evaluated_depsgraph_get()
with out.open('wb') as f:
 def ui(*k):f.write(struct.pack('<'+'I'*len(k),*k))
 def db(*k):f.write(struct.pack('<'+'d'*len(k),*k))
 def string(name):
  b=name.encode('utf8');ui(len(b));f.write(b)
 ui(0x5a475234,len(Q),len(E))
 for ob in Q:
  if ob.get('Selector_band') and cfg['Band']!=ob['Selector_band']:
   cfg['Band']=float(ob['Selector_band']);cfg.update_tag();sc.frame_set(1);bpy.context.view_layer.update()
   dg=bpy.context.evaluated_depsgraph_get()
  a=ob.evaluated_get(dg);m=np.asarray(a.matrix_world,dtype=np.float64)
  g=a.to_mesh();g.calc_loop_triangles()
  p=np.empty((len(g.vertices),3),np.float32);g.vertices.foreach_get('co',p.ravel())
  t=np.empty((len(g.loop_triangles),3),np.uint32);g.loop_triangles.foreach_get('vertices',t.ravel())
  a.to_mesh_clear()
  xyz=p.astype(np.float64)@m[:3,:3].T+m[:3,3]
  ax=m[:3,2]/np.linalg.norm(m[:3,2])
  string(ob.name);ui(len(p),len(t));db(*m[:3,3],*ax)
  f.write(xyz.tobytes());f.write(t.tobytes())
 for kind,a,b,z1,z2,module,ratio in E:
  string(kind);ui(Q.index(a),Q.index(b),z1,z2);db(module,ratio)
 print('DUMP',out,len(Q),len(E),flush=True)
