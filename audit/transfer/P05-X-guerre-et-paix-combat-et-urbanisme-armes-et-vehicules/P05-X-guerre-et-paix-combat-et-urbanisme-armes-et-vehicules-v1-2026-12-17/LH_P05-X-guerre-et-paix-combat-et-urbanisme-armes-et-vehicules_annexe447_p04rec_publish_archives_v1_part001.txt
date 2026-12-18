"""One-shot native Git transport of three already verified archives. Run in an authenticated clone. No force-push, no main writes."""
import argparse, hashlib, json, pathlib, shutil, subprocess, tempfile
BRANCH='audit/p04-2026-12-15'
DEST='audit/P04/v2/recovery/archives'
ARCHIVES={
 'LH_P04_pass2_2026-12-16.zip':'07b012ab6c33f35370c45d112c14ff2cc9d1048a504fd8596f506b88807a0498',
 'LH_P04_inputs_2026-12-16.zip':'3202a2afd465f50184c57ed2280fd14e698ac674633d47e77f2bebc47f0c23ca',
 'Lost_Humanity_P04x_G1R_reconstruction_2026-12-15.zip':'6690eb4e81c3b85cfbb9e4fb3de36df2068aa488e2b069fe95cac897462d60f6'}
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--repo',type=pathlib.Path,required=True);p.add_argument('--archives',type=pathlib.Path,required=True);p.add_argument('--publish',action='store_true');a=p.parse_args()
 a.repo=a.repo.resolve();a.archives=a.archives.resolve()
 for n,h in ARCHIVES.items():
  if sha((a.archives/n).read_bytes())!=h:raise ValueError('archive hash mismatch: '+n)
 if not a.publish:
  print(json.dumps({'status':'LOCAL_INPUTS_VERIFIED_ONLY','archives':ARCHIVES},indent=2));return
 def git(*args,cwd=a.repo):return subprocess.check_output(['git','-C',str(cwd),*args])
 # Require explicit repository destination; no accidental upload to another origin.
 origin=git('remote','get-url','origin').decode().strip()
 if origin not in ('https://github.com/ThomasValbret/nimGen_pyGen.git','https://github.com/ThomasValbret/nimGen_pyGen','git@github.com:ThomasValbret/nimGen_pyGen.git','ssh://git@github.com/ThomasValbret/nimGen_pyGen.git'):raise ValueError('unexpected origin')
 git('fetch','origin','refs/heads/'+BRANCH);parent=git('rev-parse','FETCH_HEAD').decode().strip()
 git('merge-base','--is-ancestor','9fb1c032d4410293086d6b88a503efb9ea2cad97',parent)
 with tempfile.TemporaryDirectory() as td:
  wt=pathlib.Path(td)/'worktree';git('worktree','add','--detach',str(wt),parent)
  try:
   paths=[]
   for n,h in ARCHIVES.items():
    rel=DEST+'/'+n;d=wt/rel;d.parent.mkdir(parents=True,exist_ok=True)
    if d.exists():
     if sha(d.read_bytes())!=h:raise ValueError('existing divergent file: '+rel)
    else:shutil.copyfile(a.archives/n,d);paths.append(rel)
   if paths:
    git('add','--',*paths,cwd=wt); staged=git('diff','--cached','--name-only',cwd=wt).decode().splitlines()
    if set(staged)!=set(paths):raise ValueError('unexpected staged files')
    git('commit','-m','P04: preserve original input and reconstruction archives byte-for-byte',cwd=wt)
   commit=git('rev-parse','HEAD',cwd=wt).decode().strip()
   for n,h in ARCHIVES.items():
    if sha(git('show',commit+':'+DEST+'/'+n,cwd=wt))!=h:raise ValueError('committed bytes differ')
   if paths:git('push','origin','HEAD:refs/heads/'+BRANCH,cwd=wt)
   git('fetch','origin','refs/heads/'+BRANCH,cwd=wt);remote=git('rev-parse','FETCH_HEAD',cwd=wt).decode().strip()
   git('merge-base','--is-ancestor',commit,remote,cwd=wt)
   for n,h in ARCHIVES.items():
    if sha(git('show',remote+':'+DEST+'/'+n,cwd=wt))!=h:raise ValueError('remote bytes differ')
   print(json.dumps({'status':'REMOTE_BYTES_VERIFIED','branch':BRANCH,'commit':commit,'remote':remote,'paths':list(ARCHIVES),'sha256':ARCHIVES},indent=2))
  finally:git('worktree','remove','--force',str(wt))
if __name__=='__main__':main()
