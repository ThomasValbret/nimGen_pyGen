import json,sys,hashlib,pathlib
root=pathlib.Path(sys.argv[1]);m=json.loads((root/'manifest.json').read_text());bad=[]
for r in m['files']:
 p=root/r['path'];
 if not p.is_file() or p.stat().st_size!=r['bytes'] or hashlib.sha256(p.read_bytes()).hexdigest()!=r['sha256']:bad.append(r['path'])
print(json.dumps({'checked':len(m['files']),'failed':bad,'status':'PASS' if not bad else 'FAIL'},indent=2));sys.exit(bool(bad))
