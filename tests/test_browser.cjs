const test=require('node:test'); const assert=require('node:assert/strict'); const {parseJSONL,preview}=require('../docs/preflight/preflight.js');
const a=[{item_id:'x',trial_id:'0',correct:1}],b=[{item_id:'x',trial_id:'0',sample_id:'0',answer:'A',gold:'A'}];
test('missing is not zero',()=>assert.equal(preview(a,b,'vote').target_coverage.total_tokens,0));
test('pairs and mismatches',()=>assert.equal(preview(a,[{...b[0],item_id:'y'}],'vote').target_only,1));
test('duplicate keys rejected',()=>assert.throws(()=>preview([...a,...a],b,'vote')));
test('invalid JSONL rejected',()=>assert.throws(()=>parseJSONL('{bad')));
test('zero measured resource is recorded',()=>assert.equal(preview([{...a[0],total_tokens:0}],b,'vote').target_coverage.total_tokens,1));
