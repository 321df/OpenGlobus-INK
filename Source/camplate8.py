"""Two plates per channel. See cam_pair.py for the follower synthesis."""
import cam_pair as synthesis
run('camshop8')

def camlaw8(name,speed):
 # Integrate speed in the orbit frame. Initial roller phase is arbitrary.
 spec=np.fft.rfft(speed)*2/len(speed);terms=['%.12g*G'%(spec[0].real*.5)]
 for j in range(1,41):
  a=spec[j].real/j;v=spec[j].imag/j
  if abs(a)>3e-10:terms.append('%.11g*sin(%d*G)'%(a,j))
  if abs(v)>3e-10:terms.append('%.11g*(cos(%d*G)-1)'%(v,j))
 pieces=[]
 for i in range(0,len(terms),5):
  key=name+'R'+str(i);prop(key,'+'.join(terms[i:i+5]));pieces.append(key)
 return '+'.join(pieces)

def head8(name,pa,at0,z,r,h,mat,plus=True,al=0):
 # Slotted end with a real driver kerf. Z of parent is journal direction.
 q=rz(al) if plus else INV@rz(al)
 holder=group(name+' / seat',(*at0,z),pa,q)
 o=turn(name,[(0,0),(r*.91,0),(r,.16*h),(r,h*.64),(r*.939,h*.88),(r*.82,h),(0,h)],mat,holder,n=48)
 machine(o,block('_kerf8',(2.19*r,.275*r,.811*h),steel,(0,0,.942*h),holder,be=0))
 rounded(o,min(h*.076,.014),2)
 return o

def plates8(g,xa,ta,xb,tb):
 lat=g.s<0;nm=g.short+'  ·  '
 src='M16 M21 O09 M23 | A 双凸轮与夹爪原理；H 型线、孔型、定相方式'
 fn='公转轴上的一对共轭凸轮，按两滚轮实际摆动轨迹求等距包络。弧槽供相位校准。'
 tagblock('89J  •  Conjugate cams  /  '+g.code,src,fn,fr)
 axis=group(nm+'cam pair',(0,0,g.x+46),fr)
 # Slotted adjustments and through holes, clear of the analytic working edge.
 if lat:
  arc=-1.28;fix=.279;ringr=3.278;boss=3.953;capr=.592;stem=.285
  tools=[(-3.49,5.73,1.567),(-5.883,1.615,1.476),(-4.958,-2.355,.833),(-.392,4.938,.53)]
 else:
  arc=-2.397;fix=-.563;ringr=4.309;boss=4.86;capr=.732;stem=.341
  tools=[(*xy(5.24,.334),1.29),(*xy(5.4,1.045),1.26),(*xy(4.548,1.748),1.021),(*xy(4.696,-1.254),.474)]
 pins=[xy(ringr,arc),xy(ringr,fix)]
 runs=[]
 for j,(z,t) in enumerate([(xa,ta),(xb,tb)]):
  a,loc,edge,k,pres,omega=g.profile(j)
  runs.append(camlaw8('CF'+g.code+str(j),omega))
  work=Polygon(np.column_stack((edge.real,edge.imag)))
  assert work.is_valid
  disk0=work-disk(0,0,g.bore,128)
  for x,y,r in tools:
   if j:r*=.831 if r>.75 else 1.
   assert work.contains(disk(x,y,r+.246)),(nm,j,x,y,r)
   disk0-=disk(x,y,r,72)
  trim8=LineString([xy(ringr,v)for v in np.linspace(fix-.037,fix+.037,12)])
  disk0-=trim8.buffer(stem+.039,quad_segs=12) if not j else disk(*pins[1],stem+.037,48)
  arc_path=LineString([xy(ringr,v)for v in np.linspace(arc-.294,arc+.319,57)])
  disk0-=arc_path.buffer(stem+.117,quad_segs=18) if not j else disk(*pins[0],stem+.043)
  assert disk0.is_valid and len(disk0.interiors)==7,(nm,len(disk0.interiors))
  plate0=profile_slab8(nm+('envelope cam'if not j else 'return cam'),disk0,t,ground8 if not j else steel,(0,0,z),axis,tools,not j)
  attr(plate0,('回程轮片控制对置夹爪'if j else '主轮片经摆杆、导销与横槽驱动齿条')+'。轮廓由运动反算，非原件扫描。',src,'H | 双凸轮据 O09 M16 M21，轮廓及尺寸由运动反算')
  plate0['Follower_radius_mm']=g.roller(j);plate0['Normal_relief_mm']=.000126;plate0['Sampling']=len(a)
  plate0['Analytic_max_pressure_deg']=float(max(pres));plate0['Max_Rkappa']=float(max(k)*g.roller(j))
  plate0['Cam_index']=j
 za=xa+ta/2+.024;zb=xb-tb/2-.024
 h=disk(0,0,boss,128)-disk(0,0,g.bore,128)
 for px,py,rad in tools:h-=disk(px,py,rad+.051,72)
 for pt in pins:h-=disk(*pt,stem+.044)
 hub=plank(nm+'register hub',h,zb-za,champ,(0,0,(za+zb)*.5),axis,be=.033)
 lock8(g,axis,hub,boss,za,zb,xa-ta/2,xb+tb/2)
 for j,pt in enumerate(pins):
  end=xa-ta*.5
  tube(nm+'phase stud',stem,0,end-.009,xb+tb/2-.069,steel,axis,pt,be=.021,n=48)
  head8(nm+'phase screw',axis,pt,end-.024,capr,.218 if lat else .261,steel,False,[.648,1.71][j])
  if j:ring(nm+'lock stain',capr+.111,.024,redlac,(*pt,end-.031),axis,ri=capr+.037,be=.008,n=48)
 txt='11'if lat else '4'
 a=2.455 if lat else 2.75
 pt=xy(3.93 if lat else 3.902,a)
 sign=write(txt,(*pt,xa-ta*.5-.022),.757 if lat else .891,blueblack,axis,rz(a+pi*.5)@INV,.81);sign.name=nm+'inspection mark '+txt
 attr(sign,'参照实物可见小字。位置为推定，不解释含义。',src,'H | 字样取自对应照片，位置重建')
 return runs

def clip_spring8(nm,pa,first,last,z,th,r,turns):
 # Open hooks lie in the arm plane. Wire passes through the clearance
 # between both cams. Both followers turn by the same angle: nominal
 # extension stays constant even as they swing on separate bushings.
 u0=V((*first,z));u1=V((*last,z));x0=(u1-u0).normalized();wide=V(Z).cross(x0);L=(u1-u0).length
 def co(x,y,w):return u0+float(x)*x0+float(y)*wide+float(w)*V(Z)
 pts=[];rad=.327;neck=.825
 for a in np.linspace(.70,5.99,53):pts.append(co(rad*cos(a),rad*sin(a),0))
 def herm(a,da,b,db,t):
  t=float(t)
  return (2*t**3-3*t**2+1)*a+(t**3-2*t**2+t)*da+(3*t**2-2*t**3)*b+(t**3-t**2)*db
 def coil(t):return co(neck+(L-2*neck)*t,r*cos(tau*t*turns),r*sin(tau*t*turns))
 a=pts[-1];p=(a-pts[-2]).normalized()
 for h in np.linspace(.08,.92,11):pts.append(herm(a,p*.37,coil(0),V(Z)*.336,h))
 for t in np.linspace(0.,1.,turns*24+1):pts.append(coil(t))
 a=co(L-rad*cos(5.99),rad*sin(5.99),0)
 for h in np.linspace(.08,.92,11):pts.append(herm(coil(1),V(Z)*.336,a,(x0*.29-wide*.96)*.37,h))
 for a in np.linspace(5.99,.70,53):pts.append(co(L-rad*cos(a),rad*sin(a),0))
 c=cord(nm+'extension spring',pts,th,steel,pa,False)
 c.data.bevel_resolution=3
 attr(c,'两摆臂间的预紧拉簧。名义夹角不变，按恒定伸长建模，不代表实物刚度或张力。',R,'H | 双臂与拉簧可见，未测预紧力')
 c['Eye_distance_mm']=float(L)
 return c
