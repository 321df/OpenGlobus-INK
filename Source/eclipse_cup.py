"""Working rim clutch and turned outer retainer.
Observed M14 has a smooth band in front of the scale and a visible travel slot.
Outer friction transfer is a hypothesis. It keeps the model's N4 to dial drive
while permitting independent setting of the two nested scales. No extra teeth."""
def dial_cup():
 src='M14 O16 O24 | B • smooth face and slip slot; H • cup, journal and friction stack'
 tagblock('97E  •  ECLIPSE   /   RIM COUPLING',src,'N4 外圈把半速公转量传给刻度盘。凸肩在外白盘侧，手调时允许相对滑移。隐藏端面的几何属工程推定。',sunto)
 # Older isolated blind heads occupied the face of the 216T rim. Replace them
 # with continuous thrust support, two friction faces and a shouldered seat.
 remove(*[o for o in sundrum.children if o.name.startswith(('N4  ·  ring washer','N4  ·  upset head'))])
 # Infallible radial datums are in the scale frame. M14 does not show these seats.
 # This bearing takes the S1 setting rim from inside, the N4 input from below.
 rim=turn('N  ·  white journal',[(45.386,-5.018),(48.957,-5.018),(49.186,-4.94),(49.219,-4.818),(49.219,-3.812),(49.143,-3.761),(49.108,-3.701),(49.108,-3.457),(49.03,-3.442),(45.441,-3.442),(45.386,-3.527)],lightalloy,sunto,n=384)
 attr(rim,'白盘调节齿圈 S1 的内承座。环形端面沿轴向锁紧。',src,'H | 压配量未实测')
 # A thin plate turns back under the ring. The inner diameter is relieved into
 # the window of the spider. The returned tongue is a seat, not a second gear.
 lower=turn('N  ·  return flange',[(44.021,-6.317),(44.13,-6.401),(52.193,-6.401),(52.328,-6.384),(52.385,-6.334),(52.385,-6.278),(52.317,-6.242),(49.511,-6.242),(49.397,-6.127),(49.397,-5.156),(49.362,-5.081),(49.213,-5.051),(45.342,-5.051),(45.342,-3.602),(45.274,-3.481),(45.171,-3.446),(44.105,-3.446),(44.021,-3.551)],lightalloy,sunto,n=480)
 attr(lower,'照片中刻度带下是连续浅色轮缘。翻边内保留动力齿圈和两道支承，外圈的支承方式为推定。',src,'B | 可见轮缘。H | 内部止口')
 # N4 spans -6.0565 to -5.0735 and the neighbouring S1 spans -4.735 to -3.797.
 # Keep the pad below the 18-tooth pinion's tip locus. The model is unloaded:
 # the friction faces have a small assembly allowance; no torque is claimed.
 for n0,lo,hi,radin,radout,mat in [('friction washer',-6.216,-6.083,49.58,51.046,burg),('thrust lining',-5.039,-4.768,49.49,51.076,burg),('S1 shoulder shim',-3.772,-3.707,49.409,50.991,nickel)]:
  ob=tube('N  ·  '+n0,radout,radin,lo,hi,mat,sunto,n=384,be=.033)
  attr(ob,'落在齿根以内的推力面。按空载几何间隙绘制，不模拟压紧量或打滑扭矩。',src,'H | 可让位的端面联接')
 # Seat the S0 ring on the opposite side. The raised lip does not approach
 # the projected outer scale. The adjusting gear runs hidden under its inboard face.
 turn('N  ·  inboard register',[(45.379,2.632),(49.832,2.632),(49.832,2.782),(49.441,2.814),(49.217,2.907),(49.217,5.366),(49.093,5.464),(47.661,5.464),(47.573,5.341),(47.573,2.96),(45.502,2.96),(45.379,2.862)],alu,sunti,n=384)
dial_cup()
