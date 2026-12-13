import copy, csv, json, tempfile, unittest, zipfile
from pathlib import Path
import pace_standardization as p

class TestToolkit(unittest.TestCase):
    def check(self,d,needle): self.assertTrue(any(needle in e for e in p.validate(d)['errors']),p.validate(d))
    def test_valid(self): self.assertEqual(p.validate(p.example())['errors'],[])
    def test_unknown_zero(self):
        d=p.example(); d['comparison']['resources']['cost_usd']['target']['value']=0; self.check(d,'unobserved value')
    def test_boolean(self):
        d=p.example(); d['comparison']['resources']['total_tokens']['target']['value']=True; self.check(d,'finite nonnegative')
    def test_negative(self):
        d=p.example(); d['comparison']['resources']['total_tokens']['target']['value']=-1; self.check(d,'finite nonnegative')
    def test_estimated_parity(self):
        d=p.example(); d['comparison']['resources']['total_tokens']['reference']['status']='estimated'; self.check(d,'matched axis must be measured')
    def test_difference(self):
        d=p.example(); d['comparison']['scores']['difference']=.3; self.check(d,'Difference must equal')
    def test_frontier_support(self):
        d=p.example(); d['comparison']['scope']='measured_frontier'; d['comparison']['budget']['support']='outside_support'; self.check(d,'within-support')
    def test_causal_design(self):
        d=p.example(); d['comparison']['scope']='causal_coordination'; self.check(d,'Causal claim')
    def test_no_verification(self):
        d=p.example(); d['comparison']['budget']['verification']='not_assessed'; self.check(d,'budget verification')
    def test_interval(self):
        d=p.example(); d['comparison']['uncertainty'].update(status='reported',lower=1,upper=0,level=.95); self.check(d,'Invalid uncertainty')
    def test_na(self):
        d=dict(schema=p.SCHEMA,synthetic=False,applicability='not_applicable',rationale='Theory-only paper'); self.assertEqual(p.validate(d)['status'],'declared_not_applicable')
    def test_na_with_comparison(self):
        d=p.example(); d['applicability']='not_applicable'; self.check(d,'N/A record')
    def test_output(self): self.assertIn('Synthetic example',p.render(p.example()))
    def test_malformed_axis(self):
        d=p.example(); d['comparison']['budget']['matched_axes']=[{}]; self.check(d,'Unknown matched axis')
    def test_native_draft(self):
        d=p.draft_from_native({'schema':'pace-adoption-aggregate/v1','synthetic':False,'shared_items':40,'accuracy':{'mas':.8,'sas':.7,'delta':.1}})
        self.assertFalse(d['synthetic']); self.assertEqual(d['comparison']['scores']['target'],.8); self.assertEqual(d['comparison']['resources']['total_tokens']['target']['status'],'not_recorded'); self.assertTrue(p.validate(d)['errors'])
    def test_repo(self):
        with tempfile.TemporaryDirectory() as t:
            r=Path(t); (r/'pyproject.toml').write_text('[project]\nversion="0.3.1"\n'); (r/'CITATION.cff').write_text('version: 0.3.0\n'); w=r/'.github/workflows'; w.mkdir(parents=True); (w/'a.yml').write_text('  uses: setup-python@v5\n'); result=p.audit_repo(r); codes=[x['code'] for x in result['findings']]; self.assertIn('citation-version',codes); self.assertIn('workflow-uses',codes)
    def test_wheel(self):
        with tempfile.TemporaryDirectory() as t:
            w=Path(t)/'fake.whl';
            with zipfile.ZipFile(w,'w') as z:
                z.writestr('pace_eval-0.3.1.dist-info/METADATA','Name: pace-eval\nVersion: 0.3.1\n'); z.writestr('pace_eval-0.3.1.dist-info/entry_points.txt','[console_scripts]\npace = pace.cli:main\n');
                for n in ('pace/cli.py','pace_adoption/cli.py','pace_adoption/preflight.py','pace_adoption/exports.py'): z.writestr(n,'# fixture')
            self.assertEqual(p.wheel_audit(w,'0.3.1')['errors'],[]); self.assertTrue(p.wheel_audit(w,'0.3.0')['errors'])
    def test_pilot(self):
        with tempfile.TemporaryDirectory() as t:
            r=Path(t); p.pilot(r); key=p.read(r/'pilot_answer_key.json'); f=r/'pilot_assignments.csv';
            with f.open() as stream: rows=list(csv.DictReader(stream))
            for row in rows: row['flag_issue']=str(int(key[row['case_id']])); row['minutes']='3'
            with f.open('w',newline='') as stream: w=csv.DictWriter(stream,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
            result=p.analyze_pilot(f,r/'pilot_answer_key.json'); self.assertEqual(result['addendum']['correct'],8); self.assertEqual(result['correct_difference'],0)
            rows[0]['minutes']='nan'
            with f.open('w',newline='') as stream: w=csv.DictWriter(stream,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
            with self.assertRaises(ValueError): p.analyze_pilot(f,r/'pilot_answer_key.json')
if __name__=='__main__': unittest.main()
