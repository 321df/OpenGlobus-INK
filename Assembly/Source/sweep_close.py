"""Swept surface intersections for new closure pose. Check fastener spin separately."""
from timing import *
import subprocess
data={int(k):d for k,d in json.loads((W/'orbited.json').read_text('utf8')).items()}
xyz=np.array([d['mat']for d in data.values()])
assert np.max(abs(xyz-np.load(W/'closed.npy')))<.00005
lo=np.array([[0]*3]+[d['lo'] for d in data.values()])
hi=np.array([[0]*3]+[d['hi'] for d in data.values()])
assert max(hi.max(0)-lo.min(0))<520.
n=0
with open(W/'orbited.txt','w')as out:
 for s in shots[22:24]:
  base=list(s['stock'])
  for q in moves:
   if q['shot']!=s['id']:continue
   a=q['w'];d=abs(a)-1;assert d<=2 and np.sign(q['delta'][d])==np.sign(a)
   b=np.array(base)
   for i in q['parts']:
    check=np.ones(len(b),dtype=bool)
    for axis in range(3):
     if axis!=d:check&=(lo[b,axis]<=hi[i,axis]+.001)&(hi[b,axis]>=lo[i,axis]-.001)
    for j in b[check]:
     x,y=(i,j)if a>0 else(j,i);print(x,y,d,520,file=out);n+=1
   base+=q['parts']
r=subprocess.run([str(W/'swept.exe'),'orbited.txt','orbited.bin'],cwd=W,check=True,capture_output=True)
print(r.stdout.decode())
hits=(W/'hits.txt').read_text().splitlines()
print('pairs',n,'intersections',hits[:12])
(C/'Closure.json').write_text(json.dumps(dict(frame=1791,scope='After 1082 pulses. Axis-aligned finite sweep on projected AABB candidates with 520 mm reach, sufficient to cover the full span. Screw spin checked separately.',pairs=n,hits=hits,geometry=sha(W/'orbited.bin')),indent=1),'utf8')
assert not hits
