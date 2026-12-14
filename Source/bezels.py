"""Face casting and recessed scale wells. The hole pattern is inherited from the
assembled instrument and the lugs are re-drilled using a multiview overlay. O16, O24, M00 and rear O25 show rounded eye bosses and
pale reflective scale sockets. Wall profiles and hidden lips are hypotheses."""
def eye_fits():
 from shapely.ops import polygonize
 import math
 tagblock('93F  •  FRAME   /   MOUNTING EYES','M00 O16 O24 O25 | B/H • proportions and forming process','四角安装耳、沉口和背面的翻边。孔位按装配基准，截面推定。',panel)
 casting=O['Face casting']
 pts=[tuple(v.co)for v in casting.data.vertices]
 assert len({round(p[2],4)for p in pts})==2
 # Extract every through aperture from the top edges of the side walls.
 lines=[]
 for f in casting.data.polygons:
  z=[pts[j][2]for j in f.vertices]
  if min(z)>0 or max(z)<0:continue
  for i,k in f.edge_keys:
   a,c=pts[i],pts[k]
   if min(a[2],c[2])>0:lines.append(LineString([a[:2],c[:2]]))
 cells=sorted(polygonize(lines),key=lambda p:-p.area)
 holes=[Polygon(r)for r in cells[0].interiors]
 assert len(holes)>22,(len(cells),len(holes))
 # The continuous upper arris runs in front of the grey eye flanges in M00.
 # O16 shows a second lip and the gold-coloured mounting rail. The split
 # through this 5 mm envelope and the rolled cross section are design choices.
 holes=[p for p in holes if abs(p.centroid.y)<89.]
 from shapely.affinity import translate
 ports=[j for j,a in enumerate(holes) if min(hypot(a.centroid.x-b,a.centroid.y+62.)for b in (91.,123.))<.27]
 assert len(ports)==2,ports
 for j in ports:holes[j]=translate(holes[j],yoff=-5.08)
 thin=rect(278.375,175.21,4.887)
 front=Polygon(thin.exterior,[p.exterior for p in holes])
 assert front.is_valid
 fp=plank('F  ·  front fascia',front,1.739,paint,(0.,0.,-.8695),panel,be=.159)
 attr(fp,'面板最外层，承载俄文标记与观察窗。四只安装耳留在背层。','M00 O16 | B/H','B | 照片可见安装耳前的连续横边。H | 分层、材料与板厚。')
 outer=rect(279.4,177.8,5.844)
 for sx in (-1,1):
  for sy in (-1,1):
   x0=103.25*sx;y0=96.75*sy
   holes.append(disk(x0,y0,3.179,84))
   lug=disk(x0,y0,5.755,120).union(rect(24.85,2.567,1.214,x0,sy*87.467)).convex_hull
   outer|=lug
 outer=outer.buffer(3.168,quad_segs=20).buffer(-3.168,quad_segs=18).simplify(.00083)
 plate0=Polygon(outer.exterior,[p.exterior for p in holes])
 assert plate0.is_valid
 casting.location.z=-3.3925
 shell0=plank('Frame tool',plate0,3.215,paint,casting.location,panel,be=0)
 casting.data=shell0.data;remove(shell0)
 casting['Evidence']='B | M00、O24 圆角耳、窗孔和紧固件布局。H | 内壁尺寸及加工。'
 print('FASCIA apertures',len(holes),round(plate0.area,4),flush=True)
 for eye in list(selectprefix('Mounting eye')):
  x0=math.copysign(103.25,eye.location.x);y0=math.copysign(96.75,eye.location.y)
  # Polished entry, plain sleeve through the panel, then rolled flared lip against the reverse.
  form=[(2.408,-5.12),(2.605,-5.339),(2.928,-5.381),(3.84,-5.381),(4.072,-5.228),(4.097,-5.066),(3.18,-5.039),(3.068,-5.032),(3.068,.021),(3.183,.037),(4.336,.037),(4.514,.11),(4.58,.252),(4.535,.379),(4.32,.476),(3.933,.525),(3.424,.492),(3.157,.398),(2.963,.195),(2.611,-.22),(2.408,-.332)]
  form=[(u,v-(1.744 if v>-1 else 0))for u,v in form]
  new=turn('F  ·  rolled mounting eye',form,alu,panel,(x0,y0,0),n=112)
  edge_mark(new.data,.46)
  attr(new,grade='B | M00 正面的金属亮边，O16 的圆孔。H | 套管翻口及材料。')
  remove(eye)
eye_fits()
def signal_wells():
 tagblock('93G  •  WINDOWS   /   SCALE HOODS','M00 M07 O16 O24 | B/H • inner flange and edge depths','观察窗的金属衬壁，隔开斜向的视线和内部轮缘。',panel)
 mist=colour('A • Scale cup satin',(.707,.695,.641),.317,.387)
 for j,(length,wid,zend)in enumerate([(35.2,6.5,-13.403),(32.7,7.9,-12.261)]):
  root=O['F  ·  port %02d'%(j+1)]
  q=rz(pi*.5) if j==1 else I
  old=O['F  ·  scale lining'+('.001'if j else '')]
  old.data.materials[0]=mist
  for sign in (-1,1):
   # Reflective funnel linking the flat pane to the projection of the curved band.
   st=wid-.742
   narrow=.686 if j==0 else .324
   f=Polygon([(sign*x,z)for x,z in [(st,-.979),(st,-4.893),(st-.072,-5.643),(st-.586-narrow,-5.631),(st-.721-narrow,-5.336),(st-.373,-1.051)]])
   plank('F  ·  rolled screen edge',f,length*2-2.654,mist,N,root,q@rz(pi*.5)@Q(X,pi/2),be=.102)
   st=length-1.458
   sides=Polygon([(sign*x,z)for x,z in [(st,-.977),(st,-4.914),(st-.44,zend),(st-1.321,zend+.109),(st-2.856,-11.066),(st-.647,-1.227)]])
   plank('F  ·  end reflector',sides,2*(wid-2.275),mist,N,root,q@Q(X,pi/2),be=.107)
 for suf,name,lab in [('lat','Latitude','纬度，两色半圆，2° 小格。正面读数，背面按 O24 留白。'),('lon','Longitude','经度 0–360°。2° 小格，20° 数字。')]:
  old=b.images.get(suf+'.png')
  im=b.images.load(str(S/'Ink'/(name+'.png')),check_existing=True);im.pack()
  tex=next(v for v in b.materials['Print / '+suf].node_tree.nodes if v.type=='TEX_IMAGE')
  tex.image=im;tex.extension='REPEAT';tex.interpolation='Linear'
  if old and not old.users:b.images.remove(old)
  attr(O['Vernier • '+suf],lab,'M00 M07 O16 O24','B | 文字与正面刻度按实照重新排印，刻度终点和膜厚推定。')
signal_wells()
