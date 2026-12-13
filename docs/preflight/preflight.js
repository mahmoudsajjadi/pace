'use strict';
const FIELDS=['prompt_tokens','completion_tokens','reasoning_tokens','total_tokens','calls','independent_samples','cost_usd','latency_s','tool_calls'];
function parseJSONL(text){
  const rows=text.replace(/^\uFEFF/,'').split(/\r?\n/).filter(s=>s.trim()).map((line,i)=>{let row;try{row=JSON.parse(line)}catch{throw Error(`Invalid JSON at row ${i+1}`)}if(!row||Array.isArray(row)||typeof row!=='object')throw Error(`Object required at row ${i+1}`);return row;});
  if(!rows.length||rows.length>100000)throw Error('Expected 1 to 100000 rows');return rows;
}
function id(v){if((typeof v!=='string'&&!(typeof v==='number'&&Number.isSafeInteger(v)))||!String(v).trim()||String(v).trim()!==String(v))throw Error('Missing or ambiguous identifier');return String(v)}
function summarize(rows,arm,reducer){const keys=new Set(),items=new Set();const coverage=Object.fromEntries(FIELDS.map(k=>[k,0]));
 for(const row of rows){if(['agent','round','agent_id','round_id'].some(k=>Object.hasOwn(row,k)))throw Error('Raw call rows are not supported');let item=id(row.item_id),trial=id(row.trial_id);let key=JSON.stringify(arm==='target'?[item,trial]:[item,trial,id(row.sample_id)]);if(keys.has(key))throw Error('Duplicate trial/sample key');keys.add(key);items.add(item);
  if(arm==='reference'&&reducer==='vote'){if(typeof row.answer!=='string'||!row.answer.trim()||typeof row.gold!=='string'||!row.gold.trim())throw Error('Vote requires answer and gold');}else if(typeof row.correct!=='number'||!Number.isFinite(row.correct)||row.correct<0||row.correct>1)throw Error('correct must be numeric in [0,1]');
  for(const k of FIELDS){const v=row[k];if(v===null||v===undefined||v==='')continue;if(typeof v!=='number'||!Number.isFinite(v)||v<0)throw Error(`Invalid ${k}`);coverage[k]++;}
 }return {items,rows:rows.length,coverage};}
function preview(a,b,reducer){let x=summarize(a,'target',reducer),y=summarize(b,'reference',reducer);let shared=[...x.items].filter(i=>y.items.has(i)).length;return {target_rows:x.rows,reference_rows:y.rows,shared_items:shared,target_only:x.items.size-shared,reference_only:y.items.size-shared,target_coverage:x.coverage,reference_coverage:y.coverage,scope:'Preview only. JSON duplicate-key detection, token semantics, label consistency, scientific checks and native comparison are performed by the Python workflow. No parity or validity verdict.'};}
if(typeof module!=='undefined')module.exports={parseJSONL,preview};
if(typeof document!=='undefined'){
 const $=id=>document.getElementById(id);let last=null;
 function show(value){last=value;$('result').textContent=JSON.stringify(value,null,2);$('download').disabled=false;}
 function fail(e){last=null;$('result').textContent=String(e.message);$('download').disabled=true;}
 async function read(input){const f=input.files[0];if(!f||f.size>32*1024*1024)throw Error('Select a file under 32 MiB');return parseJSONL(await f.text());}
 $('demo').addEventListener('click',()=>{try{show({...preview([{item_id:'1',trial_id:'0',correct:1,prompt_tokens:100,completion_tokens:100}],[{item_id:'1',trial_id:'0',sample_id:'0',answer:'A',gold:'A',prompt_tokens:100,completion_tokens:100}],'vote'),synthetic:true})}catch(e){fail(e)}});
 $('check').addEventListener('click',async()=>{ $('check').disabled=true;try{show(preview(await read($('target')),await read($('reference')),$('reducer').value))}catch(e){fail(e)}finally{$('check').disabled=false}});
 $('download').addEventListener('click',()=>{if(!last)return;let url=URL.createObjectURL(new Blob([JSON.stringify(last,null,2)],{type:'application/json'}));let a=document.createElement('a');a.href=url;a.download='pace-preflight.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
}
