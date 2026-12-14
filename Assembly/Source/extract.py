"""Evaluate the assembled rest pose in Blender, including deformed leads, type and stampings."""
import os,sys,csv,json,bpy,numpy as np,hashlib,collections
from pathlib import Path
S=Path(__file__).resolve().parent;U=S.parent;A=U.parent;K=A/'Source';C=U/'Checks';W=Path(os.environ.get('ASCRATCH',U/'Temp')); W.mkdir(exist_ok=True)
sc=bpy.context.scene;O=sc.objects
def rest():
 v=next(o for o in O if o.name.startswith('VIEW  •'))
 for k,x in dict(View=0,Manual=True,Auto_strip=False,Add_steps=0,Count_start=48,Band=3.,Minutes=90.,Tenths=1.,Fine=1.,EL_power=True,Explode=0.,Travel_deg=0.,Set_deg=74.,Orbit_deg=0.,Earth_deg=0.).items():v[k]=x
 v.update_tag();sc.frame_set(181);bpy.context.view_layer.update()
 return v
def main():
 v=rest();dg=bpy.context.evaluated_depsgraph_get()
 rows=list(csv.reader((A/'Checks/Parts.csv').open(encoding='utf-8-sig')))[1:]
 obs=[O[r[1]]for r in rows]
 assert all(not o.hide_render for o in obs) and len(obs)==4759
 tree={};ct=collections.Counter()
 with (W/'geometry.bin').open('wb')as file:
  for i,o in enumerate(obs,1):
   ev=o.evaluated_get(dg);m=ev.to_mesh();m.calc_loop_triangles()
   p=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',p.ravel())
   t=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',t.ravel())
   mat=np.array(o.matrix_world)[:3];a=mat[:,:3];p=p@a.T+mat[:,3]
   np.array([i,len(p),len(t)],'<i4').tofile(file);p.astype('<f8').tofile(file);t.tofile(file)
   linear=(np.array(o.parent.matrix_world@o.matrix_parent_inverse) if o.parent else np.eye(4))[:3,:3]
   c=o.parent;path=[]
   while c:
    path.append(c.name)
    if c in obs:break
    c=c.parent
   tree[i]=dict(name=o.name,anc=path,owner=(obs.index(c)+1 if c else 0),mat=mat.tolist(),lin=linear.tolist(),lo=p.min(axis=0).tolist(),hi=p.max(axis=0).tolist(),N=len(t))
   if o.constraints or any(o.delta_location):print('constrained',o.name)
   for fc in o.animation_data.drivers if o.animation_data else []:
    ct[fc.data_path]+=1
   ev.to_mesh_clear()
 print('Drivers',ct,'triangles',sum(x['N']for x in tree.values()))
 v['Explode']=1.;v.update_tag();sc.frame_set(181);bpy.context.view_layer.update()
 for i,o in enumerate(obs,1):tree[i]['sep']=(np.array(o.matrix_world)[:3,3]-np.array(tree[i]['mat'])[:,3]).round(3).tolist()
 print(collections.Counter(tuple(x['sep'])for x in tree.values()))
 (W/'items.json').write_text(json.dumps(tree,ensure_ascii=False),'utf8')
 np.save(W/'rest.npy',np.array([x['mat']for x in tree.values()]))
 print('Done')
if __name__=='__main__':main()
