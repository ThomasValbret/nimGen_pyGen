"""Reconstituer les seules pièces documentaires depuis un clone contenant les commits épinglés."""
import subprocess as sp, json, csv, hashlib, sys
from pathlib import Path
out=Path(sys.argv[2])
(out/'prior').mkdir(parents=True,exist_ok=True)
lock=[]
def git(*a):return sp.check_output(['git','-C',sys.argv[1],*a])
def read(c,path):
    b=git('show',c+':'+path)
    lock.append(dict(commit=c,path=path,bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
    return b
def save(path,data):(out/path).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def rows(b):return list(csv.DictReader(b.decode().splitlines()))
def lines(b):return list(map(json.loads,b.splitlines()))
c='a16c7b633a36636413e32075dd2dc3dc336402ed'
root='audit/evidence/lh-run-P10-v1-2026-12-21/'
manifest=json.loads(read(c,root+'manifest.json'))['files']
def p(path):
    b=read(c,root+path)
    assert lock[-1]['sha256']==next(x['sha256'] for x in manifest if x['path']==path)
    return b
e,=[r for r in rows(p('unresolved_experiments.csv')) if r['id']=='EXP-03']
refs=json.loads(e.pop('proof_refs'))
e['proof_refs']=refs
uids=e['uids'].split('|')
ports=e['ports'].split(' | ')
m=[r for r in rows(p('validation_matrix.csv')) if 'EXP-03' in r['tracking'].split('|')]
assert {r['id'] for r in m if r['kind']=='G2_UID'}==set(uids)
op,=[r for r in json.loads(p('decision_records/openings.json')) if r.get('id')=='EXP-03']
assert all(e[k]==v for k,v in op.items() if k in e)
g=[r for r in json.loads(p('decision_records/g4_ratifications.json')) if r['local_id'] in ['G4-D02','G4-D05']]
pref=[r for r in p('ratification_packet.md').decode().splitlines() if r.startswith('| PREF')]
for r in refs:
    b=read(r['commit'],r['path'])
    assert lock[-1]==r
    if r==refs[0]: gaps=[x for x in lines(b) if x.get('uid') in uids]
    else:(out/'prior/civil.json').write_bytes(b)
def source(i,path):return read(refs[i]['commit'],refs[i]['path'].split('/evidence/raw/')[0].removesuffix('/open_ports.jsonl')+'/'+path)
a=[r for r in lines(source(0,'authority_matrix.jsonl')) if r['uid'] in uids]
bindings=[r for r in json.loads(source(0,'bound_ports.json')) if r['node'] in ports]
assert len(a)==5 and all(r['production_owner'] is None for r in a)
assert {r['node'] for r in bindings}==set(ports)
orig=json.loads(source(0,'input_manifest.json'))['opened_files']
versions={}
for name in ['g','c','xp','d','c_delta']:
    b=source(0,'data/reference/'+name+'.py')
    versions[name]=[x for x in orig if x['sha256']==lock[-1]['sha256']]
    assert versions[name]
rec=json.loads(source(1,'evidence/recipe.json'))['inputs']
p7=rec['p07']
b=read(p7['commit'],p7['directory']+'/scripts/boundaries.py')
assert b'mandate["revoked_at"] = 3' in b
code=source(1,'scripts/campaign.py').split(b'def civil(')[1].split(b'def p07(')[0]
assert b'"authorized":True' in code and b'xp"].permission' not in code
for r in ['unresolved.md','benchmark_summary.md','evidence/raw/civil.sqlite']:
    source(1,r)
save('prior/checks.json',json.loads(source(1,'invariant_receipts.json'))['civil'])
save('prior/counterexamples.json',[x for x in lines(source(1,'counterexamples.jsonl')) if 'civil' in str(x)])
save('register.json',dict(experiment=e,matrix=m,authorities=a,bindings=bindings,versions=versions,open_ports=gaps,ratifications=g,preferences=pref,p09_inputs={k:rec[k] for k in ['p05j','p07']}))
save('input_lock.json',lock)
