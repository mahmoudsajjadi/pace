"""Adapter contract for verified physical-call identity, not a HAL/OTel parser.
Framework adapters must explicitly map execution identity and all usage semantics.
Never deduplicate on equal usage or trace hierarchy alone.
"""
from collections import defaultdict
from .preflight import number, ident
FIELDS=('prompt_tokens','completion_tokens','reasoning_tokens','cached_prompt_tokens','cost_usd','tool_calls','verifier_calls')

def collapse(events):
    calls={}; groups=defaultdict(list)
    for i,e in enumerate(events):
        if not isinstance(e,dict): raise ValueError('Expected event object')
        # A namespaced ID assigned to a physical execution, not merely a span ID.
        key=tuple(ident(e.get(k),k) for k in ('run_id','physical_call_id'))
        trial=tuple(ident(e.get(k),k) for k in ('item_id','trial_id'))
        if e.get('identity_verified') is not True: raise ValueError(f'Event {i+1}: unverified execution identity')
        normalized={k:number(e.get(k),k) for k in FIELDS}
        if key in calls:
            old_trial,old=calls[key]
            if old_trial!=trial: raise ValueError('Physical identity assigned to different trials')
            for k in FIELDS:
                if old[k] is not None and normalized[k] is not None and old[k]!=normalized[k]: raise ValueError(f'Conflicting usage for same physical call: {k}')
                if old[k] is None: old[k]=normalized[k]
        else:
            calls[key]=(trial,normalized); groups[(key[0],*trial)].append(key)
    out=[]
    for (run,item,trial),keys in sorted(groups.items()):
        data=[calls[k][1] for k in keys]
        r={'run_id':run,'item_id':item,'trial_id':trial,'calls':len(keys),'independent_samples':None,'latency_s':None}
        for k in FIELDS:
            values=[d[k] for d in data]
            r[k]=sum(values) if all(x is not None for x in values) else None
        out.append(r)
    return {'trials':out,'events':len(events),'unique_calls':len(calls),'scope':'Accounting only; completeness, trajectory identity, end-to-end latency and correct scores must be supplied independently. Tool calls must not be duplicated across physical calls.'}
