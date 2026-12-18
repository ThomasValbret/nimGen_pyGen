"""Verify a sealed P05-I delivery, without executing any model or source command."""
import csv,hashlib,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
manifest=json.loads((root/'manifest.json').read_bytes())
expected={r['path']:r for r in manifest['files']}
actual={str(p.relative_to(root)) for p in root.rglob('*') if p.is_file() and p.name!='manifest.json'}
# Only exclude the root manifest; historical nested manifests are ordinary payloads.
actual={str(p.relative_to(root)) for p in root.rglob('*') if p.is_file() and p!=root/'manifest.json'}
assert actual==set(expected), sorted(actual^set(expected))
for path,row in expected.items():
 p=root/path;assert not p.is_symlink() and p.resolve().is_relative_to(root.resolve())
 b=p.read_bytes();assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],path
assert hashlib.sha256((root/'analysis_pass1.md').read_bytes()).hexdigest()=='bbed331230d332c8b76ada7973b6587011d1849225c86113e074d18399e97983'
assert hashlib.sha256((root/'sources/previous_analysis_pass1.md').read_bytes()).hexdigest()=='54f7198ec128075a7758896bf6faff2469ee2547d775ec4a56cd91a21b1df7f2'
scope=list(csv.DictReader((root/'scope_items.csv').open()));assert len(scope)==3632 and len({r['uid'] for r in scope})==3632
registry=[json.loads(s) for s in (root/'function_registry.jsonl').read_text().splitlines() if s.strip()]
assert len(registry)==125 and len({r['uid'] for r in registry})==125
uids={r['uid'] for r in registry}
for p in (root/'models').glob('*.json'):assert json.loads(p.read_bytes())['uid'] in uids
gate=json.loads((root/'gate_receipt.json').read_bytes());assert gate['status']=='PARTIAL' and gate['new_experiments']['checks_passed']==gate['new_experiments']['checks_total']==504
assert not gate['documentary']['external_P04_P04x_files_required']
assert not list(root.rglob('*.zip'))
print(json.dumps(dict(status='PASS_INTEGRITY_AND_REFERENCES',payload_files=len(expected),scope_rows=len(scope),registry_rows=len(registry),scientific_gate='PARTIAL')))
