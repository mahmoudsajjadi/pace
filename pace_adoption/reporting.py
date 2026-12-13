"""Neutral reporting completeness check; never a scientific certification."""
import argparse
import json
from pathlib import Path

AXES = ('reasoning_tokens','total_tokens','cost_usd','latency_s','independent_samples','external_resources')
STATUSES = {'measured','not_recorded','not_applicable','estimated'}

def check(doc):
    errors=[]; notes=[]
    if not isinstance(doc,dict): return ['expected object'], []
    if doc.get('applicability') not in ('applicable','not_applicable'):
        errors.append('declare applicability')
    if not isinstance(doc.get('rationale'),str) or not doc['rationale'].strip(): errors.append('give applicability rationale')
    if doc.get('applicability') == 'not_applicable': return errors, notes
    for key in ('claim','task','target_policy','reference_policy','model_versions','score_definition','budget_policy','pairing','uncertainty','limitations'):
        if not isinstance(doc.get(key),str) or not doc[key].strip(): errors.append(f'missing {key}')
    axes=doc.get('resources')
    if not isinstance(axes,dict): return errors+['missing resources object'],notes
    for axis in AXES:
        r=axes.get(axis)
        if not isinstance(r,dict) or r.get('status') not in STATUSES:
            errors.append(f'{axis}: declare measurement status'); continue
        if not isinstance(r.get('method_or_reason'),str) or not r['method_or_reason'].strip(): errors.append(f'{axis}: explain method or missingness')
        if r['status'] in ('measured','estimated'):
            for arm in ('target','reference'):
                if r.get(arm) is None: errors.append(f'{axis}: supply {arm} value')
        else:
            if r.get('target') is not None or r.get('reference') is not None: errors.append(f'{axis}: unmeasured/not applicable values must be null')
            notes.append(f'{axis}: {r["status"]}; not evidence of parity')
        if r['status']=='estimated': notes.append(f'{axis}: estimated, not measured parity')
    return errors,notes

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('manifest'); args=p.parse_args()
    errors,notes=check(json.loads(Path(args.manifest).read_text(encoding='utf-8')))
    print(json.dumps({'status':'incomplete' if errors else 'disclosure-fields-present','errors':errors,'notes':notes,'scientific_validity':'not_assessed'},indent=2))
    raise SystemExit(bool(errors))
