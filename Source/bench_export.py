"""Extract the landing branch from Blender, including its driven ball and carrier.
The servo, LM1/LM2, W40, transverse arbor, take-off, both branch trains,
three complete differential sets, globe and at-rest carriers are represented.
No feedback from this experiment to the nominal animation drivers.
"""
from pathlib import Path
from collections import defaultdict
import csv, json, os, sys, math, hashlib, bpy, numpy as np
S=Path(__file__).resolve().parent;sys.path.insert(0,str(S))
from pairs import contacts
args=sys.argv[sys.argv.index('--')+1:] if '--'in sys.argv else []
base=Path(os.environ.get('ASCRATCH',S.parent/'Temp'));target=S.parent/'Checks' if 'final' in args else base
sc=bpy.context.scene;O=sc.objects;C=next(o for o in O if o.name.startswith('VIEW  •'))
names=['G','R1','R2','R3','P','motor','LM1','LM2','T','S','K','L5','L7','J7','J8']
parts=['G.01 • Orbit ↻','G.R1 • surface relay ↻','G.R2 • surface relay ↻','G.R3 • surface relay ↻','G.P • polar ↻','Rotor ↻','LM1  ·  compound ↻','LM2  ·  worm shaft ↻','TR  ·  feedback shaft ↻']
for k in names[len(parts):]:
 candidates=[ob.name for ob in O if ob.name.startswith(k+'  ·  ') and ob.name.endswith(' ↻')]
 assert len(candidates)==1,(k,candidates);parts.append(candidates[0])
for tag in ('D05','D07','D08'):
 for role,lab in [('A','A end'),('B','B end'),('P','pinion -1'),('Q','pinion 1')]:
  parts.append(tag+'  ·  '+lab+' ↻');names.append(tag+role)
joints={O[k]:i for i,k in enumerate(parts)}
joints[O['Travel arm ↻']]=names.index('T')
L=len(names);assert L==27
def put(x):
 C['Manual']=True;C['View']=0;C['Explode']=0.;C['Auto_strip']=False;C['Set_deg']=74.;C['Travel_deg']=float(x)
 C['Orbit_deg']=0.;C['Earth_deg']=0.
 C.update_tag();sc.frame_set(1);bpy.context.view_layer.update()
 return np.array([O[k].rotation_euler.z for k in parts])
# These two poses are used to check direction, not to apply torque or
# prescribe the motion of any axis in the integrator.
ref=(put(2.)-put(0.))/math.radians(2.)
put(0.);dg=bpy.context.evaluated_depsgraph_get()
def world(ob):return np.asarray(ob.matrix_world,dtype='d')
def axis(ob):
 v=world(ob)[:3,2];return v/np.linalg.norm(v)
active=[o for o in O if o.type=='MESH' and not o.hide_render and not o.name.startswith('CUT ')]
den_map={'01':2700,'02':2700,'03':2700,'04':2700,'05':8730,'06':8470,'07':7850,'08':7850,'22':2700}
def density(name):
 # Equivalent, homogeneous bulk densities, not alloy determinations.
 if 'Lock paint' in name:return 1250.
 if name[:2] in den_map:return den_map[name[:2]]
 if any(k in name for k in ('Nickel silver','Phosphor bronze','brass','CuZn')):return 8650.
 if any(k in name for k in ('tempered','steel','oxide')):return 7850.
 if any(k in name for k in ('Chrome conversion','Anodised','alumin')):return 2700.
 raise ValueError('select a reference density for '+name)
def ancestors(ob):
 out=[]
 while ob:
  if ob in joints:out.append(ob)
  ob=ob.parent
 return out
def inertia(ob,centre,dens):
 ev=ob.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles()
 vs=np.empty((len(me.vertices),3),'f');fs=np.empty((len(me.loop_triangles),3),np.int32)
 me.vertices.foreach_get('co',vs.ravel());me.loop_triangles.foreach_get('vertices',fs.ravel())
 ev.to_mesh_clear()
 mat=world(ob);tri=(vs.astype('d')@mat[:3,:3].T+mat[:3,3]-centre)[fs]*.001
 a,b,c=tri.transpose(1,0,2)
 v=np.einsum('ij,ij->i',a,np.cross(b,c))/6.
 mass=v.sum()*dens
 # Integrate x x^T exactly in each signed tetrahedron about the axis.
 def prod(x):return x.T@(x*v[:,None])
 J=(prod(a+b+c)+prod(a)+prod(b)+prod(c))*dens*.05
 H=np.trace(J)*np.eye(3)-J
 if mass<=1e-14 or np.linalg.eigvalsh(H)[0]<-1e-15:raise ValueError((ob.name,mass,np.linalg.eigvalsh(H)))
 return float(mass),H
M=np.zeros((L,L));masses=np.zeros(L);counts=np.zeros(L,int);rows=[];fields=defaultdict(list)
for ob in active:
 fam=ancestors(ob)
 if not fam:continue
 ids=[joints[k]for k in fam];i=ids[0]
 if len(fam)>1:assert i in (1,2,3,4) and ids[1:]==[0],(ob.name,ids)
 centre=world(fam[0])[:3,3]
 assert all(np.linalg.norm(centre-world(f)[:3,3])<.0003 for f in fam)
 if len(fam)>1:centre=world(O[parts[0]])[:3,3]
 mats=[r.name for r in ob.data.materials if r]
 rho=density(mats[0]);m,J=inertia(ob,centre,rho)
 masses[i]+=m;counts[i]+=1
 U=np.stack([axis(k)for k in fam])
 contribution=U@J@U.T
 M[np.ix_(ids,ids)]+=contribution
 rows.append([names[i],ob.name,mats[0],rho,m,contribution[0,0],*centre,*U[0]])
 fields[names[i]].append(ob.name)
def export(tag,labels,rows):
 with (target/(tag+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
  w=csv.writer(f);w.writerow(labels);w.writerows(rows)
export('Landing_mass',['rotor','part','assumed_material','density_kg_m3','mass_kg','spin_inertia_kg_m2','x_mm','y_mm','z_mm','ax','ay','az'],rows)
print('MASS',len(rows),L,'rotors',np.round(masses*1000,3),np.linalg.eigvalsh(M)[0],flush=True)
assert np.all(counts>0)and np.linalg.eigvalsh(M)[0]>0
# Form a separate coordinate for every freely spinning rotor. The tooth
# relation below is measured in each gear's own local +Z convention.
links=[];labels=[];C0=[]
def terms(w,fam,common):
 a=np.zeros(L)
 for k in fam:
  if k not in common:
   r=float(axis(w)@axis(k));assert abs(abs(r)-1)<1.e-5,(w.name,k.name,r)
   a[joints[k]]=round(r)
 return a
for j,(kind,a,b,z,w,m,r)in enumerate(contacts(O),1):
 aa=ancestors(a);bb=ancestors(b)
 if not (aa and bb):continue
 same=set(aa)&set(bb)
 x=terms(a,aa,same);y=terms(b,bb,same)
 if not any(x) and not any(y):continue
 # q1 and q2 are local engraving phase variables. Positive clearance
 # is in B's +Z convention. Use exactly the same signs as flanks.cpp.
 mult=-1 if r>0 else 1
 coeff=(z*x+mult*w*y)*mult
 delta=float(abs(coeff@ref));assert delta<.0019,(j,a.name,b.name,delta)
 def formula(g):return ''.join(('%+g'%v)+'*'+names[i] for i,v in enumerate(g) if v)
 links.append(dict(id=j,family=kind,A=a.name,B=b.name,teeth=[z,w],sign=mult,relation=formula(coeff),row=coeff.tolist(),relative_error=delta))
 labels.append([j,a.name,b.name,kind,z,w,formula(x),formula(y),formula(coeff),delta])
 C0.append(coeff)
A=np.array(C0)
rank=int(np.linalg.matrix_rank(A))
print('MESH CONTACT',len(links),'rank',rank,'nullity',L-rank,'locally closed loops',len(A)-rank)
print('RATIOS',dict(zip(names,np.round(ref,5))),flush=True)
export('Landing_rows',['pair','A','B','class','n_a','n_b','spin_a','spin_b','phase_rad_x_pitch','angular_residual'],labels)
assert len(links)==29 and rank==L-1
u=np.linalg.svd(A)[2][-1];u/=u[names.index('T')]
assert max(abs(ref-u))<.00027
assert abs(u[0]-1.)<1e-9 and abs(u[4]-1/16)<1.e-9 and abs(u[5]-40.*50*70/(22*18))<1e-7
mi={'tag':'Landing bench only. C05, C07, C08 clamped at rest. No powered K5. No backfeed to the nominal Blender animation.',
 'file_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'names':names,'roots':parts,'counts':counts.tolist(),
 'rank':rank,'nullspace':u.tolist(),'observed_ratios':ref.tolist(),'mass_kg':masses.tolist(),'matrix_kg_m2':M.tolist(),'links':links,
 'assumptions':'Closed solid meshes. One equivalent density per component applied to evaluated world triangles. Matrix frozen at zero. No gyroscopic terms or measured load data. Excludes readouts, D09, D10, hand devices, springs, inactive axes and the rest of the train.'}
(target/'Landing_topology.json').write_text(json.dumps(mi,ensure_ascii=False,indent=1),'utf-8')
