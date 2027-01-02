"""Run or audit the Si2 cutoff sweep. Only ecutwfc varies across cases."""
import argparse
import csv
from decimal import Decimal
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import urllib.request

HERE = Path(__file__).resolve().parent
REF = HERE / 'reference'
ECUT = [40, 50, 60, 70, 80, 90, 100]
UPF = 'Si.pz-vbc.UPF'
URL = ('https://raw.githubusercontent.com/deepmodeling/abacus-develop/'
       '0d35f6fff61d5c13b21d23eba6e627c5cfffbc7a/tests/PP_ORB/' + UPF)
SHA = '6ab22ac0f3309ea597fc4a0c634d11b9c81e1c3a99d9d504eebee2b79a5d699b'
INPUT = (REF / 'INPUT').read_text()


def checked_pp(path):
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(URL, timeout=60) as response:
            raw = response.read()
        if hashlib.sha256(raw).hexdigest() != SHA:
            raise RuntimeError("Unexpected pseudopotential checksum")
        path.write_bytes(raw)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise RuntimeError("Unexpected pseudopotential checksum")


def params(e, directory):
    text = re.sub(r'(?m)^(ecutwfc\s+)80$', lambda m: m[1] + str(e), INPUT)
    return re.sub(r'(?m)^(pseudo_dir\s+)\S+$', lambda m: m[1] + directory, text)


def run(target, exe, pp):
    checked_pp(pp / UPF)
    binary = Path(shutil.which(exe) or exe).resolve(strict=True)
    if target.exists():
        raise FileExistsError('Choose a new output directory')
    target.mkdir(parents=True)
    env = dict(os.environ, OMP_NUM_THREADS='1', MKL_NUM_THREADS='1',
               OPENBLAS_NUM_THREADS='1', OMP_DYNAMIC='FALSE')
    version = subprocess.run([binary,'--version'], check=True, env=env,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, cwd=target)
    (target / 'version.txt').write_bytes(version.stdout)
    (target / 'checksums.txt').write_text(
        f'{hashlib.sha256(binary.read_bytes()).hexdigest()}  {binary.name}\n{SHA}  {UPF}\n')
    for e in ECUT:
        loc = target / f'{e}Ry'
        loc.mkdir()
        for item in ('STRU', 'KPT'):
            shutil.copyfile(REF / item, loc / item)
        (loc / 'INPUT').write_bytes(params(e, str(pp)).encode('ascii'))
        print(f'Running {e} Ry', flush=True)
        with (loc / 'stdout.log').open('wb') as stdout:
            subprocess.run([binary], cwd=loc, stdout=stdout, stderr=subprocess.STDOUT,
                           check=True, env=env)


def audit(target):
    energies, details = {}, {}
    for e in ECUT:
        loc = target / f'{e}Ry'
        for item in ('STRU', 'KPT'):
            if (REF / item).read_bytes() != (loc / item).read_bytes():
                raise ValueError(f'{e} Ry: {item} mismatch')
        inp = (loc / 'INPUT').read_text()
        pp = re.search(r'(?m)^pseudo_dir\s+(\S+)', inp).group(1)
        if inp != params(e, pp):
            raise ValueError(f'{e} Ry: unexpected INPUT')
        log = (loc / 'OUT.Si2_80Ry_6k' / 'running_scf.log').read_text()
        final = re.findall(r'!FINAL_ETOT_IS\s+([-+0-9.Ee]+)\s+eV', log)
        ok = ('SCF IS CONVERGED' in log or 'charge density convergence is achieved' in log)
        if len(final) != 1 or not ok:
            raise ValueError(f'{e} Ry: unconverged or missing final energy')
        for field, expected in (('nkstot',216), ('nkstot_ibz',16), ('NBANDS',14),
                                ('energy cutoff for wavefunc (unit:Ry)',e),
                                ('energy cutoff for charge/potential (unit:Ry)',4*e)):
            match = re.search(r'(?m)^\s*' + re.escape(field) + r'\s*=\s*(\d+)\s*$', log)
            if not match or int(match[1]) != expected:
                raise ValueError(f'{e} Ry: unexpected {field}')
        npwx = int(re.search(r'\bnpwx\s*=\s*(\d+)',log)[1])
        grid = re.search(r'fft grid for wave functions\s*=\s*\[([^\]]+)\]',log)[1]
        dims = [int(d) for d in grid.split(',')]
        stdout = (loc / 'stdout.log').read_text()
        iters = re.findall(r'(?m)^\s*DS(\d+)\s+\S+\s+\S+\s+(\S+)\s+', stdout)
        if not iters or Decimal(iters[-1][1]) >= Decimal('1e-7'):
            raise ValueError(f'{e} Ry: final DRHO check failed')
        energies[e] = Decimal(final[0])
        details[e] = [4*e,npwx,'x'.join(map(str,dims)),*iters[-1]]
    with (target / 'cutoff.csv').open('w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['ecutwfc_Ry','E_cell_eV','delta_E_meV_per_atom','abs_delta_E_meV_per_atom',
                         'ecutrho_Ry','npwx','FFT_grid','SCF_steps','last_DRHO'])
        for e, energy in energies.items():
            delta = (energy - energies[100]) * 500
            row = [e,format(energy,'f'),format(delta,'f'),format(abs(delta),'f'),*details[e]]
            writer.writerow(row)
            print(*row)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('operation', choices=['run', 'audit'])
    ap.add_argument('--out', type=Path, default=HERE/'runs')
    ap.add_argument('--pp-dir', type=Path, default=HERE/'pp')
    ap.add_argument('--exe', default='abacus')
    a = ap.parse_args()
    if a.operation == 'run':
        run(a.out.resolve(), a.exe, a.pp_dir.resolve())
    audit(a.out.resolve())
