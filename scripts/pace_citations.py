#!/usr/bin/env python3
"""Read-only citation snapshot from official APIs; no cross-database addition.
Keys from OPENALEX_API_KEY and S2_API_KEY. No keys printed or stored.
"""
import argparse,datetime as dt,json,os,pathlib,urllib.parse as u,urllib.request as r,urllib.error

def get(url,headers=None):
    req=r.Request(url,headers={'User-Agent':'PACE-Citation-Monitor/1.0',**(headers or {})})
    with r.urlopen(req,timeout=30) as response:return json.load(response)

def snapshot(doi,max_pages):
    result={'observed_at':dt.datetime.now(dt.timezone.utc).isoformat(),'doi':doi,'sources':{}}
    key=os.environ.get('OPENALEX_API_KEY')
    if not key:result['sources']['openalex']={'status':'blocked','reason':'OPENALEX_API_KEY not configured','count':None}
    else:
        try:
            headers={'Authorization':'Bearer '+key}; base='https://api.openalex.org/works'; fields='id,doi,display_name,publication_year,cited_by_count'
            work=get(base+'?'+u.urlencode({'filter':'doi:'+doi,'select':fields,'per_page':10}),headers); matches=work['results']
            if len(matches)!=1:result['sources']['openalex']={'status':'review_identity','count':None,'matches':matches}
            else:
                w=matches[0]; citing=[];cursor='*';pages=0
                while cursor and pages<max_pages:
                    payload=get(base+'?'+u.urlencode({'filter':'cites:'+w['id'].rsplit('/',1)[-1],'select':fields,'per_page':100,'cursor':cursor}),headers)
                    citing+=payload['results'];cursor=payload['meta'].get('next_cursor');pages+=1
                    if not payload['results']:cursor=None
                result['sources']['openalex']={'status':'ok','work':w,'count':w['cited_by_count'],'citing_records':citing,'records_complete':not bool(cursor)}
        except (OSError,ValueError,KeyError) as e: result['sources']['openalex']={'status':'unavailable','reason':type(e).__name__,'count':None}
    try:
        base='https://api.semanticscholar.org/graph/v1/paper/'; headers={};key=os.environ.get('S2_API_KEY')
        if key:headers['x-api-key']=key
        fields='paperId,title,year,citationCount,externalIds,url'; w=get(base+u.quote('DOI:'+doi,safe='')+'?'+u.urlencode({'fields':fields}),headers)
        citing=[];offset=0;pages=0
        while offset is not None and pages<max_pages:
            payload=get(base+w['paperId']+'/citations?'+u.urlencode({'fields':'title,year,externalIds,url','limit':100,'offset':offset}),headers)
            citing.extend(x.get('citingPaper',{}) for x in payload['data']);offset=payload.get('next');pages+=1
        result['sources']['semantic_scholar']={'status':'ok','work':w,'count':w['citationCount'],'citing_records':citing,'records_complete':offset is None}
    except (OSError,ValueError,KeyError) as e:result['sources']['semantic_scholar']={'status':'unavailable','reason':type(e).__name__,'count':None}
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--doi',default='10.48550/arXiv.2611.17610');p.add_argument('--max-pages',type=int,default=3);p.add_argument('--out',type=pathlib.Path,required=True);a=p.parse_args()
    if a.max_pages<1 or a.max_pages>100: p.error('--max-pages must be 1–100')
    data=snapshot(a.doi,a.max_pages);a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8'); print('Saved citation snapshot:',a.out)
