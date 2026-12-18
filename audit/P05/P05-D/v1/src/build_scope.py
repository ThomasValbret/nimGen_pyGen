"""Compile a read-only P05-D scope from the exact G2 archive checkout."""
import csv,json,hashlib,sys,collections
from pathlib import Path
O=Path(__file__).resolve().parents[1];R=Path(sys.argv[1]);G=R/'audit/P02/v2'
read=lambda p:[json.loads(s) for s in p.open() if s.strip()]
def dump(p,data): (O/p).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def lines(p,data): (O/p).write_text(''.join(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n' for x in data))
def csvout(p,data,fields):
 with (O/p).open('w',newline='') as f:w=csv.DictWriter(f,fields,extrasaction='ignore');w.writeheader();w.writerows(data)
def digest(p):
 b=p.read_bytes();return {'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),'bytes':len(b)}
items=read(G/'candidate_items.jsonl');byuid={x['uid']:x for x in items}; bylabel=collections.defaultdict(list)
for i in items:bylabel[i['label']].append(i)
contracts={x['uid']:x for p in (G/'item_contracts').glob('*.jsonl') for x in read(p)}
assert len(items)==len(byuid)==len(contracts)==3632
mechs=read(G/'mechanism_contracts_candidates.jsonl');ports=json.load((G/'M40_port_spec.json').open())['contracts'];assert len(mechs)==234 and len(ports)==40
# Exact UID declarations from the original pass1; do not make a synonym merge.
primary={'p02:866b75d69bde90ba','p02:7ce68417a6afc013','p02:73269fae113d5961','p02:3291609cdbb114c3','p02:78b5560ee47301f7','p02:873430f82b704879','p02:6807b2c122f58e6f','p02:fc925fed6045319d','p02:c3e7c03ba8cb55b8','p02:9530cfb78beceead','p02:0ef2ef5e512d9058','p02:20e9f90a959e20f1','p02:5755b369d56cdee7','p02:173bc266d34e6be8','p02:3cbe298f2313619b','p02:7d77de43f70a8808','p02:c415306c7068c031','p02:3e692dcd3282623b','p02:2854566debe8fa98','p02:3caa814b2f224a03','p02:2ed17a3d6fabcc5a','p02:ede5e5ed5ccb6386','p02:550cf197f7a730a3','p02:d4051893b47e4fd1','p02:57b98b93f488d667','p02:549c578e4f713767','p02:6526ef79bce8e344','p02:0dac9400e6805514','p02:28b344b3cc13ad69'}
assert primary<=byuid.keys()
family={'M22','M03','M34'};boundary={'M01','M07','M16','M17','M20','M21','M27','M28','M32','M33'};bindings=[];shared=set();mech_uids=set()
for m in ports:
 if m['id'] not in family|boundary:continue
 for field,role in [('read_schema_ids','R'),('write_schema_ids','W_PROPOSAL'),('projection_schema_ids','P_VIEW'),('review_write_ids','REVIEW_W'),('review_projection_ids','REVIEW_P')]:
  for name in m.get(field,[]):
   candidates=[x for x in bylabel[name] if x['kind'] in {'schema_variable','extension_schema','interface_schema','example_view'}]
   ids=[x['uid'] for x in candidates];shared.update(ids)
   bindings.append({'mechanism':m['id'],'role':role,'schema_id':name,'uids':ids,'binding':'EXACT_SCHEMA_ID_ONLY' if len(ids)==1 else 'OPEN_UNRESOLVED_OR_AMBIGUOUS','authority':m['owner'],'instance_binding':'OPEN','source':'M40_port_spec.json','source_ref':'94fd654febe73f0c54c094fbd17e37aec80f8662'})
 for x in mechs:
  if x.get('source_id','').endswith(':'+m['id']) or x.get('id')==m['id']:mech_uids.add(x['uid'])
# Direct edges keep exact types; documentary participation is not a causal binding.
edges=list(csv.DictReader((G/'dependency_edges.csv').open()));seeds=primary|shared|mech_uids
incident=[x for x in edges if x['from_uid'] in seeds or x['to_uid'] in seeds];neighbors={x[k] for x in incident for k in ('from_uid','to_uid')}
rows=[];details=[]
for i in items:
 u=i['uid'];c=contracts[u];layer=i.get('layer');family_id=c.get('source_family')
 if u in primary:role='OWNED_CANDIDATE' if u in {'p02:6807b2c122f58e6f','p02:fc925fed6045319d','p02:5755b369d56cdee7'} else 'OPEN'
 elif u in shared:role='SHARED_PORT'
 elif u in mech_uids or u in neighbors:role='CONTEXT'
 elif layer=='foyer_equipage':role='OPEN_REVIEW' if i['kind']!='schema_variable' else 'OUT_OF_SCOPE_OR_CONTEXT'
 else:role='OUT_OF_SCOPE'
 # Preserve all original UID and status; no promotion of an unspecified variant.
 rows.append({'uid':u,'source_id':i['source_id'],'label':i['label'],'layer':layer,'kind':i['kind'],'status_g2':i['status'],'authority_g2':i.get('authority'),'scope_role':role,'original_domain':c.get('original_domain'),'owner_candidate':c.get('owner_candidate'),'source_family':family_id,'typed_roles':json.dumps(c.get('typed_mechanism_roles',[]),ensure_ascii=False),'open_issues':json.dumps(c.get('open_issues',[]),ensure_ascii=False),'selection_final':False})
 if u in seeds or layer=='foyer_equipage':details.append({'item':i,'contract':c,'scope_role':role})
csvout('scope_items.csv',rows,list(rows[0]));lines('scope_contracts.jsonl',details);lines('port_bindings.jsonl',bindings);csvout('scope_dependency_edges.csv',incident,list(edges[0]));
scc=json.load((G/'scc_plan.json').open());sc={k:[comp for comp in v.get('components',[]) if len(comp)>1 and set(comp)&seeds] for k,v in scc.items() if isinstance(v,dict)};dump('scope_scc.json',sc)
summary={'lot':'P05-D','g2_candidates':len(items),'g2_mechanisms':len(mechs),'g2_edges':len(edges),'household_layer':sum(x.get('layer')=='foyer_equipage' for x in items),'scope_role_counts':dict(collections.Counter(x['scope_role'] for x in rows)),'primary_uids':sorted(primary),'port_occurrences':len(bindings),'exact_port_occurrences':sum(x['binding']=='EXACT_SCHEMA_ID_ONLY' for x in bindings),'incident_edges':len(incident),'scc_nontrivial_touch':{k:len(v) for k,v in sc.items()},'limits':['filter seed from pass1 + 11 additional explicit household schemas + exact M40 schema ports; 282 nonhistorical household-layer variants require semantic review','not final selection or authority binding','source participation not causal proof','cross-lot writers unchanged']};dump('scope.json',summary)
files=['candidate_items.jsonl','crosswalk.csv','dependency_edges.csv','historical_schema_fields.json','functional_hierarchy.json','M40_port_spec.json','mechanism_contracts_candidates.jsonl','producer_role_rules.json','historical_producer_routes.jsonl','specialized_mechanism_review.jsonl','scc_plan.json','gaps.csv','gate_receipt.json']+[str(p.relative_to(G)) for p in sorted((G/'item_contracts').glob('*.jsonl'))]
basefiles=['data/catalogue/kernel_contracts.json','data/catalogue/kernels_reference.py','data/catalogue/blocked_items.json','data/catalogue/registre_individu_arbitre.json','data/game/social_household.json','data/game/social_parameters.json','worldfit/social_life.py','worldfit/game_core.py','worldfit/fitter.py','worldfit/pipeline.py','worldfit/runtime.py','data/social/README.md','data/SOURCES.md','data/evidence_bindings.json','results/summary.json']+[str(p.relative_to(R)) for p in sorted((R/'results/models').glob('*insee*.json'))]
source={'G2':{'commit':'94fd654febe73f0c54c094fbd17e37aec80f8662','files':{f'audit/P02/v2/{f}':digest(G/f) for f in files}},'historical_sources_snapshot':{'commit':'94fd654febe73f0c54c094fbd17e37aec80f8662','files':{f:digest(R/f) for f in basefiles if (R/f).exists()}},'G1R':{'commit':'6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa','files_git_blob_sha':{'audit/P03_reconciliation/v1/G1R/semantic_contracts.md':'902e19a8674dc215a960663f64bf0bd8c6af9f79','audit/P03_reconciliation/v1/handoff/P05.json':'8a41e6341a3c6ae9bf88e398066acffd918696e2','audit/P03_reconciliation/v1/gate_receipt.json':'681a410989e7af384c7e295593ab0518efc3be1d'}},'P04':{'commit':'2e7a104349191e543ad5aaa5e89c81e4b0774319','routing_receipt_git_blob_sha':'d637bbe6823f29041e5dcf5a33c06f007e902424'},'P04x':{'commit':'d3c89f733f34b146bc9c8cc07e311892833206f0','receipt_blob':'173c8bf1135ece7e85056f1a534580fd8821761a','full_proofs':'unavailable'},'pass1':{'filename':'deep-research-report (4).md',**digest(O/'analysis_pass1.md')},'Notion':{'programme':'https://app.notion.com/p/43670f92670b81f4a216ea47dc3511c3','last_edited':'2026-12-16T06:07:50.425Z','guide_version':'0.0.6','guide':'https://app.notion.com/p/40e70f92670b817c87fbf8eaef3d6cc1'}};dump('source_manifest.json',source)
print(json.dumps(summary,ensure_ascii=False,indent=2))
