import argparse, contextlib, io, json, tempfile, unittest, importlib.util
from pathlib import Path
from pace_adoption import cli, preflight, telemetry
from pace_adoption.demo_fixtures import demo_rows
from pace_adoption.exports import aggregate
from pace_adoption.reporting import check
ROOT=Path(__file__).resolve().parents[1]
class FakeResult:
    shared_items=40; delta=.10; category={'status':'verified'}
    def to_dict(self): return {'accuracy':{'mas':.8,'sas':.7,'delta':.1,'ci_low':-.05,'ci_high':.25},'shared_items':40,'category':self.category,'items':[{'item_id':'PRIVATE-123'}],'issues':['PRIVATE-123'],'parameters':{'path':'C:/secret'}}
    def to_json(self,p): p.write_text(json.dumps(self.to_dict()))
    def to_latex(self,p): p.write_text('PRIVATE-123')
    def summary(self): return 'PRIVATE-123'
class FakeBackend:
    def compare(self,a,b,**kwargs): self.kwargs=kwargs; return FakeResult()
class FailingBackend:
    def compare(self,*args,**kwargs): raise ValueError('synthetic failure')
def opts(**kw): return argparse.Namespace(**({'cmd':'demo','out':'unused'}|kw))
class Tests(unittest.TestCase):
    def inspect(self,a=None,b=None,category='C',reasoning='included',axis='tokens'):
        x,y=demo_rows(); return preflight.inspect(x if a is None else a,y if b is None else b,category,'vote',reasoning,axis)
    def test_demo(self):
        a,b,r=self.inspect(); self.assertEqual(r['shared_items'],40); self.assertFalse(r['errors']); self.assertEqual(sum(x['total_tokens'] for x in a),sum(x['total_tokens'] for x in b)); self.assertEqual(sum(x['correct'] for x in a),32)
    def test_no_inferred_calls(self):
        a,b=demo_rows(); del a[0]['calls']; x,_,_=self.inspect(a,b); self.assertIsNone(x[0]['calls'])
    def test_missing_reasoning_not_zero(self):
        a,b,r=self.inspect(); self.assertIsNone(a[0]['reasoning_tokens']); self.assertEqual(r['target']['coverage']['reasoning_tokens'],0)
    def test_missing_tokens(self):
        a,b=demo_rows(); del a[0]['prompt_tokens']; self.assertTrue(self.inspect(a,b)[2]['errors'])
    def test_duplicate(self):
        a,b=demo_rows(); self.assertRaises(ValueError,self.inspect,a+[a[0]],b)
    def test_unmatched(self):
        a,b=demo_rows(); self.assertIn('Unmatched',self.inspect(a[1:],b)[2]['errors'][0])
    def test_unknown_semantics_reject(self): self.assertRaises(ValueError,self.inspect,reasoning='unknown')
    def test_separate_requires_counts(self): self.assertRaises(ValueError,self.inspect,reasoning='separate')
    def test_total_only_rejected(self):
        a,b=demo_rows(); a[0].pop('prompt_tokens'); a[0]['total_tokens']=200; self.assertRaises(ValueError,self.inspect,a,b)
    def test_total_conflict(self):
        a,b=demo_rows(); a[0]['total_tokens']=201; self.assertRaises(ValueError,self.inspect,a,b)
    def test_gold_conflict(self):
        a,b=demo_rows(); b[1]['gold']='B'; self.assertRaises(ValueError,self.inspect,a,b)
    def test_raw_calls_reject(self):
        a,b=demo_rows(); a[0]['round']=0; self.assertRaises(ValueError,self.inspect,a,b)
    def test_nan_reject(self):
        a,b=demo_rows(); a[0]['correct']=float('nan'); self.assertRaises(ValueError,self.inspect,a,b)
    def test_overwrite(self):
        with tempfile.TemporaryDirectory() as d: self.assertRaises(FileExistsError,cli.run,opts(out=d),FakeBackend(),'mock')
    def test_failure_no_output(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/'result'; self.assertRaises(ValueError,cli.run,opts(out=str(out)),FailingBackend(),'mock'); self.assertFalse(out.exists())
    def test_exports_and_native_delegate(self):
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            out=Path(d)/'result'; f=FakeBackend(); self.assertEqual(cli.run(opts(out=str(out)),f,'mock'),0); self.assertTrue(f.kwargs['strict_category']); self.assertEqual(f.kwargs['on_unmatched'],'raise'); self.assertEqual(json.loads((out/'manifest.json').read_text())['status'],'completed'); self.assertIn('PRIVATE-123',(out/'private'/'comparison.native.json').read_text()); self.assertNotIn('PRIVATE-123',''.join(p.read_text() for p in (out/'candidate-share').iterdir())); self.assertNotIn('C:/secret',(out/'candidate-share'/'comparison.aggregate.json').read_text())
    def test_csv_width(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.csv'; p.write_text('a,b\n1\n'); self.assertRaises(ValueError,preflight.load,p)
    def test_duplicate_json_key(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.jsonl'; p.write_text('{"a":1,"a":2}'); self.assertRaises(ValueError,preflight.load,p)
    def events(self): return json.loads((ROOT/'fixtures'/'nested_spans.json').read_text())
    def test_nested_retry(self):
        r=telemetry.collapse(self.events()); self.assertEqual(r['unique_calls'],2); self.assertEqual(r['trials'][0]['prompt_tokens'],1200); self.assertIsNone(r['trials'][0]['independent_samples']); self.assertIsNone(r['trials'][0]['latency_s'])
    def test_identity_unknown(self):
        a=self.events(); a[0]['identity_verified']=False; self.assertRaises(ValueError,telemetry.collapse,a)
    def test_identity_conflict(self):
        a=self.events(); a[1]['prompt_tokens']=700; self.assertRaises(ValueError,telemetry.collapse,a)
    def test_incomplete_usage(self):
        a=self.events(); del a[2]['cost_usd']; self.assertIsNone(telemetry.collapse(a)['trials'][0]['cost_usd'])
    def test_reporting(self):
        d=json.loads((ROOT/'docs'/'reporting'/'resource-disclosure.example.json').read_text(encoding='utf-8')); self.assertFalse(check(d)[0]); d['resources']['reasoning_tokens']['target']=0; self.assertTrue(check(d)[0])
    def test_native_if_installed(self):
        if importlib.util.find_spec('pace') is None: self.skipTest('Real PACE not installed in sandbox; required release gate')
        with tempfile.TemporaryDirectory() as d,contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cli.run(opts(out=str(Path(d)/'demo'))),0)
if __name__=='__main__': unittest.main()
