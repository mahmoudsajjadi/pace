#!/usr/bin/env python3
"""Print a replacement homepage JSON-LD graph; does not edit files.
Verify dataset counts and licenses before publishing. Run from repository root.
"""
import json, pathlib, sys

def graph(m):
    base=m['urls']['canonical_site'].rstrip('/')+'/'; urls=m['urls']; paper=m['paper']; author=m['author']; person=base+'#author'; article=paper['arxiv_url']; site=base+'#website'; software=base+'#software'; studio=base+'#studio'
    items=[
        {'@type':'Person','@id':person,'name':author['name'],'affiliation':{'@type':'Organization','name':author['affiliation']}},
        {'@type':'WebSite','@id':site,'name':m['project_name'],'alternateName':m.get('brand_alias','PACE-Eval'),'url':base,'description':m['short_description']},
        {'@type':'WebPage','@id':base+'#webpage','url':base,'name':m['project_name'],'isPartOf':{'@id':site},'about':[{'@id':article},{'@id':software}]},
        {'@type':'ScholarlyArticle','@id':article,'headline':paper['title'],'name':paper['title'],'author':{'@id':person},'datePublished':paper['submitted_date'],'dateModified':paper['revised_date'],'identifier':paper['doi'],'url':article,'sameAs':[paper['doi_url'],urls['hf_paper'],urls['alphaxiv']],'inLanguage':'en','isAccessibleForFree':True},
        {'@type':'SoftwareSourceCode','@id':software,'name':m['project_name'],'version':m['version'],'codeRepository':urls['repository'],'url':urls['pypi'],'programmingLanguage':'Python','license':'https://www.apache.org/licenses/LICENSE-2.0','author':{'@id':person},'isBasedOn':{'@id':article}},
        {'@type':'WebApplication','@id':studio,'name':'PACE Studio','url':urls['hf_studio'],'applicationCategory':'DeveloperApplication','author':{'@id':person},'isBasedOn':{'@id':article}}
    ]
    # Different datasets are different entities. No shared archive DOI asserted as an identity.
    for d in m['datasets']:
        if d['license']!='CC-BY-4.0': raise ValueError('Review dataset license')
        items.append({'@type':'Dataset','@id':d['url'],'name':d['name'],'url':d['url'],'description':d['description'],'license':'https://creativecommons.org/licenses/by/4.0/','creator':{'@id':person},'isBasedOn':{'@id':article}})
    return {'@context':'https://schema.org','@graph':items}
if __name__=='__main__':
    root=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else pathlib.Path.cwd(); g=graph(json.loads((root/'project-metadata.json').read_text(encoding='utf-8')))
    print('<script type="application/ld+json">\n'+json.dumps(g,indent=2,ensure_ascii=False).replace('<','\\u003c')+'\n</script>')
