"""A traceable object register, all data from the assembled model, frame 1.
An object can be a separate piece, an inscription, a strand or a sub-shape.
Reference grades concern visible features. They are not metrology certificates.
"""
def make_register():
 from pairs import contacts
 output=(WORK if 'test' in args else ROOT/'Checks')
 def save(name,heads,rows):
  with (output/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
   w=csv.writer(f);w.writerow(heads);w.writerows(rows)
 cfg['View']=0;cfg['Explode']=0.;cfg['Manual']=False;cfg.update_tag()
 sc.frame_set(1);refresh()
 def ancestry(x):
  while x is not None:
   yield x
   x=x.parent
 def codes(ob):
  return ' '.join('%02d'%k for k in sorted(subsets) if ob in subsets[k])
 def stage(ob):return ob.get('Stage',ob.users_collection[0].name)
 def cleanup(s):
  return str(s).replace('棘爪处于止动工位','双爪由独立运动曲线驱动').replace('；','，').replace('着陆电机、换向端盖、反馈电位器，未接电','落点电机外部及端盖，内部电枢与电气接法未知')
 def truth(ob):
  sg=stage(ob).split()[0]
  ref=ob.get('Ref','')
  if 'Fit_H'in ob:return 'H | 共轴解释及刚性传扭件，未见内部'
  if ob.name.startswith('PA  ·  relieved bearing cover'):return 'B | O24, M11 外轮廓和三大开口；H | 额外轴孔及背面支柱'
  if ob.name.startswith('PA  ·  cable cleat'):return 'B | O16, O24 可辨折弯绑片；H | 螺钉、厚度和端部'
  if ob.name=='W  ·  hollow sheath':return 'B | O16, O24 弧线路径；H | 六芯数量及隐藏段'
  if ob.name.startswith(('C1  ·  slotted blade','C2  ·  slotted blade','C3  ·  slotted blade')):return 'B | O24, M11 可见拨片；H | 长孔、内端和轴向层次'
  if ob.name.startswith(('C1  ·  ratchet 126T','C2  ·  ratchet 126T','C3  ·  ratchet 126T')):return 'H | 每圈推进整齿，126 齿由校正增益与行程推定，实物齿数未知'
  if ob.name=='RW • 60 teeth':return 'A | 日转轮 60 齿。B/H | 轮廓与装配'
  if sg.startswith('83.'):return 'H | 按差速关系重建，内构与齿形推定'
  if ob.get('Rim_fit'):return 'H | '+ob['Rim_fit']
  if ob.name=='Sector • 36 teeth · Z96':return 'H | E09 与 O01 支持扇形轮。可辨 34 齿，加 2 个推定齿，整圆等效 96 齿'
  if ob.name.startswith(('LA  ·  driver •','LA  ·  follower •')):return 'H | 18∶48 为匹配预设角个位读数而选取'
  if ob.get('z_teeth') and ob.get('Evidence','').startswith('A |')==False:return 'H | 齿形与比例按运动关系选取'
  if ob.get('Evidence'):return cleanup(ob.get('Evidence'))
  if ob.get('Historical_grade','').startswith(('H','B','A')):return cleanup(ob['Historical_grade'])
  if 'H' in ref or sg in ('10','11A','18','19','60','63','70','71','72','75','41','43','24L'):return 'H | 功能等效或隐蔽装配'
  return 'B | 外形或装配按比例重建'
 def figures(v):return ', '.join('%.5f'%x for x in v)
 def axis(ob,i=2):
  return figures(ob.matrix_world.col[i].xyz.normalized())
 def point(ob):return figures(ob.matrix_world.translation)
 def mov(ob):
  ad=ob.animation_data
  if ad:
   for p in ad.drivers:
    if p.data_path in ('rotation_euler','delta_rotation_euler','location','scale','rotation_quaternion'):
     if any(v.targets[0].id==optical for v in p.driver.variables):continue
     yield p.data_path+'['+str(p.array_index)+']',p.driver.expression,p.array_index
   if ad.action and ad.action_slot:
    for la in ad.action.layers:
     for strip in la.strips:
      for chunk in strip.channelbags:
       if chunk.slot_handle!=ad.action_slot.handle:continue
       for p in chunk.fcurves:
        if p.data_path in ('rotation_euler','delta_rotation_euler','location','scale','rotation_quaternion'):yield p.data_path+'['+str(p.array_index)+']','FCurve • '+ad.action.name,p.array_index
  if ob.type in ('MESH','CURVE') and ob.data.shape_keys:
   yield 'shape_keys','限位引线随预置角弯曲' if ob.type=='CURVE' or ob.get('Flex')=='K5' else ('止逆爪回簧随摆角扭转' if 'return wire'in ob.name else '螺旋线变螺距'),2
 rows=sorted(real,key=lambda o:(stage(o),o.name))
 assert len(rows)==sum(1 for o in allvisible if o not in slices)
 drives={};axes=[];ctrl=[];unique=collections.Counter()
 for ob in sorted(O,key=lambda o:o.name):
  if 'Grade16'in ob:del ob['Grade16']
  if 'Motion'in ob:del ob['Motion']
  if 'Drive_status'in ob:del ob['Drive_status']
  if 'Function'in ob:ob['Function']=cleanup(ob['Function'])
  mm=list(mov(ob))
  if mm:
   drives[ob]=mm
   for key,ex,idx in mm:
    ax=axis(ob,idx) if key.endswith(']') and 'rotation_euler' in key else ''
    axes.append([ob.name,key,point(ob),ax,ob.get('Drive',''),ex,ob.parent.name if ob.parent else '',ob.get('Ref','')])
  if ob.animation_data:
   for fc in ob.animation_data.drivers:
    if fc.data_path in ('hide_render','hide_viewport'):continue
    matches=[]
    for var in fc.driver.variables:
     t=var.targets[0];matches.append(var.name+' = '+(t.id.name if t.id else '?')+'.'+t.data_path)
    ctrl.append([ob.name,fc.data_path,fc.array_index,fc.driver.expression,'  |  '.join(matches)])
 for k,ob in enumerate(rows,1):
  ob['Part_id']='P%04d'%k;ob['View_ids']=codes(ob);ob['Evidence']=truth(ob)
 network0=contacts(O);mates=collections.defaultdict(list)
 teeth=[]
 for i,(kind,a,b1,z1,z2,m,ratio) in enumerate(network0,1):
  for aa,bb in [(a,b1),(b1,a)]:mates[aa].append(bb['Part_id']+' '+bb.name)
  pt0=a.matrix_world.translation;pt1=b1.matrix_world.translation
  sep=(pt0-pt1).cross(a.matrix_world.col[2].xyz.normalized()).length if abs(a.matrix_world.col[2].xyz.normalized().dot(b1.matrix_world.col[2].xyz.normalized()))>.99999 else ''
  teeth.append([i,kind,a['Part_id'],a.name,b1['Part_id'],b1.name,z1,z2,round(m,7),round(ratio,11),round(sep,6) if sep!='' else '',a['Ref'],b1['Ref'],a.get('Selector_band','')])
 # The following are not uninterrupted rotary gear pairs and must not be counted
 # in the flank tests. Identify all visible teeth, including the interrupted ones.
 secondary=[]
 def other(kind,u,v,function):
  for x,y in [(u,v),(v,u)]:
   mates[x].append(y['Part_id']+' '+y.name)
  secondary.append([kind,u['Part_id'],u.name,v['Part_id'],v.name,function])
 def named(k):
  return next(v for v in rows if v.name.startswith(k))
 for l in ('λ','φ'):
  other('rack',named(l+'  ·  hobbed rack'),named(l+'  ·  instrument pinion'),'横槽滑架把主摆臂销的轴向分量传给齿条和 20 齿小轮。')
  other('cam',named(l+'  ·  envelope cam'),named(l+'  ·  rolling shoe'),'主凸轮按主夹爪上滚轮中心轨迹反算。')
  other('cam',named(l+'  ·  return cam'),named(l+'  ·  return shoe'),'回程凸轮在另一工作层约束回程摆臂。')
  other('slot',named(l+'  ·  metering roller pin'),named(l+'  ·  pin slot'),'销在横槽内侧向滑动，输出齿条方向的位移。')
  other('preload',named(l+'  ·  extension spring'),named(l+'  ·  return spring stud'),'弹簧连接两摆臂，几何约束下两簧眼距离恒定。未解力。')
 for key in ['Earth','Orbit']:
  wh=next(y for y in O['Impulse • '+key+' ↻'].children_recursive if y.name.startswith('RW •'))
  for hand in ['Push','Lock']:
   dog_tip=next(y for y in O[hand+' • '+key].children_recursive if y.name.startswith('Spring dog'))
   other('pulse',dog_tip,wh,('驱动爪推进棘轮' if hand=='Push' else '止逆爪限制回转')+'。按离散动力学轨迹追踪爪尖。')
 for ix in range(1,4):
  k='C%d  ·  '%ix
  other('detent',named(k+'detent'),named(k+'ratchet '),'锥轮回程时，止逆爪保持棘轮输出。')
  other('clutch',named(k+'friction facing'),named(k+'clutch plate'),'正程摩擦传动，回程允许滑移。未求解实际摩擦系数。')
  other('roller',O['PC  ·  variable spiral cone'],named(k+'roller tyre'),'螺旋锥的一条轨迹驱动一只随动臂。')
 for part in rows:
  if 'Drive segment' not in part.name:continue
  def near(pattern):
   return min((v for v in rows if pattern in v.name),key=lambda v:(part.matrix_world.translation-v.matrix_world.translation).length)
  c=near('Carry pinion 18T')
  disc=next(v for v in part.parent.children if 'Stop disc' in v.name)
  star=next(v for v in c.parent.children if 'Dwell star' in v.name)
  other('intermittent',part,c,'低位过 9 时仅 2 齿参与。完整节圆按 20 齿，两齿共 36°，传递轮进 40°。')
  other('dwell',disc,star,'进位区释放星轮，其余阶段限制传递轴转动。')
 other('spline',O['K3  ·  male hex'],O['K3  ·  broached hex quill'],'内钮经六角配合向滑套传递转角，同时允许轴向位移。')
 for pin in sorted([v for v in rows if v.name.startswith('K3  ·  opposed trunnion')],key=lambda v:v.name):
  other('selector',O['K3  ·  two-start slotted barrel'],pin,'外翼转动使拨销在导耳槽内直移。双槽同时作用在同一止推环。')
 for flank in sorted([v for v in rows if v.name.startswith('K3  ·  thrust flange')],key=lambda v:v.name):
  other('thrust',O['K3  ·  shift fork'],flank,'止推环推移旋转滑套的两侧凸缘。模型保留展示间隙。')
 uncovered=[ob.name for ob in rows if ob.get('z_teeth') and not mates.get(ob)]
 assert not uncovered,uncovered
 save('Contact_links',['接触类别','件 A','名称 A','件 B','名称 B','作用与限制'],secondary)
 save('Pairs',['序','类别','件 A','名称 A','件 B','名称 B','等效齿数或头数 A','等效齿数 B','名义模数 mm','同架相对角比 B/A','平行轴中心距 mm','依据 A','依据 B','仅接入的 K3 档位'],teeth)
 save('Axes',['驱动体','通道','原点 XYZ mm','旋转轴方向','运行关系','执行表达式或曲线','父级','依据'],axes)
 save('Expressions',['对象','通道','下标','表达式','变量取自'],ctrl)
 def item_hint(ob):
  n=ob.name
  for q,label in [
   ('parallel key','平键传递转矩'),('radial pin|axial pin|lever pin','销连接并限位'),('winding|continuous turn','线圈绕组'),('ratchet','棘轮逐齿分度'),
   ('^Stud • helical','螺纹段，随紧固头安装'),('washer| shim|spacer|end float','轴向定位或隔距'),('circlip|retainer|snap ring','轴向限位'),
   ('slotted cap|screw head|hex keeper|headed pin|rivet','压紧或紧固'),('pinion|gear|[0-9]T( |$)|[0-9]T[.]|bevel|planet','啮合传动'),
   ('bush|bearing|liner|oil cup|race','轴系支承或导向'),('journal|arbor|quill|spindle|shaft','支承轮系或传递转角'),('drum|printed strip','数码指示'),
   ('lockwire|safety wire','防松保险丝'),('solder|eyelet|feedthrough|binding post','电气连接点'),('etch|marking|index mark|graduation','读数或辨识标记')]:
   if re.search(q,n,re.I):return label
  return ''
 entries=[];count=collections.Counter()
 for ob in rows:
  family=list(ancestry(ob))
  chain=[v for v in family if v in drives]
  desc='装配中固定'
  if chain:
   top=chain[0];ch,ex,ii=drives[top][0]
   mode={'rotation_euler':'转动','delta_rotation_euler':'叠加转角','scale':'伸缩','location':'位移','shape_keys':'变形'}.get(ch.split('[')[0],'联动')
   desc=mode+' · '+top.name
  elif ob.name.startswith('W  ·  '):desc='线束固定'
  ob['Kinematics']=desc
  ob['Assembly']=ob.parent.name if ob.parent else 'ROOT'
  if mates.get(ob):ob['Mesh_with']=' / '.join(mates[ob])
  feat=ob.get('Fit_H',ob.get('Connection',ob.get('Fit','')))
  how=' → '.join(v.name for v in chain)
  station=next((v.get('Station')or v.get('Station_code') for v in family if v.get('Station')or v.get('Station_code')),'')
  role=item_hint(ob)
  if role:ob['Detail_role']=role
  entries.append([ob['Part_id'],ob.name,stage(ob),ob.get('Function',''),role,ob.get('Evidence'),ob.get('Ref',''),ob['Assembly'],feat,ob.get('Mesh_with',''),station,desc,how,
   point(ob),axis(ob),point(chain[0]) if chain else '',axis(chain[0],ii) if chain and 'rotation_euler' in ch else '',
   chain[0].get('Drive',ex) if chain else '',ob.get('Rim_teeth',ob.get('z_teeth',ob.get('teeth',''))),ob.get('module_mm',''),ob['View_ids'],ob.type,' / '.join(mt.name for mt in ob.data.materials if mt),ob.data.name,
   ' ← '.join(o.name for o in family[1:])])
  count[stage(ob),ob.get('Ref',''),ob['Evidence'],ob.get('Function','')]+=1
  unique[ob['Evidence'][0]]+=1
 save('Parts',['编号','对象名','组件','组用途','局部用途提示','证据分级','参考','安装父级','配合说明','啮合对象','传动站','状态','由内至外运动体','对象原点 XYZ mm','对象局部 Z 方向','第一运动体原点 XYZ mm','第一旋转方向','第一运动关系','齿数','模数 mm','可见工位','类型','材质','数据块','上级装配链'],entries)
 save('Evidence',['组件','资料','等级','用途和限度','对象数'],[[*row,n] for row,n in sorted(count.items())])
 alt=[]
 for ob in sorted(slices,key=lambda x:x.name):
  old=O[ob['Alternate']]
  ob['Part_id']=old['Part_id'];ob['Evidence']=old['Evidence'];ob['View_ids']=codes(ob)
  ob['Ref']=old['Ref'];ob['Kinematics']=old['Kinematics'];ob['Function']='剖切显示 · '+old['Function']
  alt.append([ob.name,ob['Part_id'],old.name,ob['View_ids']])
 save('Sections',['剖切替身','原编号','原件','显示工位'],alt)
 model=dict(objects=len(O),physical_objects=len(rows),data_blocks=len({o.data for o in rows}),instances=len(rows)-len({o.data for o in rows}),kinds=dict(collections.Counter(ob.type for ob in rows)),alternates=len(slices),views=len(subsets),pairs=len(network0),other_links=len(secondary),motions=len(axes),rotating_or_moving=sum(bool([u for u in ancestry(v) if u in drives]) for v in real),grades=dict(unique),unit='mm',libraries=[v.filepath for v in b.libraries],images={im.name:bool(im.packed_file) for im in b.images if im.source=='FILE' and im.users},fonts={fo.name:bool(fo.packed_file) for fo in b.fonts if fo.filepath!='<builtin>' and fo.users})
 assert all(o['Ref'] and o['Function'] and o['View_ids'] for o in rows)
 sc['Model_register']=json.dumps(model,ensure_ascii=False)
 (output/'Model.json').write_text(json.dumps(model,ensure_ascii=False,indent=2),'utf8')
 print('Register',model,flush=True)
 text_block('04 零件检索  |  PARTS','按编号或英文名查找，详见 Checks/Parts.csv。工位列表包含常规整机视图。\n\n'+'\n'.join(f"{ob['Part_id']}   {ob.name}   /   {ob['Evidence'][0]}   /   {ob['Kinematics']}"for ob in rows))
make_register()
