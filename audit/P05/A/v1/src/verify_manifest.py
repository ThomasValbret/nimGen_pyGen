import argparse,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--input',required=True);a=p.parse_args();m=Path(a.input);root=m.parent;data=json.loads(m.read_text());fail=[]
for r in data['files']:
    f=root/r['path'];
    if not f.is_file() or f.stat().st_size!=r['bytes'] or hashlib.sha256(f.read_bytes()).hexdigest()!=r['sha256']:fail.append(r['path'])
print('manifest',len(data['files'])-len(fail),'/',len(data['files']),'failed',fail);raise SystemExit(bool(fail))
