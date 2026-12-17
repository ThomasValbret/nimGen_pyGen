"""Optional controlled publication via authenticated Git shell; not run in chat.
Review package/rights and approve SHA-256 of manifest explicitly before invoking.
No merge, force, deletion, or main modification. Does not publish Notion.
"""
import argparse, pathlib, hashlib, subprocess, json, shutil, tempfile, re, sys
P=pathlib.Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('package',type=P);p.add_argument('checkout',type=P);p.add_argument('branch');p.add_argument('approved_manifest_sha256');p.add_argument('receipt',type=P);a=p.parse_args()
if not re.fullmatch(r'audit/p05-b-[A-Za-z0-9._-]+',a.branch):raise SystemExit('new or dedicated P05-B audit branch required')
if hashlib.sha256((a.package/'manifest.json').read_bytes()).hexdigest()!=a.approved_manifest_sha256:raise SystemExit('manifest digest mismatch')
subprocess.run([sys.executable,str(a.package/'scripts/verify_manifest.py'),str(a.package)],check=True)
def git(*args,cwd=a.checkout):return subprocess.check_output(['git',*args],cwd=cwd,text=True).strip()
if git('status','--porcelain'):raise SystemExit('checkout must be clean')
remote=git('remote','get-url','origin')
if not re.search(r'(?:github\.com[:/])ThomasValbret/nimGen_pyGen(?:\.git)?$',remote):raise SystemExit('unexpected origin')
main_before=git('ls-remote','origin','refs/heads/main').split()[0]
if git('ls-remote','origin','refs/heads/'+a.branch):raise SystemExit('branch exists; do not overwrite; choose a fresh audit branch')
base='94fd654febe73f0c54c094fbd17e37aec80f8662';git('cat-file','-e',base+'^{commit}')
with tempfile.TemporaryDirectory() as d:
 w=P(d)/'work';git('worktree','add','--detach',str(w),base)
 try:
  dest=w/'audit/P05/P05-B/v1'
  if dest.exists():raise SystemExit('destination exists')
  shutil.copytree(a.package,dest,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
  git('add','--','audit/P05/P05-B/v1',cwd=w);git('commit','-m','P05-B v1: scoped production and reproducible evidence',cwd=w);head=git('rev-parse','HEAD',cwd=w)
  git('push','--force-with-lease=refs/heads/'+a.branch+':','origin',head+':refs/heads/'+a.branch,cwd=w)
  readback=git('ls-remote','origin','refs/heads/'+a.branch,cwd=w).split()[0]
  git('fetch','origin','refs/heads/'+a.branch,cwd=w);checks=[]
  for r in json.loads((a.package/'manifest.json').read_text())['files']:
   data=subprocess.check_output(['git','show',readback+':audit/P05/P05-B/v1/'+r['path']],cwd=w);checks.append(hashlib.sha256(data).hexdigest()==r['sha256'])
  main_after=git('ls-remote','origin','refs/heads/main',cwd=w).split()[0]
  a.receipt.write_text(json.dumps({'branch':a.branch,'commit':head,'readback':readback,'manifest_files':len(checks),'verified':sum(checks),'main_before':main_before,'main_after':main_after,'status':'PASS' if head==readback and all(checks) and main_before==main_after else 'PARTIAL'},indent=2)+'\n')
 finally:git('worktree','remove','--force',str(w))
