"""Run against a *local built wheel*; use a temporary venv outside the checkout.
This script installs dependencies via pip unless --wheelhouse supplied; owner controls network policy.
"""
from pathlib import Path
import argparse, json, os, shutil, subprocess, sys, tempfile, venv

def main():
    p=argparse.ArgumentParser();p.add_argument('--wheel',required=True,type=Path);p.add_argument('--wheelhouse',type=Path);p.add_argument('--native-cli',action='store_true',help='Also require registered pace demo and compare-logs');a=p.parse_args()
    wheel=a.wheel.resolve(); root=Path(__file__).resolve().parents[1]
    if not wheel.is_file() or not wheel.name.startswith('pace_eval-') or wheel.suffix!='.whl': p.error('Provide verified local pace_eval wheel')
    with tempfile.TemporaryDirectory(prefix='pace-wheel-test-') as directory:
        work=Path(directory); env=work/'venv'; venv.EnvBuilder(with_pip=True).create(env)
        py=env/('Scripts/python.exe' if os.name=='nt' else 'bin/python'); exe=env/('Scripts/pace.exe' if os.name=='nt' else 'bin/pace')
        args=[str(py),'-m','pip','install'];
        if a.wheelhouse: args+=['--no-index','--find-links',str(a.wheelhouse.resolve())]
        subprocess.run(args+[str(wheel)],cwd=work,check=True)
        for sub in ('pace_adoption','tests','fixtures','templates'):
            shutil.copytree(root/sub,work/sub,ignore=shutil.ignore_patterns('__pycache__'))
        clean_env={k:v for k,v in os.environ.items() if k not in ('PYTHONPATH','PYTHONHOME')}
        def run(*args): subprocess.run([str(x) for x in args],cwd=work,env=clean_env,check=True)
        run(py,'-c','import pace,importlib.metadata; print(pace.__file__); print(importlib.metadata.version("pace-eval"))')
        run(py,'-m','unittest','discover','-s','tests','-p','test_adoption.py','-v')
        run(py,'-m','pace_adoption','demo','--out','wrapper-demo')
        if a.native_cli:
            run(exe,'demo','--out','native-demo')
            run(exe,'compare-logs','--target','fixtures/demo/target.csv','--reference','fixtures/demo/reference.csv','--category','C','--axis','tokens','--reducer','vote','--reasoning','included','--tol','0','--out','native-comparison')
        print('Wheel verification passed. Temporary data will be removed.')
if __name__=='__main__': main()
