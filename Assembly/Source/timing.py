"""24 fps motion schedule. All distances are in mm. Pre-stage every rigid part. No mid-shot visibility keys."""
from pathlib import Path
import numpy as np,sys,os,math,json,hashlib,collections
S=Path(__file__).resolve().parent;U=S.parent;A=U.parent;K=A/'Source';C=U/'Checks'
W=Path(os.environ.get('ASCRATCH',U/'Temp'));W.mkdir(exist_ok=True)
score=json.loads((S/'score.json').read_text('utf8'));shots=score['shots'];moves=score['moves']
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def shot(f):return next(x for x in shots if f<=x['end'])
fps=24;frames=score['total']
def smooth(t):
 x=np.clip(t,0,1);return x*x*(3-2*x)
t=np.arange(1,frames+1);travel=74*(smooth((t-835)/108.)-smooth((t-950)/108.)+smooth((t-1794)/121.))
def phase(q):
 return {1:.61,6:.67,23:.76,24:.29}[q['shot']]
def matrices(meta):
 ids=sorted(meta)
 delta=np.zeros((len(ids)+1,frames,3),dtype=np.float64)
 vis=np.zeros((len(ids)+1,frames),dtype=bool)
 spin={}
 for q in shots:vis[q['stock'],q['first']-1:q['end']]=True
 for q in moves:
  ids=q['parts'];a=q['f'];b=q['last'];e=shots[q['shot']-1]['end']
  first=shots[q['shot']-1]['first']
  vis[ids,first-1:e]=True
  z=(t[a-1:b]-a)/(b-a)
  v=np.array(q['delta']);L=np.linalg.norm(v)
  y=1-smooth(z)
  if q['spin']:
   pitch,depth=q['spin']
   s=phase(q)
   stroke=depth*(1-smooth((z-s)/(1-s)))
   dy=stroke+(L-depth)*(1-smooth(z/s))
   if q['shot']==24:dy=stroke+(L-depth)*np.maximum(0,1-z/.29)**2
   y=dy/L
   for i in ids:
    if meta[i]['name'].startswith(('Slotted cap','Stud • helical')):
     spin[i]=np.zeros(frames)
     spin[i][first-1:a-1]=stroke[0]*2*math.pi/pitch
     spin[i][a-1:b]=(stroke/pitch)*2*math.pi
  delta[ids,first-1:a-1,:]=v
  delta[ids,a-1:b,:]=y[:,None]*v[None,:]
 return delta,vis,spin
def camera(f,q):
 a=(f-q['first'])/(q['end']-q['first'])
 if q['id'] in (7,8,11,12,13,15,16,22,23):
  # Matched compositions. Short acceleration ramps soften the velocity change at the joins.
  a=(f-q['first']+.5)/(q['end']-q['first']+1)
  u=float(.26*a+.74*smooth(a))
 else:u=float(.48*a+.52*smooth(a)) if q['id'] not in (14,25) else float(smooth(a))
 def lerp(a,b):return np.array(a)*(1-u)+np.array(b)*u
 aim=lerp(q['origin'],q['endpt']);z=lerp(q['v0'],q['v1']);z=z/np.linalg.norm(z)
 x=np.cross(q['up'],z);x/=np.linalg.norm(x);y=np.cross(z,x)
 w=q['width'][0]*(q['width'][1]/q['width'][0])**u;d=w*q['mm']/36
 if q['id']==24:aim[1]+=1.2*(1-smooth((f-1753)/16))
 return aim+z*d,np.array([x,y,z]).T,d,d+lerp(*q['focus'])

# Atlas Direct input. Two physical 1 Hz channels, 90.11 minute period. Controlled stops at whole seconds.
def orbit_clock(f):
 if f<=1076:return 0.
 if f<1196:return (f-1076)/24.
 if f<1292:return 5.+(f-1196)/384.
 if f<1382:return 5.25+(f-1292)/24.
 if f<1514:return float(round(9+(541-9)*(f-1382)/132))
 if f<1634:return float(round(541+(1082-541)*(f-1514)/120))
 return 1082.
clock=np.array([orbit_clock(f)for f in t])
def channels():
 # Timing is discrete above 9 seconds. Each sampled settled pose uses the true whole-tooth offset.
 # Absolute fast wheel angles remain unwrapped to retain downstream rotation counts.
 s=np.minimum(clock,9.)
 plus=np.maximum(clock-9.,0.)
 with np.load(K/'Drive/Pulse4800.npz')as f:
  q={k:np.interp(s*4800,f['tick'],f[k])for k in f.files if k!='tick'}
 for k in ['E','O','pinO']:q[k]+=plus*math.tau/60
 d=np.genfromtxt(K/'Drive/Direct.csv',names=True,delimiter=',',encoding='utf8')
 for k in ['stepE','stepO','IE','IO','brakePin','drivePin']:
  q[k]=np.interp(s,d['s'],d[k])
 for k in ['stepE','stepO']:q[k]+=plus
 return q
