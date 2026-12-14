"""Compile the subset of Blender native drivers actually used here.
Only a white list of literal arithmetic, comparisons and standard maths is accepted.
No exec / eval in the browser. Expressions are topologically sorted during export.
F-curves are read from the saved file. Binary time records retain all their fractional keys.
"""
from math import *
import ast,sys,os,collections,numpy as np,json
import bpy
def dump(x):return json.dumps(x,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def val(n,names):
 op=type(n)
 if op==ast.Constant:
  assert type(n.value) in (bool,int,float);return dump(n.value)
 if op==ast.Name:
  if n.id=='pi':return 'Math.PI'
  if n.id=='frame':return 'f'
  return names[n.id]
 if op==ast.Call:
  assert n.func.id in ('atan2','floor','min','max','sin','asin','cos','tan','sqrt','acos','abs','ceil','atan')
  return 'Math.'+n.func.id+'('+','.join(val(a,names) for a in n.args)+')'
 if op==ast.UnaryOp:
  sign={ast.USub:'-',ast.UAdd:'+',ast.Not:'!'}[type(n.op)]
  return '('+sign+'('+val(n.operand,names)+'))'
 if op==ast.IfExp:return '('+val(n.test,names)+'?'+val(n.body,names)+':'+val(n.orelse,names)+')'
 if op==ast.BoolOp:
  join={ast.And:'&&',ast.Or:'||'}[type(n.op)]
  return '('+join.join(val(a,names) for a in n.values)+')'
 if op==ast.BinOp:
  a=val(n.left,names);b=val(n.right,names)
  if type(n.op)==ast.Mod:return 'mod('+a+','+b+')'
  if type(n.op)==ast.Pow:return 'Math.pow('+a+','+b+')'
  j={ast.Mult:'*',ast.Add:'+',ast.Sub:'-',ast.Div:'/'}[type(n.op)]
  return '('+a+j+b+')'
 if op==ast.Compare:
  cmp={ast.Eq:'==',ast.NotEq:'!=',ast.Lt:'<',ast.LtE:'<=',ast.Gt:'>',ast.GtE:'>='}
  q=[val(a,names) for a in [n.left,*n.comparators]]
  return '('+'&&'.join(q[j]+cmp[type(k)]+q[j+1]for j,k in enumerate(n.ops))+')'
 raise ValueError(ast.dump(n))
def fcs(o):
 ad=o.animation_data
 if ad is None:return
 for f in ad.drivers:
  if f.data_path not in ('hide_render','hide_viewport'):yield f,'driver'
 if ad.action and ad.action_slot:
  for ly in ad.action.layers:
   for st in ly.strips:
    for bag in st.channelbags:
     if bag.slot_handle==ad.action_slot.handle:
      for f in bag.fcurves:
       if not f.mute:yield f,'action'
def key(o,fc):
 p=fc.data_path
 if p in ('rotation_euler','delta_rotation_euler','location','scale','rotation_quaternion'):
  p+='['+str(fc.array_index)+']'
 return o,p
def get(k):
 o,p=k
 return float(o.path_resolve(p))
def export(dest,cfg,nodes,ni,store,short=False):
 scene=bpy.context.scene;O=scene.objects
 pool=list(O)+list(bpy.data.shape_keys)
 tracks={key(o,fc):(fc,tag)for o in pool for fc,tag in fcs(o)}
 print('Available driver inputs',len(tracks),flush=True)
 curve=[];used={};lines=[];stack=set();keys=[];sources=[]
 def emit(k):
  ob,path=k
  if k in used:return used[k]
  assert k not in stack,k
  stack.add(k)
  if k not in tracks:
   if ob==cfg:
    field=json.loads(path[1:-1]);expr='c['+dump(field)+']';sources.append(field)
   else:expr=dump(get(k))
   category='source'
  else:
   fc,category=tracks[k]
   if category=='driver':
    names={}
    for v in fc.driver.variables:
     assert v.type=='SINGLE_PROP',(ob.name,path,v.name,v.type)
     target=v.targets[0]
     names[v.name]='x['+str(emit((target.id,target.data_path)))+']'
    s=fc.driver.expression
    try:expr=val(ast.parse(s,mode='eval').body,names)
    except:
     print('FAILED',s,names,ob,path);raise
   else:
    points=fc.keyframe_points
    typ=np.empty(len(points),'i');points.foreach_get('interpolation',typ)
    if np.all(typ==1):
     coords=np.empty((len(points),2),'f')
     points.foreach_get('co',coords.ravel())
    else:
     # Dense table for the two eased selector tracks. Exact keys at every full frame.
     end=int(min(2222,ceil(max(pt.co.x for pt in points))))+1
     frames=np.arange(1.,end+.001,1/16)
     coords=np.array([(i,fc.evaluate(i))for i in frames],'f')
    assert (np.diff(coords[:,0])>0).all(),(ob.name,path)
    expr='table('+str(len(curve))+',f)'
    curve.append([store(np.ascontiguousarray(coords.T).tobytes()),len(coords),category])
  j=len(keys)
  keys.append(k)
  if path.startswith('[') and isinstance(ob.path_resolve(path),bool):expr='+!!('+expr+')'
  else:expr='Math.fround('+expr+')'
  if path=='rotation_euler[2]' or (ob.name.startswith('Σ  •  mechanics')and path in ('["G"]','["North"]')):
   # Optional dynamics overlay. All downstream followers still evaluate after
   # the measured shaft coordinate. The main interactive motion is unchanged.
   expr='(c.Dynamic?.['+str(j)+']??'+expr+')'
  lines.append('x['+str(j)+']='+expr)
  stack.remove(k);used[k]=j;return j
# Register only physical transforms and projected readouts. Visibility is taken from the station manifest.
 xforms=[]
 for ob,n in ni.items():
  moves=[];rots=[]
  for fc,cat in fcs(ob):
   d=fc.data_path;idx=fc.array_index
   if d not in ('rotation_euler','location','delta_rotation_euler','scale'):continue
   j=emit(key(ob,fc))
   if d=='location':moves.append([idx,j])
   elif 'rotation_euler' in d:
    assert idx==2 and ob.rotation_mode=='XYZ' and max(abs(v)for v in ob.rotation_euler[:2])<1e-5,ob.name
    rots.append(j)
   else:raise ValueError(d)
  morph=[]
  sk=getattr(ob.data,'shape_keys',None)
  if sk:
   for b in list(sk.key_blocks)[1:]:morph.append(emit((sk,b.path_from_id('value'))))
  if moves or rots or morph:
   init=sum(get(keys[j])for j in rots)
   xforms.append([n,moves,rots,init,morph])
 meters={}
 for ob in O:
  if ob.name.startswith('Σ  •  mechanics'):
   for p in ['V','G','L','Yd','Day','North','Lam','Normal','Ticks','Drum0','Sleeve','East','Hand','Range','Min','Corr','Phi','Whole','Tenth','Period_min','SelectK','Nominal','Pitch3','click1','click2','click3','tooth1','tooth2','tooth3']:
    if p in ob:meters[p]=emit((ob,'["'+p+'"]'))
  if ob.name=='Return stop module':
   for p in ['Preset_deg','EL_on']:
    if p in ob:meters[p]=emit((ob,'["'+p+'"]'))
  if ob.name.startswith('Δ  •  Direct'):
   for p in ['IE','IO','IM','VM','VA','stepE','stepO']:
    if p in ob:meters[p]=emit((ob,'["'+p+'"]'))
 cfgdef={k:cfg[k] for k in dict.fromkeys(sources)}
 code='globalThis.GA_motion=function(c,f,x,table){const mod=(a,b)=>a-Math.floor(a/b)*b;\n'+'\n'.join(s+';'for s in lines)+'\n};\n'
 (dest/'motion.js').write_text(code,'utf8')
 print('Math tracks',len(keys),len(xforms),len(curve),cfgdef,flush=True)
 # Motion reference data is small, taken before muting visibility and geometry keys.
 check=[]
 def state(f,**kw):
  for k,v in kw.items():cfg[k]=v
  cfg.update_tag();a=floor(f)
  scene.frame_set(a,subframe=float(f-a));bpy.context.view_layer.update()
  check.append([f,{k:cfg[k]for k in cfgdef},[get(v)for v in keys]])
 for f in [1,43,98,161,185.5,186,187,198,272.25,340,374,507,515,697,1102.75,1203,1372,1461,1694,2221]:state(f)
 for i in range(21 if short else 95):
  state(1,Manual=True,Set_deg=36+(i%20)*2,Travel_deg=((i*.91753)%1)*74,Orbit_deg=sin(i*.56)*318.,Earth_deg=cos(i*.763)*174.,Count_start=((9,99,999,9999)[i%4]),Add_steps=(i*1143)%5812,Minutes=86.+(i%11),Tenths=float(i*7%10),Band=float(1+i%3),Fine=float(i%10),Shadow_pct=float((i*29)%51),Light_phase_deg=sin(i*.38)*180.,Explode=(i*.31)%1,View=[0,0,0,2,6,8,16,50,51,52,56][i%11],Fit_sep=(i*.731)%1)
 for i in range(11 if short else 51):
  state(1,Manual=True,Add_steps=0,Band=1.+.04*i,Minutes=90.,Tenths=1.,Fine=1.,Explode=0.,View=81)
 for j,k in enumerate(['Minutes','Tenths','Fine']):
  for q in range(11 if short else 31):
   wave=dict(Minutes=90.,Tenths=1.,Fine=1.);wave[k]=86.+q/3 if j==0 else q*.3
   state(1,Manual=True,Add_steps=0,Band=1.+j,View=82+j,**wave)
 for k,v in cfgdef.items():cfg[k]=v
 cfg['View']=0;cfg['Manual']=False;cfg.update_tag();scene.frame_set(1);bpy.context.view_layer.update()
 report={'checks':check,'keys':[[o.name,p] for o,p in keys]}
 if not short:
  # Independent world-space samples. Each cut is tested in the view in which it is active.
  poses=[]
  for view,f,exp,fit in [(0,1,0,1),(0,371,.317,1),(1,194,0,1),(0,829,.777,1),(2,2221,0,1),
                         (6,411,0,1),(8,218,0,1),(16,894,0,1),(45,185,0,1),(50,421,0,.642),
                         (51,157,0,.419),(52,568,0,.812),(56,183,0,.614),(57,525,0,1),(58,372,0,1),
                         (59,482,0,1),(61,88,0,1),(65,136,0,1),(66,286,0,1),(68,464,0,1),(69,366,0,1),(70,1,0,1),(71,1,0,1),(72,418,0,1),(73,289,0,1),(74,10,0,1),(75,214,0,1),(76,386,0,1),(77,81,0,1),(78,403,0,1),(79,1309,0,1)]+[(v,1+(v*413)%2220,0,1) for v in range(80,len(__import__('atlas_views').VIEWS))]+[(v,1,0,1) for v in (80,81,82,83,84,85,86,87,89,90,91,92,93)] :
   cfg['Bench_deg']=99.32 if view==70 else 99.874;cfg['View']=view;cfg['Manual']=False;cfg['Explode']=float(exp);cfg['Fit_sep']=float(fit)
   if view>=80 and f==1:
    cfg['Manual']=True;cfg['Add_steps']=4659 if view>=86 else 0
    cfg['Minutes']=89.;cfg['Tenths']=7.;cfg['Fine']=4.;cfg['Band']=1.+view%3
    if view==81:cfg['Band']=2.467
    if view==82:cfg['Tenths']=7.114
    if view==85:cfg['Tenths']=4.67
   cfg.update_tag();scene.frame_set(f);bpy.context.view_layer.update()
   poses.append([f,{k:cfg[k]for k in cfgdef},[[k,*[c for row in list(ob.matrix_world)[:3]for c in row]]for ob,k in ni.items() if ob.type!='EMPTY' and not ob.hide_render]])
  for k,v in cfgdef.items():cfg[k]=v
  for view,setting,stroke in [(17,36,36),(61,36,10),(94,38.4,38.4),(94,63.17,0),(60,56.54,7.3),(86,66.65,4),(98,37.65,12)]:
   cfg['Manual']=True;cfg['View']=view;cfg['Set_deg']=float(setting);cfg['Travel_deg']=float(stroke)
   cfg.update_tag();scene.frame_set(1);bpy.context.view_layer.update()
   poses.append([1,{k:cfg[k]for k in cfgdef},[[k,*[c for row in list(ob.matrix_world)[:3]for c in row]]for ob,k in ni.items()if ob.type!='EMPTY'and not ob.hide_render]])
  for k,v in cfgdef.items():cfg[k]=v
  cfg.update_tag();scene.frame_set(1);bpy.context.view_layer.update()
  report['world']=poses
 return dict(jointVars={o.name:i for i,(o,p)in enumerate(keys)if p=='rotation_euler[2]'},tracks=xforms,vars=len(keys),meters=meters,init=cfgdef,curves=curve),report
