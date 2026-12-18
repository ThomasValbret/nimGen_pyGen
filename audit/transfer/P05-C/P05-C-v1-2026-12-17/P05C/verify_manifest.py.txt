import hashlib,json,pathlib
p=pathlib.Path(__file__).resolve().parent
m=json.loads((p/'manifest.json').read_text());errors=[]
for f in m['files']:
 x=p/f['path'];
 if not x.is_file() or x.stat().st_size!=f['bytes'] or hashlib.sha256(x.read_bytes()).hexdigest()!=f['sha256']:errors.append(f['path'])
print('verified',len(m['files'])-len(errors),'/',len(m['files']),'errors',errors)
assert not errors
