"""Read the saved scene back and verify world transforms, without executing the construction scripts."""
from pathlib import Path
from math import *
import sys,os,bpy,csv,json,collections,numpy as np
from mathutils import Vector as V
S=Path(__file__).resolve().parent;ROOT=S.parent
sys.path.insert(0,str(S));import train,period as pc
net=train.Gearset();sc=bpy.context.scene;O=sc.objects
cmd=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
dest=ROOT/'Checks' if 'final' in cmd else Path(os.environ['ASCRATCH'])
cfg=next(o for o in O if o.name.startswith('VIEW  •'));cfg['View']=0;cfg['Manual']=False
cfg['Explode']=0.;cfg['Add_steps']=0;cfg.update_tag();sc.frame_set(1);bpy.context.view_layer.update()
stations={o.get('Station',''):o for o in O if o.get('Station','')}
solver=next(o for o in O if o.name.startswith('Σ  •'))
def rotor(code):
 if code.endswith('C') and code.startswith('D'):
  return O[code[:3]+'  ·  carrier ↻']
 if code.startswith('D'):return O[code[:3]+'  ·  '+code[-1]+' gear']
 return next(o for o in O if o.get('Station_code','')==code and o.get('Drive',''))
def roll(o):
 m=o.matrix_world;return atan2(m[1][0],-m[2][0])
def mod(x):return atan2(sin(x),cos(x))
def measure(o):return o.rotation_euler.z
def err(x,y):return abs(degrees(mod(x-y)))
def save(name,h,rows):
 with (dest/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(h);w.writerows(rows)
def anchor(n):
 if n.startswith('D'):return rotor(n)
 if n=='IN':return O['G.01 • Orbit ↻']
 if n=='OUT':return O['G.R1 • surface relay ↻']
 if n=='E4':return O['E4 • day output ↻']
 return rotor(n)
shaft={k:anchor(k) for k in net.r}
ar=O['Travel arm ↻'];ep=O['G.P • polar ↻'];lim=O['Landing setting ↻'];sun=O['sun • readout ↻']
N=collections.Counter()
report=[];checks=[];pk=collections.defaultdict(float);where={}
def take(k,val,w=''):
 if val>pk[k]:pk[k]=val;where[k]=(fc,w)
def check(manual,f,v=0.,e=0.,d=0.,p=74.,steps=0):
 global fc
 fc='manual:%g,%g,%g,%g+%ds'%(v,e,d,p,steps) if manual else 'auto:%d'%f
 cfg['Manual']=bool(manual);cfg['Add_steps']=int(steps)
 for k,x in [('Orbit_deg',v),('Earth_deg',e),('Travel_deg',d),('Set_deg',p)]:cfg[k]=float(x)
 cfg.update_tag();sc.frame_set(f);bpy.context.view_layer.update()
 vals={k:roll(s) for k,s in shaft.items()}
 for k in net.diff:
  a0,b0,c0=[vals[k+c] for c in 'ABC']
  take('differential_deg',err(a0+b0,2*c0),k)
  for side in [-1,1]:
   pl=O[k+'  ·  pinion '+str(side)+' ↻']
   take('planet_deg',err(measure(pl),c0-b0),pl.name)
 for u,z in net.pairs:
  a,b=stations[u.name],stations[z.name]
  p1,p2=a.matrix_world.translation,b.matrix_world.translation
  d0=hypot(p1.y-p2.y,p1.z-p2.z);c=u.R+z.R;beta=atan2(p2.z-p1.z,p2.y-p1.y)+pi/2
  lab=u.name+' '+z.name
  take('centre_mm',abs(d0-c),lab);take('plane_mm',abs(p1.x-p2.x),lab)
  take('axis_component',max(abs(a.matrix_world[i][2]-(i==0)) for i in range(3)),lab)
  tooth=abs(mod(u.n*(beta-roll(a))+z.n*(beta+pi-roll(b))-pi))/tau
  take('phase_pitch',tooth,lab)
  if f==1 and not manual:report.append((u.name,z.name,a.name,b.name,u.n,z.n,u.m,d0,c,p1.x,-u.n/z.n,tooth))
 A=measure(ar)+tau
 preset=measure(lim)
 dt0=max(0.,measure(O['O1  ·  overrun output ↻'])+tau)+steps*pi/30
 day=(max(0.,measure(O['Impulse • Earth ↻'])+tau)+steps*pi/30)*60/84952+(radians(e) if manual else 0)
 vv,c1,b2,c2=[v0*tau for v0 in pc.solve_rev(dt0/tau)]
 normal=vv+(radians(v) if manual else 0)
 for k,ang in [('D01C',c1),('D02B',b2),('D02C',c2),('D03C',-vv/2)]:take('correction_deg',err(vals[k],ang),k)
 take('cone_deg',err(measure(O['Cone • period ↻']),-pc.MULTIPLE*vv))
 take('sun_arbor_deg',err(measure(O['N4  ·  dial arbor ↻']),-6*normal))
 take('hand1_deg',err(measure(O['K6 • control ↻']),-radians(v)*30/88))
 take('hand2_deg',err(measure(O['K6 • control ↻'])+measure(O['Daily correction ↻']),-radians(e)*54/44))
 for i0,exp in enumerate((c1,b2,c2),1):
  t0=measure(O['C%d  ·  ratchet shaft ↻'%i0])
  a0=pc.cams[i0-1]
  take('hold_deg',err(t0,exp/pc.rate[i0-1]*pc.MULTIPLE*a0.sign*a0.strokes/a0.wheel),'C%d'%i0)
 lat=measure(O['lat • readout ↻'])-pi;lon=measure(O['lon • readout ↻'])-1.5*pi+100*pi/180
 earth=day+A/16;g=normal+A;lon0=earth-atan2(cos(radians(51+46/60))*sin(g),cos(g))
 take('signal_globe_deg',err(vals['IN'],g))
 take('signal_sleeve_deg',err(vals['OUT'],g-2*earth))
 take('signal_pole_deg',err(measure(ep),earth))
 take('day_night_deg',err(measure(sun)-1.5*pi+.12,normal/2))
 take('latitude_deg',err(lat,asin(sin(radians(51+46/60))*sin(g))))
 take('longitude_deg',err(lon,lon0))
 take('lon_arbor_deg',err(measure(O['Q3  ·  dial arbor ↻']),-12*lon0))
 take('travel_pivot_deg',err(vals['T'],A))
 take('power_worm_deg',err(measure(O['LM2  ·  worm shaft ↻']),A*40))
 take('power_motor_deg',err(measure(O['Rotor ↻']),A*40*50*70/(22*18)))
 take('knob_deg',err(measure(O['K5 • control ↻'])+.93,-measure(O['Worm ↻'])))
 if manual:
  take('command_deg',err(A,radians(min(d,p))))
  take('preset_deg',err(preset,radians(p)))
 checks.append([fc,*(round(degrees(xx),7) for xx in (normal,day,preset,A,vals['T'],vals['IN'],vals['OUT'],measure(ep),lat,-lon,measure(sun)-1.5*pi+.12)),O['Return stop module']['EL_on']])
for f in ([1,72,161,270,271,345,385,496,503,750,1201,1357,1404,2221] if 'final' not in cmd else sorted(set(range(1,2222,9))|{1,161,270,271,345,385,496,502,503,504,513,514,515,516,1199,1201,1398,1403,1404,1405,1423,1424,1425,2221})):
 check(False,f)
for angles in [(0,0,0,54),(0,0,60,54),(45,0,0,74),(0,45,0,74),(0,0,74,74),(36,41,65,66),(-214,-62,23.5,72),(124,16,42,68),(0,0,0,74)]:
 check(True,1,*angles)
if 'final' in cmd:
 for u in range(73):check(True,1,-360.+10*u,180*sin(u*tau/72),74*u/72,64.+10*cos(u*.14))
for step in list(range(0,5408,53 if 'final' in cmd else 487))+[1,2,5406,5407]:
 check(True,1,steps=step)
invalid=[]
for ob in list(O)+list(bpy.data.node_groups)+list(bpy.data.shape_keys)+list(bpy.data.lights)+[sc,sc.camera.data]+[m.node_tree for m in bpy.data.materials if m.node_tree]:
 if ob.animation_data:
  for fc0 in ob.animation_data.drivers:
   if not fc0.is_valid or not fc0.driver.is_valid:invalid.append([ob.name,fc0.data_path,fc0.driver.expression])
save('Spur_Stations.csv',['A','B','part_A','part_B','N_A','N_B','module_mm','measured_centre_mm','pitch_centre_mm','plane_x','speed_B_A','phase_error_pitch'],report)
save('Measured_motion.csv',['case','normal_deg','daily_deg','setting_deg','sweep_deg','cross_deg','G_abs_wrapped','outer_abs_wrapped','polar_deg','latitude_deg','relative_longitude_deg','sun_deg','EL'],checks)
info=dict(sample_cases=len(checks),pairs=len(report),maxima=pk,location=where,invalid=invalid)
(dest/'Verification.json').write_text(json.dumps(info,indent=1,ensure_ascii=False),'utf8')
print('PEAKS',dict(pk));print('LOCATIONS',where)
print('INVALID',len(invalid),invalid[:2])
for row in checks[-9:-3]:print(row)
