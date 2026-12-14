"""Attribute the landing bench's lost angle without altering the scene.
Reproject all archived states into the measured gear-gap coordinates. Then
vary ONLY the unilateral envelopes in independent zero-initial-state runs.
Never write a solution back into the nominal trajectory or the Blender file.
"""
from pathlib import Path
import os,sys,csv,json,math,hashlib,subprocess,tempfile
import numpy as np
source=Path(__file__).resolve().parent
work=Path(os.environ.get('ASCRATCH',source.parent/'Temp'))
C=source.parent/'Checks'
out=C if 'final' in sys.argv else work
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
 with p.open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def save(n,R):
 with (out/(n+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
  w=csv.DictWriter(f,list(R[0].keys()));w.writeheader();w.writerows(R)
master=sha(C.parent/'Globus-Atlas.blend')
d=json.loads((C/'Landing_topology.json').read_text('utf8'))
assert d['file_sha256'].lower()==master
exe=work/('landing.exe' if os.name=='nt' else 'landing')
env=C/'Landing_envelopes.tsv'
L=env.read_text('utf8').splitlines()
N,M=map(int,L[0].split());geom=[l.split() for l in L[N+1:]]
names=[l.split()[0]for l in L[1:N+1]]
assert names==d['names']
A=np.array([t[3:]for t in geom],dtype=float)
lim=np.array([t[1:3]for t in geom],dtype=float)
ids=[int(t[0])for t in geom]
assert ids==[p['id'] for p in d['links']]
groups={'LM 0→T':[96,97,98],'T→S→K':[1,2],'K→L5 / D05→G':[3,4,7],'D05':[72,73,74,75],
 'K→L7':[5,6],'D07':[80,81,82,83],'J7 / J8':[15,16,17],'D08':[84,85,86,87],
 'D08→外套':[8],'球内联动':[100,101,102]}
assert sorted(sum(groups.values(),[]))==sorted(ids)
I,X,Y=[names.index(k)for k in ('T','G','P')]
Q=np.eye(N)[[X,Y]]-np.asarray(d['nullspace'])[[X,Y],None]*np.eye(N)[I]
# A has redundant rows at differential planets. The minimum norm solution
# splits the coefficients symmetrically. This is an angular identity only.
W=np.linalg.lstsq(A.T,Q.T,rcond=None)[0]
assert np.linalg.norm(A.T@W-Q.T,np.inf)<1.e-11
record=rows(C/'Landing_trace.csv')
u=np.array([[r['rad_'+k]for k in names] for r in record],float)
t=np.array([r['seconds']for r in record],float)
phi=u@A.T
assert max((-phi-lim[:,0]).max(),(phi-lim[:,1]).max())<1.e-7
tot=np.degrees(u@Q.T)
byset={g:np.degrees(phi[:,ix]@W[ix])for g,r in groups.items() for ix in [[ids.index(i)for i in r]]}
err=np.max(abs(sum(byset.values())-tot))
assert err<1.e-8 and len(record)==3841
R=[]
for g,p in byset.items():
 a=p[int(np.argmin(abs(t-32)))];b=p[-1]
 R.append(dict(stage=g,pairs=' '.join(map(str,groups[g])),G_out_error_deg=a[0],P_out_error_deg=a[1],
  G_return_error_deg=b[0],P_return_error_deg=b[1],G_envelope_deg=np.max(abs(p[:,0])),P_envelope_deg=np.max(abs(p[:,1]))))
save('Lash_by_stage',R)
save('Lash_by_pair',[dict(pair=k,G_deg_per_pitch=W[j,0]*360,P_deg_per_pitch=W[j,1]*360,
  final_phase_pitch=phi[-1,j]/math.tau,final_G_deg=math.degrees(phi[-1,j]*W[j,0]),final_P_deg=math.degrees(phi[-1,j]*W[j,1]))for j,k in enumerate(ids)])
def trial(root,g,f,mask):
 args=[]
 for j,original in enumerate(geom):
  row=original.copy()
  if ids[j]in mask:row[1:3]=[str(float(x)*f) for x in row[1:3]]
  args.append(' '.join(row))
 table=root/'test.tsv';table.write_text('\n'.join(L[:N+1]+args)+'\n','utf8')
 cmd=[str(exe),str(table),str(root/'s'),'4800','64','32','74','12','1','.1','0']
 subprocess.run(cmd,check=True,stdout=subprocess.PIPE)
 a=rows(root/'s_summary.csv')[0];r={k:float(x)for k,x in a.items()}
 assert r['energy_error_J']<1.e-6 and r['pitch_violation']<1.e-6 and r['arm_back_during_out_deg']<1.e-6 and r['hold_drift_deg']<1.e-6
 assert r['loaded']==29 and 1.5<r['t_out_s']<32<r['t_home_s']<64 and abs(r['arm_end_deg'])<1.e-8
 result=dict(stage=g,factor=f,pairs=' '.join(map(str,mask)),G_out_error_deg=r['carrier_at_reverse_deg']-74,
  P_out_error_deg=r['pole_at_reverse_deg']-74/16,G_return_error_deg=r['carrier_end_deg'],P_return_error_deg=r['pole_end_deg'],
  t_out_s=r['t_out_s'],t_home_s=r['t_home_s'],arm_reversal_deg=r['arm_back_during_out_deg'],
  energy_residual_J=r['energy_error_J'],bound_error_pitch=r['pitch_violation'])
 print(g,f,*(round(result[k],7)for k in ('G_return_error_deg','P_return_error_deg','t_out_s')),flush=True)
 return result
with tempfile.TemporaryDirectory(dir=work)as td:
 root=Path(td)
 tests=[trial(root,'全部',f,ids)for f in (1.,.75,.5,.25,.1,.02)]
 assert max(abs(tests[0][k]-tot[-1,j]) for j,k in enumerate(('G_return_error_deg','P_return_error_deg')))<1.e-7
 tests.extend(trial(root,g,.1,mask)for g,mask in groups.items())
save('Lash_sensitivity',tests)
report=dict(sha256=master,envelopes_sha256=sha(env),trace_sha256=sha(C/'Landing_trace.csv'),states=len(record),
  group_reconstruction_max_deg=err,steps=len(tests)*4800*64,runs=len(tests),
  simultaneous_scaling=tests[:6],worst_energy_error_J=max(x['energy_residual_J'] for x in tests),
  method='Minimum-norm decomposition of actual pose minus ideal per T. Split over redundant planet pairs is a convention. The separate numerical clearance scalings are counterfactuals. No re-machining, collision certification, preload, historical tolerance or back-drive threshold is inferred from them.')
(out/'Lash.json').write_text(json.dumps(report,indent=1,ensure_ascii=False),'utf8')
