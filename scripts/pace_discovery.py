#!/usr/bin/env python3
"""Additive PACE SEO audit, sitemap builder and live smoke check. Python 3.11+; stdlib only.
Run from repository root. Does not modify existing HTML or contact remote sites unless requested.
"""
from __future__ import annotations
import argparse, collections, datetime as dt, json, pathlib, re, sys, urllib.error, urllib.parse as u, urllib.request as r, urllib.robotparser, xml.etree.ElementTree as ET
from html.parser import HTMLParser
import tomllib

NS='http://www.sitemaps.org/schemas/sitemap/0.9'
ET.register_namespace('', NS)
class Page(HTMLParser):
    def __init__(self,text):
        super().__init__(convert_charrefs=True); self.meta=collections.defaultdict(list); self.canon=[]; self.links=[]; self.ids=[]; self.titles=[]; self.h1=[]; self.jsonld=[]; self.lang=None; self._capture=None; self._buf=[]; self.feed(text); self.close()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='html': self.lang=a.get('lang')
        if tag=='meta':
            key=(a.get('name') or a.get('property') or '').lower()
            if key: self.meta[key].append(a.get('content') or '')
        if tag=='link' and 'canonical' in (a.get('rel') or '').lower().split(): self.canon.append(a.get('href') or '')
        if tag in ('title','h1') or (tag=='script' and (a.get('type') or '').lower()=='application/ld+json'):
            self._capture=tag; self._buf=[]
        if a.get('id'): self.ids.append(a['id'])
        if tag=='a' and a.get('name'): self.ids.append(a['name'])
        for k in ('href','src','poster'):
            if a.get(k): self.links.append((tag,k,a[k]))
        if tag=='img' and 'alt' not in a: self.links.append(('img','missing-alt',a.get('src','')))
    def handle_endtag(self,tag):
        if tag==self._capture:
            s=''.join(self._buf).strip()
            {'title':self.titles,'h1':self.h1,'script':self.jsonld}[tag].append(s); self._capture=None
    def handle_data(self,data):
        if self._capture: self._buf.append(data)

def canonical(rel,base):
    return base + ('' if rel=='index.html' else rel[:-10] if rel.endswith('/index.html') else rel)
def normalized(s): return ' '.join(s.split()).casefold()
def noindex(p): return any(re.search(r'\b(noindex|none)\b',x,re.I) for k in ('robots','googlebot','bingbot') for x in p.meta.get(k,[]))
def load(root):
    m=json.loads((root/'project-metadata.json').read_text(encoding='utf-8')); base=m['urls']['canonical_site'].rstrip('/')+'/'
    if u.urlsplit(base).scheme!='https' or not u.urlsplit(base).netloc: raise ValueError('canonical_site must be a public HTTPS URL')
    docs=root/'docs'; pages={p.relative_to(docs).as_posix():Page(p.read_text(encoding='utf-8')) for p in sorted(docs.rglob('*.html'))}
    policy_path=root/'config'/'pace-discovery.json'; policy=json.loads(policy_path.read_text()) if policy_path.exists() else {}
    return m,base,docs,pages,policy

def target_for(url,base,docs):
    p,b=u.urlsplit(url),u.urlsplit(base)
    if (p.scheme,p.netloc)!=(b.scheme,b.netloc) or not p.path.startswith(b.path): return None
    rel=u.unquote(p.path[len(b.path):]); path=(docs/rel).resolve()
    if not path.is_relative_to(docs.resolve()): raise ValueError('path escapes docs')
    if p.path.endswith('/') or path.is_dir(): path=path/'index.html'
    return path

def included(rel,p,policy): return rel not in policy.get('exclude_html',[]) and not noindex(p)
def sitemap_expected(base,pages,policy):
    return {canonical(rel,base) for rel,p in pages.items() if included(rel,p,policy)} | {u.urljoin(base,x) for x in policy.get('indexable_assets',[])}
def build_sitemap(root,write=False):
    m,base,docs,pages,policy=load(root); urls=sitemap_expected(base,pages,policy); elem=ET.Element(f'{{{NS}}}urlset')
    for url in sorted(urls):
        path=target_for(url,base,docs)
        if path is None or not path.is_file(): raise ValueError(f'Invalid sitemap target {url}')
        row=ET.SubElement(elem,f'{{{NS}}}url'); ET.SubElement(row,f'{{{NS}}}loc').text=url
        rel=path.relative_to(docs.resolve()).as_posix(); stamp=policy.get('lastmod',{}).get(rel)
        if stamp: dt.date.fromisoformat(stamp); ET.SubElement(row,f'{{{NS}}}lastmod').text=stamp
    ET.indent(elem,space='  '); text=ET.tostring(elem,encoding='unicode',xml_declaration=False)
    text='<?xml version="1.0" encoding="UTF-8"?>\n'+text+'\n'
    if write: (docs/'sitemap.xml').write_text(text,encoding='utf-8')
    else: print(text,end='')

def audit(root):
    m,base,docs,pages,policy=load(root); errors=[]; warnings=[]; titles={}; descriptions={}; inbound=collections.Counter()
    def issue(level,rel,code,msg): (errors if level=='error' else warnings).append(dict(file=rel,code=code,message=msg))
    if not pages: issue('error','docs','empty','No HTML pages')
    for rel,p in pages.items():
        c=canonical(rel,base); indexed=included(rel,p,policy)
        if indexed:
            for key,values in [('title',p.titles),('description',p.meta.get('description',[])),('canonical',p.canon)]:
                if len(values)!=1 or not values[0].strip(): issue('error',rel,key,'Expected exactly one non-empty value')
            if p.canon!=[c]: issue('error',rel,'canonical',f'Expected {c}, got {p.canon}')
            if not p.lang: issue('error',rel,'lang','Missing document language')
            if len(p.h1)!=1: issue('warning',rel,'h1',f'{len(p.h1)} H1 elements; review hierarchy')
            for key,values,seen in [('title',p.titles,titles),('description',p.meta.get('description',[]),descriptions)]:
                if values:
                    n=normalized(values[0]);
                    if n in seen: issue('error',rel,'duplicate-'+key,seen[n])
                    seen[n]=rel
            for key in ('og:title','og:description','og:url'):
                if len(p.meta.get(key,[]))!=1 or not p.meta[key][0]: issue('warning',rel,key,'Missing or duplicate Open Graph tag')
            if p.meta.get('og:url') and p.meta['og:url']!=[c]: issue('error',rel,'og:url','Does not match canonical')
            if not p.jsonld: issue('warning',rel,'jsonld','No JSON-LD; add only if useful')
        if noindex(p) and rel not in policy.get('exclude_html',[]): issue('error',rel,'noindex','Unexpected noindex; document intentionally excluded pages')
        for i,block in enumerate(p.jsonld):
            try: json.loads(block)
            except ValueError as e: issue('error',rel,'jsonld',f'Block {i+1}: {e}')
        for ident,n in collections.Counter(p.ids).items():
            if n>1: issue('warning',rel,'duplicate-id',ident)
        for tag,key,raw in p.links:
            if key=='missing-alt': issue('warning',rel,'alt',raw); continue
            if tag=='link' and raw in p.canon: continue
            raw=raw.strip()
            if u.urlsplit(raw).scheme not in ('','http','https'): continue
            url=u.urljoin(c,raw); q=u.urlsplit(url); b=u.urlsplit(base)
            if (q.scheme,q.netloc)==(b.scheme,b.netloc) and not q.path.startswith(b.path): issue('warning',rel,'outside-base',raw); continue
            try: dest=target_for(url,base,docs)
            except ValueError as e: issue('error',rel,'escape',str(e)); continue
            if dest is None: continue
            if not dest.is_file(): issue('error',rel,'broken-link',raw); continue
            drel=dest.relative_to(docs.resolve()).as_posix()
            if tag=='a' and drel in pages and drel!=rel: inbound[drel]+=1
            if q.fragment and drel in pages and u.unquote(q.fragment) not in pages[drel].ids: issue('warning',rel,'fragment',raw)
        for key in ('citation_title','dc.title'):
            for value in p.meta.get(key,[]):
                if value!=m['paper']['title']: issue('error',rel,'paper-title',f'{key} differs from central paper.title')
    for rel,p in pages.items():
        if rel!='index.html' and included(rel,p,policy) and inbound[rel]==0: issue('warning',rel,'orphan','No incoming HTML anchor from another local page')
    try:
        tree=ET.parse(docs/'sitemap.xml'); locs=[x.text.strip() for x in tree.findall(f'{{{NS}}}url/{{{NS}}}loc') if x.text]; expected=sitemap_expected(base,pages,policy)
        if tree.getroot().tag!=f'{{{NS}}}urlset': issue('error','sitemap.xml','root','Expected urlset')
        for loc,n in collections.Counter(locs).items():
            if n>1: issue('error','sitemap.xml','duplicate',loc)
        for loc in sorted(expected-set(locs)): issue('error','sitemap.xml','missing-url',loc)
        for loc in sorted(set(locs)-expected): issue('warning','sitemap.xml','extra-url',loc)
        for loc in locs:
            dest=target_for(loc,base,docs)
            if dest is None or not dest.is_file(): issue('error','sitemap.xml','invalid-target',loc)
    except (OSError,ValueError,ET.ParseError) as e: issue('error','sitemap.xml','parse',str(e))
    try:
        project=tomllib.loads((root/'pyproject.toml').read_text())['project']
        if project['version']!=m['version']: issue('error','pyproject.toml','version','Metadata differs')
        if project['name']!=m['package_name']: issue('error','pyproject.toml','name','Metadata differs')
    except (OSError,KeyError,ValueError) as e: issue('error','pyproject.toml','parse',str(e))
    try:
        if (root/'llms.txt').read_bytes()!=(docs/'llms.txt').read_bytes(): issue('error','llms.txt','drift','Root and deployed versions differ')
    except OSError as e: issue('error','llms.txt','missing',str(e))
    return {'base':base,'pages':len(pages),'errors':errors,'warnings':warnings}

def fetch(url,timeout=20):
    req=r.Request(url,headers={'User-Agent':'PACE-Discovery-Audit/1.0 (site-owner diagnostic)'})
    try:
        with r.urlopen(req,timeout=timeout) as response: return response.status,response.geturl(),dict(response.headers.items()),response.read(4_000_000).decode('utf-8','replace'),None
    except urllib.error.HTTPError as e: return e.code,e.geturl(),dict(e.headers.items()),'',str(e)
    except (OSError,ValueError) as e: return None,url,{},'',str(e)

def live(root):
    _,base,docs,pages,policy=load(root); result=[]; origin=u.urljoin(base,'/robots.txt'); status,final,headers,body,error=fetch(origin)
    robots={'url':origin,'status':status,'final':final,'error':error,'rules':None}
    if status==200:
        rp=urllib.robotparser.RobotFileParser(); rp.parse(body.splitlines()); robots['rules']={bot:rp.can_fetch(bot,base) for bot in ['Googlebot','Bingbot','OAI-SearchBot','Claude-SearchBot','PerplexityBot']}; robots['note']='Approximate parser; manually verify provider semantics and actual crawler access.'
    for url in sorted(sitemap_expected(base,pages,policy)|{u.urljoin(base,'sitemap.xml'),u.urljoin(base,'llms.txt')}):
        status,final,headers,body,error=fetch(url); headers={k.lower():v for k,v in headers.items()}; page=Page(body) if 'html' in headers.get('content-type','').lower() and status==200 else None
        result.append({'url':url,'status':status,'final':final,'content_type':headers.get('content-type'),'x_robots_tag':headers.get('x-robots-tag'),'canonical':page.canon if page else None,'html_noindex':noindex(page) if page else None,'error':error})
    return {'host_robots':robots,'urls':result}

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--root',type=pathlib.Path,default=pathlib.Path.cwd()); parser.add_argument('--out',type=pathlib.Path); sub=parser.add_subparsers(dest='cmd',required=True); sub.add_parser('audit'); s=sub.add_parser('sitemap'); s.add_argument('--write',action='store_true'); sub.add_parser('live'); args=parser.parse_args(); root=args.root.resolve()
    if args.cmd=='sitemap': build_sitemap(root,args.write); return 0
    data=audit(root) if args.cmd=='audit' else live(root); text=json.dumps(data,indent=2,ensure_ascii=False)+'\n'
    if args.out: args.out.parent.mkdir(parents=True,exist_ok=True); args.out.write_text(text,encoding='utf-8')
    else: print(text,end='')
    if args.cmd=='audit': return bool(data['errors'])
    return int(any(x['status']!=200 or x['final']!=x['url'] or x['html_noindex'] or (x['canonical'] is not None and x['canonical']!=[x['url']]) or re.search(r'\b(noindex|none)\b',x['x_robots_tag'] or '',re.I) for x in data['urls']))
if __name__=='__main__': raise SystemExit(main())
