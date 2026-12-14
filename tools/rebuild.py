"""Rebuild public Blender projects and/or the browser replica from the repository root."""
from pathlib import Path
import argparse, os, shutil, subprocess, sys
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--blender',default=os.environ.get('BLENDER','blender'))
parser.add_argument('--jobs',type=int,default=6)
parser.add_argument('--only',choices=['all','atlas','assembly','bench','web','pictures'],default='all')
parser.add_argument('--pictures',action='store_true')
args=parser.parse_args()
def want(stage):
    return args.only in ('all',stage)
stage=root/'Temp'
stage.mkdir(exist_ok=True)
env={**os.environ,'ASCRATCH':str(stage),'OPENBLAS_NUM_THREADS':'1','PYTHONUTF8':'1'}
env.setdefault('INK_DEPS',str(root/'Source/Deps'))
def call(*cmd):
    print('>',*cmd,flush=True)
    subprocess.run(cmd,cwd=root,env=env,check=True)
def blend(script,*extra,scene='Globus-Atlas'):
    path=root/(scene+'.blend')
    if not path.is_file():raise FileNotFoundError(path)
    call(args.blender,'-b','-Y',str(path),'-t',str(args.jobs),'--python-exit-code','1','-P',str(root/(script+'.py')),'--',*extra)
if want('atlas'):
    blend('Source/build','release',scene='Source/Base/Globus-Landing')
if want('assembly'):
    blend('Assembly/Source/extract')
    blend('Assembly/Source/compose')
    blend('Assembly/Source/verify',scene='Globus-Assembly')
if want('bench'):
    blend('Source/bench_export','save')
    blend('Source/bench_play','save')
    blend('Source/bench_play','verify',scene='Globus-Bench')
if want('web'):
    blend('Source/Web/export')
    blend('Source/Web/bench_check')
    npm=shutil.which('npm.cmd' if os.name=='nt' else 'npm')
    if not npm:raise SystemExit('Install Node.js and npm.')
    for task in ['build','verify']:call(npm,'--prefix','Source/Web','run',task)
if args.pictures or args.only=='pictures':
    blend('Source/shoot','photos')
    blend('tools/preview',scene='Globus-Assembly')
    call(sys.executable,'tools/encode_preview.py')
