"""Aggregate-only candidate blind-review export. No raw IDs, paths, text, or hashes.
Not a guarantee of anonymity: distinctive experimental results can identify a study.
"""
import json, math
from pathlib import Path

def finite(v):
    if v is None: return None
    if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v): raise ValueError('Unexpected non-finite/native scalar')
    return v

def aggregate(result, options, version, synthetic=False):
    d=result.to_dict(); acc=d['accuracy']; allowed=('mas','sas','delta','ci_low','ci_high')
    count=d['shared_items']
    if isinstance(count,bool) or not isinstance(count,int) or count<=0: raise ValueError('Invalid native shared_items')
    resources={arm:{axis:finite(d.get('resources',{}).get(arm,{}).get(axis)) for axis in ('total_tokens','reasoning_tokens','calls','independent_samples','cost_usd','latency_s','tool_calls','verifier_calls')} for arm in ('mas','sas')}
    return {'resources_mean_per_item':resources,'schema':'pace-adoption-aggregate/v1','shared_items':count,'accuracy':{k:finite(acc.get(k)) for k in allowed},'options':{k:options[k] for k in ('category','axis','reducer','reasoning','tol','seed')},'pace_version':version,'synthetic':synthetic,'native_category_status':d['category']['status'] if d['category']['status'] in ('verified','rejected','inferred') else 'other','scope':'Pairwise comparison of supplied policies; not a frontier estimate or a causal effect. Native interval is exploratory until calibration and assumptions are established. Review anonymity manually.'}

def write_public(folder, data):
    folder.mkdir()
    (folder/'comparison.aggregate.json').write_text(json.dumps(data,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    def pct(x): return 'n/r' if x is None else f'{100*x:.2f}'
    a=data['accuracy']; label='Synthetic demonstration only. ' if data['synthetic'] else ''
    # Fixed strings and numeric scalars only, no interpolated untrusted TeX.
    table=(r'\begin{table}[t]'+'\n'+r'\centering'+'\n'+r'\caption{'+label+'Pairwise comparison, percentage points for difference. Resource means per item; latency is summed, not wall clock. Native interval is exploratory; not a frontier or causal estimate.}'+'\n'+r'\begin{tabular}{lr}\toprule'+'\n')
    for key,val in [('Paired items',str(data['shared_items'])),('Target score (percent)',pct(a['mas'])),('Reference score (percent)',pct(a['sas'])),('Difference (pp)',pct(a['delta'])),('Native lower bound (pp)',pct(a['ci_low'])),('Native upper bound (pp)',pct(a['ci_high']))]: table+=key+' & '+val+r' \\'+'\n'
    for axis in ('total_tokens','reasoning_tokens','calls','independent_samples','cost_usd','latency_s','tool_calls','verifier_calls'):
        name=axis.replace('_',' ')
        for arm,arm_label in [('mas','Target'),('sas','Reference')]:
            value=data['resources_mean_per_item'][arm][axis]
            table+=arm_label+' '+name+' & '+('n/r' if value is None else f'{value:.6g}')+r' \\'+'\n'
    table+=r'\bottomrule\end{tabular}'+'\n'+r'\end{table}'+'\n'
    (folder/'pace_card.tex').write_text(table,encoding='utf-8')
    (folder/'REVIEW_BEFORE_SHARING.md').write_text('Candidate blind-review export only. Do not upload private/ to a submission. Review venue anonymity rules; results can identify a project. Complete the resource disclosure and report native interval method, assumptions and limitations. No scientific certification is implied.\n',encoding='utf-8')
