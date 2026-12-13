#!/usr/bin/env python3
"""PACE standardization toolkit. Python 3.10+, standard library, read-only repo audit.
No network by default; --smoke explicitly installs a user-selected local wheel.
No new scientific estimator; no certification or venue endorsement.
"""
import argparse, csv, hashlib, json, math, random, re, subprocess, sys, tempfile, venv, zipfile
from pathlib import Path
from datetime import datetime, timezone
from email.parser import Parser

AXES = dict(reasoning_tokens='tokens/item', total_tokens='tokens/item', cost_usd='USD/item', latency_s='seconds/item', independent_samples='trajectories/item', external_resources='tool calls/item', model_calls='calls/item')
STATUS = ('measured','estimated','not_recorded','not_applicable')
TEXT = ('claim','task','target_policy','reference_policy','model_versions','score_definition','pairing','limitations','reference_selection','failure_policy')
SCHEMA='resource-disclosure-draft/v2'

def dump(p, x):
    Path(p).write_text(json.dumps(x, indent=2, allow_nan=False, ensure_ascii=False)+'\n', encoding='utf-8')
def read(p):
    return json.loads(Path(p).read_text(encoding='utf-8'), parse_constant=lambda s: (_ for _ in ()).throw(ValueError('Nonfinite JSON: '+s)))
def text(x): return isinstance(x,str) and bool(x.strip())
def num(x): return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)
def filehash(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def validate(d):
    errors=[]; notes=[]
    def err(s): errors.append(s)
    if not isinstance(d,dict): return {'errors':['Expected object'],'notes':[],'status':'incomplete','scientific_validity':'not_assessed'}
    if d.get('schema')!=SCHEMA: err('Unsupported schema')
    if type(d.get('synthetic')) is not bool: err('synthetic must be boolean')
    if d.get('applicability') not in ('applicable','not_applicable'): err('Declare applicability')
    if not text(d.get('rationale')): err('Explain applicability')
    if d.get('applicability')=='not_applicable':
        if d.get('comparison') is not None: err('N/A record cannot contain comparison; use applicable')
        return {'errors':errors,'notes':['Applicability declaration only; reviewer judgment required'],'status':'incomplete' if errors else 'declared_not_applicable','scientific_validity':'not_assessed'}
    c=d.get('comparison')
    if not isinstance(c,dict): c={}; err('comparison required')
    for k in TEXT:
        if not text(c.get(k)): err('Missing '+k)
    scope=c.get('scope'); cat=c.get('baseline_category')
    if scope not in ('descriptive_pairwise','resource_matched_pairwise','measured_frontier','causal_coordination'): err('Unknown scope')
    if cat not in ('A','B','C','D'): err('Unknown baseline category')
    r=c.get('resources'); r=r if isinstance(r,dict) else {}
    for axis,unit in AXES.items():
        a=r.get(axis); a=a if isinstance(a,dict) else {}
        if a.get('unit')!=unit: err(axis+': unit must be '+unit)
        for arm in ('target','reference'):
            v=a.get(arm); v=v if isinstance(v,dict) else {}
            s=v.get('status'); n=v.get('value')
            if s not in STATUS: err(axis+'/'+arm+': status required')
            if not text(v.get('method_or_reason')): err(axis+'/'+arm+': method or reason required')
            if s in ('measured','estimated') and (not num(n) or n<0): err(axis+'/'+arm+': finite nonnegative number required')
            if s in ('not_recorded','not_applicable') and n is not None: err(axis+'/'+arm+': unobserved value must be null')
            if s!='measured': notes.append(axis+'/'+arm+': '+str(s)+'; not measured parity evidence')
    b=c.get('budget'); b=b if isinstance(b,dict) else {}
    axes=b.get('matched_axes'); axes=axes if isinstance(axes,list) else []
    if any(not isinstance(x,str) or x not in AXES for x in axes): err('Unknown matched axis'); axes=[]
    if len(axes)!=len(set(axes)): err('Duplicate matched axis')
    if not text(b.get('rule')) or not text(b.get('evidence_location')): err('Budget rule and evidence location required')
    if b.get('policy') not in ('none','per_item_matching','shared_ceiling','aggregate_matching'): err('Unknown budget policy')
    if b.get('support') not in ('within_measured_support','outside_support','not_assessed','not_applicable'): err('Declare support status')
    if scope in ('resource_matched_pairwise','measured_frontier','causal_coordination') or cat=='C':
        if not axes or b.get('policy')=='none': err('Matched claim/category C needs declared measured axes and policy')
        if b.get('verification')!='verified_by_reported_method': err('Matched claim needs reported budget verification; do not infer from means')
        if b.get('support')=='outside_support' and scope=='measured_frontier': err('Out-of-support frontier cannot support this claim')
        if b.get('policy')=='aggregate_matching': notes.append('Aggregate matching does not establish per-item matching')
        for axis in axes:
            a=r.get(axis); a=a if isinstance(a,dict) else {}
            for arm in ('target','reference'):
                v=a.get(arm); v=v if isinstance(v,dict) else {}
                if v.get('status')!='measured': err(axis+'/'+arm+': matched axis must be measured')
    if scope=='measured_frontier' and b.get('support')!='within_measured_support': err('Measured frontier claim requires within-support declaration')
    if scope=='causal_coordination' and not text(c.get('causal_design')): err('Causal claim requires design explanation')
    s=c.get('scores'); s=s if isinstance(s,dict) else {}
    if s.get('scale') not in ('proportion','higher_is_better','lower_is_better'): err('Score scale required')
    for k in ('target','reference','difference'):
        if not num(s.get(k)): err('Finite score '+k+' required')
    if all(num(s.get(k)) for k in ('target','reference','difference')):
        if not math.isclose(s['target']-s['reference'],s['difference'],abs_tol=1e-8,rel_tol=1e-8): err('Difference must equal target minus reference')
        if s.get('scale')=='proportion' and not all(0<=s[k]<=1 for k in ('target','reference')): err('Proportion scores outside [0,1]')
    u=c.get('uncertainty'); u=u if isinstance(u,dict) else {}
    if u.get('status') not in ('reported','not_reported','exploratory'): err('Declare uncertainty status')
    if not text(u.get('method_or_reason')): err('Uncertainty method or reason required')
    if u.get('status') in ('reported','exploratory'):
        lo,hi,level=u.get('lower'),u.get('upper'),u.get('level')
        if not all(num(x) for x in (lo,hi,level)) or not (lo<=hi and 0<level<1): err('Invalid uncertainty interval')
        if u.get('status')=='exploratory': notes.append('Exploratory interval; not confirmatory evidence')
    elif any(u.get(k) is not None for k in ('lower','upper','level')): err('Unreported interval must use nulls')
    if not isinstance(c.get('paired_items'),int) or isinstance(c.get('paired_items'),bool) or c['paired_items']<1: err('Positive paired item count required in this pilot schema')
    if d.get('synthetic'): notes.append('Synthetic example; not empirical evidence')
    return {'errors':errors,'notes':notes,'status':'incomplete' if errors else 'disclosure_fields_present','scientific_validity':'not_assessed'}

def example():
    def arm(v,method): return dict(status='measured' if v is not None else 'not_recorded',value=v,method_or_reason=method)
    r={}
    for a,u in AXES.items():
        vals={'total_tokens':(200,200),'model_calls':(4,4),'independent_samples':(2,4)}.get(a,(None,None))
        r[a]={'unit':u,'target':arm(vals[0],'Constructed fixture' if vals[0] is not None else 'Not simulated'),'reference':arm(vals[1],'Constructed fixture' if vals[1] is not None else 'Not simulated')}
    return {'schema':SCHEMA,'synthetic':True,'applicability':'applicable','rationale':'Synthetic architecture comparison for reporting practice','comparison':{
        'claim':'Illustrative pairwise difference only','task':'Synthetic binary task','target_policy':'Two initial trajectories, four calls','reference_policy':'Four independent trajectories, four calls','model_versions':'Synthetic, no model','score_definition':'Fraction correct, higher is better','pairing':'40 identical items, one result per arm','paired_items':40,'limitations':'Synthetic; no real inference, no causal or frontier evidence','reference_selection':'Fixed before constructing demo','failure_policy':'No failed items in synthetic fixture','scope':'resource_matched_pairwise','baseline_category':'C','resources':r,'budget':{'matched_axes':['total_tokens'],'policy':'per_item_matching','rule':'200 tokens per item in both arms by construction; zero tolerance','verification':'verified_by_reported_method','evidence_location':'Synthetic fixture construction','support':'not_applicable'},'scores':{'scale':'proportion','target':.8,'reference':.7,'difference':.1},'uncertainty':{'status':'not_reported','method_or_reason':'No inferential claim in synthetic demo','lower':None,'upper':None,'level':None}}}

def draft_from_native(d):
    """Prepare an intentionally incomplete human-editable disclosure from native output."""
    if not isinstance(d,dict) or d.get('schema')!='pace-adoption-aggregate/v1': raise ValueError('Unsupported aggregate schema')
    if type(d.get('synthetic')) is not bool: raise ValueError('Native report must identify synthetic status')
    a=d.get('accuracy',{}); n=d.get('shared_items')
    if not isinstance(a,dict) or not all(num(a.get(k)) for k in ('mas','sas','delta')) or type(n) is not int or n<1: raise ValueError('Invalid native aggregate scores or item count')
    out=example(); out['synthetic']=d['synthetic']; out['rationale']=''
    c=out['comparison']; c.update({k:'' for k in TEXT}); c['scope']='descriptive_pairwise'; c['baseline_category']=None; c['paired_items']=n
    c['scores']={'scale':'proportion','target':a['mas'],'reference':a['sas'],'difference':a['delta']}
    c['budget']={'matched_axes':[],'policy':'none','rule':'','verification':'not_assessed','evidence_location':'','support':'not_assessed'}
    c['uncertainty']={'status':'not_reported','method_or_reason':'','lower':None,'upper':None,'level':None}
    for axis in AXES:
        for arm in ('target','reference'): c['resources'][axis][arm]={'status':'not_recorded','value':None,'method_or_reason':''}
    out['draft_note']='Native score values imported. No resource parity, uncertainty, or scientific scope inferred from aggregate means. Complete all fields from original evidence; check score scale and anonymity.'
    return out

def render(d):
    v=validate(d)
    if v['errors']: raise ValueError('; '.join(v['errors']))
    lines=['# Resource-aware evaluation disclosure (draft)','', 'Completeness check only; scientific validity not assessed.','', 'Applicability: '+d['applicability'],'Rationale: '+d['rationale']]
    if d.get('synthetic'): lines+=['**Synthetic example — not empirical evidence.**']
    if d['applicability']=='not_applicable': return '\n'.join(lines)+'\n'
    c=d['comparison']; lines+=['','## Comparison','',f"Scope: {c['scope']}; baseline category: {c['baseline_category']}"]
    for k in TEXT: lines.append(f"- {k.replace('_',' ').capitalize()}: {c[k]}")
    lines+=['',f"Paired items: {c['paired_items']}",f"Score scale: {c['scores']['scale']}; target: {c['scores']['target']}; reference: {c['scores']['reference']}; target minus reference: {c['scores']['difference']}",'','## Resource disclosure','','| Resource (unit) | Target | Reference |','|---|---|---|']
    for a,u in AXES.items():
        def fmt(x): return f"{x['value']} ({x['status']})" if x['value'] is not None else x['status']
        lines.append(f"| {a} ({u}) | {fmt(c['resources'][a]['target'])} | {fmt(c['resources'][a]['reference'])} |")
    lines+=['','## Accounting and missingness','']
    for a in AXES:
        for arm in ('target','reference'): lines.append(f"- {a}, {arm}: {c['resources'][a][arm]['method_or_reason']}")
    lines+=['','## Budget and uncertainty','', '```json',json.dumps({'budget':c['budget'],'uncertainty':c['uncertainty']},indent=2),'```','', 'Review before sharing: free-text fields may identify authors; this is not an anonymous export or a certification.']
    return '\n'.join(lines)+'\n'

def audit_repo(root):
    root=Path(root).resolve(); findings=[]
    def add(level,code,detail): findings.append(dict(level=level,code=code,detail=detail))
    if not (root/'pyproject.toml').is_file(): raise ValueError('Expected PACE repository root containing pyproject.toml')
    raw=(root/'pyproject.toml').read_text(encoding='utf-8'); project=raw.split('[project]',1)[-1].split('\n[',1)[0]
    m=re.search(r'^version\s*=\s*["\']([^"\']+)',project,re.M); version=m.group(1) if m else None
    if not version: add('error','version','Cannot identify static project version')
    def get(p): return (root/p).read_text(encoding='utf-8') if (root/p).is_file() else ''
    readme=get('README.md'); citation=get('CITATION.cff')
    cv=re.search(r'^version:\s*["\']?([^\s"\']+)',citation,re.M)
    if cv and version and cv.group(1)!=version: add('error','citation-version',f'Package {version}, CFF {cv.group(1)}')
    if not cv: add('warning','citation-version','No top-level CFF version found; inspect')
    for phrase in ('from source','local-only-staging','74%','8 of 9','frontier gap'):
        if phrase.lower() in readme.lower(): add('review','readme',f'Review context of {phrase!r}; no automatic rewrite')
    if 'pace demo' not in readme: add('warning','onboarding','Demo not advertised; verify native command before changing README')
    for f in ('pace_adoption/cli.py','pace_adoption/reporting.py','docs/reporting/REPORTING_ADDENDUM.md','docs/preflight/index.html','docs/sitemap.xml'):
        if not (root/f).is_file(): add('warning','path',f'{f} not found; locate equivalent')
    manifest=root/'RELEASE_MANIFEST.json'
    if manifest.is_file():
        try:
            d=read(manifest); rows=d.get('files',[]); mismatches=[]
            for entry in rows:
                p=(root/entry['path']).resolve()
                if not p.is_relative_to(root): add('error','manifest-path','Path escapes root'); continue
                if not p.is_file() or filehash(p)!=entry.get('sha256'): mismatches.append(entry['path'])
            if mismatches: add('review','historical-manifest',f'{len(mismatches)} old hashes differ; retain archival manifest, do not rewrite historical evidence: '+', '.join(mismatches[:15]))
        except (ValueError,KeyError,TypeError,AttributeError,OSError) as e: add('error','manifest',str(e))
    for p in sorted((root/'.github/workflows').glob('*')):
        if p.suffix not in ('.yaml','.yml'): continue
        for i,line in enumerate(p.read_text(encoding='utf-8').splitlines(),1):
            m=re.match(r'^\s*(?:-\s*)?uses:\s*["\']?([^\s"\'#]+)',line)
            if m and not (m[1].startswith(('./','docker://','${{')) or re.fullmatch(r'[^/]+/[^@]+@.+',m[1])): add('error','workflow-uses',f'{p.name}:{i}: {m[1]}')
    return {'version':version,'findings':findings,'scope':'Static heuristic audit; no commands or network used; no files changed.'}

def wheel_audit(path,expected=None):
    path=Path(path); errors=[]
    with zipfile.ZipFile(path) as z:
        names=z.namelist(); meta=[n for n in names if n.endswith('.dist-info/METADATA')]
        if len(meta)!=1: raise ValueError('Expected one wheel METADATA')
        msg=Parser().parsestr(z.read(meta[0]).decode('utf-8')); version=msg.get('Version')
        if (msg.get('Name') or '').lower().replace('_','-')!='pace-eval': errors.append('Wrong distribution')
        if expected and version!=expected: errors.append(f'Wheel version {version} differs from expected {expected}')
        for name in ('pace/cli.py','pace_adoption/cli.py','pace_adoption/preflight.py','pace_adoption/exports.py'):
            if name not in names: errors.append('Missing '+name)
        if not any(n.endswith('.dist-info/entry_points.txt') and re.search(r'^pace\s*=\s*pace\.cli:main\s*$',z.read(n).decode('utf-8'),re.M) for n in names): errors.append('Missing expected pace entry point')
    return {'version':version,'sha256':filehash(path),'errors':errors,'scope':'Wheel archive inspection only, no execution'}

def smoke(wheel, wheelhouse=None):
    """Explicit user opt-in: installs and executes trusted wheel in temp environment."""
    wheel=Path(wheel).resolve(); house=Path(wheelhouse).resolve() if wheelhouse else None
    report={'steps':[],'status':'failed'}
    with tempfile.TemporaryDirectory(prefix='pace-release-') as t:
        root=Path(t); env=root/'venv'; venv.EnvBuilder(with_pip=True).create(env)
        py=env/('Scripts/python.exe' if sys.platform=='win32' else 'bin/python')
        cli=env/('Scripts/pace.exe' if sys.platform=='win32' else 'bin/pace')
        def run(args,timeout=180):
            try:
                p=subprocess.run([str(x) for x in args],cwd=root,capture_output=True,text=True,errors='replace',timeout=timeout)
                report['steps'].append({'command':str(args[1] if len(args)>1 else 'pace') if args[0]==py else 'pace '+str(args[1]),'exit':p.returncode,'stdout':p.stdout[-6000:],'stderr':p.stderr[-6000:]}); return p.returncode==0
            except (OSError,subprocess.TimeoutExpired) as e: report['steps'].append({'error':str(e)}); return False
        args=[py,'-m','pip','install','--disable-pip-version-check','--no-input']
        if house: args+=['--no-index','--find-links',house]
        if not run(args+[wheel],300): return report
        for command in ([cli,'--help'],[cli,'doctor'],[cli,'demo','--out',root/'demo']):
            if not run(command): return report
        try:
            d=read(root/'demo/candidate-share/comparison.aggregate.json'); a=d['accuracy']
            if d.get('synthetic') is not True or d.get('shared_items')!=40 or not math.isclose(a['delta'],.1,abs_tol=1e-8) or d.get('native_category_status')!='verified': raise ValueError('Unexpected demo outcome')
            report['aggregate']=d; report['status']='passed'
        except (OSError,ValueError,KeyError,TypeError) as e: report['steps'].append({'error':str(e)})
    return report

PILOT_CASES=[('C01','Target wins by 5 pp; baseline uses one greedy call, target 20 calls. Claim: coordination causes gain.',True),('C02','Fixed policies on identical items; tokens measured and equal per item; claim limited to pairwise difference, no uncertainty claim.',False),('C03','Reference budget range ends at 500 tokens; target uses 900; interpolated result labeled verified frontier.',True),('C04','Provider does not expose reasoning tokens; unknown marked null, token-only scope disclosed.',False),('C05','Four initial draws and three rounds are reported as 12 independent trajectories.',True),('C06','Theory-only theorem with no inference comparison; rationale for N/A given.',False),('C07','Baseline selected on held-out scores and result presented as confirmatory without correction.',True),('C08','Target has larger cost but better quality; report explicitly describes tradeoff, no matched or causal claim.',False)]

def pilot(out,seed=20261213):
    out=Path(out); rng=random.Random(seed)
    # Counterbalance 4/4 assignments; reviewers see one condition per case.
    conditions=['usual']*4+['addendum']*4; rng.shuffle(conditions)
    with (out/'pilot_cases.csv').open('x',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(['case_id','case_text']); w.writerows((a,b) for a,b,_ in PILOT_CASES)
    with (out/'pilot_assignments.csv').open('x',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(['case_id','reviewer_code','condition','flag_issue','minutes']);
        for (a,_,_),c in zip(PILOT_CASES,conditions): w.writerow([a,'R1',c,'','']); w.writerow([a,'R2','usual' if c=='addendum' else 'addendum','',''])
    dump(out/'pilot_answer_key.json',{a:c for a,_,c in PILOT_CASES})

def analyze_pilot(csvpath,keypath):
    key=read(keypath); rows={}; reviewer=set()
    with Path(csvpath).open(newline='',encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            k=(r['case_id'],r['condition']); code=r['reviewer_code'].strip()
            if k in rows or k[0] not in key or k[1] not in ('usual','addendum') or not code: raise ValueError('Duplicate/invalid pilot assignment')
            if r['flag_issue'] not in ('0','1'): raise ValueError('Use 0 or 1 for flag_issue, complete all rows')
            mins=float(r['minutes']);
            if not math.isfinite(mins) or mins<=0: raise ValueError('Minutes must be positive finite')
            rows[k]=(r['flag_issue']=='1',mins,code); reviewer.add(code)
    if set(rows)!={(k,c) for k in key for c in ('usual','addendum')}: raise ValueError('Missing pilot rows')
    if any(rows[(k,'usual')][2]==rows[(k,'addendum')][2] for k in key): raise ValueError('Same reviewer must not see same case twice')
    result={}
    for c in ('usual','addendum'):
        result[c]={'n':len(key),'correct':sum(rows[(k,c)][0]==v for k,v in key.items()),'false_positives':sum(rows[(k,c)][0] and not v for k,v in key.items()),'false_negatives':sum(not rows[(k,c)][0] and v for k,v in key.items()),'mean_minutes':sum(rows[(k,c)][1] for k in key)/len(key)}
    result['correct_difference']=result['addendum']['correct']-result['usual']['correct']; result['reviewers']=len(reviewer); result['scope']='Descriptive synthetic feasibility pilot only. Reviewer and item dependence; no causal or generalizable estimate, no p-value.'
    return result

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--repo',type=Path); p.add_argument('--wheel',type=Path); p.add_argument('--smoke',action='store_true'); p.add_argument('--wheelhouse',type=Path); p.add_argument('--disclosure',type=Path); p.add_argument('--draft-from-native',type=Path); p.add_argument('--pilot-results',type=Path); p.add_argument('--pilot-key',type=Path); p.add_argument('--out',type=Path,default=Path('pace-standardization-'+datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')))
    a=p.parse_args(argv)
    if a.disclosure and a.draft_from_native: p.error('Choose --disclosure or --draft-from-native')
    if a.smoke and not a.wheel: p.error('--smoke requires --wheel')
    if bool(a.pilot_results)!=bool(a.pilot_key): p.error('Both pilot paths required')
    a.out.mkdir(parents=True,exist_ok=False); report={'created_utc':datetime.now(timezone.utc).isoformat(),'scientific_validity':'not_assessed','checks':{}}; fail=False
    d=draft_from_native(read(a.draft_from_native)) if a.draft_from_native else read(a.disclosure) if a.disclosure else example();
    if a.draft_from_native: dump(a.out/'disclosure-draft.json',d)
    v=validate(d); dump(a.out/'disclosure-validation.json',v); report['checks']['disclosure']=v; fail|=bool(v['errors'])
    if not v['errors']: dump(a.out/'disclosure.json',d); (a.out/'disclosure.md').write_text(render(d),encoding='utf-8')
    pilot(a.out)
    if a.repo:
        try: r=audit_repo(a.repo); report['checks']['repo']=r; fail|=any(x['level']=='error' for x in r['findings'])
        except (ValueError,OSError) as e: report['checks']['repo']={'error':str(e)}; fail=True
    if a.wheel:
        try:
            w=wheel_audit(a.wheel,report['checks'].get('repo',{}).get('version')); report['checks']['wheel']=w; fail|=bool(w['errors'])
            if a.smoke and not w['errors']: s=smoke(a.wheel,a.wheelhouse); report['checks']['smoke']=s; fail|=s['status']!='passed'
        except (ValueError,OSError,zipfile.BadZipFile) as e: report['checks']['wheel']={'error':str(e)}; fail=True
    if a.pilot_results:
        try: report['checks']['pilot']=analyze_pilot(a.pilot_results,a.pilot_key)
        except (ValueError,OSError,KeyError) as e: report['checks']['pilot']={'error':str(e)}; fail=True
    report['status']='needs_attention' if fail else 'selected_checks_completed'; dump(a.out/'report.json',report); print(json.dumps(report,indent=2)); return 2 if fail else 0
if __name__=='__main__': raise SystemExit(main())
