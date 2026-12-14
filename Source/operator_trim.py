"""Visible controls from M00/O06; the attachment of the wing and the hidden
spindle broach are engineering reconstructions. No inferred serial numbers.
"""
def remould():
 # Independent finger spindle and range wing. Every swept cross section is
 # annular. Avoid a thin coplanar replacement overlay on the old model.
 source='M00 O06 | B/H • profile, knurl and engraved witness'
 tagblock('90G  •  DIAL   /   TRIM CAP',source,'周期校正旋钮。滚花内芯带动方榫和六角调节轴，外翼选挡。',k3b)
 wing=O['Bakelite wing.001'];paw=wing.parent;boss=O['Selector boss.001']
 ma=wing.data.materials[0]
 def rebind(old,new,p,loc=N):
  part=replace(old,new);part.scale=(1.,1.,1.);mount(part,loc,p)
  return part
 # Pressed shoulder and a nose barrel under the wing pivot. Arbor .008
 # clears the handshaft; retain the same bore through the rotating members.
 collar=[(1.333,3.006),(9.128,3.006),(9.46,3.134),(9.578,3.358),(9.578,4.987),(9.463,5.566),(9.055,5.96),(8.568,6.123),(7.84,6.132),(7.69,6.573),(7.46,6.746),(1.469,6.746),(1.333,6.566)]
 rebind(boss,turn('_boss',collar,ma,k3a,n=116),k3a)
 # Section sizes taken along the profile in the axial view. A cubic Bezier
 # strip forms each half right up to both rounded terminals.
 path=[(0.,-18.838)]
 for handle in [((2.87,-18.838),(4.147,-17.382),(4.967,-14.357)),
                ((5.8,-11.241),(8.534,-5.712),(8.534,-1.3)),
                ((8.534,4.5),(4.32,11.247),(2.28,15.272)),
                ((1.18,17.461),(.885,18.745),(0.,18.745))]:
  pts=np.array([path[-1],*handle]);u=np.linspace(0.,1.,20)[1:]
  path.extend(map(tuple,np.array([(1-u)**3,3*u*(1-u)**2,3*u*u*(1-u),u**3]).T@pts))
 loop=path+[(-x,y)for x,y in path[-2:0:-1]]
 n=len(loop);vs=[];fs=[];sm=[]
 def add(xx,yy,z,kind=False,cap=False):
  i=len(vs)//n
  for x,y in loop:
   hyp=hypot(x,y)
   vs.append((xx*x/(hyp if kind else 1.),yy*y/(hyp if kind else 1.),z))
  if i:
   for j in range(n):
    start=(i-1)*n;v=start+j;w=start+(j+1)%n
    fs.append((v,w,w+n,v+n));sm.append(not cap)
 add(1.328,1.328,6.829,True)
 add(.931,.97,6.829,cap=True)
 for k in [(.962,.981,6.91),(.992,.996,7.121),(1,1,7.365),(.997,.997,8.26),(.952,.996,9.21),(.889,.992,10.15),(.813,.986,10.957),(.716,.97,11.596),(.647,.961,11.989),(.589,.953,12.173),(.53,.944,12.231)]:add(*k)
 add(1.43,1.43,12.231,True,True)
 add(1.328,1.328,12.117,True)
 for j in range(n):
  e=(j+1)%n;start=len(vs)-n
  fs.append((start+j,start+e,e,j));sm.append(True)
 new=obj('_cast',data('K3 • moulded shoulder',vs,fs,sm),N,paw,I,ma)
 rebind(wing,new,paw)
 attr(wing,'三位选择手柄。齿轮脱开后换挡。','O06 M00','B | 前端细长、后缘圆钝。H | 脱模斜度、截面与键合方式。')
 inlay=slot((0,6.588),(0,16.15),.409)
 ref0=O['Pointer inlay.001']
 rebind(ref0,plank('_witness',inlay,.085,ivory,N,paw,be=0),paw,(0,0,12.306))
 rounded(ref0,.015,2)
 # Axial flutes with a rolled root radius and a chamfered run-out on each end.
 # 14.565 is the top of the locally broached stem, never resize the square.
 ring0=O['Knurl.002']
 k=54;profiles=[(14.603,5.415,.0),(14.724,5.605,.18),(14.978,5.784,.567),
     (15.382,5.978,.969),(15.592,6.009,1.),(24.838,6.009,1.),(25.079,5.97,.917),(25.472,5.805,.518),(25.68,5.636,.079),(25.783,5.422,0)]
 steps=[(0,.99),(.134,.94),(.348,.158),(.426,.015),(.574,.015),(.652,.158),(.866,.94)]
 rim=[((i+a)*tau/k,d)for i in range(k)for a,d in steps]
 n=len(rim)
 vs=[(*xy(rad-.317*(1-d)*amp,t),z)for z,rad,amp in profiles for t,d in rim];fs=[];sm=[]
 for h in range(len(profiles)-1):
  for j in range(n):
   ii=h*n+j;jj=h*n+(j+1)%n
   fs.append((ii,jj,jj+n,ii+n));sm.append(True)
 vs.extend([(0,0,profiles[0][0]),(0,0,profiles[-1][0])])
 for j in range(n):
  end=(j+1)%n;last=(len(profiles)-1)*n
  fs.extend([(len(vs)-2,end,j),(len(vs)-1,last+j,last+end)]);sm.extend([False,False])
 alloy=colour('A • Fluted ebonite',(.028,.025,.024),.275,.308)
 rebind(ring0,obj('_grip',data('K3 • 54 axial scallops',vs,fs,sm),N,k3b,I,alloy),k3b)
 attr(ring0,'周期内芯防滑滚花，54 条为推定。',source,'B | 直纹与端面轮廓。H | 纹数与倒角。')
 def cap(name,prof,m):
  return rebind(O[name],turn('_collar',prof,m,k3b,n=112),k3b)
 cap('Ferrule.002',[(0,25.812),(5.456,25.812),(5.677,25.984),(5.782,26.297),(5.778,26.689),(5.61,26.969),(5.373,27.079),(0,27.079)],ma)
 cap('Enamel inset.002',[(0,27.095),(5.343,27.095),(5.225,27.29),(5.052,27.365),(0,27.365)],ma)
 cap('K3  ·  face inlay',[(4.649,27.371),(5.047,27.371),(5.127,27.391),(5.077,27.444),(4.658,27.444)],ivory)
 remove('Scale witness')
 # A fine painted key for the daily correction cap. The lower word on the
 # scalloped flange is hidden except for ОР in M00, so identify its status.
 tagblock('87F  •  CALIBRATION   /   HANDWHEELS','M00 M07 | B/H','同心公转与日转校正手柄。中央白色弧线随内轴转动。',K62)
 remove('Inlay','M • slot.043')
 base=O['Enamel inset.005'];base.data=base.data.copy();base.modifiers.clear()
 rebind(base,turn('_cap',[(0.,26.111),(5.519,26.111),(5.501,26.31),(5.335,26.537),(5.048,26.643),(0.,26.643)],base.data.materials[0],K62,n=96),K62)
 def paint_arc(s,angles,r,wide):
  return LineString([(*xy(r,radians(a)),)for a in np.linspace(*angles,s)]).buffer(wide,quad_segs=12)
 fig=paint_arc(84,(-51,231),3.643,.592)|slot((0.,.063),(0.,3.393),.624)
 sig=plank('K6  ·  ivory key',fig,.054,ivory,(0,0,26.677),K62,be=.014)
 attr(sig,'中央弧形标记，按 M00 可见轮廓重绘。','M00 N21','B | 白色符号按实照转角描记。N21 图 5.1 内旋钮写 Э，对应赤道。图中外钮与这台样机不同。')
 # The visible prefix on the lower arc is ОР, not ЗЕ. Duplicate the first
 # inscription 180 degrees away as an explicit hypothesis, not a transcription.
 letters=sorted([o for o in K61.children if o.name.startswith('Etch ')],key=lambda o:o.location.x)
 shown=sorted([o for o in letters if o.location.y>0],key=lambda o:o.location.x)
 other=[o for o in letters if o not in shown]
 if len(shown)==6 and len(other)==5:
  remove(*other)
  for j,l in enumerate(shown):
   d=dup(l,'K6  ·  legend reverse '+str(j+1),(-l.location.x,-l.location.y,l.location.z),K61,rz(pi)@l.matrix_basis.to_quaternion())
   d.scale=l.scale
   attr(d,'手轮下半圈字样，后四字母按对侧重复推定。','M00','B | 可见 ОР。H | 后四个字母被遮挡，按另一侧推定。')
 # New white rings are on the rotating tips, not attached to the stationary gland.
 tagblock('93H  •  HARDWARE   /   PANEL INK','M00 | B/H','小旋钮端面的白色漆圈。',panel)
 for k,sf in enumerate(['','.001','.003','.004']):
  base=O['Enamel inset'+sf]
  pa=base.parent;z=max(v.co.z*base.scale.z for v in base.data.vertices)+base.location.z
  r=max(hypot(v.co.x*base.scale.x,v.co.y*base.scale.y)for v in base.data.vertices)
  if k==2:remove('Polished inlay','Polished inlay.001')
  ringmark=tube('F  ·  rotating end ring',r-.131,r-.547,z+.018,z+.066,ivory,pa,n=96,be=.007)
  attr(ringmark,'黑色端面上的白环。与内芯一同转动。','M00','B | 漆圈形状可辨，厚度按工艺推定。')
 # The paired scale control shows a curved arrow beside ТЕНЬ/СВЕТ.
 arrow0=paint_arc(80,(109,224),10.844,.219)
 t=radians(109);c=V(xy(10.844,t));a=V((sin(t),-cos(t)));nv=V(xy(1,t))
 arr=arrow0|Polygon([tuple(c+a*1.364),tuple(c-a*2.108+nv*.797),tuple(c-a*2.108-nv*.797)])
 arrow=plank('F  ·  direction',arr,.024,ink,(-88.,-76.,.024),panel,be=.004)
 attr(arrow,'明暗时段调节方向标记。','M00','B | 弧线和箭头按照片取形。')
remould()
