"""Build reproducible candidate slice, no G2 writes. Usage: scope.py G2_ROOT P04X_DIR [D_DIR E_DIR]."""
import csv,json,sys,hashlib,collections
from pathlib import Path
R=Path(__file__).resolve().parents[1]; base=Path(sys.argv[1]); b=base/'audit/P02/v2'; p=Path(sys.argv[2]);
read=lambda f:[json.loads(s) for s in f.read_text().splitlines() if s.strip()]
def dump(f,obj): (R/f).write_text(json.dumps(obj,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
def jl(f,rows): (R/f).write_text(''.join(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n' for x in rows))
def csvw(f,rows,keys=None):
    with (R/f).open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=keys or list(rows[0]));w.writeheader();w.writerows(rows)
items={x['uid']:x for x in read(b/'candidate_items.jsonl')}; c={x['uid']:x for f in sorted((b/'item_contracts').glob('*.jsonl')) for x in read(f)}; m=read(b/'mechanism_contracts_candidates.jsonl');
assert set(items)==set(c) and len(items)==3632 and len(m)==234
core={'M02','M16','M17'}; mm={x['id']:x for x in m if x.get('id') in core}; assert set(mm)==core
core_uids={x['uid'] for x in mm.values()}; roles=collections.defaultdict(list); participants=set(); spec=set()
for k,x in mm.items():
    participants.update(x['participants'])
    for role in ('reads','writes','projections','events','actions','trigger','open_ports'):
        v=x.get(role,[]);v=[v] if isinstance(v,str) else v or []
        for uid in v:
            if isinstance(uid,str) and uid in items: roles[uid].append((k,role))
for x in m:
    if set(x.get('source_family_candidates',[]))&core and x['uid'] not in core_uids: spec.add(x['uid'])
# Direct outputs whose function is investigated in F; this is work-scope, not ownership.
# Shared outputs retain their existing candidate authority. All other exact occurrences remain contextual/OPEN.
shared={'p02:8fe5c801ff3065f3','p02:3cae888a55b510aa','p02:fb958233a4dcb932','p02:fec7bcdfb6b520e5','p02:1cec65d9d4198051','p02:0e51afcfd1890036','p02:e93b5540afe68eb5','p02:9ae39f1d252496e9','p02:4480fbe28c4f44fd','p02:8b0170287bce4ecd','p02:7193d8aed7f95adc','p02:6bb8465b1c3890c9','p02:5852ed78de58093a','p02:06aec4ffdfcef73c','p02:f2dded1c8e2175cb','p02:1d774eff2e3db2c0','p02:cf2549895aa627f0','p02:5e1141217a4333ee'}
families={'commerce','monnaie','monnaie_et_reglement','dette','stocks_financiers_et_contrats','foncier_et_location','fiscalite','comptabilite_et_droits_exclusifs','dependances_et_substitutions','capacites_materielles','communs'}
protected={u for u,x in items.items() if x['status']=='R_PROTECTED_BASELINE'};assert len(protected)==158
reprs={x['uid']:x for x in read(p/'representation_contracts.jsonl')}; assert set(reprs)==set(items)
bp=json.loads((p/'boundary_ports.json').read_text()); bym={x['mechanism_uid']:x for x in bp['mechanisms']};assert core_uids<=set(bym)
# Existing exact family membership is not treated as an executable parent.
rows=[]
for uid,x in sorted(items.items()):
    q=c[uid]; family=q.get('source_family'); r=roles[uid]; declared=set(q.get('mechanism_families') or [])
    if uid in protected: status,why='KEEP','protected G2 historical baseline; preserve, not empirical certification'
    elif uid in core_uids: status,why='OWNED','core mechanism in mandate; authority instance remains open'
    elif uid in shared and r: status,why='SHARED_PORT','shared exact schema occurrence; never second authority'
    elif r and any(v in ('writes','projections','events') for k,v in r):status,why='OWNED','direct core output/event in scope; not ratified producer'
    elif r:status,why='OPEN','exact input/action/trigger; semantics/instance and temporal binding open'
    elif uid in spec:status,why='OPEN','specialization/composition candidate; no automatic inheritance of core W'
    elif family in families:status,why='OPEN','structured historical family adjacent to F; verify producer/delta before any law'
    elif uid in participants or declared&core:status,why='CONTEXT','documentary participation/family link, not causal proof'
    else:status,why='OUT_OF_SCOPE','outside qualified F slice; no deletion or final exclusion'
    rows.append({'uid':uid,'source_id':x['source_id'],'label':x['label'],'layer':x['layer'],'kind':x['kind'],'status_g2':x['status'],'scope_role':status,'why':why,'source_family':family or '', 'exact_roles':';'.join(k+':'+v for k,v in r), 'declared_families':';'.join(sorted(declared)), 'semantic_type':q.get('semantic_type',''),'dimension_candidate':q.get('dimension_candidate',''),'authority_candidate':q.get('authority_candidate',''),'owner_candidate':q.get('owner_candidate',''),'domain':q.get('domain',''),'representation':reprs[uid]['status'],'selection_final':False})
byu={r['uid']:r for r in rows}; counts=dict(collections.Counter(r['scope_role'] for r in rows));
csvw('scope_items.csv',rows)
csvw('keep_or_delta.csv',[{'uid':u,'status':'KEEP_NO_MUTATION','reason':'protected historical baseline; no new law' if u in protected else 'G2 unchanged'} for u in sorted(protected|core_uids)])
ports=[]
for u in sorted(roles):
    for k,r in roles[u]:
        ports.append({'mechanism_id':k,'mechanism_uid':mm[k]['uid'],'uid':u,'source_id':items[u]['source_id'],'role':r,'domain':c[u].get('domain'),'dimension_candidate':c[u].get('dimension_candidate'),'status':'OPEN_INSTANCE_BINDING','authority_candidate':c[u].get('authority_candidate'),'P04x_status':bym[mm[k]['uid']]['port_resolution'],'read_versions':'OPEN','temporal_binding':'OPEN','selection_final':False})
jl('port_bindings.jsonl',ports)
# Map only fixture portions of existing schema, not final law or output authority.
fixtures={
'p02:d4320f7a55dbe4fc':('production_limit; produce','fixed recipe, one conserved substance, explicit budgets, batch quantities'),
'p02:d4359d7a55df0c1d':('purchase; clearing; posted; negotiate','immediate local same issuer exchange; one-unit orders; institutional choice not calibrated'),
'p02:d4359c7a55df0a6a':('originate; accrue; repay; default; forgive','one issuer, one explicit instrument, approved operations only; interbank/FX open'),
'p02:b3114a6095b38227':('Loan.positions','single instrument nominal principal+accrued interest, same currency; projection not independent stock'),
'p02:52cbee2b1644bece':('Loan.positions','negative signed liability representation of same instrument; source unit/sign reconciliation open'),
'p02:b67d5379947ca4dd':('Loan; originate; repay; accrue; forgive','local proposal, no authority or register integration'),
'p02:35657d09dc8eccc6':('default','authorized due date witness, no universal legal default or hazard'),
'p02:313224e6f0acdb65':('clearing; posted; negotiate','different institutions on same orders, no equilibrium universal law'),
'p02:313221e6f0acd64c':('purchase','payment and delivery trace, local atomic purchase; external admissibility'),
'p02:b7f9b0c179f1c30d':('originate','bank loan/deposit or nonbank transfer distinguished'),
'p02:b7f9aec179f1bfa7':('repay; settlement','same currency and same issuer fixture'),
'p02:b7f9acc179f1bc41':('default','default does not itself cancel principal or interest'),
'p02:b7f9aac179f1b8db':('forgive','externally authorized write-off / remission; not automatic default'),
'p02:1bda8c3ba478ba69':('produce','local physical production witness, no real recipe or date calibration'),
'p02:cfbee1a316b1b2c4':('purchase','conditional authorized purchase, not a full player-act contract'),
'p02:cfbee2a316b1b477':('purchase','conditional seller transfer, not full player-act contract'),
'p02:d10bc4f204f238d5':('originate','external approval; no credit behavior law'),
'p02:d10bc1f204f233bc':('repay','repayment fixture, external admissibility and actual due schedule open')}
assert set(fixtures)<=set(items)
reg=[]
for r in rows:
    u=r['uid']; role=r['scope_role']
    if role not in ('OWNED','SHARED_PORT','OPEN') and not (u in protected and (roles[u] or set(c[u].get('mechanism_families') or [])&core)):continue
    f,lim=fixtures.get(u,(None,'no qualified function: retain upstream; resolve actual producer, typed inputs, domain, temporal/instance binding and evidence'))
    status='PARTIAL_FIXTURE' if f else ('KEEP_HISTORICAL_NO_DELTA' if u in protected else 'OPEN_DEPENDENCY' if role=='SHARED_PORT' else 'OPEN_NO_LAW')
    if u in {'p02:b3114a6095b38227','p02:52cbee2b1644bece'}:status='EXACT_FIXTURE_CONDITIONAL'
    reg.append({'item_uid':u,'source_id':r['source_id'],'label':r['label'],'scope_role':role,'status':status,'form':f,'conditions':lim,'port_roles':r['exact_roles'],'domain':r['domain'],'unit':r['dimension_candidate'],'authority':r['authority_candidate'],'owner_candidate':r['owner_candidate'],'instance_binding':'OPEN','time_profile':'fixture ticks / batch; canonical time and validity not bound','provenance':'G2 v2; P04x reconstruction; G1R conditional principles','evidence':'evidence/tests_final.log; evidence/witnesses.json' if f else None,'alternatives':'see research_P05.md and calibration.json','validation':'synthetic only' if f else 'not validated','world_value':'exact feasibility or event meaning within fixture; no claimed general law','game_value':'admissible interventions or observations in toy fixture; no human playtest','refutation':'counterexample or violation of scoped invariant; resolve real inputs for integration','cost':'no production benchmark','selection_final':False})
jl('function_registry.jsonl',reg)
# Only candidate causal edge classes in closure, including all exact M boundaries. Preserve typed participation separately.
edges=list(csv.DictReader((b/'dependency_edges.csv').open())); exact={u for u,v in roles.items() if v}|core_uids; assert len(edges)==12587
scoped=[x for x in edges if (x['from_uid'] in exact or x['to_uid'] in exact)];csvw('evidence/scoped_edges.csv',scoped)
scc=json.loads((b/'scc_plan.json').read_text());hits={}
for k,v in scc.items():
    if 'components' not in v:continue
    hits[k]=[{'component_index':i,'size':len(a),'exact_intersection':sorted(set(a)&exact)} for i,a in enumerate(v['components']) if len(a)>1 and set(a)&exact]
# Provisional boundary ownership is consumed, never changed. D/E local archive registry consulted.
neighbors={}
for n,folder in zip(('D','E'),sys.argv[3:]):
    f=Path(folder)/'function_registry.jsonl';
    if not f.exists():continue
    rr=read(f); hitsn=[]
    for row in rr:
        uu=[x['uid'] for x in row.get('uid_refs',[])] if isinstance(row.get('uid_refs'),list) else []
        if row.get('item_uid'):uu.append(row['item_uid'])
        for u in sorted(set(uu)&set(byu)):
            if byu[u]['scope_role']!='OUT_OF_SCOPE':hitsn.append({'uid':u,'scope_F':byu[u]['scope_role'],'function_D_or_E':row.get('function_id'),'status':row.get('status')})
    neighbors[n]=hitsn
handoffs={'D':'work, time, household consumption, expenses, revenue, debt service; never duplicate household balance','E':'population/household formation/migration; remittances in transit not population law','G':'legal rights, mandates, enforcement, taxes and default authority; G D02 legal/receipt/execution distinction','H':'materials, energy, infrastructure, transit and capacity; no physical law duplication','B':'decision/search/expectation inputs; no cognition law in F','I':'skills/technology/innovation; no automatic productivity gain'}
dump('dependencies_and_handoffs.json',{'lot':'P05-F','exact_boundary_uid_count':len(exact),'scoped_edge_count':len(scoped),'scoped_edge_types':dict(collections.Counter(x['type'] for x in scoped)),'nontrivial_SCC_intersections':hits,'interpretation':'candidate graph only; no causal validation; no automatic sequential execution; G1R shared solve or explicit justified delay','neighbor_registry_overlap':neighbors,'shared_dependencies':handoffs,'open':'instance authority, typed time/units, exact D/E/G/H/B/I bindings, R2, D3, P05-J'})
dump('scope.json',{'lot':'P05-F','version':'v1','status':'PARTIAL_WORK_SCOPE_NOT_FINAL','uids':len(items),'counts':counts,'historical_protected':len(protected),'core_mechanisms':{k:x['uid'] for k,x in mm.items()},'exact_port_occurrences':len(ports),'unique_exact_boundary_uids':len(exact),'specializations_open':len(spec),'function_registry_rows':len(reg),'function_registry_statuses':dict(collections.Counter(x['status'] for x in reg)),'scoped_edges':len(scoped),'SCC':hits,'limitations':['working classification; no new authority or G2 mutation','documentary participants not causal','unknown historic families OPEN or outside first slice, not excluded finally','P04x reconstruction, not original']})
# Source-manifest actual local bytes; source paths are pinned, remote blob checks recorded separately.
paths=[b/f for f in ('candidate_items.jsonl','crosswalk.csv','M40_port_spec.json','mechanism_contracts_candidates.jsonl','functional_hierarchy.json','historical_schema_fields.json','producer_role_rules.json','historical_producer_routes.jsonl','specialized_mechanism_review.jsonl','dependency_edges.csv','scc_plan.json','gaps.csv','gate_receipt.json','source_manifest.json','review_receipt.json')]+sorted((b/'item_contracts').glob('*.jsonl'))
paths += [base/f for f in ('worldfit/fitter.py','worldfit/pipeline.py','worldfit/game_core.py','worldfit/runtime.py','worldfit/game_links.py','worldfit/kernels.py','worldfit/social_life.py','data/SOURCES.md','data/evidence_bindings.json')]+sorted((base/'tests').glob('*.py'))
paths += [p/f for f in ('representation_contracts.jsonl','boundary_ports.json','family_representation_policies.json','decision_P04x.md','interfaces/P05_interface.json','run_manifest.json')]
# Read and parse remaining required G2 files, including schema/producer routes/crosswalk/gaps.
source=[]
for f in paths:
    data=f.read_bytes(); ext=f.suffix
    if ext=='.json':json.loads(data)
    elif ext=='.jsonl':read(f)
    elif ext=='.csv':list(csv.DictReader(f.open()))
    if f.is_relative_to(base):path=str(f.relative_to(base)); commit='94fd654febe73f0c54c094fbd17e37aec80f8662' if f.is_relative_to(b) else '9307df90f0258ccb39aae0e8c9f38f76b7b0dd29'
    else:path=str(f.relative_to(p));commit='a7d5b12b72bb53c68e1a1887867cbc756284ca93'
    source.append({'path':path,'commit':commit,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest(),'access':'LOCAL_ARCHIVE_OPENED_HASHED'})
dump('evidence/local_source_manifest.json',source)
print(json.dumps(json.loads((R/'scope.json').read_text()),ensure_ascii=False,indent=2))
