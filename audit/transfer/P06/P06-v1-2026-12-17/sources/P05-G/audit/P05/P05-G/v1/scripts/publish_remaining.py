"""Verify/copy the remaining archive files to the isolated remote branch checkout.
No push, overwrite, checkout, or commit is performed. Run in an authorized clone only.
"""
from pathlib import Path
import argparse, subprocess, json, hashlib, shutil
D=Path(__file__).resolve().parents[1];p=argparse.ArgumentParser();p.add_argument('checkout',type=Path);p.add_argument('--copy',action='store_true');a=p.parse_args();root=a.checkout.resolve()
def git(*args):return subprocess.check_output(['git','-C',str(root),*args],text=True).strip()
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
assert git('branch','--show-current')=='audit/p05-g-v1-2026-12-17','wrong branch'
assert git('rev-parse','HEAD')=='642da461572f7628398c925a966db5f451339efe','unexpected head; review new changes first'
assert not git('status','--porcelain'),'working tree not clean'
m=json.loads((D/'manifest.json').read_text());target=root/'audit/P05/P05-G/v1';pending=[];same=[]
for name,meta in m['files'].items():
 src=D/name;dst=target/name;assert src.is_file() and sha(src)==meta['sha256'],f'local checksum mismatch: {name}'
 if dst.exists():assert dst.is_file() and sha(dst)==meta['sha256'],f'conflicting remote file: {name}';same.append(name)
 else:pending.append((src,dst))
for src,name in [(D/'manifest.json','manifest.json'),(D/'publication_receipt.json','publication_verification_local.json')]:
 dst=target/name
 if dst.exists():assert sha(dst)==sha(src),f'conflicting remote file: {name}'
 else:pending.append((src,dst))
print(json.dumps({'identical':len(same),'missing':len(pending),'mode':'copy' if a.copy else 'check_only','missing_paths':[str(x[1].relative_to(root)) for x in pending]},indent=2))
if a.copy:
 for src,dst in pending:dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
print('No commit or push performed; review git diff/status first.')
