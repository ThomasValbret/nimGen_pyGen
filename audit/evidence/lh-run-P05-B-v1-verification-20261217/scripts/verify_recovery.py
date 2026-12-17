"""Read-only comparison of recovered P05-B bytes and immutable Git inputs."""
import hashlib, json, pathlib, subprocess, sys, zipfile

remote, objects, dest = map(pathlib.Path, sys.argv[1:])
root = remote / 'audit/P05/P05-B'
payload = root / 'v1'
sha = lambda b: hashlib.sha256(b).hexdigest()
def git(*args):
    return subprocess.check_output(['git', '-C', str(objects), *args])
def dump(name, data):
    with (dest/name).open('x') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')

receipt = json.loads(git('show', '7eca9bb3508d4dae7f8d9f1c29e47ff810cb23ab:audit/orchestrator-receipts/p05-b-v1.json'))
inventory = [{'path':p.relative_to(root).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in sorted(root.rglob('*')) if p.is_file()]
assert inventory == receipt['files']
manifest = json.loads((payload/'manifest.json').read_bytes())
assert {r['path'] for r in manifest['files']} == {p.relative_to(payload).as_posix() for p in payload.rglob('*') if p.is_file()} - {'manifest.json'}
for row in manifest['files']:
    b = (payload/row['path']).read_bytes()
    assert len(b) == row['bytes'] and sha(b) == row['sha256'], row['path']
archive = root/'transport-v1/Lost_Humanity_P05-B_v1_2026-12-17.zip'
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    entries = [n for n in z.namelist() if not n.endswith('/')]
    assert len(entries) == len(set(entries)) == 97
    assert set(entries) == {p.relative_to(payload).as_posix() for p in payload.rglob('*') if p.is_file()}
    assert all(z.read(n) == (payload/n).read_bytes() for n in entries)
original = (payload/'analysis_pass1.md').read_bytes()
named = payload/'LH_P05-B_cognition-attention-et-apprentissage_analysis_pass1_v1_2026-12-17.md'
assert named.read_bytes() == original
assert sha(original) == 'ec02b0973d83bb1ad6ddd4e76724b61bf6662cad8bc44b60a7df2938462fbbf2'
sources = json.loads((payload/'source_manifest.json').read_bytes())
comparisons = []
for row in sources['local_files']:
    b = git('show', row['commit']+':'+row['path'])
    oid = git('rev-parse', row['commit']+':'+row['path']).decode().strip()
    comparisons.append({'path':row['path'],'commit':row['commit'],'bytes':len(b),'sha256':sha(b),'git_blob_sha':oid,'matches':len(b)==row['bytes'] and sha(b)==row['sha256'] and oid==row['git_blob_sha_computed']})
for row in sources['remote_refs']:
    b = git('show', row['commit']+':'+row['path'])
    oid = git('rev-parse', row['commit']+':'+row['path']).decode().strip()
    comparisons.append({'path':row['path'],'commit':row['commit'],'bytes':len(b),'sha256':sha(b),'git_blob_sha':oid,'matches':oid==row['git_blob_sha']})
embedded=[]
with zipfile.ZipFile(payload/'inputs/G2_v2_nimGen_pyGen_94fd654.zip') as z:
    assert z.testzip() is None
    for info in z.infolist():
        if info.is_dir(): continue
        rel=info.filename.split('/',1)[1]
        b=z.read(info.filename)
        actual=git('show','94fd654febe73f0c54c094fbd17e37aec80f8662:'+rel)
        embedded.append({'path':rel,'bytes':len(b),'sha256':sha(b),'matches':b==actual})
dump('source_byte_comparisons.json',comparisons)
dump('g2_archive_git_comparison.json',embedded)
dump('recovery_verification.json',{'status':'PASS' if all(r['matches'] for r in comparisons+embedded) else 'FAIL','commit':receipt['commit'],'remote_files':len(inventory),'manifest_entries':len(manifest['files']),'archive_entries_equal':len(entries),'archive_sha256':sha(archive.read_bytes()),'pass1_bytes':len(original),'pass1_sha256':sha(original),'input_references':len(comparisons),'g2_archive_files':len(embedded),'import_report':'NOT_APPLICABLE_LEGACY_TITLE; original preserved bytewise','scope':'Integrity only; no recalibration or new scientific validation'})
assert all(r['matches'] for r in comparisons+embedded)
print(json.dumps({'remote_files':len(inventory),'manifest_entries':len(manifest['files']),'archive_entries':len(entries),'input_references':len(comparisons),'g2_archive_files':len(embedded),'status':'PASS'}))
