"""Read-only G2 scope compiler. No final selection or authority assignment."""
import csv, json, zipfile, hashlib, collections, pathlib, sys
D=pathlib.Path(__file__).resolve().parents[1]
Z=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else D/'inputs/G2_v2_nimGen_pyGen_94fd654.zip'
z=zipfile.ZipFile(Z); assert z.testzip() is None
prefix=z.namelist()[0].split('/')[0]+'/'
def b(p): return z.read(prefix+p)
def js(p): return json.loads(b(p))
def jl(p): return [json.loads(l) for l in b(p).splitlines() if l.strip()]
def dump(p,x): (D/p).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def rows(p,x): (D/p).write_text(''.join(json.dumps(a,ensure_ascii=False)+'\n' for a in x))
def table(p,x):
    with (D/p).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(x[0]));w.writeheader();w.writerows(x)
v='audit/P02/v2/'
a={x['uid']:x for x in jl(v+'candidate_items.jsonl')}; assert len(a)==3632
cs={x['uid']:x for n in z.namelist() if '/v2/item_contracts/' in n and n.endswith('.jsonl') for x in map(json.loads,z.read(n).splitlines())}; assert set(cs)==set(a)
m=jl(v+'mechanism_contracts_candidates.jsonl'); assert len(m)==234
families={'M04','M08','M20','M21','M40'}; own={'M08','M20','M21'}
core={x['id']:x for x in m if x.get('id') in families}; assert set(core)==families
assert core['M21']['uid']=='p02:d42b867a55d69083'
roles=collections.defaultdict(list); participants=set(); ports=[]
for name,x in core.items():
    roles[x['uid']].append(name+':operator')
    participants.update(x.get('participants',[]))
    for role in ['reads','writes','projections','events','actions','open_ports']:
        for uid in x.get(role,[]):
            assert uid in a
            roles[uid].append(name+':'+role)
            ports.append({'mechanism':name,'mechanism_uid':x['uid'],'role':role,'uid':uid,'source_id':a[uid]['source_id'],'label':a[uid]['label'],'authority_original':a[uid]['authority'],'domain':cs[uid].get('domain'),'unit_status':cs[uid].get('dimension_candidate'),'owner_candidate':cs[uid].get('owner_candidate'),'binding':'G2_EXACT_SCHEMA_PORT; instance OPEN; write proposal only'})
    if x.get('trigger') in a: roles[x['trigger']].append(name+':trigger')
comp=js('data/catalogue/individual_compilation.json')['items']; hist={x['id']:x for x in comp}
# Match historical schema by explicit source identity, not across variants or names alone.
protected={u for u,c in cs.items() if c.get('proofs',{}).get('baseline')=='D02'}
assert len(protected)==158, len(protected)
for u in protected: assert a[u]['source_id'].startswith('35a:variables:')
owned_exact={'p02:3dccb7251be509dd','p02:da61bcd0bcc46503','p02:e2ac73cc1a8e96a4','p02:3a37d1f93a920d87','p02:14ffc5662fc3467a','p02:515ebedd4362d532'}
shared_w={'p02:f4143cfb7c45721b','p02:d51686138d7fae0e','p02:1b9cf62c958846ab','p02:979224b8110e7840','p02:e1ec3bf5885e4e93','p02:22614700755ab164','p02:310b345fd51ac9aa','p02:ff1c8e80b0d55d6c','p02:b2a5fa4779f8289f'}
# All specializations are kept with candidate binding open, no inheritance of writes.
special={x['uid']:x for x in m if set(x.get('source_family_candidates',[])) & families and x.get('id') not in families}
main_families={'flux_demographiques','population_et_filiation','viabilite_reproductive','heredite_et_populations','graphe_de_contact'}
# Include exact non-documentary dependency edges touching core or candidate roles, not transitively claim ownership.
edges=list(csv.DictReader(b(v+'dependency_edges.csv').decode().splitlines())); assert len(edges)==12587
bound=set(roles); near=set(); dep=[]
for e in edges:
    if e['type']!='participation' and (e['from_uid'] in bound or e['to_uid'] in bound):
        near.update([e['from_uid'],e['to_uid']]);dep.append(e)
report=[]
for u,x in a.items():
    c=cs[u]; rr=roles[u]; fam=set(c.get('mechanism_families') or []); hs=hist.get(x['source_id'].removeprefix('35a:variables:')) if u in protected else None
    if u in shared_w or rr and all(r.split(':')[0] not in own for r in rr): s,why='SHARED_PORT','exact cross-mechanism boundary; instance authority open'
    elif u in owned_exact: s,why='OWNED','exact projection candidate; no canonical write'
    elif rr and any(r.split(':')[0] in own and r.split(':')[1] in ('operator','writes','projections','events','trigger') for r in rr): s,why='OWNED','core scope; candidate only, not owner assignment'
    elif rr: s,why='SHARED_PORT','exact read/action boundary; no ownership claim'
    elif u in special: s,why='OPEN','specialization references relevant family; exact binding not inherited'
    elif c.get('source_family') in main_families: s,why='OPEN','source semantic family; qualification and producer still open'
    elif u in near: s,why='CONTEXT','declared non-participation edge to core port; causality not validated'
    elif fam & families or u in participants: s,why='CONTEXT','documentary family/participation only; not causal or binding evidence'
    else: s,why='OUT_OF_SCOPE','outside this first qualified slice; not a deletion or definitive exclusion'
    keep=bool(hs and hs['compile_status'] in ['EXECUTABLE_CONTRACT','ARCHIVE_READ_ONLY'])
    report.append({'uid':u,'source_id':x['source_id'],'label':x['label'],'kind':x['kind'],'layer':x['layer'],'scope_status':s,'why':why,'exact_roles':';'.join(rr),'source_family':c.get('source_family'),'declared_families':';'.join(sorted(fam)),'authority_original':x['authority'],'domain':c.get('domain'),'dimension_candidate':c.get('dimension_candidate'),'owner_candidate':c.get('owner_candidate'),'protected_D02':u in protected,'historical_compile_status':hs['compile_status'] if hs else None,'historical_kernel':hs['kernel_id'] if hs else None,'keep_contract':keep,'validation':'historical contract preserved; empirical and instance bindings not inferred','source':x['ref']})
counts=collections.Counter(x['scope_status'] for x in report)
table('scope_items.csv',report);rows('port_bindings.jsonl',ports);table('evidence/dependency_edges_scoped.csv',dep)
sc=js(v+'scc_plan.json'); affected=[]
for typ,s in sc.items():
    for i,comp0 in enumerate(s.get('components',[])):
        if len(comp0)>1 and set(comp0)&bound: affected.append({'graph':typ,'component_index':i,'size':len(comp0),'core_members':sorted(set(comp0)&bound),'members':comp0,'status':'candidate graph only; temporal overlay and solver binding required'})
dump('evidence/scc_intersections.json',affected)
rows('inputs/core_mechanisms.jsonl',core.values());rows('inputs/core_item_contracts.jsonl',[cs[u] for u in sorted(bound)])
rows('inputs/specializations.jsonl',special.values());rows('inputs/historical_compilation_scoped.jsonl',[hist[a[u]['source_id'].removeprefix('35a:variables:')] for u in sorted(bound&protected) if a[u]['source_id'].removeprefix('35a:variables:') in hist])
for k in ['kernel_contracts.json','kernels_reference.py','blocked_items.json']:
    (D/'inputs'/k).write_bytes(b('data/catalogue/'+k))
for k in ['SOURCES.md','evidence_bindings.json']:(D/'inputs'/k).write_bytes(b('data/'+k))
for k in ['fitter.py','pipeline.py']:(D/'inputs'/k).write_bytes(b('worldfit/'+k))
# Candidate variant-specific details are available in the parent archive; no duplicated master registry.
selected=[x for x in report if x['scope_status'] in ('OWNED','SHARED_PORT','OPEN')]
review=jl(v+'variant_review_status.jsonl'); rows('inputs/variant_review_relevant.jsonl',[x for x in review if x['uid'] in near or x['uid'] in bound or any(y in bound for y in x.get('historical_candidates',[]) if isinstance(y,str))])
scoped_protected=[x for x in report if x['protected_D02'] and x['scope_status'] in ('OWNED','SHARED_PORT','OPEN')]
keep=[{'uid':x['uid'],'source_id':x['source_id'],'status':'KEEP_CONTRACT' if x['keep_contract'] else 'KEEP_IDENTITY_OPEN_LAW','reason':x['historical_compile_status'],'kernel':x['historical_kernel']} for x in scoped_protected]
table('keep_or_delta.csv',keep)
dump('scope.json',{'lot':'P05-E','version':'v1','status':'PARTIAL_QUALIFIED_SCHEMA_SLICE','counts':dict(counts),'core':{k:x['uid'] for k,x in core.items()},'exact_port_occurrences':len(ports),'unique_core_with_operators_and_triggers':len(bound),'specializations_open':len(special),'protected_total':len(protected),'protected_scoped':len(scoped_protected),'protected_keep_contract':sum(x['keep_contract'] for x in scoped_protected),'dependency_edges_scoped':len(dep),'nontrivial_candidate_scc_intersections':len(affected),'limits':['scope not final selection; broad contextual and variant participation does not prove a port','instance authority and full specialization bindings open','G1R overlays linked separately; no causal validation of edges']})
# exact blob verification for all local inputs, source commit pinned, hashes are of original bytes
manifest=[]
for n in z.namelist():
    if n.endswith('/'):continue
    rel=n[len(prefix):]; data=z.read(n)
    if rel.startswith(('audit/P02/v2/','data/catalogue/','data/physiology/','data/tobacco/','data/game/','recipes/empirical/','results/models/','results/fits/','worldfit/')) or rel in ('data/SOURCES.md','data/evidence_bindings.json','results/summary.json'):
        manifest.append({'path':rel,'commit':'94fd654febe73f0c54c094fbd17e37aec80f8662','sha256':hashlib.sha256(data).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest(),'bytes':len(data),'source':'supplied snapshot ZIP; per-file remote verification not universal'})
dump('source_manifest.json',{'archive_sha256':hashlib.sha256(Z.read_bytes()).hexdigest(),'archive_crc':'PASS','files':manifest})
print(json.dumps(json.loads((D/'scope.json').read_text()),ensure_ascii=False))
