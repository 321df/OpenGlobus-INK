"""Optional interpretation of the two shoulders in the 12 V trial.
Not evidence that the Soviet mechanism has this hardware.
The one-sided brake is a term in the earlier dynamic model, not a brake shown here.
"""
def coupling_ring():
 rat=O['Impulse • Orbit ↻']
 tagblock('96G  •  IMPULSE   /   OVERRUN (H)','Direct • 12 V | H','试验模型的带隙驱动肩。销与槽给出 0.025 rad 角行程。单向阻力用原记录的等效力矩表示。',rat)
 g=O['Impulse pinion • 20T']
 g.parent=overrun
 outer=O['E  ·  gear thrust ring']
 outer.parent=overrun
 # One stepped inner collar, visually separate from the flat slotted disc.
 remove('E  ·  gear thrust ring.001')
 rb=3.509;limit=.025;angles=(.363,.363+pi)
 rivets=[xy(2.061,a+pi*.452) for a in angles]
 driven=turn('OV  ·  flanged sleeve',[(1.509,-2.738),(2.413,-2.738),(2.526,-2.645),(2.526,-2.473),(2.19,-2.311),(2.19,-1.764),(2.391,-1.607),(2.398,-1.536),(1.509,-1.536)],nickel,overrun,n=80)
 ring1=disk(0,0,4.624,136)-disk(0,0,1.506,84)
 ring2=disk(0,0,4.609,136)-disk(0,0,1.496,84)
 for k,a0 in enumerate(angles):
  rc=xy(rb,a0);ea=xy(rb,a0-limit)
  ring1-=LineString([ea,rc]).buffer(.398,quad_segs=21)
  ring2-=disk(*rc,.402,64)
  ring1-=disk(*rivets[k],.275,48)
  ring1-=slot(xy(3.338,a0+.972),xy(3.338,a0+1.227),.468)
  ring2-=slot(xy(3.454,a0+1.948),xy(3.454,a0+2.242),.497)
  # 0.006 nominal head clearance on zero. Do not resize to match a photographed part.
  peg=tube('OV  ·  driving shoulder '+str(k+1),.392,0,-1.463,1.15,steel,rat,rc,be=.046,n=56)
  peg['Limit_rad_H']=limit;peg['Radial_station_mm_H']=rb
  for m in (outer,g,driven):
   machine(m,ring('_drill',.275,4.12,steel,(*rivets[k],-2.618),overrun,n=44,be=0))
  turn('OV  ·  peened rivet',[(0,-4.353),(.288,-4.353),(.351,-4.315),(.351,-4.232),(.263,-4.232),(.263,-.425),(.234,-.391),(0,-.391)],cu,overrun,(*rivets[k],0),n=40)
 p=plank('OV  ·  lost motion slots',ring1,1.154,cu,(0,0,-.936),overrun,be=.032)
 f=plank('OV  ·  drive disc',ring2,1.349,nickel,(0,0,.527),rat,be=.033)
 fix=turn('OV  ·  driver shoulder',[(1.495,1.218),(2.643,1.218),(2.643,1.336),(2.25,1.523),(2.25,1.876),(2.382,1.975),(2.289,2.066),(1.495,2.066)],cu,rat,n=80)
 # The retaining pin is outside the rotating interface. It bridges the ratchet and the collar.
 peg0=xy(1.645,2.164)
 for o in [O['Arbor.057'],O['RW • 60 teeth.001'],fix,f]:
  machine(o,ring('_stake',.329,4.291,iron,(*peg0,1.925),rat,n=48,be=0))
 tube('OV  ·  ratchet dowel',.317,0,-.131,3.873,steel,rat,peg0,be=.051,n=48)
 for o in (p,f):o['Fit_H']='Two pins at r3.509 mm. Slot travel 0.025 rad. One-sided damping is a trace, not a mechanical brake model.'
 attr(p,'槽盘跟随 20 齿小轮，允许相对于棘轮短时超前。','Globus-12V/Direct • H','H | 外部试算假设')
 overrun['Source']='Globus-12V/Direct.csv | pinO'
 return rat
ratchet_up=coupling_ring()
