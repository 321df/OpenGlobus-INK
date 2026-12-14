import bpy,json,os,sys
from pathlib import Path
S=Path(__file__).resolve().parent.parent;sys.path.insert(0,str(S))
from bench_pose import Bench
work=Path(os.environ.get('ASCRATCH',S.parent/'Temp'))
src=S.parent/'Checks'
playback=Bench(src)
# Compare the actual, assembled world matrices, including the unloaded
# indicators, with the independent implementation in the offline viewer.
obs=[o for o in bpy.context.scene.objects if o.type in ('MESH','CURVE','FONT')and not o.hide_render]
def read():
 return [[c for row in list(o.matrix_world)[:3] for c in row]for o in obs]
report=dict(parts=[o.name for o in obs],poses=[])
for i in (0,98,111,131,170,762,1183,1504,1517,1671,1923,1954,2038,2528,3039,3357,3791):
 playback.apply(i)
 report['poses'].append((i,read()))
(work/'Web_dynamics.json').write_text(json.dumps(report,ensure_ascii=False,separators=(',',':')),'utf8')
print('Bench sampling',len(report['poses']),len(obs))
