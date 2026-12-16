from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
files=[]
for p in sorted(ROOT.rglob('*')):
    if not p.is_file() or '__pycache__' in p.parts or p.name=='manifest.json':continue
    b=p.read_bytes();files.append({'path':p.relative_to(ROOT).as_posix(),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest(),'provenance':'pass1 exact' if p.name=='analysis_pass1.md' else 'P05-A v1 local delivery','status':'preserved' if p.name=='analysis_pass1.md' else 'fixture_or_documentation'})
(ROOT/'manifest.json').write_text(json.dumps({'version':'P05-A.v1','self_excluded':True,'files':files},ensure_ascii=False,indent=2,sort_keys=True)+'\n')
print('manifest',len(files),'files')
