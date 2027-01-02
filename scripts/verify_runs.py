"""Verify the fixed ABACUS historical performance matrix with Python 3, standard library only.

Run `python verify_runs.py path/to/abacus-cpu-project` or run from this checkout without arguments.
This verifies archived observations, without running the ABACUS executables.
"""
from pathlib import Path
from statistics import median
import argparse, csv, json, math, re, sys

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('repo', nargs='?', type=Path, default=Path(__file__).resolve().parents[1])
p.add_argument('--csv',type=Path, help='Optional path for independent summary')
args = p.parse_args()
base = args.repo / 'data/final'
read = lambda path:path.read_text(encoding='utf-8')
summary = json.loads(read(base / 'summary.json'))
records = {}
inputs = {}
env = json.loads(read(base/'environment.json'))
def check(cond, label):
    if not cond:
        raise ValueError(label)
def extract(pattern, text, path):
    m = re.search(pattern, text, re.M)
    check(m is not None, f'{path}: {pattern}')
    return m[1]
for path in sorted((base/'runs').glob('*/run.json')):
    r = json.loads(read(path))
    logfile, = path.parent.glob('OUT.*/running_scf.log')
    t = read(logfile)
    check('#SCF IS CONVERGED#' in t and r['converged'] and r['returncode']==0, path)
    check(r['wall_seconds']>0 and math.isfinite(r['wall_seconds']), path)
    e = float(extract(r'!FINAL_ETOT_IS\s+([-+.eE0-9]+)\s+eV',t,path))
    v = float(extract(r'^\s*Operator\s+veff_pw\s+([.0-9]+)',t,path))
    check(e == r['energy_eV'] and v == r['veff_pw_seconds'],path)
    check(int(extract(r'^\s*Operator\s+veff_pw\s+[.0-9]+\s+(\d+)',t,path))==r['veff_pw_calls'],path)
    key = (r['case'],r['omp'],r['run_id'])
    check(key not in records,path)
    r['nbands'] = int(extract(r'\(NBANDS\) = (\d+)', t, path))
    r['nrxx'] = int(extract(r'Number of FFT grids this proc. = (\d+)', t, path))
    r['nk'] = int(extract(r'Number of irreducible k-points = (\d+)',t,path))
    r['scf_steps'] = t.count('Average iterative diagonalization steps for k-points')
    out = read(path.parent/'stdout.log')
    check(f"Local MPI proc number: 1,OpenMP thread number: {r['omp']}," in out,path)
    check(len(set(r['cores'].split(',')))==r['omp'],path)
    binary_type = 'baseline' if 'base' in r['run_id'] else 'candidate'
    check(r['binary']==env[binary_type]['path'],path)
    check(re.search(r'^gamma_only\s+0\s',read(logfile.parent/'INPUT.info'),re.M),path)
    records[key]=r
    for name in ('KPT','INPUT','STRU','stdout.log'):
        check((path.parent/name).stat().st_size>0,path)
        if name!='stdout.log':
            val=read(path.parent/name)
            check(inputs.setdefault((r['case'],name),val)==val,path)
check(len(records)==72,'Expected 72 records')
check(len(summary['results'])==9 and summary['passed'],'Expected 9 valid configurations')
rows=[]
for src in summary['results']:
    case,omp = src['case'],src['omp']
    check(src['valid'],(case,omp))
    groups=[[records[case,omp,tag+'-r'+str(i)] for i in range(3)] for tag in ['base','cand']]
    check(all((case,omp,'warmup-'+tag) in records for tag in ('base','cand')),case)
    rs = groups[0]+groups[1]
    en = [r['energy_eV'] for r in rs]
    spread = max(en)-min(en)
    check(spread==src['abs_delta_energy_eV'] and spread <= 1.e-8,case)
    def common(k):
        val, = {r[k] for r in rs}
        return val
    row = dict(case=case,omp=omp,nbands=common('nbands'),nrxx=common('nrxx'),k_irreducible=common('nk'),
               scf_steps=common('scf_steps'),veff_calls=common('veff_pw_calls'),energy_spread_eV=spread)
    for label in ('wall','veff_pw'):
        b,c = [[r[label+'_seconds'] for r in g] for g in groups]
        if label=='wall':
            check(src['baseline_wall_runs_s']==b and src['candidate_wall_runs_s']==c,case)
        s = [x/y for x,y in zip(b,c)]
        for stat, val in [('baseline_'+label+'_median_s',median(b)),('candidate_'+label+'_median_s',median(c)),(label+'_speedup_median_paired',round(median(s),4))]:
            check(val==src[stat],(case,omp,stat,val,src[stat]))
            row[stat]=val
        row[label+'_ratios']=' / '.join(f'{x:.5f}' for x in s)
        row[label+'_time_reduction_pct']=round(100*(1-1/median(s)),3)
    f=row['baseline_veff_pw_median_s']/row['baseline_wall_median_s']
    row['baseline_veff_wall_share']=round(f,5)
    row['amdahl_veff_only']=round(1/(1-f+f/row['veff_pw_speedup_median_paired']),5)
    rows.append(row)
if args.csv:
    with args.csv.open('w',newline='',encoding='utf-8-sig') as out:
        wr = csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
        wr.writeheader()
        wr.writerows(rows)
print('72/72 converged and cross-checked against SCF logs. Verified 9/9 summary rows, 54 timed runs, 18 warmups.')
wr=csv.DictWriter(sys.stdout,fieldnames=list(rows[0]),lineterminator="\n")
wr.writeheader()
wr.writerows(rows)
