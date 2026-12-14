#!/usr/bin/env python3
"""Four read-only P01 baseline probes; execution in a fresh temporary copy."""
import argparse, hashlib, io, json, pathlib, platform, subprocess, sys, tempfile, zipfile
BASELINE='9307df90f0258ccb39aae0e8c9f38f76b7b0dd29'
ARCHIVE_SHA='1110523d9b72a83ba91c2c81574f866e5d41d4832b852c375e11da3fae7013a6'
CODE=r'''
import json, hashlib, platform
from worldfit.game_core import GameWorld, canonical_bytes
from worldfit.game_links import project_all
w=GameWorld(seed='p01-probe',population=2)
uid='person-0000'
before=canonical_bytes(w.snapshot()); project_all(w,uid); after=canonical_bytes(w.snapshot())
print(json.dumps({'probe':'projection_purity','equal':before==after,'snapshot_sha256':hashlib.sha256(before).hexdigest()}))
print(json.dumps({'probe':'hash_input_rename','stable_uid_draw':w._hash_int(uid,'purpose')==w._hash_int(uid,'purpose'),'mutable_name_draw_differs':w._hash_int('Alice','purpose')!=w._hash_int('Alicia','purpose')}))
try:
    event=w.emit('p01_alias_probe',uid,parents=[{'path':'body.water','value':2},{'path':'alias_of_body.water','value':2}])
    print(json.dumps({'probe':'two_paths_not_semantic_arity','accepted':True,'parents':event['parents'],'note':'artificial input to public extension port; not a normal simulated event'}))
except Exception as e:
    print(json.dumps({'probe':'two_paths_not_semantic_arity','accepted':False,'exception':str(e)}))
try:
    a=w.validate_input({'kind':'deliver_water','amount':1,'tick':0})
    print(json.dumps({'probe':'global_action_without_actor','accepted':True,'validated':a,'note':'validation of author/test port, not proof UI player access'}))
except Exception as e:
    print(json.dumps({'probe':'global_action_without_actor','accepted':False,'exception':str(e)}))
print(json.dumps({'python':platform.python_version(),'platform':platform.platform()}))
'''
def digest(data): return hashlib.sha256(data).hexdigest()
def git_blob(data): return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('archive',type=pathlib.Path); args=ap.parse_args()
    sha=digest(args.archive.read_bytes()); assert sha==ARCHIVE_SHA,sha
    with zipfile.ZipFile(args.archive) as z, tempfile.TemporaryDirectory(prefix='p01-probe-') as td:
        assert z.testzip() is None
        man=z.read('SHA256SUMS.txt'); files={i.filename for i in z.infolist() if not i.is_dir()}
        hashes={}
        for line in man.decode().splitlines():
            h,n=line.split(maxsplit=1); n=n.lstrip('*'); assert n not in hashes
            with z.open(n) as f: got=hashlib.file_digest(f,'sha256').hexdigest()
            assert got==h,n; hashes[n]=h
        assert files==set(hashes)|{'SHA256SUMS.txt'}
        evidence=json.loads(z.read('evidence/documentary/git_match_receipt.json'))
        assert evidence['baseline']==BASELINE
        a=z.read('originals/atelier_relations_social_2026-12-14.zip')
        root=pathlib.Path(td)
        blobs={}
        with zipfile.ZipFile(io.BytesIO(a)) as s:
            for i in s.infolist():
                p=pathlib.PurePosixPath(i.filename)
                if i.is_dir() or p.is_absolute() or '..' in p.parts or len(p.parts)<3 or p.parts[:1]!=('atelier_relations',) or p.parts[1] not in ('data','worldfit'): continue
                path='/'.join(p.parts[1:]); raw=s.read(i); blobs[path]=git_blob(raw)
                dst=root/path; dst.parent.mkdir(parents=True,exist_ok=True); dst.write_bytes(raw)
        # P00 expected Git blobs of the three exact files examined (individually pinned).
        expected={'worldfit/game_core.py':'e5d44dcb5551dcf7624e3c04e16d014da232c376','worldfit/game_links.py':'16bb28e42e0e081d1ef12f2d4fadd1f1559060a3','worldfit/social_life.py':'6da1e2e6207a3628618c1cd3654e0fe4aea61574'}
        assert all(blobs[k]==v for k,v in expected.items())
        pre={k:digest((root/k).read_bytes()) for k in blobs}
        proc=subprocess.run([sys.executable,'-B','-c',CODE],cwd=root,text=True,capture_output=True,check=True)
        assert pre=={k:digest((root/k).read_bytes()) for k in blobs}
        rows=[json.loads(line) for line in proc.stdout.splitlines()]
        receipt={'schema':'p01.baseline_probes.v1','baseline':BASELINE,'proof_archive_sha256':sha,'proof_manifest_sha256':digest(man),'verified_manifest_entries':len(hashes),'zip_crc':'PASS','baseline_source_blobs':expected,'sources_unchanged':True,'execution_files':len(blobs),'command':'python -B probe_baseline.py <P00 archive>','subprocess_exit':proc.returncode,'stderr':proc.stderr,'observations':rows,'scope':'One artificial extension input and validation of a test/author input, plus two narrow projection/RNG probes. Not an engine-wide acceptance campaign. No proof of semantic arity across actual events.'}
        print(json.dumps(receipt,indent=2,ensure_ascii=False))
if __name__=='__main__': main()
