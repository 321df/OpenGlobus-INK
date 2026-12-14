"""Acquire the public reference *numeric grids* and vector features needed to redraw the map.
No photographs, external 3D assets or scans. Optional: the final lithograph is already in the .blend."""
from pathlib import Path
import os,sys,urllib.request,hashlib,json,zipfile,concurrent.futures
HERE=Path(__file__).resolve().parent
CACHE=Path(os.environ.get('ASCRATCH',HERE.parent/'Temp'))/'cartography'
CACHE.mkdir(exist_ok=True,parents=True)
def loadjob(job):
 name,web=job;target=CACHE/name
 if target.exists():
  check(name,target.read_bytes());return
 for url in web:
  try:
   with urllib.request.urlopen(url,timeout=90) as rr: dat=rr.read()
   if name.endswith('grd'):assert dat[:4]==b'\x89HDF' or dat[:3]==b'CDF'
   if name.endswith('zip'):assert dat[:2]==b'PK'
   check(name,dat)
   target.write_bytes(dat)
   print(name,len(dat),url,flush=True)
   return
  except Exception as e:print('skip',url,e,flush=True)
 raise RuntimeError('No mirror returned the expected format for '+name)
ds='ETOPO2v2g_f4_netCDF.zip'
jobs=[(ds,['https://www.ngdc.noaa.gov/mgg/global/relief/ETOPO2/ETOPO2v2-2006/ETOPO2v2g/netCDF/'+ds])]
for g in ('land','lakes','rivers_lake_centerlines','geographic_lines'):
 zn='ne_50m_'+g+'.zip'
 jobs.append((zn,['https://naturalearth.s3.amazonaws.com/50m_physical/'+zn,'https://naciscdn.org/naturalearth/50m/physical/'+zn]))
expected=json.loads((HERE/'relief_sha256.json').read_text('utf8'))
def check(name,data):
 if hashlib.sha256(data).hexdigest()!=expected[name]:
  raise ValueError('Unexpected archive, check against project source: '+name)
def verify():
 for name,_ in jobs:check(name,(CACHE/name).read_bytes())
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(loadjob,jobs))
 verify()
 print('Verified',len(jobs),'geographic sources')
