#!/usr/bin/env python3
"""Score manually adjudicated GEO tests. Never treats an untested prompt as a negative."""
import argparse,csv,collections,json,math,pathlib
KEYS=('correct_entity','recommended','cited','accurate')
def interval(k,n):
    if not n:return None
    z=1.96;p=k/n;d=1+z*z/n;c=(p+z*z/(2*n))/d;h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [round(max(0,c-h),4),round(min(1,c+h),4)]
def score(rows):
    grouped=collections.defaultdict(list); seen=set()
    for row in rows:
        if row['status']!='completed' or row['branded']!='0':continue
        key=tuple(row[x] for x in ('date','provider','model','mode','prompt_id','trial'))
        if key in seen:raise ValueError(f'Duplicate trial: {key}')
        seen.add(key)
        for f in ('mentioned',*KEYS):
            if row[f] not in ('0','1'):raise ValueError(f'Missing/invalid {f} for {key}')
        if any(row[f]=='1' for f in KEYS) and row['mentioned']=='0':raise ValueError(f'Inconsistent labels {key}')
        if any(row[f]=='1' for f in ('recommended','cited','accurate')) and row['correct_entity']=='0':raise ValueError(f'Wrong entity labeled as successful {key}')
        if row['cited']=='1' and not row.get('source_url','').strip():raise ValueError(f'Citation without source {key}')
        grouped[tuple(row[x] for x in ('date','provider','model','mode'))].append(row)
    out=[]
    for key,rs in sorted(grouped.items()):
        n=len(rs);mentions=sum(int(x['mentioned']) for x in rs);correct=sum(int(x['correct_entity']) for x in rs)
        metrics={}
        for name,k,d in [('mention_rate',mentions,n),('recommendation_rate',sum(int(x['recommended']) for x in rs),n),('citation_rate',sum(int(x['cited']) for x in rs),n),('entity_accuracy',correct,mentions),('factual_accuracy',sum(int(x['accurate']) for x in rs),correct)]:
            metrics[name]={'numerator':k,'denominator':d,'rate':round(k/d,4) if d else None,'wilson_95':interval(k,d)}
        out.append(dict(zip(('date','provider','model','mode'),key),metrics=metrics))
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('input',type=pathlib.Path);p.add_argument('--out',type=pathlib.Path);a=p.parse_args()
    with a.input.open(newline='',encoding='utf-8') as f: data=score(csv.DictReader(f))
    text=json.dumps(data,indent=2)+'\n'
    if a.out:a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(text)
    else:print(text,end='')
