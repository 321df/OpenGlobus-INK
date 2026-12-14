"""K5. The teeth on E09 are much finer than the old generic 40T pair.
Keep the separate LM2 power drive. Fit this stage numerically and keep 96 as a hypothesis.
The units sleeve is now part of the same rotation as its driving quill.
"""
def angle_reduction():
 tag='E09 O01 O16 M20 | B • straight edge, single open bore and studs. H • 34 tip picks, two hidden teeth, Z96 equivalent pitch, single start'
 tagblock('75A  •  RETURN   /   ANGLE SET',tag,'由手动轴向蜗轮单级减速。两端喇叭口、穿销、开关支座与取数锥轮均可单独选取。',mod)
 single=O['Drive worm'];wheel=O['Wheel • 40T'];wheel.name='Sector • 36 teeth · Z96'
 n=96;m=.270;pitch=pi*m;radius=n*m/2;root=radius-1.25*m
 r0=2.16;rw=1.25*m
 # Left/right basis calibrated by the old stop body. One start with axial lead pi*m.
 bind(worm,'-96*(preset-74)*pi/180',-2*pi)
 attr(worm,'手调蜗杆局部轴向与 K5 相反。模型按单头处理，预设增大 1° 时转过 −96°。',tag,'H | 蜗杆头数及旋向')
 attr(O['Worm journal'],'预设轴与摆臂轴相交错。两端导套固定，壳体不随轴回转。',tag,'H | 孔距按现装配')
 attr(knob,'K5 落点角调节。模型每转使预设角增加 3.75°，限位开关和角度数字同时改变。',tag,'H | 整转比未实测')
 # Tip widths and the two end tapers are independent from angular pitch. At the contact line
 # the worm travels one step while the wheel advances by one pitch. Envelope clearance 0.023.
 def thread():
  vv=[];ff=[];n0=80;L=464;hi=3.083
  for j in range(L+3):
   z=-hi+2*hi*j/L if j<=L else hi if j==L+1 else -hi
   for h in range(n0):
    phase=tau*h/n0+pi/2
    dist=abs((z-(phase-pi/2)*m/2+pitch/2)%pitch-pitch/2)
    depth=max(-rw,min(.847*m,(m*(pi/4-.087)-dist)/tan(20*D)))
    r=r0-rw+(depth+rw)*min(1,max(0,(hi-abs(z))/.281)) if j<=L else .835
    vv.append((r*cos(phase),r*sin(phase),z))
    a=(j+1)%(L+3);c=(h+1)%n0
    ff.append((j*n0+h,j*n0+c,a*n0+c,a*n0+h))
  return data('K5  /  axial lead %.6f'%pitch,vv,ff,[1]*(L*n0)+[0]*(3*n0))
 single.data=thread();single.data.materials.append(steel)
 single['Starts_H']=1;single['Lead_mm_H']=pitch;single['Pitch_dia_H']=2*r0
 single['Centre_H']=15.143;single['module_mm']=m
 attr(single,'落点角预设单头蜗杆。按 E09 中可见螺旋数重建，动力蜗杆另设。',tag,'H | 单头及模数')
 for sign in [-1,1]:
  pin=group('K5  ·  tapered end',(0,0,0),worm,I if sign>0 else INV)
  bell=turn('K5  ·  flared guide',[(.853,3.099),(1.961,3.099),(1.998,3.151),(2.967,5.209),(2.967,5.339),(2.856,5.384),
    (1.681,5.384),(1.485,5.616),(1.172,5.616),(1.135,5.562),(1.135,5.413),(.849,5.413)],steel,pin,n=92)
  q=rz(.401 if sign<0 else 2.023)@RX
  for member in [O['Arbor.082'],bell]:
   machine(member,ring('_drill',.2176,5.3,steel,(0,0,4.576),pin,q,n=44,be=0))
  rounded(bell,.024,2,.445)
  axle=ring('K5  ·  guide peg',.207,4.217,cu,(0,0,4.576),pin,q,be=.035,n=44)
  axle['Fit_H']='孔 Ø0.4352 / 销 Ø0.414 mm。端部标记以对应横销解释。'
 rounded(O['Arbor.082'],.021)
 # Do not twist the central drillings along with a helical rim. The web has a fixed
 # radial bolt circle, with the flank phase evaluated independently on the two faces.
 datum=-74*D+pi/n
 # Both images show a straight boundary terminating the rim. In the
 # fitted switch frame it is near -84 degrees; end at the root gap
 # (-85.25). The visible span supports 34 tips. Complete two additional
 # pitches beneath the arm. The integer used to set angular pitch is
 # still 96; the solid carries 36 teeth, not 96.
 def outline(count=36):
  end=-4
  flank=teeth(n,m)
  stride=len(flank)//n
  raw=[(rho*cos(phi+datum),rho*sin(phi+datum)) for phi,rho in flank[(n+end-count+1)*stride:(n+end+1)*stride+1]]
  # Cut back to a continuous circular hub. Do not leave artificial tips
  # under the far side of the rotating assembly.
  return Polygon(raw+[(3.042,-4.614),(3.313,-1.842),(2.207,1.672),(-1.207,3.449),(-6.689,6.923)])
 peg_angle=atan2(25.8,-8.766);shaft_hole=xy(4.35,peg_angle)
 g=outline()|disk(0.,0.,4.523,152)|disk(*shaft_hole,1.156,56)
 g-=disk(0.,0.,2.568,128)
 g-=disk(-5.117,-7.944,2.103,84)
 # Two pilot holes at the cut end and the pair securing the adjustable
 # shoe. The rear retainer itself is hidden, represented by a short link.
 pilots=[(-.557,-10.524),(-.944,-6.394)]
 for p in pilots:g-=disk(*p,.467,56)
 link=slot(pilots[0],pilots[1],1.074)
 for p in pilots:link-=disk(*p,.472,56)
 a=plank('K5  ·  sector backing',link,.473,nickel,(0.,0.,-1.984),shift,be=.058)
 attr(a,'穿过两铆点的衬条，保留背面两处铆接。只能证实正面的两点，背面衬条为推定。',tag,'H | 两点可辨，背面不可见。')
 for x,y in pilots:
  turn('K5  ·  sector pin',[(0,-2.556),(.414,-2.556),(.601,-2.47),(.688,-2.363),(.688,-2.259),(.431,-2.259),
   (.431,-.144),(.794,-.144),(.846,-.087),(.846,.013),(.738,.134),(.502,.158),(.36,.113),(.221,.063),(0,.051)],cu,shift,(x,y,0),n=56)
 for pt in [(-8.436,-4.837),(-8.785,3.317)]:g-=disk(*pt,.854,60)
 g-=disk(*shaft_hole,.493,60)
 crown=plank('_wheel',g,1.52,brass,(0,0,-.937),shift,I,0)
 for v in crown.data.vertices:
  x,y,z=v.co
  if hypot(x,y)>root-.002:
   ang=z*m/(2*r0*radius);v.co.x=x*cos(ang)-y*sin(ang);v.co.y=x*sin(ang)+y*cos(ang)
 crown.data.update()
 replace(wheel,crown);wheel.rotation_mode='QUATERNION';wheel.rotation_quaternion=I
 wheel['Effective_z']=n;wheel['Rim_teeth']=36;wheel['Tip_picks']=34;wheel['Angle_span_deg']=135.
 wheel['z_teeth']=n;wheel['module_mm']=m;wheel['pitch_mm']=2*radius
 wheel['Survey_H']='E09 O01 | 34 manual tip picks + 2 hidden (H). Sector rim z=36. Equivalent pitch Z=96. No complete original count.'
 attr(wheel,'扇形蜗轮带动可调限位。实体 36 齿，其中实物照片上可辨 34 个齿尖，另两齿为推定。等效整圆 96 齿。',tag,'H | 扇缘、夹片和铆点参照 E09、O01，遮蔽段未数清。')
 rounded(wheel,.011,2,.47)
 # A shank inside the through-hole and a fitted stand-off connect the mobile switch carrier.
 plate0=O['Contact bracket.001']
 machine(plate0,ring('_hole',.502,2.4,steel,(*shaft_hole,1.865),shift,n=48,be=0))
 tube('K5  ·  switch stand-off',.892,.508,-.158,1.219,nickel,shift,shaft_hole,n=60,be=.059)
 state=random.getstate()
 fasten('K5  ·  switch tie',(*shaft_hole,2.375),shift,3.904,.681,I,steel)
 random.setstate(state)
 return wheel
wheel=angle_reduction()
