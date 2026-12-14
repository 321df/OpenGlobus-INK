"""Bind one 60 Hz SI solution to the evaluated joints of the original assembly.
All movement is local delta radians on the bearing axes. Only the 27 dynamic
coordinates are independent; indicator mechanisms are unloaded followers."""
import bpy,csv,json,math,os
from pathlib import Path
class Bench:
 def __init__(self,where):
  self.data=d=json.loads((where/'Landing_topology.json').read_text('utf-8'))
  self.names=d['names']
  with (where/'Landing_trace.csv').open(encoding='utf8')as f:self.rows=list(csv.DictReader(f))
  sc=bpy.context.scene;O=sc.objects
  self.cfg=c=next(o for o in O if o.name.startswith('VIEW  •'))
  self.motion=m=next(o for o in O if o.name.startswith('Σ  •  mechanics'))
  c['View']=0;c['Explode']=0.;c['Auto_strip']=False;c['Manual']=True;c['Set_deg']=74.;c['Travel_deg']=0.
  c['Add_steps']=0;c['Orbit_deg']=0.;c['Earth_deg']=0.;c.update_tag()
  sc.frame_set(1);bpy.context.view_layer.update()
  # D09 is attached at IN / OUT before the relay. The displayed longitude
  # therefore follows -R1/2 even when the polar bevel has lost motion.
  for key in ['G','North']:assert m.driver_remove('["'+key+'"]')
  self.roots=[]
  for k,n in [*zip(d['names'],d['roots']),('T','Travel arm ↻')]:
   o=O[n];z=o.rotation_euler.z
   expect=-math.tau if n=='Travel arm ↻' else 0.
   assert abs(z-expect)<.000002,(n,k,z)
   assert o.driver_remove('rotation_euler',2)
   self.roots.append((o,k,z))
 def apply(self,frame,save=False):
  row=self.rows[frame];c=self.cfg;m=self.motion
  c['Travel_deg']=float(row['T_deg'])
  m['G']=float(row['rad_G']);m['North']=-.5*float(row['rad_R1'])
  if save:
   c.keyframe_insert('["Travel_deg"]',frame=frame+1)
   for key in ['G','North']:m.keyframe_insert('["'+key+'"]',frame=frame+1)
  for o,k,z in self.roots:
   o.rotation_euler.z=z+float(row['rad_'+k])
   if save:o.keyframe_insert('rotation_euler',index=2,frame=frame+1)
  c.update_tag();m.update_tag()
  if not save:
   bpy.context.scene.frame_set(1);bpy.context.view_layer.update()
