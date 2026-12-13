/* Educational examples only; native PACE remains authoritative. No network calls. */
(function(root){
  'use strict';
  const cases = Object.freeze({
    greedy: {name:'Single greedy response',score:60,tokens:100,tone:'warn',verdict:'Unequal token budgets',explanation:'The target looks 20 percentage points better, but uses twice the tokens. This comparison alone cannot distinguish architecture benefits from additional resources.',next:'Next: construct a stronger reference with a comparable budget.'},
    matched:{name:'Independent sampling',score:70,tokens:200,tone:'ok',verdict:'Token-matched by construction',explanation:'The target scores 10 percentage points higher than this specified reference at equal synthetic token totals. This is not evidence of a frontier or causal coordination gain.',next:'Next: assess reference strength, uncertainty and other resource dimensions.'},
    strong:{name:'Stronger independent reference',score:85,tokens:200,tone:'neutral',verdict:'A stronger reference changes the result',explanation:'The target now scores 5 percentage points lower with the same synthetic token total. The direction depends on the chosen reference policy.',next:'Next: use a justified reference family and measure its support.'}
  });
  function comparison(key){if(!Object.hasOwn(cases,key)) throw new Error('Unknown scenario'); const c=cases[key];return {...c,delta:80-c.score};}
  function plan(calls,calltokens,overhead,sampletokens){
    const values=[calls,calltokens,overhead,sampletokens];
    if(!values.every(Number.isSafeInteger)||calls<1||calls>10000||calltokens<1||calltokens>10000000||overhead<0||overhead>100000000||sampletokens<1||sampletokens>10000000) throw new Error('Enter whole numbers within the indicated limits.');
    const total=calls*calltokens+overhead; const samples=Math.floor(total/sampletokens);return {total,samples,remainder:total-samples*sampletokens};
  }
  function fixtures(){const target=[],reference=[];for(let i=0;i<40;i++){const item_id=`synthetic-${String(i).padStart(2,'0')}`;target.push({item_id,trial_id:'0',correct:Number(i<32),prompt_tokens:140,completion_tokens:60,calls:2});const correct=i<24||(i>=32&&i<36);for(let j=0;j<2;j++)reference.push({item_id,trial_id:'0',sample_id:String(j),answer:correct?'A':'B',gold:'A',prompt_tokens:70,completion_tokens:30,calls:1});}return {target,reference};}
  const jsonl = rows=>rows.map(r=>JSON.stringify(r)).join('\n')+'\n';
  if(typeof module!=='undefined'&&module.exports){module.exports={comparison,plan,fixtures,jsonl};return;}
  const doc=root.document;if(!doc)return;const $=id=>doc.getElementById(id);const fmt=n=>n.toLocaleString('en-US');
  const mini=$('pace-home-explorer');
  if(mini){
    for(const b of mini.querySelectorAll('[data-pace-case]'))b.addEventListener('click',()=>{
      const c=comparison(b.dataset.paceCase);
      for(const x of mini.querySelectorAll('[data-pace-case]'))x.setAttribute('aria-pressed',String(x===b));
      const set=(key,value)=>{mini.querySelector('[data-pace-value="'+key+'"]').textContent=value;};
      set('score',c.score+'%');set('tokens',fmt(c.tokens));set('delta',(c.delta>0?'+':c.delta<0?'−':'')+Math.abs(c.delta)+' pp');set('verdict',c.verdict);set('explanation',c.explanation);
    });
  }
  if(!$('download-demo'))return;

  function save(name,text,mime='text/plain;charset=utf-8'){const url=URL.createObjectURL(new Blob([text],{type:mime}));const a=doc.createElement('a');a.href=url;a.download=name;doc.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);}
  // Create a single JSON bundle, avoiding browser multi-download prompts.
  $('download-demo').addEventListener('click',()=>{const f=fixtures();save('pace-synthetic-demo.json',JSON.stringify({synthetic:true,description:'Matched teaching fixture only. No inference was performed. Use the native PACE demo or extract each array into JSONL.',target:f.target,reference:f.reference,expected:{paired_items:40,target_accuracy:0.8,reference_accuracy:0.7,pairwise_delta:0.1,tokens_per_item:200},commands:['pace demo --out pace-demo']},null,2)+'\n','application/json');$('demo-status').textContent='Synthetic JSON bundle prepared. For native JSONL output, run pace demo.';});
  for(const b of doc.querySelectorAll('[data-case]'))b.addEventListener('click',()=>{const c=comparison(b.dataset.case);for(const x of doc.querySelectorAll('[data-case]'))x.setAttribute('aria-pressed',String(x===b));$('reference-name').textContent=c.name;$('reference-score').textContent=c.score+'%';$('reference-bar').style.width=c.score+'%';$('reference-tokens').textContent=fmt(c.tokens);$('delta').textContent=(c.delta>0?'+':c.delta<0?'−':'')+Math.abs(c.delta)+' pp';$('verdict').textContent=c.verdict;$('explanation').textContent=c.explanation;$('next').textContent=c.next;$('result').dataset.tone=c.tone;});
  const ids=['calls','calltokens','overhead','sampletokens'];const read=()=>ids.map(id=>$(id).value.trim()===''?NaN:Number($(id).value));
  function updatePlan(){try{const p=plan(...read());$('plan-total').textContent=fmt(p.total)+' tokens';$('plan-count').textContent=fmt(p.samples)+' whole estimated samples; '+fmt(p.remainder)+' tokens remaining.';$('download-plan').disabled=false;}catch(e){$('plan-total').textContent='Check inputs';$('plan-count').textContent=e.message;$('download-plan').disabled=true;}}
  ids.forEach(id=>$(id).addEventListener('input',updatePlan));updatePlan();
  $('download-plan').addEventListener('click',()=>{const [calls,calltokens,overhead,sampletokens]=read();const p=plan(calls,calltokens,overhead,sampletokens);save('pace-experiment-plan.json',JSON.stringify({status:'planning_only',calls,calltokens,overhead,sampletokens,...p,warning:'Estimated tokens only; not an executed experiment, parity determination, or published PACE estimator.'},null,2)+'\n','application/json');});
  const checks=[...doc.querySelectorAll('#checklist input')];const count=()=>checks.filter(x=>x.checked).length;const update=()=>{$('readiness').textContent=`${count()} of ${checks.length} questions reviewed`;};checks.forEach(x=>x.addEventListener('change',update));
  $('download-checklist').addEventListener('click',()=>save('pace-research-checklist.md','# Resource-aware research checklist\n\nSelf-reported; not certification.\n\n'+checks.map(x=>`- [${x.checked?'x':' '}] ${x.parentElement.textContent.trim()}`).join('\n')+'\n'));
  for(const button of doc.querySelectorAll('[data-copy]'))button.addEventListener('click',async()=>{const text=$(button.dataset.copy).textContent;try{await navigator.clipboard.writeText(text);$('copy-status').textContent='Commands copied.';}catch{const range=doc.createRange();range.selectNodeContents($(button.dataset.copy));const selection=root.getSelection();selection.removeAllRanges();selection.addRange(range);$('copy-status').textContent='Commands selected. Press Ctrl+C (or Command+C) to copy.';}});
})(typeof window!=='undefined'?window:globalThis);
