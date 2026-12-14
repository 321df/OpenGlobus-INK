"""Globus ИНК-2С | Atlas reconstruction. Run on our Globus-Landing.blend; units mm."""
import bpy,os,math,bmesh,sys,time,json,csv,random,re,collections,numpy as np
from pathlib import Path
from mathutils import Vector as V, Quaternion as Q, Matrix
from math import *
S=Path(__file__).resolve().parent;ROOT=S.parent;BASE=ROOT.parent
WORK=Path(os.environ.get('ASCRATCH',ROOT/'Temp')).resolve();WORK.mkdir(exist_ok=True,parents=True)
sys.path[:0]=[str(S),os.environ.get('INK_DEPS',str(S/'Deps' if (S/'Deps').is_dir() else S/'Deps'))]
import train
b=bpy.data;sc=bpy.context.scene;O=sc.objects
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
random.seed(224);tic=time.perf_counter()
def mark(note):
 print('ATLAS',note,len(b.objects),round(time.perf_counter()-tic,2),flush=True)
def run(s):
 fn=S/(s+'.py');exec(compile(fn.read_text('utf8'),str(fn),'exec'),globals());mark(s)
(ROOT/'Checks').mkdir(exist_ok=True)
cfg=next(o for o in O if o.name.startswith('VIEW  •'))
assert '0–14' in cfg.name,'Starting file must be Globus-Landing.blend.'
cfg['View']=0;cfg.update_tag();sc.frame_set(1);bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
steel=next(v for v in b.materials if v.name.startswith('07 •'))
run('kit');run('studio')
oldmodes=collections.defaultdict(list);oldposes=[]
for k0 in [0,1,2,3,4,5,6,7,8]:
 cfg['View']=k0;cfg.update_tag();sc.frame_set(1);bpy.context.view_layer.update()
 oldposes.append([*sc.camera.location,*sc.camera.rotation_quaternion,sc.camera.data.ortho_scale])
 for ob in O:
  if ob.type in ('MESH','FONT','CURVE') and not ob.hide_render:oldmodes[ob.name].append(k0)
cfg['View']=0;cfg.update_tag();sc.frame_set(1)
# Keep the independent measured and experimental timelines. Clear obsolete camera and inspection routing.
def unbind(o,name,idx=-1):
 if o.animation_data:
  for d0 in list(o.animation_data.drivers):
   if d0.data_path==name and (idx<0 or d0.array_index==idx):
    if name in ('location','rotation_euler','rotation_quaternion','scale'):o.driver_remove(name,d0.array_index)
    else:o.driver_remove(name)
for ob in O:
 for key in ('hide_render','hide_viewport'):unbind(ob,key)
 if ob.type in ('MESH','CURVE','FONT'):ob.hide_render=False;ob.hide_viewport=False
for id0 in (sc.camera,sc.camera.data):id0.animation_data_clear()
B=O['B • Analog computer'];panel=O['F • Plate'];shell=O['H • Shell']
for k0 in [k0 for k0 in B.keys() if k0.startswith('Optic')]:
 unbind(B,'["'+k0+'"]');del B[k0]
mod=O['Return stop module'];arm=O['Travel arm ↻'];shift=O['Landing setting ↻'];worm=O['Worm ↻']
wheel=O['Wheel • 40T'];knob=O['K5 • control ↻'];selector=O['K2 • control ↻']
eq=O['G.03 • Web'];base=O['G.02 • Equator'];fr=O['G.01 • Orbit ↻'];pole=O['G.P • polar ↻']
rr=[O['G.R%d • surface relay ↻'%i] for i in [1,2,3]];rad=rr[2];groot=O['G • Orbit module']
M=O['Landing'];MO=O['Rotor ↻'];ver='Atlas | ИНК-2С'
def material(i):return next(m for m in b.materials if m.name.startswith('%02d •'%i))
paint,edge,alu,dural,brass,champ,steel,iron,black=[material(i) for i in range(1,10)]
ink,orange,lam,ivory,pvc=[material(i) for i in [11,14,15,18,19]]
jade=next(m for m in b.materials if 'sea green' in m.name)
seal=next(m for m in b.materials if 'Terminal varnish' in m.name)
oxide=colour('A • Chrome conversion',(.425,.312,.176),.82,.319)
cu=colour('A • Phosphor bronze',(.48,.209,.078),.804,.328)
nickel=colour('A • Nickel silver',(.53,.493,.388),.816,.304)
redlac=colour('A • Lock paint',(.243,.018,.012),.037,.284)
blueblack=colour('A • Black oxide steel',(.067,.075,.088),.8,.345)
def attr(ob,func=None,ref=None,grade=None):
 if func:ob['Function']=func
 if ref:ob['Ref']=ref
 if grade:ob['Evidence']=grade
 return ob
def remove(*ns):
 pool=set()
 for n in ns:
  o=O.get(n) if isinstance(n,str) else n
  if o:pool.update([o,*o.children_recursive])
 for o in pool:catalog.pop(o,None)
 if pool:b.batch_remove(ids=list(pool))
def clear(o):
 if o.animation_data:o.animation_data_clear()
 if 'Motion' in o:del o['Motion']
 if 'System_channel' in o:del o['System_channel']
 return o
def mount(o,pos,pa,q=I):
 o.parent=pa;o.matrix_parent_inverse=Matrix.Identity(4);o.location=pos;o.rotation_mode='QUATERNION';o.rotation_quaternion=q
 return o
def tagblock(name,ref,role,pa=None):
 section(name,ref,role,pa or B)
def assembly(n,ref,role,pos=N,pa=None,q=I):
 tagblock(n,ref,role,pa)
 return group(n.split('•')[-1].strip()+'  /  座',pos,pa or B,q)
def dup(o,n,pos,pa,q=I):
 z=obj(n,o.data,pos,pa,q)
 for md in o.modifiers:
  md2=z.modifiers.new(md.name,md.type)
  for prop in md.bl_rna.properties:
   if not prop.is_readonly and prop.identifier not in ('name','type'):
    try:setattr(md2,prop.identifier,getattr(md,prop.identifier))
    except:pass
 return z
def localrot(name,pa,pos=N,q=I):
 ax=group(name+'  ·  座',pos,pa,q);rotor=group(name+' ↻',N,ax)
 rotor.rotation_mode='XYZ'
 return rotor
def rounded(o,width=.03,steps=2,ang=.55):
 md=o.modifiers.new('Radius | R%.3g'%width,'BEVEL');md.width=width;md.segments=steps;md.limit_method='ANGLE';md.angle_limit=ang;md.harden_normals=True
 md=o.modifiers.new('Face normals','WEIGHTED_NORMAL');md.keep_sharp=True
 return o
def machine(ob,tool,op='DIFFERENCE',exact=True):
 old=[m for m in ob.modifiers if m.show_viewport]
 for md in old:md.show_viewport=False
 modf=ob.modifiers.new('Drill','BOOLEAN');modf.operation=op;modf.solver='EXACT' if exact else 'FLOAT';modf.object=tool
 bpy.context.view_layer.update();mesh=b.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
 ob.modifiers.remove(modf);ob.data=mesh;remove(tool)
 for md in old:md.show_viewport=True
 return ob
def replace(old,new):
 old=O[old] if type(old)==str else old
 old.data=new.data
 for md in list(old.modifiers):old.modifiers.remove(md)
 remove(new)
 return old
def refresh():
 bpy.context.view_layer.update()
def flt(obj_,key,val,low,high,txt):
 obj_[key]=val;obj_.id_properties_ui(key).update(min=low,max=high,description=txt)
def val(o,k):return (o,'["'+k+'"]')
def axleprop(o):return (o,'rotation_euler[2]')
def flag(key,v,explain):
 cfg[key]=v;cfg.id_properties_ui(key).update(description=explain)
case=O['H • Shell']
network=train.Gearset()
assert not network.collisions(),network.collisions()
run('rig')
run('fabricate')
run('motor')
# Register the knob, optical port and complete angular counter on the new common K5 axis.
for k0 in ['K5 • gland','LAND','Counter trim.002','Window rebate.005','Flat PMMA.005','Worm journal']:
 O[k0].location.y-=5.08
run('gearbank')
for modfile in ('frames','orbital','registers','instruments','regulator','escapement','odometer','skins','fascia','bezels','socket32','relays','electronics','bodywork','sidereal','shadow','eclipse_cup','selector','harness','service','adjuster','digit','fine','ink_plates','operator_trim','rigging','mountings','tails','board_finish','frame_feet','right_plate','lon_frame','closures','winding','keeper','springs','sightline','bridge_survey','motor_detail','plate_drive','stops','stop_loops','couplings','edge_finish','keyed','overrun','retainer7','supports7','jacks7','sundial7','tail7','straps7','motor7','jaw8','finish','preview','inspections'):
 run(modfile)
sc.frame_set(1);refresh()
if 'test' in args:
 dest=WORK/'prototype.blend'
else:dest=ROOT/'Globus-Atlas.blend'
for coll in list(b.collections):
 if not len(coll.objects) and not len(coll.children):b.collections.remove(coll)
for ob in b.objects:
 if ob in catalog and 'Evidence' not in ob:ob['Evidence']='H | 功能等效' if 'H' in ob.get('Ref','') else 'B | 比例重建'
for xx in [b.meshes,b.curves,b.actions,b.materials]:
 ids=[me for me in xx if not me.users]
 if ids:b.batch_remove(ids=ids)
for im in b.images:
 if im.users and im.source=='FILE' and im.packed_file:
  savefile=S/'Ink'/im.name
  if not savefile.is_file():savefile.write_bytes(im.packed_file.data)
  assert im.packed_file.data==savefile.read_bytes(),im.name
  im.filepath_raw='//Source/Ink/'+im.name
run('manifest')
sc['Edition']='OpenGlobus-INK • NOAA ETOPO2v2 / Natural Earth • CC BY-SA 4.0'
for font in b.fonts:
 if font.packed_file:font.filepath='//third_party/LiberationSans-Bold.ttf'
sc.render.use_persistent_data=False
sc.render.filepath='//Frames/'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
mark('saved '+str(dest))
