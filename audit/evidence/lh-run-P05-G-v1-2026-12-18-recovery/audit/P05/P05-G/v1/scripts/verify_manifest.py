import json, hashlib
from pathlib import Path
D=Path(__file__).resolve().parents[1];m=json.loads((D/'manifest.json').read_text());errors=[]
for p,x in m['files'].items():
 f=D/p
 if not f.is_file() or f.stat().st_size!=x['bytes'] or hashlib.sha256(f.read_bytes()).hexdigest()!=x['sha256']:errors.append(p)
print(json.dumps({'verified':len(m['files'])-len(errors),'total':len(m['files']),'errors':errors}));raise SystemExit(bool(errors))
