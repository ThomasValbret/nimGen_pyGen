"""Read-only G2 scope qualification. All classification is per delivery, not a G2 delta."""
from pathlib import Path
import sys,json,csv,collections,re,hashlib
D=Path(__file__).resolve().parents[1]
G=Path(sys.argv[1]); P=G/'audit/P02/v2'

def jl(p): return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]
def dump(p,v): (D/p).write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
def lines(p,v): (D/p).write_text(''.join(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n' for x in v))
def csvout(p,rows,fields):
 with (D/p).open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
items={x['uid']:x for x in jl(P/'candidate_items.jsonl')}
contracts={x['uid']:x for p in sorted((P/'item_contracts').glob('*.jsonl')) for x in jl(p)}
assert len(items)==len(contracts)==3632 and items.keys()==contracts.keys()
mechs=jl(P/'mechanism_contracts_candidates.jsonl'); assert len(mechs)==234
roles=('reads','writes','projections','actions','events','open_ports')
core={'M18','M19','M32'}; boundary={'M15','M26','M27','M28','M30'}
ports=collections.defaultdict(list); participants=set(); spec=set(); coreids=set(); boundaryids=set()
for m in mechs:
 mid=m.get('id'); u=m['uid']
 if mid in core: coreids.add(u);participants.update(m.get('participants',[]))
 if mid in boundary: boundaryids.add(u)
 if not mid and core.intersection(m.get('source_family_candidates',[])):spec.add(u)
 for role in roles:
  for p in m.get(role,[]):
   assert p in items
   ports[p].append((mid or u,role))
coreport={u for u,v in ports.items() if any(m in core for m,k in v)}
boundaryport={u for u,v in ports.items() if any(m in boundary for m,k in v)}
report=(D/'analysis_pass1.md').read_text(); reportuids=set(re.findall(r'p02:[0-9a-f]{16}',report)); assert reportuids<=items.keys()
# Reviewed historical semantic families, not lexical equivalence. Membership, family, exact port role and scope all recorded.
owned_families={'droit_et_juridiction','institution_et_succession','justice','communs'}
shared_families={'institutions','institutions_et_legitimite','institutions_identite_legitimite','legitimite_et_soutien','chaine_de_commande','relations_exterieures','appartenance_et_perimetres','legitimite_et_reputation_derivees'}
# Explicit family exceptions and boundary qualifications derived from source contracts; no authority assignment.
shared_ids=set('3281e504fb0a8002 8a23ef7ca692f234 8dfdb25fe0cc6d55 ff71acba8c06a85c 6a29f149feb0dcca 093327a8066afd38 2e9e1a7a0060352c 48f276a1f650674a 26f57356925934e1 436f418114eb0bf2 487e41b1fb9ac541 655fb56e87cdfb6b b6974476840d81a4 3cae888a55b510aa 82ebeee0068e4859 979224b8110e7840'.split());shared_ids={'p02:'+x for x in shared_ids if len(x)==16}
# Scope selection independent of proof of runtime port. Mark institutional law prototypes only when mapped to a function.
fnmap={
 '5852ed78de58093a':'rule_version_commit','880e2f9757844b44':'competence','697289a39b9a63bd':'competence','88e84635d2192ff1':'rights_at','42763faf33f51759':'claim_vs_decision','3f39616a4b90fca7':'case_service','3e4c8ca9c5538d55':'pending_execution','ae008fee71b920e4':'mandate_valid','30456b1e9a5f48d8':'revoke','123aac4728377ecb':'succession','c87a1b2081413795':'delegate','489dbd6efe64762f':'collective_decision','8858b8d5f067370d':'collective_decision','cacd4b5af649fac1':'collective_decision','4b12afb84fdf9ed8':'appeal_route','206303975c41951e':'case_service','612dddc245d8e927':'occupied_mandates','b4bd13c8d03613e9':'unresolved_case_count','31aeceecbdba9678':'law_application_gap','3281e504fb0a8002':'succession','2f8aba856cb1e7a0':'legitimacy_model','2e9e1a7a0060352c':'case_service','f48d027e6526547f':'mandate_valid'}
fnmap={'p02:'+k:v for k,v in fnmap.items()}; assert set(fnmap)<=items.keys()
# Historical kernels: retain contracts without rewriting. These outputs are already executable given supplied ports.
comp=json.loads((G/'data/catalogue/individual_compilation.json').read_text())['items']; hist={r['id']:r for r in comp}; assert len(hist)==158
assert sum(c.get('proofs',{}).get('baseline')=='D02' for c in contracts.values())==158
historical_keep={u:hist[i['label']] for u,i in items.items() if contracts[u].get('proofs',{}).get('baseline')=='D02' and i['label'] in hist and hist[i['label']]['compile_status']=='EXECUTABLE_CONTRACT' and i['label'] in {'individu.droits_acces[objet]','individu.obligations','individu.mandats','individu.appartenances','individu.legitimite_procedure[institution]','individu.legitimite_resultat[institution]','individu.statut_juridique','individu.nom_civil'}}
initial={u for u,c in contracts.items() if c.get('source_family') in owned_families|shared_families}|reportuids|coreids|coreport|spec|set(fnmap)|set(historical_keep)|boundaryids
# Edges touching initial scope: one-hop only, excluding pure documentary edges from causal closure.
all_edges=list(csv.DictReader((P/'dependency_edges.csv').open())); assert len(all_edges)==12587
near=set(); relevant_edges=[]; doc_edges=set()
for e in all_edges:
 a,b=e['from_uid'],e['to_uid'];
 if a in initial or b in initial:
  relevant_edges.append(e)
  if e['type'] in {'participation','mechanism_correspondence','unresolved_documentary_reference','composition_reference','technology_context_correspondence','recipe_source_part','recipe_application_candidate','audit_reference'}: doc_edges.update((a,b))
  else: near.update((a,b))
# Producer roles for selected candidates and gap counts.
gaps=collections.defaultdict(list)
for e in csv.DictReader((P/'gaps.csv').open()): gaps[e['uid']].append(e['issue'])
routes={x['uid']:x for x in jl(P/'historical_producer_routes.jsonl')}
# Qualification by exact item contract and role. OWNED is work ownership only; runtime authority stays OPEN.
rows=[]; core_rows=[]; bindings=[]; functions=[]; keep=[]; eg=[]
for u,i in sorted(items.items()):
 c=contracts[u]; fam=c.get('source_family'); rr=ports[u]; writers=sorted({m for m,k in rr if k=='writes'}); projections=sorted({m for m,k in rr if k=='projections'}); corewrites=bool(set(writers)&core); otherwrites=bool(set(writers)-core); h=historical_keep.get(u); prot=c.get('proofs',{}).get('baseline')=='D02'
 if u in historical_keep: q,reason='KEEP','D02 historical executable contract; reuse conditional on supplied ports'
 elif u in coreids:q,reason='OWNED','M18/M19/M32 work scope; normative source retained'
 elif u in spec:q,reason='OPEN','specialization references core mechanism; no inherited writes or effects'
 elif u in boundaryids:q,reason='SHARED_PORT','M15/M26/M27/M28/M30 boundary; other chain not implemented'
 elif u in shared_ids or (corewrites and otherwrites):q,reason='SHARED_PORT','shared proposal/consumed authority; unique instance writer unbound'
 elif u in fnmap or fam in owned_families or (corewrites and not otherwrites):q,reason='OWNED','candidate output or constitutive family; no ratification of production authority'
 elif u in coreport:
  if any(m in core and k in ('events','actions','open_ports') for m,k in rr):q,reason='OPEN','event/act interface; actual intervention/instance binding open'
  elif any(m in core and k=='projections' for m,k in rr):q,reason='OWNED','candidate projection under complete canonical inputs'
  else:q,reason='SHARED_PORT','core reads or external writes; no local substitute'
 elif fam in shared_families or u in reportuids:q,reason='SHARED_PORT','institutional family or pass1 UID; legal/physical/perceptual owner cross-lot'
 elif u in near:q,reason='SHARED_PORT','one-hop non-documentary candidate dependency; causality/authority not validated'
 elif u in participants or u in doc_edges:q,reason='CONTEXT','documentary participation/correspondence only, no causal conclusion'
 else:q,reason='OUT_OF_SCOPE','outside current tranche, not excluded from later P05-J or G2'
 if q in ('OWNED','KEEP','OPEN','SHARED_PORT'):
  maturity='KEEP_HISTORICAL_CONDITIONAL' if h else ('PROXY_SYNTHETIC_ONLY' if fnmap.get(u)=='legitimacy_model' else ('PARTIAL_FIXTURE' if u in fnmap else 'OPEN_NO_INSTANCE_LAW'))
 else:maturity='NOT_TREATED'
 row={'uid':u,'label':i['label'],'source_id':i['source_id'],'kind':i['kind'],'layer':i.get('layer'),'family':fam,'type':c.get('semantic_type'),'authority':c.get('authority_candidate'),'domain':c.get('domain'),'unit':c.get('dimension_candidate'),'owner_candidate':c.get('owner_candidate'),'qualification':q,'reason':reason,'maturity':maturity,'protected_D02':prot,'historical_kernel':h['kernel_id'] if h else '', 'candidate_writers':';'.join(writers),'candidate_projections':';'.join(projections),'roles':';'.join(f'{m}:{k}' for m,k in rr),'parents':';'.join(c.get('parents',[])),'mechanism_families':';'.join(c.get('mechanism_families',[])),'gaps':';'.join(gaps[u]),'temporal_contract':c.get('horizon'),'source_contract':i.get('semantic_ref'),'representation':'P04 route by exact UID; instance OPEN','KEEP_G2':True}
 rows.append(row)
 if q in ('OWNED','KEEP','OPEN','SHARED_PORT'):
  core_rows.append(row); keep.append({'uid':u,'status':'KEEP_G2_NO_DELTA','function_status':maturity,'proof':i.get('semantic_ref') or 'candidate_items.jsonl','historical_kernel':row['historical_kernel']})
  fid=fnmap.get(u) if not h else h['kernel_id']
  # A mapping to fixture is not a production binding. Exact historical contracts remain distinct.
  functions.append({'uid':u,'function':fid,'status':maturity,'source_id':i['source_id'],'authority':c.get('authority_candidate'),'owner_candidate':c.get('owner_candidate'),'scope':q,'domain':c.get('domain'),'unit':c.get('dimension_candidate'),'parents':c.get('parents',[]),'temporal_contract':c.get('horizon'),'mechanism_roles':rr,'law':'historical unchanged operator' if h else (('binary synthetic proxy; ordinal state law remains OPEN' if fid=='legitimacy_model' else 'fixture reference; semantic adapter required') if fid else 'OPEN'),'alternatives':c.get('alternatives',[]),'game_justification':'admissible action or view only under verified authority and information; no human playability claim','simulation_justification':c.get('justification'),'proof':('scripts/calibrate.py + model_receipts.jsonl (binary proxy only)' if fid=='legitimacy_model' else 'scripts/reference.py + evidence/reference_raw.json (partial input-bound fixture)') if fid and not h else ('data/catalogue/individual_compilation.json@BASE and G1R overlay' if h else None),'refutation':c.get('discriminating_test'),'instance_binding':'OPEN','empirical_validation':False})
  if maturity!='KEEP_HISTORICAL_CONDITIONAL':eg.append({'uid':u,'family':fam,'status':'OPEN','missing':'exact runtime owner/unit/conditions and adapter; empirical data if behavioral output','next':c.get('discriminating_test')})
 if q in ('OWNED','KEEP','SHARED_PORT','OPEN') and rr:
  for mid,role in rr:
   if mid in core|boundary or mid in spec:
    bindings.append({'uid':u,'mechanism':mid,'role':role,'source_id':i['source_id'],'profile':'G2 candidate, see G1R/P04 locked parents','authority_instance':'OPEN','status':'KEEP_SCHEMA_NOT_RUNTIME'})
fields=list(rows[0]);csvout('scope_items.csv',rows,fields);csvout('keep_or_delta.csv',keep,list(keep[0]));csvout('empirical_gaps.csv',eg,list(eg[0]));lines('port_bindings.jsonl',bindings);lines('function_registry.jsonl',functions);lines('g2_delta.jsonl',[])
lines('inputs/scoped_historical_contracts.jsonl',[{'uid':u,'contract':h} for u,h in sorted(historical_keep.items())]);lines('inputs/core_mechanisms.jsonl',[m for m in mechs if m.get('id') in core|boundary]);
csvout('evidence/dependency_edges_scoped.csv',relevant_edges,list(all_edges[0]));
sc=json.loads((P/'scc_plan.json').read_text()); scresult={}
focus={r['uid'] for r in rows if r['qualification'] in ('OWNED','KEEP')}
for name,x in sc.items():
 if isinstance(x,dict) and 'components' in x:
  hits=[{'size':len(c),'intersection':sorted(set(c)&focus),'members':c} for c in x['components'] if len(c)>1 and set(c)&focus];scresult[name]=hits
counts=dict(collections.Counter(r['qualification'] for r in rows)); status_counts=dict(collections.Counter(r['maturity'] for r in rows)); dump('evidence/scc_intersections.json',scresult)
summary={'lot':'P05-G','version':'v1','status':'PARTIAL_WORK_SCOPE_NOT_FINAL','counts':counts,'maturities':status_counts,'uids':len(items),'report_uids_verified':len(reportuids),'historical_protected':158,'historical_KEEP':len(historical_keep),'port_occurrences_scoped':len(bindings),'direct_core_mechanisms':sorted(core),'shared_mechanisms':sorted(boundary),'specializations_open':len(spec),'scoped_edges':len(relevant_edges),'scoped_nontrivial_SCC':{k:[x['size'] for x in v] for k,v in scresult.items()},'limitations':['one-hop candidate dependency slice, not transitive closure or final selection','roles are candidate; documentary participants are not causal','no instance authority; no G2 mutation','scope labels identify work, not new D producer ownership']};dump('scope.json',summary)
print(json.dumps(summary,ensure_ascii=False,indent=2))
