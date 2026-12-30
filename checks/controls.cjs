// Node.js 20+. Offline only. Inspect workflow code before running any modified copy.
// Uses literal synthetic records and a minimal n8n input adapter. No credentials, network client or n8n connection.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const loc=path.resolve(__dirname,'../workflows');
const graphs=fs.readdirSync(loc).filter(f=>f.endsWith('.json')).sort().map(f=>JSON.parse(fs.readFileSync(path.join(loc,f),'utf8')));
assert.equal(graphs.length,9);
const node=(i,n)=>graphs[i].nodes.find(t=>t.name===n);
const src=(i,n)=>node(i,n).parameters.jsCode;
const compile=s=>new vm.Script('(function(){\n'+s+'\n})()');
let parsed=0;
for (const g of graphs) for(const n of g.nodes) if(n.parameters.jsCode){compile(n.parameters.jsCode);parsed++}
assert.equal(parsed,80);
const pack=a=>({all:()=>a.map(json=>({json})),first:()=>({json:a[0]})});
function call(i,name,input,env={},id='800000'){
 const rows=compile(src(i,name)).runInNewContext({$input:pack(input),$:k=>{if(!env[k])throw Error('Missing test input '+k);return pack(env[k])},$execution:{id}},{timeout:1000,contextCodeGeneration:{strings:false,wasm:false}});
 return rows[0]?.json
}
let checks=0;
function ok(condition,desc){assert.ok(condition,desc);checks++;console.log('PASS',desc)}
const t=Date.now(),iso=new Date(t-2000).toISOString(),reply={data:{approved:true,respondedAt:iso}};
const view={ok:true,run:'800000',q:{mode:'review'},shown:t-4000,expires:t-4000+600000};
const act=(a,v=view)=>call(0,'Validate Jira response',[a],{'Prepare Jira review':[v]});
ok(act(reply).check===true,'A valid button proceeds only to a fresh check');
ok(!act({chatInput:'approve'}).check,'Typed text grants no Jira approval');
ok(!act({...reply,chatInput:'approve'}).check,'Mixed input stops');
ok(!act(reply,{...view,run:'different'}).check,'Different review session stops');
ok(act(reply,{...view,shown:t-610000,expires:t-10000}).decision==='expired','Expired approval stops');
ok(!act({data:{approved:false,respondedAt:iso}}).check,'Declining stops execution');
const row={case_id:'STS-SRC-111',feedback_id:'FB-111',action_marker:'demo',draft_version:1,draft_text:'demo',stage:'pending',proposed_action:'create_story'};
const reviewEnv={'Prepare exact review':[{review:true,shown:iso,row}],'PM decision':[reply]};
const signed=call(0,'Check human response',[reply],reviewEnv);
ok(signed.record&&signed.audit.decision_kind==='draft_content'&&!signed.audit.consumed_at,'Draft approval produces a content record only');
ok(!call(0,'Check human response',[{chatInput:'approve'}],reviewEnv).record,'Draft approval requires the button');
ok(!call(0,'Compare signed-off text',[{...row,draft_text:'new'}],{'Check human response':[signed]}).canCommit,'A changed draft blocks a stale decision');
ok(call(4,'Check request',[{case_id:row.case_id,draft_version:1,approve:true}]).status==='invalid_request','Injected approval flags are rejected');
ok(call(4,'Check approval',[{}],{'Check request':[row],'Read all versions':[{}]}).status==='case_missing','Missing case blocks preflight');
const section=call(5,'15 draft sections',[{}]);
ok(section.sections.length===15&&new Set(section.sections.map(x=>x.chunk_id)).size===15,'All fifteen embedded PRD sections are distinct');
const checkNS=n=>call(5,'Check destination',[{namespaces:[{name:'signaltostory',record_count:n}]}]);
ok(!checkNS(15).empty,'An existing full index goes to verification');
assert.throws(()=>checkNS(3),/Unexpected section count/);ok(true,'A partial index stops');
assert.throws(()=>call(5,'One item per section',[checkNS(0)]),/locked/);ok(true,'Indexing is locked before upload');
const catalog=(i,n)=>JSON.parse(src(i,n).split('\n').find(x=>x.startsWith('const catalog=')).slice('const catalog='.length,-1));
const ref=catalog(3,'Compare learner need');
ok(Object.keys(ref).length===13&&[catalog(8,'Check exact proposal'),catalog(8,'Verify comment')].every(o=>JSON.stringify(o)===JSON.stringify(ref)),'Search and both comment checks share the thirteen-issue baseline');
const list=Object.entries(ref).map(([key,v])=>({key,fields:{summary:v.summary,description:v.description,issuetype:{name:v.type},status:{name:v.status},labels:[key==='STS-13'?'REPLACE_VERIFIED_STS13_LABEL':'seed'+key.substring(4).padStart(2,'0')]}}));
const read=(issues,isLast=true)=>call(3,'Verify complete backlog',[{issues,isLast}],{'Check product decision':[{feedback_text:'I fly from Toronto to Tokyo on Monday. Which date counts as the first day if I schedule a learning break before boarding? Can the calendar tell me?',category:'enhancement'}]});
const compare=a=>call(3,'Compare learner need',[a]);
ok(read(list,false).status==='unknown','Partial page means unknown coverage');
ok(read([...list,list[0]]).status==='unknown','Repeated key stops the read');
ok(read(list.slice(1)).status==='unknown','Missing seed label stops the read');
ok(compare(read(list.slice(0,12))).status==='needs_review','Original twelve issues alone cannot pass current inventory review');
const found=compare(read(list));ok(found.target_issue_key==='STS-3'&&found.proposed_action==='propose_comment'&&found.write_authorized===false,'Matching scope recommends evidence without granting permission');
const conflict=structuredClone(list);conflict[1].fields.labels.push(list.at(-1).fields.labels[0]);
ok(compare(read(conflict)).status==='needs_review','A repeated marker requires review');
const wrong=structuredClone(list);wrong[2].fields.summary='Changed scope';
ok(compare(read(wrong)).status==='needs_review','An altered ticket stops the comparison');
const lost=call(7,'Interpret response',[{statusCode:500}]);
ok(!lost.identified,'Uncertain creation result needs recovery');
ok(!call(7,'Interpret response',[{statusCode:201,body:{key:'OTHER-1',id:'55'}}]).identified,'Different Jira project cannot be accepted');
for (const i of [7,8]){
 const prefix='STS-0'+i+' / ', command=chatInput=>call(i,'Read private command',[{chatInput}]);
 const stub=['STS','SRC','111','v1','800001','jira','800002'].join('-');
 ok(!command('yes').ok,prefix+'free text stops');
 ok(!command('/execute '+stub).ok,prefix+'execution locked before case reservation');
 const q=command('/check '+stub);ok(q.ok&&q.mode==='check',prefix+'eligibility command still parses');
 ok(command('/reconcile '+stub).mode==='reconcile',prefix+'recovery command remains distinct');
 const denied=call(i,'Validate decision',[{}],{'Read private command':[q],'Read action approvals':[{}]});
 ok(!denied.ok&&!denied.send,prefix+'missing action approval stops');
 const invalid=call(i,'Prepare one attempt',[{}],{'Check exact proposal':[{mode:'execute',reserve:true,exp:t-1000}]});
 ok(!invalid.claim,prefix+'an expired reservation cannot be claimed');
}
console.log('PASS.',checks,'offline checks and',parsed,'Code node syntax checks. No live workflow ran.');
