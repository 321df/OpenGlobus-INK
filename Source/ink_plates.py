"""M00, O06. Reconstructed drum lettering, selector rim and lower scale ledge.
The stencil paths are new, not scans or a facsimile of the original typography."""
def renew_transfer():
 def tag(mat,name):
  tex=next(v for v in mat.node_tree.nodes if v.type=='TEX_IMAGE')
  old=tex.image
  im=b.images.load(str(S/'Ink'/(name+'.png')),check_existing=True);im.pack()
  tex.image=im;tex.extension='REPEAT';tex.interpolation='Linear'
  if old and not old.users:b.images.remove(old)
 for k,name in enumerate(('Minutes_L','Minutes_R')):
  rl=O['Printed strip.%03d'%(k+7)]
  m=rl.active_material.copy();m.name='Print / '+name
  rl.data=rl.data.copy();rl.data.materials[0]=m;tag(m,name)
 for key,name in [('number','Counting'),('red','DecimalRed')]:
  tag(b.materials['Print / '+key],name)
 for rl in list(selectprefix('Printed strip')):
  attr(rl,grade='B | M00 O06 文字、配色和字面比例。H | 按滚筒节距展开重绘，非原厂字模。')
 # Each label retains its original anchor, except the switch positions and the right end.
 for txt,kx,ky,x,y in [
  ('Д',1.47,1.37,-86,75),('Ш',1.446,1.452,-126,33),('ПЕРИОД',1.193,1.252,94,65),
  ('МИН.',1.141,1.168,120.3,55.1),('МП.',1.318,1.36,22,68),('З',1.316,1.425,34.9,75.35),('ОТКЛ.',1.245,1.34,51.4,75.35),
  ('ВИТКИ',1.311,1.345,87,-22.96),('УГОЛ ПОСАДКИ',1.192,1.231,91.4,-57.93),('ТЕНЬ',1.16,1.236,-104.8,-68.0),
  ('СВЕТ',1.223,1.254,-105,-83.6),('УСТАНОВ. С.Т.',1.051,1.074,5.1,-84.84),(',',2.12,1.96,94,54.995)]:
  ob=O['Etch '+txt];ob.scale.x*=kx;ob.scale.y*=ky;ob.location.x=x;ob.location.y=y
 for ob in selectprefix('Etch '):
  if ob.parent.name=='K6 • control ↻':ob.scale.x*=1.058;ob.scale.y*=1.228
 tagblock('90G  •  DIAL   /   TRIM CAP','O06 | B • white ring, section depth H','周期内旋钮端面白圈。',k3b)
 rim=tube('K3  ·  face inlay',6.757,6.095,24.636,24.694,ivory,k3b,n=128,be=.017)
 attr(rim,grade='B | O06 白圈，厚度及嵌入方式按涂漆推定。')
 wit=O['Scale witness'];wit.scale.x*=.744;wit.scale.y*=.744;wit.active_material=ivory
 # Window lip is stationary and ends ahead of the moving dual sectors.
 m=b.materials['A • Scale cup satin']
 O['F  ·  scale lining.002'].data.materials[0]=m
 old=O['N  ·  silver sill']
 sec=Polygon([(-4.297,-1.019),(-1.186,-1.133),(-.979,-1.268),(-.979,-1.419),(-1.216,-1.547),(-3.742,-1.624),(-4.074,-3.099),(-4.291,-3.099)])
 new=plank('Sill die',sec,66.88,m,N,front0,rz(pi*.5)@Q(X,pi/2),be=0)
 old.location=(0,0,0);old.rotation_mode='QUATERNION';old.rotation_quaternion=rz(pi*.5)@Q(X,pi/2)
 old.data=new.data;remove(new)
renew_transfer()
