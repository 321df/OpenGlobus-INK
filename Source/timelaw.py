"""Functional kinematic model of the three-rate feedback. Its nominal parameters
are documented as INK family data. Mechanical equivalents are marked H.
Each step is one second; sixty steps on the solenoid input shaft.
"""
import period as pc
for key,val0,lo0,hi0,explain0 in [
 ('Minutes',90.,86.,96.,'白字整分鼓。另见第 19、20、24 工位。'),
 ('Tenths',1.,0.,9.,'红字十分位。'),
 ('Fine',1.,0.,9.,'红字百分位。第一帧停机联调时可连续转动，运行按整格。'),
 ('Band',3.,1.,3.,'外翼指向。1 选整分，2 选十分位，3 选百分位。'),
 ('Add_steps',0,0,5811,'整秒输入。5,811 步对应 96.85 分，手动加步不重复求解电磁力。')]:
 flt(cfg,key,val0,lo0,hi0,explain0);sources[key]=val(cfg,key)
prop('extra','floor(Add_steps+.5) if Manual else 0')
prop('Stopped','1 if Manual and frame==1 and extra==0 else 0')
prop('SelectK','min(3,max(1,Band)) if Stopped else min(3,max(1,floor(Band+.5)))')
prop('IndexK','(-4-16*(SelectK-2)+2*(SelectK-2)**2)*pi/180')
prop('SlideK','.936*(3-SelectK)')
prop('Whole','Minutes if Stopped and SelectK==1 else floor(Minutes+.5)')
prop('Tenth','Tenths if Stopped and SelectK==2 else floor(Tenths+.5)')
prop('Range','Fine if Stopped and SelectK==3 else floor(Fine+.5)')
prop('WholeBack','96-Whole')
prop('Period_min','Whole+.1*Tenth+.01*Range')
prop('Nominal','1 if Period_min>=86.84999 and Period_min<=96.85001 else 0')
knames=('WholeBack','Tenth','Range')
for i0,name0 in enumerate(knames,1):
 # Digit motion as seen at the three output stages of the selector.
 prop('Pitch%d'%i0,'%.14g*(%s-%d)'%(pc.PITCH,name0,pc.MID[i0-1]))
 prop('Level%d'%i0,'floor('+name0+'+.5)')
 prop('Adj%d'%i0,'%d*pi*(%s-%d)'%(2 if i0==1 else -2,name0,pc.MID[i0-1]))
prop('FineIn','Adj3')
prop('WheelK','Adj1+Adj2+Adj3')
dep(overrun,'delta_rotation_euler',2,'(extra%60)*(pi/30)',**exprvars('extra'))
prop('Ticks','max(0,pulseO+2*pi)+extra*(pi/30)')
prop('Base','Ticks/96')
prop('Yd','(max(0,pulseE+2*pi)+extra*(pi/30))*60/84952')
for p0 in ('Orbit','Earth'):
 dep(O['Impulse • '+p0+' ↻'],'delta_rotation_euler',2,'(extra%60)*(pi/30)',**exprvars('extra'))
prop('Iter0','10*Ticks/(2*pi*max(1,Period_min))')
def lawexpr(name,valexpr,span):
 d=pc.BRK;d1=span-d;a=valexpr
 expression=f'(min({a},{d})**2/{2*d}+max(0,{a}-{d})-max(0,{a}-{d1:.14g})**2/{2*d})/{d1:.14g}'
 assert len(expression)<252,len(expression)
 prop(name,expression)
for it in range(10):
 ex='Iter%d'%it
 ax=[]
 for spec0 in pc.cams:
  nm='u%d%d'%(it,spec0.i)
  ee=ex+'+%.14g'%spec0.phase
  prop(nm,'('+ee+')-floor('+ee+')')
  lawexpr(nm+'h','min('+nm+',%.14g)'%pc.RISE,pc.RISE)
  prop(nm+'g',f'floor({ee})+{nm}h-%.13g'%pc.smooth(min(spec0.phase,pc.RISE),pc.RISE))
  ax.append(nm+'g')
 a0,b0,c0=ax
 if it<9:prop('Iter%d'%(it+1),f'10*Base/(2*pi)+{a0}*WholeBack/96-{b0}*Tenth/960-{c0}*Range/9600')
for jj,h0 in enumerate(ax):
 prop('Lift%d'%(jj+1),h0+'*(2*pi)*'+knames[jj])
prop('Min','Base+Lift1/960')
prop('Ten','Min-Lift2/9600')
prop('V','Ten-Lift3/96000')
prop('CamA','10*V')
for aa in pc.cams:
 i0=aa.i;key=knames[i0-1];nm='u9%d'%i0
 lawexpr('fall%d'%i0,'max(0,'+nm+'-%.14g)'%pc.RISE,1.-pc.RISE)
 prop('Neutral%d'%i0,'acos(((%.12g+%.12g*%s)**2-%.12g)/%.12g)-%.12g'%(pc.offset(0),pc.offset(1)-pc.offset(0),key,pc.RARM**2+pc.REACH**2,2*pc.RARM*pc.REACH,pc.start(aa.level)))
 prop('Swing%d'%i0,('Neutral%d+(%sh-fall%d)*%.15g*%s'%(i0,nm,i0,aa.unit,key)))
 prop('Pillar%d'%i0,f'(-Swing{i0})*{aa.teeth[0]}/{aa.teeth[1]}')
 prop('Hold%d'%i0,'Lift%d*%d/%d'%(i0,aa.sign*aa.strokes,aa.wheel))
 # Roll local paths by integrating geometric travel in the shaft frame.
 # Encoder keys ensure all poses work offline, with native Blender expressions.
 def rolllaw(a,keyid):
  count=8192
  v=np.arange(count)*tau/count;p=a.pts(v)
  ds=abs(np.roll(p,-1)-np.roll(p,1))/(4*pi/count);f=np.fft.rfft(ds/pc.RROLL-1)/count
  out=[]
  for j in range(1,44,4):
   frag=[]
   for h in range(j,j+4):
    co=f[h]*2/h
    frag.append('%.10g*sin(%d*CamA)+%.10g*(cos(%d*CamA)-1)'%(co.real,h,co.imag,h))
   key0='rr%d_%d'%(keyid,j)
   prop(key0,'+'.join(frag));out.append(key0)
  prop('rr%d'%keyid,'%.12g*CamA+'%(f[0].real)+'+'.join(out))
 terms=[]
 for h in range(11 if i0==1 else 10):
  keyid=20*i0+h;rolllaw(pc.cam(i0,h),keyid)
  terms.append(f'rr{keyid}*(Level{i0}=={h})')
 prop('Race%d'%i0,'+'.join(terms)+'-Swing%d'%i0)
