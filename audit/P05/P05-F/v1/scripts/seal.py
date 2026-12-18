"""Manifest generation; publication receipt and manifest itself excluded to avoid self-reference."""
from pathlib import Path
import hashlib,json
r=Path(__file__).resolve().parents[1]
files=[]
for p in sorted(r.rglob('*')):
    if not p.is_file() or p.name in ('manifest.json','publication_receipt.json') or '__pycache__' in p.parts:continue
    b=p.read_bytes();files.append({'path':str(p.relative_to(r)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()})
(r/'manifest.json').write_text(json.dumps({'lot':'P05-F','version':'v1','status':'PARTIAL','entries':files,'excludes':['manifest.json','publication_receipt.json'],'note':'All listed bytes must match before consumption; separate publication receipt refers to delivery commit.'},ensure_ascii=False,indent=2)+'\n')
print(len(files))
