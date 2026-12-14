"""Parametric construction toolkit • own ИНК-2С, globe and landing project routines."""
from shapely.geometry import Polygon,Point,box,LineString
from shapely.geometry.polygon import orient
from shapely.affinity import rotate
import mapbox_earcut as ear
from shapely.ops import unary_union
T=tau;D=pi/180;X=(1,0,0);Y=(0,1,0);Z=(0,0,1);N=(0,0,0);I=Q();RX=Q(Y,pi/2);RY=Q(X,-pi/2);INV=Q(X,pi)
store={};meshes={};catalog={};cs={};joints=[];links=[];wheels=[]
def rz(a):return Q(Z,a)
def at(pos,q,z):return V(pos)+q@V((0,0,z))
def section(name,ref,role,parent=None):
 global C,R,F,P
 if name not in cs:
  c=b.collections.new(name);cs[name]=c;sc.collection.children.link(c)
 C=cs[name];R=ref;F=role;P=parent
def obj(name,me=None,pos=N,par=None,q=I,ma=None):
 ob=b.objects.new(name,me);C.objects.link(ob);ob.parent=par if par!=None else P
 ob.location=pos;ob.rotation_mode='QUATERNION';ob.rotation_quaternion=q
 if ma and not len(me.materials):me.materials.append(ma)
 if me is None:ob.empty_display_type='PLAIN_AXES';ob.empty_display_size=2
 ob['Ref']=R;ob['Function']=F;ob['Stage']=C.name
 catalog[ob]=(R,F,C.name)
 return ob
def group(name,pos=N,pa=None,q=I):return obj(name,None,pos,pa,q)
def data(tag,vs,fs,smooth=(),uv=None):
 me=b.meshes.new(tag);me.from_pydata(vs,[],fs);me.update()
 if smooth==True:me.polygons.foreach_set('use_smooth',np.ones(len(fs),dtype=bool))
 elif len(smooth):me.polygons.foreach_set('use_smooth',np.array(smooth,dtype=bool))
 if uv is not None:
  u=me.uv_layers.new();u.data.foreach_set('uv',np.asarray(uv,np.float32).reshape(-1))
 return me
def solid(name,key,make,ma,pos,pa,q,be=0):
 key=(key,ma.name)
 if key not in meshes:
  me=make();meshes[key]=me
 ob=obj(name,meshes[key],pos,pa,q,ma)
 if be:
  mod=ob.modifiers.new('Edge radius','BEVEL');mod.width=be;mod.segments=3 if be>.19 else 2;mod.limit_method='ANGLE';mod.angle_limit=.5;mod.harden_normals=True
  mod=ob.modifiers.new('Machined normals','WEIGHTED_NORMAL');mod.keep_sharp=True
 return ob
def lathe(name,prof,ma,pos=N,pa=None,q=I,n=64,smooth=True,uv=False,closed=True):
 def make():
  vs=[];fs=[];sf=[];tex=[];z0=min(z for r,z in prof);z1=max(z for r,z in prof)
  rows=[]
  for r,z in prof:
   if r<1e-6:
    rows.append([len(vs)]*n);vs.append((0,0,z))
   else:
    rows.append(list(range(len(vs),len(vs)+n)));vs.extend([(r*cos(T*i/n),r*sin(T*i/n),z) for i in range(n)])
  for j in range(len(prof) if closed else len(prof)-1):
   k=(j+1)%len(prof)
   for i in range(n):
    l=(i+1)%n;face=[];uvs=[]
    for a,h,t in [(j,i,i),(j,l,i+1),(k,l,i+1),(k,i,i)]:
     if rows[a][h] not in face:
      face.append(rows[a][h])
      if uv:uvs.append((t/n, (prof[a][1]-z0)/(z1-z0) if uv==True else uv[a]))
    if len(face)<3:continue
    fs.append(face);sf.append(smooth and abs(prof[k][1]-prof[j][1])>1e-7)
    if uv:tex.extend(uvs)
  return data(name,vs,fs,sf,tex if uv else None)
 return solid(name,('rot',tuple(prof),n,smooth,bool(uv),closed),make,ma,pos,pa,q)
def ring(name,r,h,ma,pos=N,pa=None,q=I,ri=0,be=.12,n=48):
 z=h/2;a=min(be,h*.35,(r-ri)*.38)
 pp=[(ri,-z),(r,-z),(r,z),(ri,z)] if not a else [(ri,-z),(r-a,-z),(r,-z+a),(r,z-a),(r-a,z),(ri,z)]
 return lathe(name,pp,ma,pos,pa,q,n,n>10)
def disk(x,y,r,n=48):return Point(x,y).buffer(r,quad_segs=n//4)
def rect(w,h,r=.01,x=0,y=0):
 a=w/2;b=h/2;r=min(a-.00001,b-.00001,r)
 return box(x-a+r,y-b+r,x+a-r,y+b-r).buffer(r,quad_segs=8) if r>0 else box(x-a,y-b,x+a,y+b)
def plate(name,poly,th,ma,pos=N,pa=None,q=I,be=.08,tag=None):
 def make():
  vs=[];fs=[];sm=[]
  for piece in getattr(poly,'geoms',[poly]):
   if piece.area<.00001:continue
   piece=orient(piece,1);pts=[];end=[]
   for loop in [piece.exterior,*piece.interiors]:pts+=list(loop.coords)[:-1];end.append(len(pts))
   tri=ear.triangulate_float64(np.array(pts),np.array(end,dtype='uint32')).reshape(-1,3).tolist()
   j=len(vs);n=len(pts);vs+=[(x,y,z) for z in [-th/2,th/2] for x,y in pts]
   for h in tri:
    fs+=[tuple(i+j for i in reversed(h)),tuple(i+j+n for i in h)];sm+=[False,False]
   for a,k in zip([0]+end,end):
    for i in range(a,k):
     l=i+1 if i+1<k else a
     fs.append((i+j,l+j,l+j+n,i+j+n));sm.append(False)
  return data(name,vs,fs,sm)
 return solid(name,('extrude',tag if tag else poly.wkb,th),make,ma,pos,pa,q,be)
def block(name,size,ma,pos=N,pa=None,q=I,be=.16):
 w,h,z=size
 return plate(name,rect(w,h,0),z,ma,pos,pa,q,min(be,.3*min(size)),('box',w,h))
def cord(name,pts,r,ma,pa=None,soft=True):
 me=b.curves.new(name,'CURVE');me.dimensions='3D';me.bevel_depth=r;me.bevel_resolution=2;me.resolution_u=10;me.use_fill_caps=True
 sp=me.splines.new('BEZIER' if soft else 'POLY')
 if soft:
  sp.bezier_points.add(len(pts)-1)
  for p,c in zip(sp.bezier_points,pts):p.co=c;p.handle_left_type=p.handle_right_type='AUTO'
 else:
  sp.points.add(len(pts)-1)
  for p,c in zip(sp.points,pts):p.co=(*c,1)
 return obj(name,me,N,pa,I,ma)
def teeth(n,m,d=0):
 r=n*m*.5;alpha=(22.5 if n in (15,75,90) else 20)*D
 base=r*cos(alpha);root=r-1.25*m;tip=r+m;pitch=r
 def inv(v):
  a=acos(min(1,base/v));return tan(a)-a
 if d:
  L=r/sin(d);base=asin(sin(d)*cos(alpha));pitch=d
  tip=d+atan(m/L);root=d-atan(1.25*m/L)
  def inv(v):return acos(min(1,cos(v)/cos(base)))/sin(base)-acos(min(1,tan(base)/tan(v)))
 def flank(v):return (pi*.5-(.059 if d else .039))/n+inv(pitch)-inv(v)
 lo=max(root,base);rr=[lo+(tip-lo)*(i/6)**1.4 for i in range(7)]
 a=[(-pi/n,root)]
 if root<base:a.append((-flank(base)-.044/n,root))
 a+=[(-flank(v),v) for v in rr]
 a=a+[(0,tip)]+[(-x,y) for x,y in a[:0:-1]]
 return [(x+i*T/n,y) for i in range(n) for x,y in a]
def bevel(pa,n,L,delta,bore,ma,phase=0,tag='Miter',h=None):
 m=2*L*sin(delta)/n;lo=L-h if h else L*.73
 def make():
  vs=[];fs=[];flank=teeth(n,m,delta)
  for t,d in flank:
   row=[]
   for l in [lo,L]:
    a=asin(bore/l);row.append([(l*sin(u)*cos(t),l*sin(u)*sin(t),l*cos(u)) for u in [a+(d-a)*i/4 for i in range(5)]])
   vs+=row[0]+row[1][::-1]
  for i in range(len(flank)):
   for k in range(10):
    a=i*10;b=(i+1)%len(flank)*10;j=(k+1)%10
    fs.append((a+k,b+k,b+j,a+j))
  return data(tag,vs,fs)
 o=solid(tag+' • %dT'%n,('bev',n,L,delta,bore,h),make,ma,N,pa,rz(phase));o['z_teeth']=n;o['module_mm']=m;o['pitch_mm']=n*m;o['cone_half_deg']=degrees(delta);o['axis_bore_mm']=2*bore;wheels.append(o)
 return o
def turn(name,prof,ma,par,pt=N,q=I,n=80):
 return lathe(name,prof,ma,pt,par,q,n)
def tube(name,r,ri,z1,z2,ma,par,xy=(0,0),q=I,be=.06,n=72):
 return ring(name,r,z2-z1,ma,V((xy[0],xy[1],0))+q@V((0,0,(z2+z1)/2)),par,q,ri,be,n)
def rot(pl,a):return rotate(pl,a,origin=(0,0),use_radians=True)
def xy(r,a):return (r*cos(a),r*sin(a))
def slot(p,q,r):return LineString([p,q]).buffer(r,quad_segs=12)
def clean(p,r=.1):return p.buffer(r,quad_segs=6).buffer(-r,quad_segs=6).simplify(.005)
def plank(key,poly,t,ma,pos,par,q=I,be=.075):
 assert poly.geom_type=='Polygon' and poly.is_valid,key
 return plate(key,orient(poly,1),t,ma,pos,par,q,be)
def window(x0,x1,y0,y1,r):
 return Polygon([(x0,-y0),(x1,-y1),(x1,y1),(x0,y0)]).buffer(r,quad_segs=9)
def fasten(title,origin,par,depth,sz=1,q=I,mat=steel,low=False,thread=0):
 # Separation between head, washer and parent represents the tolerance of the visual model.
 # Diameter and pitch nominal. Threads only on male fasteners, receiver uses its envelope.
 u=group(title,origin,par,q@rz(random.random()*pi))
 R=sz
 tube('Washer • spring steel',2.26 if low else 1.52*R,.74*R,.012,.157*R,iron,u,be=.025,n=48)
 prof=[(0,.175),(.72,.175),(1.25,.175),(1.325,.245),(1.325,.756),(1.29,.843),(1.18,.917),(1.04,.94),(0,.94)]
 if low:prof=[(0,.175),(.84,.175),(1.48,.175),(1.525,.207),(1.525,.422),(1.477,.472),(1.375,.50),(0,.50)]
 key=('head',sz,mat.name,low)
 if key not in meshes:
  h=turn('Slotted cap',[(x*R,y*R) for x,y in prof],mat,u)
  tool=block('Mill tool',(3.5*R,.387*R,.91*R),steel,(0,0,(.765 if low else 1.0)*R),u,be=0)
  mod=h.modifiers.new('Driver kerf','BOOLEAN');mod.operation='DIFFERENCE';mod.object=tool;mod.solver='EXACT'
  bpy.context.view_layer.update()
  me=bpy.data.meshes.new_from_object(h.evaluated_get(bpy.context.evaluated_depsgraph_get()))
  h.modifiers.remove(mod);h.data=me;meshes[key]=me
  catalog.pop(tool);b.objects.remove(tool,do_unlink=True)
 else:h=obj('Slotted cap',meshes[key],N,u,I,mat)
 md=h.modifiers.new('Milled edge','BEVEL');md.width=.018*R;md.segments=2;md.limit_method='ANGLE';md.angle_limit=.6;md.harden_normals=True
 md=h.modifiers.new('Cap shading','WEIGHTED_NORMAL');md.keep_sharp=True
 def threaded():
  start=-depth;end=.165*R;pitch=.30*R
  nt=end if not thread else min(end,start+thread)
  nv=32;nr=1+int((nt-start)*9/pitch);vs=[];fs=[]
  zrow=[start+(nt-start)*j/nr for j in range(nr+1)]
  if nt<end:
   assert nt<end-.35*R
   zrow.extend([nt+.16*R,end]);nr+=2
  for j,z in enumerate(zrow):
   for i in range(nv):
    a=i*T/nv
    zeta=((z-start)/pitch-i/nv)%1.
    t=min(1,max(0,1.19-2.55*abs(zeta-.5)))
    amp=max(0,min(1,(z-start)/(.22*R),(-z/R-.30)/.35))
    if thread:amp=min(amp,max(0,(nt-z)/(.27*R)))
    r=R*(.56+.12*amp*t-.052*max(0,1-(z-start)/(.09*R))) if z<=nt else .648*R
    vs.append((r*cos(a),r*sin(a),z))
    if j:
     a1=(j-1)*nv+i;a2=(j-1)*nv+(i+1)%nv;fs.append((a1,a2,a2+nv,a1+nv))
  fs.extend([tuple(reversed(range(nv))),tuple(range(nv*nr,nv*(nr+1)))])
  return data('Thread • turned root',vs,fs,[True]*(nr*nv)+[False,False])
 solid('Stud • helical',('stud',sz,depth,thread),threaded,steel,N,u,I)
 return u
def dep(o,path,idx,expr,**vars):
 f=o.driver_add(path,idx) if idx!=-1 else o.driver_add(path)
 # Strip the default two-key identity mapping; its near-key snapping loses sub-100 microradian motions.
 f.keyframe_points.clear()
 d=f.driver;d.type='SCRIPTED'
 for name,(obj0,p0) in vars.items():
  v=d.variables.new();v.type='SINGLE_PROP';v.name=name;v.targets[0].id=obj0;v.targets[0].data_path=p0
 assert len(expr)<255;d.expression=expr
 return f
def colour(n,col,metal=0.1,rough=.4):
 m=b.materials.new(n);m.use_nodes=True;m.diffuse_color=(*col,1)
 sh=m.node_tree.nodes.get('Principled BSDF');sh.inputs[0].default_value=(*col,1)
 sh.inputs['Roughness'].default_value=rough;sh.inputs['Metallic'].default_value=metal
 return m
def write(txt,pos,h,ma,pa,q=I,ratio=1):
 me=b.curves.new(txt,'FONT');me.body=txt;me.font=b.fonts['Liberation Sans Bold'];me.align_x='CENTER';me.align_y='CENTER';me.size=h*1.37;me.extrude=.006;me.resolution_u=7
 o=obj('A · '+txt,me,pos,pa,q,ma);o.scale.x=ratio;return o
