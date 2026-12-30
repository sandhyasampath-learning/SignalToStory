"""Read-only, offline export checks. Only uses Python's standard library."""
from pathlib import Path
from collections import Counter,defaultdict
import json,csv,re
root=Path(__file__).resolve().parents[1]
def require(ok,what):
 if not ok: raise ValueError(what)
def table(name):
 with (root/'setup'/(name+'.csv')).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def load(p):return json.loads(p.read_text(encoding='utf-8'))
files=sorted((root/'workflows').glob('*.json'))
W={p.stem[:6]:load(p) for p in files}
require(len(files)==len(W)==9,'Expected nine unique files')
counts=table('inventory')
require(len(counts)==9,'Inventory length')
roles={(r['workflow'],r['node']):r['credential_role'] for r in table('credentials')}
links={(r['workflow'],r['node']):r['select_imported_workflow'] for r in table('workflow-links')}
tables=set(r['table']for r in table('tables'))
require(Counter(roles.values())=={'Jira Read':10,'Jira Write':2,'OpenRouter':2,'Pinecone':5},'Role map')
require(len(links)==14 and len(tables)==7,'Dependency count')
seen_links={};seen_roles={};all_tables=set();seen_id=set();hits=[];tot=Counter()
rules={
'email':r'[\w.+-]+@[\w.-]+\.[a-z]{2,}',
'potential API key':r'\b(?:ATATT|sk-(?:or-|proj-)?|pcsk_|AKIA|ghp_|github_pat_|xox[bpa]-|AIza)[a-zA-Z0-9_-]{12,}',
'auth header':r'\b(?:Bearer|Basic)\s+[A-Za-z0-9+/=_\-.]{9,}|-----BEGIN [A-Z ]*PRIVATE KEY',
'jwt':r'eyJ[\w\-]{12,}\.[\w\-]{9,}\.[\w\-]{8,}',
'inline secrets':r'''["']?(?:api[-_]?key|password|client_secret|access_token|refresh_token|authorization|cookie|secret|private_key)["']?\s*[:=]\s*["'][^"']{4,}''',
'device or tenant':r'''[A-Z]:\\+Users\\+|/Users/|/home/\w|localhost|(?:\d{1,3}\.){3}\d{1,3}\b|[\w-]+\.(?:atlassian\.net|pinecone\.io)|/webhook(?:-test)?/''',
'live receipt':r'STS-SRC-\d+-v\d+-\d+|[\w-]+-jira-\d+',
'executable dependency':r'\b(?:eval|require|fetch|import|Function)\s*\(|\$env\b|\$secrets\b|\bprocess\.env',
}
types={'agent','aggregate','chainLlm','chat','chatTrigger','code','dataTable','dataTableTool','executeWorkflow','executeWorkflowTrigger','httpRequest','if','lmChatOpenRouter','manualTrigger','outputParserStructured','set','stickyNote','toolWorkflow','wait'}
for rec in counts:
 k=rec['workflow'];w=W[k];nodes={n['name']:n for n in w['nodes']}
 require(len(w['nodes'])==len(nodes)==int(rec['canvas_items']) and w['name'].startswith(k+' | '),k+' item count or name')
 require(set(w)=={'nodes','name','connections','settings','active'} and w['active'] is False,k+' active or extra content')
 require(w['settings']['saveManualExecutions']==False and w['settings']['saveDataSuccessExecution']==w['settings']['saveDataErrorExecution']=='none',k+' history policy')
 s=json.dumps(w,ensure_ascii=False)
 require(not re.search(r'"(?:credentials|webhookId|cachedResultUrl|cachedResultName|pinData|staticData|versionId|instanceId|shared|accessToken|apiKey)"\s*:',s),k+' private metadata')
 for label,rule in rules.items():
  if re.search(rule,s,re.I): hits.append((k,label))
 edges=[(src,e['node'],channel,port,e['type'])for src,o in w['connections'].items()for channel,outs in o.items()for port,slot in enumerate(outs) for e in slot or []]
 require(len(edges)==int(rec['connections']),k+' edge count')
 require(all(a in nodes and b in nodes and t==u for a,b,t,_,u in edges),k+' disconnected reference')
 tot['connections']+=len(edges);tot['canvas items']+=len(nodes)
 graph=defaultdict(set)
 for a,b,ch,port,kind in edges:
  if ch=='main':graph[a].add(b)
  else:graph[b].add(a)
 starts={x for x,n in nodes.items() if n['type'].endswith('Trigger')}
 def reach(skip=None):
  todo=list(starts);seen=set()
  while todo:
   v=todo.pop()
   if v==skip or v in seen:continue
   seen.add(v);todo.extend(graph[v])
  return seen
 reachset=reach()
 for name,n in nodes.items():
  node=k+' / '+name;p=n['parameters'];typ=n['type'].split('.')[-1]
  require(n['id'] not in seen_id and typ in types and not n.get('disabled'),node+' ID or type');seen_id.add(n['id'])
  if typ=='stickyNote':tot['notes']+=1
  else:require(name in reachset,node+' unreachable')
  if typ=='chatTrigger':require(p.get('public') is False,node+' public chat')
  if typ=='code':tot['Code nodes']+=1
  for val in p.values():
   if isinstance(val,str):
    for ref in re.findall(r"""\$\(['"]([^'"]+)['"]\)""",val):require(ref in nodes,node+' invalid expression reference '+ref)
  if 'workflowId'in p:
   key=p['workflowId']['value'];child=key.removeprefix('RELINK_').replace('_','-')
   require(key.startswith('RELINK_STS_') and child in W and child not in ('STS-07','STS-08'),node+' unexpected subworkflow')
   schema=next(y['parameters']['workflowInputs']['values'] for y in W[child]['nodes'] if y['type'].endswith('executeWorkflowTrigger'))
   require(set(p['workflowInputs']['value'])<={f['name']for f in schema},node+' input mismatch')
   seen_links[k,name]=child
  if 'dataTableId'in p:
   t=p['dataTableId'];require(t['mode']=='name' and t['value'] in tables,node+' unknown table')
   all_tables.add(t['value']);tot['table nodes']+=1
  if typ=='lmChatOpenRouter':seen_roles[k,name]='OpenRouter'
  if typ=='httpRequest':
   url=p['url'];method=p.get('method','GET');tot['HTTP nodes']+=1
   require(p['options']['redirect']['redirect']['followRedirects'] is False,node+' redirect')
   require(method in ('GET','POST'),node+' method')
   for head in p.get('headerParameters',{}).get('parameters',[]):require(head['name']=='X-Pinecone-Api-Version',node+' manual header')
   if 'api.atlassian.com' in url:
    require('https://api.atlassian.com/ex/jira/REPLACE_JIRA_CLOUD_ID/rest/api/3/' in url and p['genericAuthType']=='httpBasicAuth',node+' Jira destination')
    seen_roles[k,name]='Jira Read' if method=='GET' else 'Jira Write'
    if method=='POST':
     require((k,name) in {('STS-07','Create one STS Story'),('STS-08','Post one comment')} and n.get('retryOnFail') is False,node+' unguarded POST')
     require([a for a,b,_,i,_ in edges if b==name]==['Final write gate?'] and ('Final write gate?',name,'main',0,'main') in edges,node+' unexpected incoming edge')
     for g in ['Read private command','Validate decision','Revalidate via STS-04','Check exact proposal','Execute once?','Reserve exact case','Consume exact receipt','Recheck versions','Recheck approvals','Final write gate?']:
      require(g in reachset and name not in reach(g),node+' missing gate '+g)
     require('ALLOW_JIRA_WRITES = false;' in nodes['Read private command']['parameters']['jsCode'],node+' missing lock')
     require(all(not nodes[x].get('retryOnFail') and nodes[x]['parameters']['matchType']=='allConditions' for x in ['Reserve exact case','Consume exact receipt']),node+' reservation guard')
   elif url.startswith('https://pinecone.example.invalid/'):
    seen_roles[k,name]='Pinecone'
    if 'upsert' in url:
     require(k=='STS-05' and not n.get('retryOnFail') and 'ALLOW_INDEX_WRITE = false;' in nodes['One item per section']['parameters']['jsCode'] and name not in reach('One item per section'),node+' index write')
   else:require(url=='https://embedding.example.invalid/v1/embeddings' and method=='POST',node+' unexpected destination')
  for h in re.findall(r'https?://([a-zA-Z0-9.:-]+)',json.dumps(n)):
   require(h in ['api.atlassian.com','embedding.example.invalid','pinecone.example.invalid','jira.example.invalid'],node+' other host')
require(seen_roles==roles and seen_links==links and tables==all_tables,'Dependency map mismatch')
require(not hits, str(hits))
print('PASS. Nine inactive workflows. Every executable node is connected. Both Jira paths require the checked gates.')
print(dict(tot));print('PASS. No known secret patterns in workflow files. Inspect changes manually before sharing.')
