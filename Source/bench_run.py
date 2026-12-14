"""Use measured phase envelopes of Atlas gears. Requires the same saved file as bench_export.py and flanks.py."""
import csv,subprocess,sys,os,json,hashlib,math
from pathlib import Path
S=Path(__file__).resolve().parent
work=Path(os.environ.get('ASCRATCH',S.parent/'Temp'))
final='final' in sys.argv
out=S.parent/'Checks' if final else work
data=json.loads((out/'Landing_topology.json').read_text('utf8'))
def csvin(path):
 with path.open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def prepare(source):
 refs=csvin(source)
 path=out/'Landing_envelopes.tsv'
 report=[]
 with path.open('w',encoding='utf8')as f:
  print(len(data['names']),len(data['links']),file=f)
  for name,row in zip(data['names'],data['matrix_kg_m2']):print(name,*row,file=f)
  for link in data['links']:
   j=link['id'];grp=refs[j-1]
   assert grp['part_A']==link['A']and grp['part_B']==link['B'],(j,grp['part_A'],link['A'])
   if int(grp['binds'])or int(grp['no_flank']):raise ValueError(grp)
   # Take the smaller safe angle on each side over the observed phases.
   # A 1% numerical reserve is applied to both. This is a conservative
   # constant gap approximation, not a load-dependent gear stiffness.
   w=link['teeth'][1]
   m=math.radians(float(grp['min_minus_deg']))*w*.99
   p=math.radians(float(grp['min_plus_deg']))*w*.99
   assert .00001<m<2. and .00001<p<2.
   print(j,m,p,*link['row'],file=f)
   report.append([j,link['A'],link['B'],int(grp['phases']),w,m,p,m/(math.tau),p/(math.tau)])
 with (out/'Landing_clearance.csv').open('w',encoding='utf-8-sig',newline='')as f:
  g=csv.writer(f);g.writerow(['id','A','B','sample_count','Z_B','lower_rad_x_pitch','upper_rad_x_pitch','lower_pitch','upper_pitch']);g.writerows(report)
 return path
if __name__=='__main__':
 table=prepare(out/('Flanks.csv'if final else sys.argv[1]))
 print('TABLE',table,flush=True)
def margins(path):
 import numpy as np
 from scipy.optimize import linprog
 n=len(data['names'])
 a=np.asarray([x['row'] for x in data['links']],float)
 c=np.asarray([r.split()[1:3] for r in path.read_text('utf8').splitlines()[1+n:]],float)
 assert np.linalg.matrix_rank(a)==n-1
 # With the landing arm held, offsets from the ideal ratio form a
 # bounded polytope. Compute their separate extrema, not a simultaneous pose.
 b=[(None,None)]*n;b[data['names'].index('T')]=(0,0)
 ideal=np.asarray(data['nullspace'])
 assert np.linalg.norm(a@ideal,np.inf)<1.e-9
 bounds=[]
 for name,e in zip(data['names'],np.eye(n)):
  lo,hi=0.,0.
  if name!='T':
   A=np.vstack([-a,a]);B=c.T.ravel()
   def solve(u):
    r=linprog(u,A_ub=A,b_ub=B,bounds=b,method='highs')
    if not r.success or (A@r.x-B).max()>1.e-7:raise ArithmeticError(r)
    return math.degrees(r.fun)
   lo,hi=solve(e),-solve(-e)
  bounds.append(dict(axis=name,min_deg=lo,max_deg=hi,span_deg=hi-lo,ideal_per_T=ideal[len(bounds)]))
 write('Landing_bounds',bounds)
 return bounds
def write(tag,rows):
 with (out/(tag+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  g=csv.DictWriter(f,list(rows[0]));g.writeheader();g.writerows(rows)
jobs={
 'nominal':(4800,64,32,74,12,1,.1,0),
 'half_dt':(9600,64,32,74,12,1,.1,0),
 'quarter_dt':(19200,64,32,74,12,1,.1,0),
 'early':(4800,34,17,74,12,1,.1,0),
 'lower':(4800,34,17,36,12,1,.1,0),
 'middle':(4800,44,22,55,12,1,.1,0),
 'drag70':(4800,64,32,74,12,.7,.1,0),
 'drag130':(4800,64,32,74,12,1.3,.1,0),
 'load4':(4800,64,32,74,12,1,.4,0),
 'off':(4800,9,5,74,0,1,.1,0),
 'open96':(4800,9,5,74,12,1,.1,96),
 'open98':(4800,9,5,74,12,1,.1,98),
 'open01':(4800,9,5,74,12,1,.1,1)}
def digest(path):
 return hashlib.sha256(path.read_bytes()).hexdigest()
def run_all(table):
 import numpy as np
 bounds=margins(table)
 print('FREE PLAY',bounds[0],bounds[4],flush=True)
 assert len(data['names'])==27 and len(data['links'])==29
 if final:
  assert digest(S.parent/'Globus-Atlas.blend').lower()==data['file_sha256'].lower()
  stamp=json.loads((out/'Run_gear.json').read_text('utf8'))
  assert stamp['sha256'].lower()==data['file_sha256'].lower(),'Finish the 64 phase gear test on this file first'
 exe=work/('landing.exe' if os.name=='nt' else 'landing')
 results={};full=[];pairs=[];tracks=[];vectors=[];bank={}
 z=np.array([r['ideal_per_T']for r in bounds])
 lo=np.array([r['min_deg']for r in bounds]);hi=np.array([r['max_deg']for r in bounds])
 def near(x,a,tol=1.e-6):
  assert abs(x-a)<=tol,(x,a,tol)
 for key,args in jobs.items():
  temp=work/('Trial_'+key)
  saved=temp.with_suffix('.csv');sfile=Path(str(temp)+'_summary.csv');pfile=Path(str(temp)+'_pairs.csv')
  if 'reuse' not in sys.argv:subprocess.run([str(exe),str(table),str(temp),*map(str,args)],check=True)
  row=csvin(sfile)[0]
  r={x:float(v)for x,v in row.items()}
  results[key]=r
  lines=csvin(saved)
  assert len(lines)==args[1]*60+1 and r['Hz']==args[0] and r['steps']==args[0]*args[1]
  poses=np.asarray([[q['rad_'+name] for name in data['names']]for q in lines],float)
  assert np.isfinite(poses).all()
  tbase=np.array([[r['seconds'],r['command_V'],r['current_A'],r['omega_motor_rad_s'],r['battery_J']]for r in lines],float)
  bank[key]=dict(start=sum(len(x)for x in vectors),count=len(lines),test=r)
  vectors.append(np.concatenate((tbase,poses),axis=1))
  T=poses[:,data['names'].index('T')]
  assert min(T)>=-1.e-8 and max(T)<=math.radians(r['limit_deg'])+1.e-8
  if not r['cut']:
   free=np.degrees(poses-np.outer(T,z))
   assert (lo-free).max()<1.e-5 and (free-hi).max()<1.e-5,(key,free.min(axis=0),free.max(axis=0))
  assert r['pitch_violation']<1.e-6 and r['energy_error_J']<1.e-6 and r['positive_contact_work_J']<1.e-6
  assert r['arm_back_during_out_deg']<.0001 and r['hold_drift_deg']<.0001
  if key in ('open96','open98','off'):
   near(np.abs(poses[:,[0,4,8]]).max(),0)
   if key=='off':near(np.abs(poses).max(),0)
  elif key=='open01':
   near(np.abs(poses[:,[0,4,9]]).max(),0)
   assert r['arm_at_reverse_deg']>1
  elif key=='early':
   assert r['t_out_s']==-1 and 30<r['arm_at_reverse_deg']<65 and r['t_home_s']>17
  elif key!='drag130':
   assert r['loaded']==len(data['links']) and 1.5<r['t_out_s']<=r['reverse_s']<r['t_home_s']<=args[1],(key,r)
   near(r['arm_at_reverse_deg'],r['limit_deg'])
   near(r['arm_end_deg'],0.)
  full.append(dict(trial=key,**row))
  for b in csvin(pfile):pairs.append(dict(trial=key,**b))
  if key=='nominal':
   (out/'Landing_trace.csv').write_bytes(saved.read_bytes())
  tracks.extend(dict(trial=key,**{k:l[k]for k in list(l)[:11]})for l in lines[::6])
  if 'keep' not in sys.argv:
   for p in (saved,sfile,pfile):p.unlink()
 errors={}
 for key in ('half_dt','quarter_dt'):
  errors[key]={}
  for label in ['t_out_s','t_home_s','carrier_at_reverse_deg','pole_at_reverse_deg','carrier_end_deg','pole_end_deg','peak_A']:
   e=abs(results[key][label]-results['nominal'][label]);errors[key][label]=e
   assert e<.003,(key,label,e)
 write('Landing_runs',full);write('Landing_contacts',pairs);write('Landing_plot',tracks)
 report={'file_sha256':data['file_sha256'],'trials':len(full),'integrated_steps':sum(int(x['steps'])for x in full),
  'flank_table_sha256':digest(table),'cpp_sha256':digest(S/'landing.cpp'),'mass_parts':sum(data['counts']),
  'trace_Hz':60,'time_0':'input applied at 1.5 s','nominal':results['nominal'],'convergence_absolute':errors,
  'max_gap_excess_pitch':max(r['pitch_violation']for r in results.values()),
  'max_energy_error_J':max(r['energy_error_J']for r in results.values()),
  'note':'Model test. No historical motor, bearing, damping or tolerance data. Zero-speed clamped carriers. No claim for impact force convergence.'}
 import gzip,base64
 # Keep all 27 solved positions. Durations are in seconds, angles in radians.
 # The raw CSVs and hashes stay accessible without opening the 3D viewer.
 assets=out/'WebData' if not final else S.parent/'Viewer'/'data'
 assets.mkdir(parents=True,exist_ok=True)
 raw=np.ascontiguousarray(np.vstack(vectors),dtype='<f4')
 packed=base64.b64encode(gzip.compress(raw.tobytes(),compresslevel=6,mtime=0)).decode('ascii')
 info=dict(index=bank,columns=['s','V','A','rad_s','J']+data['names'],bounds=bounds,
  components=sum(data['counts']),sha=data['file_sha256'],joints=data['roots'],contacts=len(data['links']))
 (assets/'landing.js').write_text('globalThis.AtlasBench='+json.dumps(info,separators=(',',':'),ensure_ascii=False)+';\nGA_chunk("landing","'+packed+'");\n','utf8')
 (out/'Landing.json').write_text(json.dumps(report,indent=1),'utf-8')
 print('PASS',report['trials'],'runs',report['integrated_steps'],'steps',flush=True)
if __name__=='__main__' and 'prepare' not in sys.argv:run_all(table)
