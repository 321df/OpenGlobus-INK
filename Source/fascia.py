"""Sight head, pressure ring and index. The shallow D cheeks follow the globe clearance."""
sref='M00 M04 M07 O01 | B/H • analytic curvature and pressure fitting'
tagblock('93B  •  SIGHT   /   ACRYLIC',sref,'透明弧罩、压圈、裁光片和刻线。依据照片中的单圆十字线及两侧直边。',panel)
pp0=(-46.,-4.)
viewframe=group('F  ·  sight glass',(*pp0,0),panel)
remove(*[o for o in panel.children if o.name.startswith(('Datum','Graticule','Graduation','Outer index','Gasket','Recess'))])
remove('PMMA dome','Machined sight bezel')
remove(*[o for o in panel.children if o.name.startswith('M • slot')])
def lightglass():
 ma=b.materials.new('A • Cast PMMA | 1.491');ma.use_nodes=True;ma.diffuse_color=(.79,.9,.96,.069)
 nt=ma.node_tree;nn=nt.nodes;nn.clear()
 output=nn.new('ShaderNodeOutputMaterial');output.location=(543,13)
 mx=nn.new('ShaderNodeMixShader');mx.location=(284,0)
 comp=nn.new('ShaderNodeBsdfGlass');comp.location=(-28,-233)
 comp.inputs['Color'].default_value=(.996,.999,1.,1);comp.inputs['IOR'].default_value=1.491;comp.inputs['Roughness'].default_value=.036
 bg=nn.new('ShaderNodeBsdfTransparent');bg.location=(0,-6)
 ray=nn.new('ShaderNodeLightPath');ray.location=(-444,211)
 md=nn.new('ShaderNodeMath');md.operation='COMPARE';md.inputs[1].default_value=0;md.inputs[2].default_value=.5;md.location=(-150,200)
 nt.links.new(ray.outputs['Is Shadow Ray'],md.inputs[0]);nt.links.new(md.outputs[0],mx.inputs[0]);nt.links.new(bg.outputs[0],mx.inputs[1]);nt.links.new(comp.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],output.inputs[0])
 return ma
clearPM=lightglass()
dome0=group('F  ·  dome assembly',(0,0,-40),viewframe)
def arc(R,chord,n):
 a=acos(chord/R)
 return [(R*sin(a*i/n),R*cos(a*i/n)) for i in range(n+1)]
# Lathe traverses from the inner pole outwards, across the annular seat and back up the outer face.
sight=turn('F  ·  PMMA dome',arc(72.935,44.2,98)+arc(73.8,44.2,98)[::-1],clearPM,dome0,n=288)
edge_mark(sight.data,.51)
sight['wall_mm']=.865;sight.visible_shadow=False;sight.display_type='WIRE'
# Metal stop, black elastomer and thin anodised D masks. The masks cover the otherwise visible ends of the shafts.
turn('F  ·  gasket',[(57.849,3.88),(59.39,3.88),(59.489,3.959),(59.489,4.116),(59.354,4.174),(57.866,4.174)],blueblack,viewframe,n=224)
turn('F  ·  clamp seat',[(57.82,2.552),(59.42,2.552),(59.634,2.749),(59.634,3.764),(59.526,3.853),(57.817,3.853)],alu,viewframe,n=224)
def curved_leaf(name,vs,faces,ma,pa,r0,r1):
 xx=[];fs=[];n=len(vs)
 for r in [r0,r1]:xx.extend([(x,y,sqrt(r*r-x*x-y*y)) for x,y in vs])
 edges={}
 for f in faces:
  fs.append(tuple(reversed(f)))
  fs.append(tuple(q+n for q in f))
  for x0,y0 in zip(f,f[1:]+f[:1]):
   if (y0,x0) in edges:del edges[(y0,x0)]
   else:edges[(x0,y0)]=True
 for x0,y0 in edges:fs.append((x0,y0,y0+n,x0+n))
 o0=obj(name,data(name,xx,fs,True),N,pa,I,ma);edge_mark(o0.data,.42);return o0
def dmask():
 # From the straight stop at x=42.75 mm to the circular rim; taper both terminal vertices exactly.
 r=57.782;h=42.75;u=acos(h/r)
 vv=[];ff=[];nu=144;nv=19
 for i in range(nu+1):
  th=u*(2*i/nu-1);x=h/cos(th)
  idx=[]
  for j in range(nv+1):
   if j==0 or i not in (0,nu):
    idx.append(len(vv));vv.append(xy(x+(r-x)*j/nv,th))
   else:idx.append(idx[-1])
  if i:
   for k in range(nv):
    ff.append(tuple(dict.fromkeys((prev[k],prev[k+1],idx[k+1],idx[k]))))
  prev=idx
 lp=curved_leaf('F  ·  field stop R',vv,ff,paint,dome0,71.943,72.403)
 dup(lp,'F  ·  field stop L',N,dome0,rz(pi))
dmask()
# M00: only one round reticle, the horizontal and vertical strokes terminate inside it.
rmark=73.852
def sag(x,y=0):return sqrt(rmark*rmark-x*x-y*y)
markring=turn('F  ·  reticle circle',[(14.445,sag(14.445)-.012),(14.699,sag(14.699)-.012),(14.699,sag(14.699)+.012),(14.445,sag(14.445)+.012)],ink,dome0,n=256)
for j,(aa,bb) in enumerate([(-14.433,14.433),(.108,14.431),(-14.431,-.108)]):
 vv=[];ff=[]
 for t in np.linspace(aa,bb,105):
  m=len(vv);vv.extend([(t,-.101),(t,.101)])
  if m:ff.append((m-2,m,m+1,m-1))
 gr=curved_leaf('F  ·  reticle '+str(j),vv,ff,ink,dome0,73.838,73.865)
 if j:gr.rotation_quaternion=rz(pi/2)
# Top reading index on the painted rim.
block('F  ·  north index',(.467,2.34,.05),ink,(0,60.09,7.935),viewframe,be=.015)
tagblock('93C  •  SIGHT   /   RETAINER',sref,'八处螺钉与沉台。沉孔、面板通孔从相同基准生成。',panel)
from turned_bezel import surface as rim_shell
fastxy=[xy(69.85,pi/8+i*pi/4) for i in range(8)]
rim0=obj('F  ·  pressure bezel',data('F  ·  pressure bezel',*rim_shell(fastxy)),N,viewframe,I,paint)
attr(rim0,'压住有机玻璃和密封圈。经度、纬度和明暗窗侧各有一个铣平面。','M00 O16 | picked fastener circle, H section','B | 螺钉位置与平面。H | 沉孔、台阶的深度与轮廓。')
def bore_xy(o0,pts,r0,a,b0,pa,n=48):
 shape=unary_union([disk(x,y,r0,n) for x,y in pts])
 machine(o0,plate('Drill jig',shape,b0-a,steel,(0,0,(a+b0)*.5),pa,I,be=0))
bore_xy(O['Face casting'],fastxy,.94,-6.,1.,viewframe,48)
edge_mark(rim0.data,.46)
for p0 in fastxy:tapping((*p0,2.036),viewframe,6.062,1.291)
tagblock('93D  •  WINDOWS   /   SCALES',sref,'七处前窗及齐平内台阶、薄挡边。经度、纬度和明暗刻度各有游标基线。',panel)
for o0 in selectprefix('Mounting eye'):o0.location.z+=.029
O['Seam'].location.z=-5.223;O['Seam'].scale.z=.899
for j,(rw,rh) in enumerate([(35.2,6.5),(7.9,32.7),(34.7,5.1),(19.7,5.7),(18.2,5.7),(14.2,5.7),(13.7,6.7)]):
 ext='' if j==0 else '.%03d'%j
 window0=O['Window rebate'+ext];glass0=O['Flat PMMA'+ext]
 x,y=window0.location.xy;ma=glass0.data.materials[0]
 # Casting permits a 0.05 mm gap. Rebate and glass use the same corner radii.
 hi=rect(rw*2-.121,rh*2-.121,1.126);inside=rect(rw*2-1.356,rh*2-1.356,.656)
 shape=hi-inside;tint=window0.data.materials[0]
 remove(window0,glass0)
 pocket=group('F  ·  port %02d'%(j+1),(x,y,0),panel)
 plank('F  ·  scale lining',shape,4.951,tint,(0,0,-2.386),pocket,be=.057)
 frame0=rect(rw*2-1.433,rh*2-1.433,.617)
 plank('F  ·  edge seal',frame0-rect(rw*2-2.179,rh*2-2.179,.426),.202,iron,(0,0,-.829),pocket,be=.046)
 g=plank('F  ·  flat glazing',frame0,.401,ma,(0,0,-.501),pocket,be=.064)
 if j<3:
  o0=O['Hairline'+ext];o0.location.z=-.154;o0.scale.z=.923
  if j==1:o0.location.x-=.249
  else:o0.location.y-=.257
# M00 comma between the third and fourth white rollers; M02's 012.3 confirms the scale.
tagblock('93E  •  WINDOWS   /   ВИТКИ','M00 M02 | A • tenths scale, B • printed comma','圈数窗小数逗号。右起第一位为 0.1 圈。',panel)
dcomm=Polygon([(-.362,.637),(-.29,.831),(.296,.831),(.396,.531),(.354,-.195),(.139,-.511),(-.43,-.922),(-.553,-.616),(-.21,-.347),(-.169,-.02),(-.372,.025)])
dc=plank('F  ·  decimal comma ВИТКИ',dcomm,.032,ivory,(95.802,-35.108,-.744),panel,be=.005)
attr(dc,grade='A | M00 004,8；M02 012.3。B | 数字窗后逗号的位置、线宽及附着面。')
