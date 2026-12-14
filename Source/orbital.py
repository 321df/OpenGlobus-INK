"""The photos constrain the inputs and geometry at the globe rim; the interior is a functional hypothesis."""
gsec='M02 M04 M17 | H • rim-to-pole reduction unobserved'
remove('G • radial • 28T','G • polar • 28T')
tagblock('11A  •  POLAR   /   FINAL PAIR',gsec,'将外套相对赤道框的转角反向减半。与 D9 等端轮线性平均相容。',eq)
radbevel=bevel(rad,20,14.,atan(.5),1.342,brass,0,'G · radial')
polbevel=bevel(pole,40,14.,atan(2),1.813,nickel,pi/40,'G · polar')
for ob in (radbevel,polbevel):
 ob['Evidence']='H | 20:40 • 未见原件内部'
 ob['Formula']='P = (G - outer)/2'
for nm in ('R • flared saddle -1','R • flared saddle 1'):
 o0=O[nm];o0.data=o0.data.copy()
 # Relief on inside of large swept triangle. Edge-to-edge chord error would otherwise scrape a meridian.
 for vt in o0.data.vertices:
  le=vt.co.length
  if le<64.29 and vt.co.y>18:
   f=min(1,(vt.co.y-18.)/9)
   vt.co*=1+.205*f*(64.29-le)/(.20*le)
 # Remove a redundant vertex between two faces that would triangulate to the
 # same sliver with opposite normals. The source n-gons themselves are closed.
 o0.data.update();o0.data.calc_loop_triangles()
 tb={}
 scrap=set()
 for tr0 in o0.data.loop_triangles:
  key0=tuple(sorted(tr0.vertices))
  if key0 in tb:scrap.update(key0)
  tb[key0]=tr0.index
 if scrap:
  bm=bmesh.new();bm.from_mesh(o0.data);bm.verts.ensure_lookup_table()
  take0=[bm.verts[j]for j in scrap if len(bm.verts[j].link_edges)==2]
  assert take0
  bmesh.ops.dissolve_verts(bm,verts=take0,use_face_split=False,use_boundary_tear=False)
  bm.normal_update();bm.to_mesh(o0.data);bm.free();o0.data.update()
attr(fr,'水平内轴驱动赤道框。套轴绝对转角另取自 D8。')
attr(rr[0],'套轴在随动框中以外轴减内轴的转角驱动球面三轮。','M17 M04 | H')
attr(pole,'南北半球绕极轴同转。缩放由球心的一对锥轮实现。',gsec,'H | 运动等效')
# Two close-fitting, independently selectable paper and drawn-metal skins. No polar stacking of 12 cylinders.
remove(*[o for o in O if o.name.startswith('Paper gore seam')])
tagblock('12A  •  GORES   /   PAPER', 'M00 M04 O05 | B','独立纸瓣外层、内侧铝半壳及十二条窄接缝。纬度映射沿用原贴图。',groot)
def edge_mark(me,w):
 bm=bmesh.new();bm.from_mesh(me)
 for e0 in bm.edges:
  if e0.is_manifold and e0.calc_face_angle(0)>w:e0.smooth=False
 bm.to_mesh(me);bm.free();me.update()
for side0 in (-1,1):
 pa=O['Gores '+str(side0)]
 surf=next(o for o in pa.children if o.name.startswith('Lithographed shell'))
 alloy=next(o for o in pa.children if o.name.startswith('Spun hemisphere'))
 for old0,ri0,ro0 in [(surf,63.419,63.50),(alloy,62.96,63.392)]:
  c0=asin(1.641/ri0);aa=[c0+(pi*.5-c0)*i/96 for i in range(97)]
  if side0<0:aa=[-t for t in aa[::-1]]
  seq=[(ro0,t) for t in aa]+[(ri0,t) for t in aa[::-1]]
  pr=[(r*cos(t),r*sin(t)) for r,t in seq]
  ob0=lathe('G · formed shell',pr,old0.data.materials[0],N,pa,n=336,uv=[.5+t/pi for r,t in seq] if old0==surf else None)
  edge_mark(ob0.data,.7);replace(old0,ob0)
  old0['wall_mm']=ro0-ri0
 # Extremely fine seam ribbons on top of the lithography; stop short of the polar cap.
 aa=[side0*(asin(1.664/63.5)+(1.538-asin(1.664/63.5))*j/140) for j in range(141)]
 if side0<0:aa.reverse()
 vs=[];fs=[];ns=4
 for t in aa:
  rim=63.5*cos(t)
  for x0,y0 in [(-.018,.011),(.018,.011),(.018,.021),(-.018,.021)]:
   a=x0/rim;r=63.5+y0
   vs.append((r*cos(t)*cos(a),r*cos(t)*sin(a),r*sin(t)))
 for i in range(len(aa)-1):
  for j in range(ns):
   u=i*ns+j;v=i*ns+(j+1)%ns
   fs.append((u,u+ns,v+ns,v))
 j=(len(aa)-1)*ns
 fs.extend([(0,1,2,3),(j+3,j+2,j+1,j)])
 me=data('G · seam',vs,fs)
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
 bm.to_mesh(me);bm.free()
 for k in range(12):obj('G · gore edge',me,N,pa,rz(T*k/12),dural)
