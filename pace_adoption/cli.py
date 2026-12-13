"""Standalone adoption CLI or register with native pace.cli subparser."""
import argparse, csv, hashlib, json, math, os, shutil, sys, tempfile
from pathlib import Path
from importlib.metadata import version
from .preflight import inspect, load
from .exports import aggregate, write_public
from .demo_fixtures import demo_rows
from .reporting import check

def write_csv(path,rows):
    with path.open('x',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def jsonfile(path,value): path.write_text(json.dumps(value,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def options(args):
    if args.cmd=='demo': return dict(category='C',axis='tokens',reducer='vote',reasoning='included',tol=0.0,seed=42)
    return {k:getattr(args,k) for k in ('category','axis','reducer','reasoning','tol','seed')}

def data(args):
    if args.cmd=='demo': return demo_rows()
    return load(args.target),load(args.reference)

def prepare(args):
    opt=options(args)
    if not math.isfinite(opt['tol']) or not 0<=opt['tol']<=1: raise ValueError('Tolerance must be finite in [0,1]; justify it before analysis')
    a,b=data(args)
    return inspect(a,b,opt['category'],opt['reducer'],opt['reasoning'],opt['axis'])

def run(args,backend=None,backend_version=None):
    a,b,report=prepare(args)
    if getattr(args,'dry_run',False):
        print(json.dumps(report,indent=2)); return 2 if report['errors'] else 0
    if report['errors']: raise ValueError('; '.join(report['errors']))
    if backend is None:
        import pace as backend
        backend_version=version('pace-eval')
    opt=options(args); out=Path(args.out).absolute(); out.parent.mkdir(parents=True,exist_ok=True)
    if out.exists() or out.is_symlink(): raise FileExistsError('Output exists; choose a new directory')
    temp=Path(tempfile.mkdtemp(prefix='.pace-adoption-',dir=out.parent))
    try:
        private=temp/'private'; private.mkdir()
        # Preserve canonical numeric input only; raw source files remain at user-selected paths.
        for name,rows in [('target',a),('reference',b)]:
            (private/(name+'.jsonl')).write_text(''.join(json.dumps(r,allow_nan=False)+'\n' for r in rows),encoding='utf-8')
        # Use canonical lists rather than files. Native API owns all score aggregation and comparison.
        result=backend.compare(a,b,baseline_category=opt['category'],matched_resource=opt['axis'],sas_reducer=opt['reducer'],tol=opt['tol'],seed=opt['seed'],on_unmatched='raise',strict_category=True,reasoning_in_completion={'included':True,'separate':False,'unknown':'auto'}[opt['reasoning']])
        if opt['category']=='C' and result.category['status']!='verified': raise ValueError('Native backend did not verify requested category')
        if args.cmd=='demo' and (result.shared_items!=40 or abs(result.delta-.10)>1e-9): raise ValueError('Real backend disagrees with demo fixture; investigate, do not publish')
        jsonfile(private/'preflight.json',report)
        result.to_json(private/'comparison.native.json')
        (private/'summary.txt').write_text('PAIRWISE; exploratory native interval; not causal or frontier evidence.\n'+result.summary()+'\n',encoding='utf-8')
        result.to_latex(private/'pace_card.native.tex')
        jsonfile(private/'provenance.json',{'pace_version':backend_version,'synthetic':args.cmd=='demo','canonical_target_sha256':sha(private/'target.jsonl'),'canonical_reference_sha256':sha(private/'reference.jsonl'),'options':opt})
        write_public(temp/'candidate-share',aggregate(result,opt,backend_version,args.cmd=='demo'))
        jsonfile(temp/'manifest.json',{'status':'completed','scientific_validity':'not_certified','private_directory':'Do not publish without review','candidate_share':'Aggregate only; manual anonymity review required'})
        # Reserve destination exclusively, then publish children; manifest moved last.
        out.mkdir(exist_ok=False)
        try:
            for child in sorted(temp.iterdir(),key=lambda p:p.name=='manifest.json'): child.rename(out/child.name)
        except Exception:
            # Keep partial output visible, but without success manifest; never delete pre-existing user files.
            raise
        print('Comparison complete. Candidate-share contains aggregate report; private contains native results. Review scope before publication.')
        return 0
    finally: shutil.rmtree(temp,ignore_errors=True)

def doctor(args):
    import inspect as ins
    import pace
    print(json.dumps({'pace_version':version('pace-eval'),'compare_parameters':list(ins.signature(pace.compare).parameters),'offline':True},indent=2)); return 0

def templates(args):
    out=Path(args.out); out.mkdir(parents=True,exist_ok=False)
    a,b=demo_rows()
    write_csv(out/'target.csv',a); write_csv(out/'reference.csv',b)
    (out/'README.txt').write_text('Synthetic data, not measurements. Target rows represent complete trials. Reference rows are independent samples by construction. Run compare-logs with category C, axis tokens, reducer vote, reasoning included, tol 0.0.\n',encoding='utf-8')
    return 0

def reporting(args):
    errors,notes=check(json.loads(Path(args.manifest).read_text(encoding='utf-8')))
    print(json.dumps({'errors':errors,'notes':notes,'scientific_validity':'not_assessed'},indent=2)); return 2 if errors else 0

def dispatch(handler):
    def wrapped(args):
        try: return handler(args)
        except (ValueError,TypeError,KeyError,AttributeError,ImportError,OSError) as e:
            print(f'PACE adoption: {e}',file=sys.stderr); return 2
    return wrapped

def register(sub):
    existing = set(getattr(sub, 'choices', None) or ())
    if 'demo' not in existing:
        d=sub.add_parser('demo',help='Offline synthetic comparison'); d.add_argument('--out',default='pace-demo'); d.set_defaults(func=dispatch(run),cmd='demo')
    if 'compare-logs' not in existing:
        c=sub.add_parser('compare-logs',help='Strict canonical log workflow'); c.add_argument('--target',required=True); c.add_argument('--reference',required=True); c.add_argument('--out',default='pace-report'); c.add_argument('--category',choices=['A','B','C'],required=True); c.add_argument('--axis',choices=['tokens','reasoning_tokens','calls','cost_usd'],required=True); c.add_argument('--reducer',choices=['vote','mean'],required=True); c.add_argument('--reasoning',choices=['included','separate','unknown'],required=True); c.add_argument('--tol',type=float,required=True); c.add_argument('--seed',type=int,default=42); c.add_argument('--dry-run',action='store_true'); c.set_defaults(func=dispatch(run),cmd='compare-logs')
    if 'input-templates' not in existing:
        t=sub.add_parser('input-templates',help='Write synthetic CSV example'); t.add_argument('--out',required=True); t.set_defaults(func=dispatch(templates))
    if 'doctor' not in existing:
        q=sub.add_parser('doctor',help='Inspect installed backend, no network'); q.set_defaults(func=dispatch(doctor))
    if 'check-disclosure' not in existing:
        r=sub.add_parser('check-disclosure',help='Check reporting fields, not validity'); r.add_argument('manifest'); r.set_defaults(func=dispatch(reporting))

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__); register(p.add_subparsers(dest='cmd',required=True)); a=p.parse_args(argv); return a.func(a)
if __name__=='__main__': raise SystemExit(main())
