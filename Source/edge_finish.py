"""Physical face breaks on involute profiles. Avoid modifier clamping to sub-float
offsets at tiny internal corners. Preserve tooth station, phase and full-height lands.
Also clear redundant edges on a few imported machined faces from the earlier build."""
def dress_edges():
 from pathlib import Path
 import os,sys,bpy,bmesh,numpy as np
 import mapbox_earcut as m
 from shapely.geometry import Polygon
 from shapely.geometry.polygon import orient
 from collections import Counter
 b=bpy.data
 def coord(me):
  x=np.empty((len(me.vertices),3),np.float32);me.vertices.foreach_get('co',x.ravel())
  return x.astype(float)
 def profile(me):
  x=coord(me);z=np.unique(x[:,2])
  if len(z)!=2 or me.uv_layers or len(me.materials)!=1:return
  # A worm wheel has a real lead angle. Keep the helix and its native flank relief.
  e=np.empty((len(me.edges),2),np.int32);me.edges.foreach_get('vertices',e.ravel())
  delta=x[e[:,0]]-x[e[:,1]]
  if np.max(abs(delta[abs(delta[:,2])>.00001,:2]))>1.e-6:return
  # An oriented contour is defined by the bottom edge of each side quad.
  links={}
  for p in me.polygons:
   if len(p.vertices)!=4:continue
   ids=tuple(p.vertices)
   low=[i for i,j in enumerate(ids) if x[j,2]==z[0]]
   if not low:continue
   if len(low)!=2:continue
   k=low[1] if low==[0,3] else low[0]
   links[ids[k]]=ids[(k+1)%4]
  if len(links)<3 or len(links)*2!=len(x):return
  loops=[]
  while links:
   now=initial=next(iter(links));p=[]
   while now in links:
    p.append(now);now=links.pop(now)
    if now==initial:break
   if now!=initial or len(p)<3:return
   loops.append(x[p,:2])
  loops.sort(key=lambda a:Polygon(a).area,reverse=True)
  p=Polygon(loops[0],loops[1:])
  if not p.is_valid:return
  p=orient(p.simplify(.00006,preserve_topology=True),1)
  return p,z
 def inset(pts,amt):
  # Move the endpoints of every side segment inwards along the two adjacent normals.
  d=np.roll(pts,-1,axis=0)-pts;l=np.linalg.norm(d,axis=1);t=d/l[:,None]
  normal=np.stack([-t[:,1],t[:,0]],1);before=np.roll(normal,1,axis=0)
  k=1.+np.einsum('ij,ij->i',normal,before)
  if k.min()<.00001:return None
  v=(normal+before)*(amt/k)[:,None]
  dot=lambda x,y: np.einsum('ij,ij->i',x,y)
  overshoot=np.maximum(dot(v,t),0.)/l
  setback=np.maximum(-dot(v,np.roll(t,1,axis=0)),0.)/np.roll(l,1)
  shrink=np.maximum(1.,np.maximum(overshoot,setback)/.406)
  return pts+v/shrink[:,None]
 def bevel_plate(old,p,z,width):
  outlines=[np.asarray(r.coords[:-1],dtype=float)for r in [p.exterior,*p.interiors]]
  original=np.concatenate(outlines)
  ends=np.cumsum([len(row)for row in outlines],dtype=np.uint32)
  ln=len(original);nxt=np.arange(ln)+1
  nxt[ends-1]=[0,*ends[:-1]]
  a=np.arange(ln)
  for turn in range(14):
   h=min(width,.27*(z[1]-z[0]))*.74**turn
   new=[inset(row,h)for row in outlines]
   if any(k is None for k in new):return
   ring=Polygon(new[0],new[1:])
   if not ring.is_valid or ring.area>=p.area:continue
   end=np.concatenate(new)
   pos=np.vstack([np.column_stack((xy,np.full(ln,w)))for xy,w in ((end,z[0]),(original,z[0]+h),(original,z[1]-h),(end,z[1]))]).astype(np.float32)
   tri=m.triangulate_float64(pos[:ln,:2].astype(float).copy(),ends).reshape(-1,3)
   if len(tri)!=ln+2*len(outlines)-4:continue
   u,v,w=pos.astype(float)[tri].transpose(1,0,2)
   ar=np.cross(v-u,w-u)[:,2]
   if np.min(ar)<1.e-11:continue
   cap=np.vstack((tri[:,::-1],tri+ln*3));strip=np.stack([a,nxt,nxt+ln,a+ln],1)
   sides=np.vstack([strip+j*ln for j in range(3)])
   n=b.meshes.new('Face chamfer  |  '+old.name[:44]);n.from_pydata(pos.tolist(),[],cap.tolist()+sides.tolist())
   n.materials.append(old.materials[0]);n.update()
   smooth=np.ones(len(n.polygons),bool);smooth[:len(cap)]=False
   n.polygons.foreach_set('use_smooth',smooth)
   n.set_sharp_from_angle(angle=.522)
   n['Land_mm']=h
   return n
 def bad(me,detail=False):
  me.calc_loop_triangles()
  fs=np.empty((len(me.loop_triangles),3),np.int32);me.loop_triangles.foreach_get('vertices',fs.ravel())
  x=coord(me);u,v,w=x[fs].transpose(1,0,2)
  aa=np.linalg.norm(np.cross(v-u,w-u),axis=1)
  return int((aa<1.e-12).sum())
 def clean_mesh(mesh,dist=4.e-6):
  bm=bmesh.new();bm.from_mesh(mesh);bm.normal_update()
  bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=dist)
  bmesh.ops.dissolve_degenerate(bm,dist=dist,edges=list(bm.edges))
  # On a flat stock face remove obsolete internal Boolean subdivisions first.
  bmesh.ops.dissolve_limit(bm,angle_limit=.00038,verts=list(bm.verts),edges=list(bm.edges),use_dissolve_boundaries=False,delimit={'MATERIAL','UV','SHARP'})
  if len(bm.faces)<5000:
   bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3],quad_method='BEAUTY',ngon_method='BEAUTY')
   bmesh.ops.beautify_fill(bm,faces=list(bm.faces),edges=[e for e in bm.edges if e.is_contiguous and e.calc_face_angle()<.0005 and e.smooth],use_restrict_tag=False,method='AREA')
  bm.normal_update()
  good=all(e.is_manifold and e.is_contiguous for e in bm.edges)and bm.calc_volume(signed=True)>0
  if good:bm.to_mesh(mesh);mesh.update()
  bm.free()
  return good
 flat=('Stop base','Dial rim','Q  ·  slotted gasket','Q  ·  globe rail','BD  ·  dial bearer','BD  ·  transverse support','EC  ·  carrier angle','Cross angle.001','LM • laminate','C1  ·  detent','C2  ·  detent','C3  ·  detent','PA  ·  relieved bearing cover','P2  ·  drilled sideplate','Face casting','F  ·  front fascia','F  ·  direction','K6  ·  ivory key','PC  ·  perforated transmission lid','N  ·  saddle','Cheek • milled sector','Ring • integral mounting lugs','P0  ·  drilled sideplate','P1  ·  drilled sideplate','PC  ·  counter bearing frame','V0  ·  timing arm','H  ·  stamp','H  ·  anchor nut','FR  ·  pillar plate','S  ·  lower bearing plate')
 to_fix=('Q  ·  slotted end','RS  ·  slotted flat head','RS  ·  terminal carrier','F  ·  pressure bezel','Selector boss','Arbor.008','Legend disc','G • cross drilled collar','M  ·  slotted screw')
 from index_relief import relieved
 pin_raw=profile(b.objects['Carry pinion 18T'].data)[0]
 seen={};count=Counter();more=[]
 for ob in list(bpy.context.scene.objects):
  if ob.type!='MESH':continue
  bevel=next((m for m in ob.modifiers if m.type=='BEVEL'),None)
  if not (ob.get('z_teeth') or ob.name.startswith(flat+to_fix) or ' ·  ratchet ' in ob.name):continue
  if bevel and sorted(md.type for md in ob.modifiers)!=['BEVEL','WEIGHTED_NORMAL']:continue
  if not bevel and not ob.name.startswith(to_fix):continue
  key=(ob.data,bevel.width if bevel else 0.)
  if key not in seen:
   new=None;orig=ob.data
   info=profile(orig) if bevel else None
   if info and 'Drive segment' in ob.name:
    sector,zs=info
    fixed=relieved(sector,pin_raw)
    print('INDEX DRESS',ob.name,'area removed',sector.area-fixed.area,flush=True)
    info=fixed,zs
   if info and ob.name=='RW • 60 teeth':
    # Only the day's four punched windows are visible in E06/M19. Reuse the
    # measured duty surfaces, arbor and original zero. Do not transfer to the orbit wheel.
    from shapely.geometry import Point
    pp,zs=info
    before=np.asarray(pp.exterior.coords)
    newp=Polygon(pp.exterior,[min(pp.interiors,key=lambda w:Polygon(w).centroid.distance(Point(0.,0.)))])
    p0=Point(0.,0.)
    zone=(p0.buffer(7.581,quad_segs=66)-p0.buffer(3.777,quad_segs=45))&Polygon([(1.293,1.293),(11.,1.293),(11.,11.),(1.293,11.)])
    zone=zone.buffer(-.987,quad_segs=9).buffer(.987,quad_segs=12).simplify(.003)
    for j0 in range(4):newp-=rot(zone,(j0+.59)*pi/2)
    newp=orient(newp,1)
    assert len(newp.interiors)==5 and len(before)==len(newp.exterior.coords)
    assert Polygon(pp.exterior).equals(Polygon(newp.exterior))
    info=newp,zs
    attr(ob,'日转电磁铁 60 齿棘轮。四个圆角扇形窗口，外圈保留推爪和止回爪的工作齿面。','M19, E06 | 60T & red wheel, H • faces','A/B/H | 齿数与外形可见，齿面按功能重建')
    ob['Punches']=4
    print('RED WHEEL WEB mm2',pp.area,newp.area,flush=True)
   if info:new=bevel_plate(orig,*info,bevel.width)
   if new:count['chamfered']+=1
   else:count['retain']+=1
   seen[key]=new
  if (ne:=seen[key]):
   ob.modifiers.clear();ob.data=ne;ob['Face_break_mm']=ne['Land_mm'];count['improved']+=1
  else:more.append(ob)
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 fixes={}
 for ob in more:
  key=(ob.data,tuple((m.type,getattr(m,'width',0.)) for m in ob.modifiers))
  if key in fixes:continue
  ev=ob.evaluated_get(dg)
  if not bad(ev.data):fixes[key]=None;continue
  me=b.meshes.new_from_object(ev)
  for d in [4.e-6,3.e-5,.00019,.0008]:
   if clean_mesh(me,d) and not bad(me):break
  else:
   print('FACE-CHECK',ob.name,bad(me),flush=True);b.meshes.remove(me);me=None
  fixes[key]=me
 for ob in more:
  key=(ob.data,tuple((m.type,getattr(m,'width',0.)) for m in ob.modifiers))
  if (ne:=fixes[key]):
   ob.modifiers.clear();ob.data=ne;count['refaced']+=1
 print('EDGES',dict(count),flush=True)
dress_edges()
