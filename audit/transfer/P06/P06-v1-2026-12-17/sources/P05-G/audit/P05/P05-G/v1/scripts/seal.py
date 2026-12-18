import json, hashlib
from pathlib import Path
D=Path(__file__).resolve().parents[1];files={}
for p in sorted(D.rglob('*')):
 if p.is_file() and p.name not in {'manifest.json','publication_receipt.json'} and '__pycache__' not in p.parts:
  b=p.read_bytes();files[str(p.relative_to(D))]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha1':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
(D/'manifest.json').write_text(json.dumps({'lot':'P05-G','version':'v1','status':'PARTIAL','exclusions':['manifest.json','publication_receipt.json'],'files':files},ensure_ascii=False,sort_keys=True,indent=2)+'\n')
