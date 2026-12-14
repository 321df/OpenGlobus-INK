"""Replay both independent numerical fixtures and check physically relevant outputs."""
from pathlib import Path
import argparse,csv,subprocess,math,sys,tempfile
ROOT=Path(__file__).resolve().parents[1]
def run(exe,case,where,params):
    prefix=where/case
    cmd=[str(exe),str(prefix)]+params.split()
    if case=='landing':
        cmd.insert(1,str(ROOT/'Checks/Landing_envelopes.tsv'))
    subprocess.run(cmd,check=True,cwd=ROOT/'Source/Drive/Engine')
    with (where/(case+'_summary.csv')).open(encoding='utf-8-sig') as fp:
        return next(csv.DictReader(fp))
def expect(row,field,value,atol):
    if not math.isclose(float(row[field]),value,abs_tol=atol):
        raise ValueError(f'{field} = {row[field]}, expected {value} ± {atol}')
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--bin',type=Path,default=ROOT/'build')
    ap.add_argument('--landing-only',action='store_true')
    args=ap.parse_args()
    def exe(name):
        return args.bin.resolve()/(name+('.exe' if sys.platform=='win32' else ''))
    with tempfile.TemporaryDirectory() as tmp:
        a=run(exe('landing'),'landing',Path(tmp),'4800 64 32 74 12 1 0.1 0')
        for k,v in {'t_out_s':25.2652,'t_home_s':55.9256,'arm_end_deg':0,'carrier_end_deg':1.56847,'pole_end_deg':2.06319,'peak_A':0.12864,'loaded':29}.items():
            expect(a,k,v,.002)
        print('Landing reference OK',flush=True)
        if args.landing_only:return
        b=run(exe('coupled'),'clock',Path(tmp),'34 4800 60 27 27 0.1 0.1 0 1 none 256 48 0.03 0.46 12 17 1.5 0.002 12 0.00018 0.0017 0.004 0.00016 6 0 0.000135 0.25 0.0015')
        for k in ('Earth_steps','Orbit_steps'):expect(b,k,34,0)
        for k in ('miss_E','miss_O','extra_E','extra_O','back_E','back_O'):expect(b,k,0,0)
        print('Clock reference OK. Both ratchets advanced 34 teeth.')
if __name__=='__main__':main()
