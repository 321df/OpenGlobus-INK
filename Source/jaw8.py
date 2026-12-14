"""Independent pivot bushes, loaded clamp arms and pin-slot motion."""
run('camplate8')
def pivot8(g,pa,ar,t,br,k):
 lat=g.s<0;nm=g.short+'  ·  '
 hx,hy=g.pivot().real,g.pivot().imag
 cp=(hx,hy)
 face=g.x
 if lat:
  # A tapped blind bore in the return cheek; shoulder on the inboard face.
  wall=O['Trunnion frame']
  boring7(wall,pa,(*cp,0),-3.953,-1.954,.573)
  tube(nm+'fixed pivot',.499,0,-3.806,1.102,steel,pa,cp,be=.035)
  tube(nm+'pivot step',.947,.532,-2.135,ar-t*.5-.057,champ,pa,cp,be=.038)
  tube(nm+'pivot cap',.826,0,br+k*.5+.059,1.263,steel,pa,cp,be=.024)
 else:
  # An extension from P1 runs through the clearance at the OD of
  # the 36 tooth orbital drive, not through any part of that wheel.
  wall=O['P1  ·  drilled sideplate']
  boring7(wall,pa,(*cp,0),15.78,19.191,.614)
  post7(nm+'frame pillar',pa,cp,br+k*.5+.062,60.102-face,1.111,.601,dural)
  fasten(nm+'fixed upright',(*cp,ar-t*.5-.068),pa,62.001-face-ar+t*.5+.068,.789,INV,thread=2.989)
 tube(nm+'shoulder sleeve',.923,.586,ar+t*.5+.064,br-k*.5-.064,steel,pa,cp,be=.066)
 attr(wall,wall.get('Function','')+'；共轭凸轮固定枢轴孔 H',wall.get('Ref','')+' / '+R)

def jaws8(g):
 lat=g.s<0;nm=g.short+'  ·  ';r0=g.W;gname='Phi' if lat else 'Corr'
 sl=O[nm+'spring carriage'];support=sl.parent
 # Both rollers are on their own pivots; only the slotted link is attached to the rack.
 if lat:
  xa,ta,xb,tb=-.943,.605,.395,.626
  aa,at0,bb,bt=-1.49,.34,.959,.353
  level,yt=-1.921,.347
 else:
  xa,ta,xb,tb=-1.131,1.045,.791,1.135
  aa,at0,bb,bt=-2.034,.616,1.757,.658
  level,yt=-2.693,.512
 za=xa+ta*.5;zb=xb-tb*.5;z=(za+zb)*.5
 runs=plates8(g,xa,ta,xb,tb)
 src='M16 M21 M23 O09 | A 双片与拉簧夹爪；H 摆杆长度、滚子、导槽与固定方式'
 fn='同轴分置的双摆臂各由一片凸轮约束，之间装拉簧。主臂销在横槽内移动，转为齿条直移。'
 tagblock('89K  •  Pincers  /  '+g.code,src,fn,support)
 root=group(nm+'jaw frame',(g.x,-4,-40),support,RX)
 pivot8(g,root,aa,at0,bb,bt)
 # Constant opening is a deliberate conjugate pair. Separate pivot
 # drivers avoid using a rigid parent to hide the independent load paths.
 betaname=g.code+'Pitch'
 prop(betaname,'-asin(%.14g*%s)'%(g.s*g.r/g.H,gname))
 al=('%d*'%int(g.s*g.side))+betaname
 z0=-58.25 if lat else -20.7
 dr='%.12g*sin(%s)'%(-g.s*g.H,betaname)
 unbind(sl,'location',2);dep(sl,'location',2,str(z0)+'+'+dr,**exprvars(dr));sl['Drive']=dr
 attr(sl,'横槽只取主臂销的 Z 向运动，销在槽内有横向余量。',src,'H | 横槽与齿条为工作假设')
 pivot=(g.pivot().real,g.pivot().imag)
 def pt(h,w):return (-g.s*(w-g.W),g.side*(h-g.H))
 def fixed(h,w):return (-g.s*w,g.side*h)
 pivA=pt(0,g.W);pivB=pt(g.H,0)
 clipA=pt(.341*g.H,g.W+(1.291 if lat else .975))
 clipB=pt(g.H+(1.292 if lat else .911),.376*g.W)
 for j,(tip,hook,mid,th,c,s,fnn) in enumerate([(pivA,clipA,aa,at0,xa,ta,'metering'),(pivB,clipB,bb,bt,xb,tb,'return')]):
  seat=(0,0)
  lbl=nm+fnn
  # The arm root and roller are tied by the same machined web.
  rocker=bind(localrot(lbl+' jaw',root,(*pivot,0)),al)
  attr(rocker,fn,src,'H | 轴心与摆角反求')
  rocker['Journal_span_mm']=float(g.W if j else g.H)
  toe=.71 if lat else .789
  rad=.648 if lat else .711
  # Offset circular arc through pivot, spring pin and bearing.
  end2=np.array(tip);ho=np.array(hook)
  o2=np.linalg.solve(np.array([ho,end2])*2,np.array([ho@ho,end2@end2]))
  a0=atan2(-o2[1],-o2[0]);a1=atan2(*(end2-o2)[::-1]);delta=(a1-a0+pi)%tau-pi
  vec=np.linspace(a0,a0+delta,57)
  arc=o2+np.linalg.norm(o2)*np.c_[np.cos(vec),np.sin(vec)]
  shape=unary_union([disk(0,0,1.331 if lat else 1.403,72),disk(*tip,toe,52),
          disk(*hook,.746,48),LineString(arc).buffer(rad,quad_segs=16)])
  shape=clean(shape,.64)
  shape-=disk(0,0,.739,64)
  shape-=disk(*tip,.348,56)
  shape-=disk(*hook,.261)
  arm=plank(lbl+' lever',shape,th,steel if j else ground8,(0,0,mid),rocker,be=.041)
  attr(arm,'独立回程夹爪，维持两侧跟随。' if j else '主夹爪，销端带动直槽，夹爪不随凸轮自转。',src,'H | 摆臂轮廓和轴距推定')
  tube(lbl+' journal bronze',.708,.549 if lat else .572,mid-th*.5-.023,mid+th*.5+.023,cu,rocker,n=60,be=.024)
  # Loose eye round a pin, retainer on the inside of each arm.
  direction=1 if not j else -1
  lo,hi=sorted((mid-direction*(th*.5-.023),z+direction*.132))
  tube(lbl+' spring stud',.227,0,lo,hi,nickel,rocker,hook,be=.023,n=44)
  ring(lbl+' spring seat',.407,.087,cu,(*hook,z-direction*.134),rocker,ri=.255,be=.019,n=48)
  ring(lbl+' split retainer',.399,.06,steel,(*hook,z+direction*.116),rocker,ri=.253,be=.014,n=48)
  cap_z=mid-direction*(th*.5+.058)
  ring(lbl+' spring rivet',.381,.094,nickel,(*hook,cap_z),rocker,be=.03,n=56)
  if j==0:clip_spring8(nm,rocker,clipA,clipB,z,.041 if lat else .047,.223 if lat else .277,29 if lat else 24)
  # Roller spin measured in the fixed frame. Subtract the swing given by
  # its parent so that the bearing turns only once, about its own axis.
  rotname=nm+('roller' if not j else 'opposed roller')
  follower=bind(localrot(rotname,rocker,(*tip,c)),runs[j]+'-('+al+')')
  rr=g.roller(j)
  h=s*.5+.014
  tire=turn(nm+('return shoe' if j else 'rolling shoe'),[(.354,-h),(rr-.073,-h),(rr,-h+.079),
       (rr,h-.076),(rr-.077,h),(.354,h)],steel,follower,n=240)
  attr(tire,'同轴滚轮，按凸轮本体坐标系中滚子中心轨迹的有符号切向速度积分。',src,'H | 滚轮倒角、直径及纯滚动条件')
  ring(lbl+' oil index',.079,.013,blueblack,(rr-.194,0,direction*(h+.019)),follower,be=.003,n=28)
  ext=c+direction*(h+.181)
  pin0=level-yt/2+.042 if not j else bb+bt/2+.011
  low,high=sorted((pin0,ext))
  tube(lbl+' roller pin',.308,0,low,high,cu,rocker,tip,be=.047,n=48)
  ring(lbl+' roller thrust',.475,.097,iron,(*tip,c+direction*(h+.092)),rocker,ri=.333,be=.016,n=64)
  if j==1:
   head8(lbl+' keeper head',rocker,tip,bb+bt/2+.034,.464,.095 if lat else .147,nickel,True,.725)
 # A straight slot picks off one coordinate of the circular travel.
 tagblock('89L  •  Slotted follower  /  '+g.code,src,fn,sl)
 stem0=(.3216 if lat else -5.9472)
 rack=group(nm+'forked crosshead',(g.x,-4.,-40.-z0),sl,RX)
 st0=fixed(0,g.W)
 travel=g.H-(g.H*g.H-(3.5*radians(51+46/60) if lat else 1.077)**2)**.5
 st1=fixed(travel,g.W);st2=(-g.s*(g.W+(2.362 if lat else 0)),stem0+4.)
 p=clean(slot(st1,st0,.706)|slot(st0,st2,.69),.23)-slot(st0,st1,.349)
 plate0=plank(nm+'pin slot',p,yt,champ,(0,0,level),rack,be=.032)
 plate0['Pin_radius_mm']=.308;plate0['Slot_radius_mm']=.349
 end=level+yt*.5+.024
 # An integral lug with a drilled shoulder, kept clear of the spinning cam.
 u=(.708+end)*.5
 cap=rect(1.278 if lat else 1.372,1.061,.173,*st2)-disk(*st2,.288,48)
 plank(nm+'crosshead',cap,.708-end,nickel,(0,0,u),rack,be=.051)
 boring7(plate0,rack,(*st2,0),level-.6,level+.6,.292)
 tube(nm+'crosshead pin',.248,0,level-yt*.5+.016,.674,steel,rack,st2,be=.025,n=48)
 arm_pin=ring(nm+'crosshead button',.397,.129,cu,(*st2,.797),rack,be=.036,n=52)
 attr(arm_pin,'横槽转换处销钉尾帽。',src,'H | 轴向装配')
for pair8 in synthesis.pairs():jaws8(pair8)
