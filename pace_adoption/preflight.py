"""Conservative canonical-log validation; intentionally narrower than native PACE.
One target row per item/trial; reference rows are complete independent samples.
No raw call logs, aliases, guessed scores or inferred independence.
"""
from __future__ import annotations
import csv, json, math
from collections import Counter, defaultdict
from pathlib import Path
AXES = ('prompt_tokens','completion_tokens','reasoning_tokens','cached_prompt_tokens','total_tokens','calls','independent_samples','cost_usd','latency_s','tool_calls','verifier_calls')
MISSING = (None, '')
MAX_BYTES = 32 * 1024 * 1024
MAX_ROWS = 100000

def load(path):
    path=Path(path)
    if path.stat().st_size > MAX_BYTES: raise ValueError('File exceeds 32 MiB starter limit')
    with path.open(encoding='utf-8-sig', newline='') as f:
        if path.suffix.lower()=='.csv':
            reader=csv.DictReader(f, strict=True)
            if not reader.fieldnames or len(set(reader.fieldnames))!=len(reader.fieldnames) or '' in reader.fieldnames: raise ValueError('CSV headers must be unique and nonempty')
            rows=list(reader)
            if any(None in row or None in row.values() for row in rows): raise ValueError('Malformed CSV row width')
        elif path.suffix.lower()=='.jsonl':
            def pairs(entries):
                out={}
                for k,v in entries:
                    if k in out: raise ValueError('Duplicate JSON key')
                    out[k]=v
                return out
            rows=[json.loads(line, object_pairs_hook=pairs) for line in f if line.strip()]
        else: raise ValueError('Use .csv or .jsonl')
    if not rows or len(rows)>MAX_ROWS or any(not isinstance(r,dict) for r in rows): raise ValueError('Expected 1 to 100000 object rows')
    return rows

def number(v, key):
    if v is None or v=='': return None
    if isinstance(v,bool): raise ValueError(f'{key}: boolean is not a numeric resource/score')
    try: x=float(v)
    except (TypeError,ValueError): raise ValueError(f'{key}: expected number') from None
    if not math.isfinite(x) or x<0: raise ValueError(f'{key}: expected finite nonnegative number')
    if key.endswith('_tokens') or key in ('calls','independent_samples','tool_calls','verifier_calls'):
        if not x.is_integer(): raise ValueError(f'{key}: expected integer count')
        return int(x)
    return x

def ident(v, key):
    if not isinstance(v,(str,int)) or isinstance(v,bool) or not str(v).strip(): raise ValueError(f'{key}: required nonempty identifier')
    if str(v).strip()!=str(v): raise ValueError(f'{key}: leading/trailing whitespace is ambiguous')
    return str(v)

def validate(rows, arm, reducer, reasoning):
    seen=set(); out=[]; counts=Counter(); golds={}; groups=defaultdict(int)
    if arm not in ('target','reference') or reducer not in ('mean','vote') or reasoning not in ('included','separate','unknown'): raise ValueError('Invalid declared semantics')
    for i,r in enumerate(rows,1):
        try:
            if set(r)&{'agent','round','agent_id','round_id'}: raise ValueError('Raw calls not supported in this workflow; aggregate verified complete trials first')
            x={k:ident(r.get(k),k) for k in ('item_id','trial_id')}
            key=(x['item_id'],x['trial_id'])
            if arm=='reference':
                x['sample_id']=ident(r.get('sample_id'),'sample_id'); key+= (x['sample_id'],)
            if key in seen: raise ValueError('duplicate item/trial/sample key')
            seen.add(key); groups[key[:2]]+=1
            if arm=='reference' and reducer=='vote':
                for k in ('answer','gold'):
                    if not isinstance(r.get(k),str) or not r[k].strip(): raise ValueError(f'{k} required for vote')
                    x[k]=r[k]
                if x['item_id'] in golds and golds[x['item_id']]!=x['gold']: raise ValueError('inconsistent gold labels')
                golds[x['item_id']]=x['gold']
            else:
                x['correct']=number(r.get('correct'),'correct')
                if x['correct'] is None or x['correct']>1: raise ValueError('correct must be in [0,1]')
            for k in AXES:
                x[k]=number(r.get(k),k)
            if x['cached_prompt_tokens'] is not None and (x['prompt_tokens'] is None or x['cached_prompt_tokens']>x['prompt_tokens']): raise ValueError('cache count requires prompt tokens and cannot exceed them')
            p,c,t=x['prompt_tokens'],x['completion_tokens'],x['reasoning_tokens']
            if reasoning=='included' and t is not None and c is not None and t>c: raise ValueError('included reasoning exceeds completion tokens')
            # Never compute a total with unresolved token semantics. Explicit totals may be audited, but not used for C with unknown semantics.
            total=None
            if p is not None and c is not None:
                if reasoning=='included': total=p+c
                elif reasoning=='separate' and t is not None: total=p+c+t
            if reasoning=='unknown' and any(v is not None for v in (p,c,t,x['total_tokens'])): raise ValueError('Native token normalization assumes inclusion for unknown semantics; declare a verified convention or leave token fields unreported in this strict workflow')
            if reasoning=='separate' and p is not None and c is not None and t is None: raise ValueError('Separate reasoning requires recorded reasoning counts when prompt and completion are known')
            if x['total_tokens'] is not None and total is None: raise ValueError('Native comparison needs token components, not a standalone total')
            if total is not None:
                if x['total_tokens'] is not None and x['total_tokens']!=total: raise ValueError('explicit total conflicts with declared token semantics')
                x['total_tokens']=total
            for k in AXES:
                if x[k] is not None: counts[k]+=1
            out.append(x)
        except ValueError as e: raise ValueError(f'{arm} row {i}: {e}') from None
    return out, {'rows':len(out),'items':len({r['item_id'] for r in out}),'coverage':{k:counts[k] for k in AXES},'min_rows_per_trial':min(groups.values()),'max_rows_per_trial':max(groups.values())}

def inspect(target,reference,category,reducer,reasoning,axis):
    a,sa=validate(target,'target',reducer,reasoning); b,sb=validate(reference,'reference',reducer,reasoning)
    ai={r['item_id'] for r in a}; bi={r['item_id'] for r in b}
    errors=[]; notes=[]
    if len(ai&bi)<2: errors.append('At least two paired items required for this report; this is not a power guarantee')
    if ai!=bi: errors.append(f'Unmatched items: target-only={len(ai-bi)}, reference-only={len(bi-ai)}')
    if category=='A' and sb['max_rows_per_trial']!=1: errors.append('Category A expects one reference sample per item/trial; greedy policy still requires external verification')
    if category=='B' and sb['min_rows_per_trial']<2: errors.append('Category B expects multiple samples per item/trial')
    field={'tokens':'total_tokens','reasoning_tokens':'reasoning_tokens','calls':'calls','cost_usd':'cost_usd'}[axis]
    if category=='C':
        if field=='total_tokens' and reasoning=='unknown': errors.append('Declare known token semantics before token matching')
        if sa['coverage'][field]!=sa['rows'] or sb['coverage'][field]!=sb['rows']: errors.append(f'Category C: missing {field}; cannot establish complete accounting')
        if not errors and sum(r[field] for r in a)==0 and sum(r[field] for r in b)==0: errors.append('Zero resource on both arms cannot establish a meaningful positive budget comparison')
    notes.append('Preflight checks syntax and coverage only. Independence, policy comparability, accounting completeness and scientific validity require evidence.')
    notes.append('Reference mean scores are not voting/ensemble accuracy. Category C native matching checks mean resource usage, not per-item hard ceilings.')
    return a,b,{'target':sa,'reference':sb,'shared_items':len(ai&bi),'errors':errors,'notes':notes,'status':'blocked' if errors else 'ready_for_native_comparison'}
