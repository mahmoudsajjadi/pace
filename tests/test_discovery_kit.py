import importlib.util,json,pathlib,tempfile,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
def module(name):
    s=importlib.util.spec_from_file_location(name,ROOT/'scripts'/f'{name}.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
D=module('pace_discovery'); G=module('pace_geo_score'); S=module('pace_schema')
BASE='https://example.org/pace/'
META={'project_name':'PACE','package_name':'pace-eval','version':'0.3.0','short_description':'Resource-aware evaluation','urls':{'canonical_site':BASE,'repository':'https://github.com/example/pace','pypi':'https://pypi.org/project/pace-eval/','hf_paper':'https://huggingface.co/papers/2611.17610','hf_studio':'https://huggingface.co/spaces/example/pace','alphaxiv':'https://www.alphaxiv.org/abs/2611.17610'},'paper':{'title':'PACE: Test','arxiv_url':'https://arxiv.org/abs/2611.17610','doi':'10.48550/arXiv.2611.17610','doi_url':'https://doi.org/10.48550/arXiv.2611.17610','submitted_date':'2026-11-13','revised_date':'2026-11-22'},'author':{'name':'Example Author','affiliation':'Example institution'},'datasets':[{'name':'D1','url':'https://huggingface.co/datasets/example/d1','license':'CC-BY-4.0','description':'D1'},{'name':'D2','url':'https://huggingface.co/datasets/example/d2','license':'CC-BY-4.0','description':'D2'}]}
def html(name,canonical,body=''):
    return f'<html lang="en"><head><title>{name}</title><meta content="Description {name}" name="description"><link href="{canonical}" rel="canonical"><meta property="og:title" content="{name}"><meta property="og:description" content="Description {name}"><meta property="og:url" content="{canonical}"><script type="application/ld+json">{{"@type":"WebPage"}}</script></head><body><h1>{name}</h1>{body}</body></html>'
class TestKit(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=pathlib.Path(self.temp.name);(self.root/'docs'/'metrics').mkdir(parents=True)
        (self.root/'project-metadata.json').write_text(json.dumps(META));(self.root/'pyproject.toml').write_text('[project]\nname="pace-eval"\nversion="0.3.0"\n')
        for path in ['llms.txt','docs/llms.txt']:(self.root/path).write_text('# PACE')
        (self.root/'docs/index.html').write_text(html('Home',BASE,'<a href="/pace/metrics/#frontier">Metrics</a>'))
        (self.root/'docs/metrics/index.html').write_text(html('Metrics',BASE+'metrics/','<h2 id="frontier">Frontier</h2><a href="../">Home</a>'))
        D.build_sitemap(self.root,True)
    def test_clean(self): self.assertEqual(D.audit(self.root)['errors'],[])
    def test_canonical_and_title(self):
        p=self.root/'docs/index.html';p.write_text(p.read_text().replace('rel="canonical"','rel="canonical"><link rel="canonical" href="https://example.org/other/"').replace('<title>Home</title>','<title>Metrics</title>'))
        codes={x['code'] for x in D.audit(self.root)['errors']};self.assertIn('canonical',codes);self.assertIn('duplicate-title',codes)
    def test_absolute_broken(self):
        p=self.root/'docs/index.html';p.write_text(p.read_text().replace('/pace/metrics/#frontier','https://example.org/pace/missing/'));self.assertIn('broken-link',{x['code'] for x in D.audit(self.root)['errors']})
    def test_noindex(self):
        p=self.root/'docs/index.html';p.write_text(p.read_text().replace('</head>','<meta content="noindex" name="robots"></head>'));self.assertIn('noindex',{x['code'] for x in D.audit(self.root)['errors']})
    def test_citation_title(self):
        p=self.root/'docs/index.html';p.write_text(p.read_text().replace('</head>','<meta name="citation_title" content="Old title"></head>'));self.assertIn('paper-title',{x['code'] for x in D.audit(self.root)['errors']})
    def test_duplicate_sitemap(self):
        p=self.root/'docs/sitemap.xml';p.write_text(p.read_text().replace('</urlset>',f'<url><loc>{BASE}</loc></url></urlset>'));self.assertIn('duplicate',{x['code'] for x in D.audit(self.root)['errors']})
    def test_schema(self):
        g=S.graph(META);ds=[x for x in g['@graph'] if x['@type']=='Dataset'];self.assertEqual(len(ds),2);self.assertNotEqual(ds[0]['@id'],ds[1]['@id']);self.assertTrue(all('sameAs' not in x for x in ds));json.dumps(g)
    def test_geo(self):
        row=dict(date='2026-12-13',provider='example',model='m',mode='search',prompt_id='q1',trial='1',branded='0',status='completed',mentioned='1',correct_entity='1',recommended='0',cited='1',accurate='1',source_url='https://example.org/pace/'); skip={**row,'trial':'2','status':'blocked'};out=G.score([row,skip]);self.assertEqual(out[0]['metrics']['mention_rate']['denominator'],1);self.assertEqual(out[0]['metrics']['recommendation_rate']['rate'],0)
        with self.assertRaises(ValueError):G.score([row,row])
if __name__=='__main__':unittest.main()
