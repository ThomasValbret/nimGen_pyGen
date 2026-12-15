"""Run the same b2.2 raw-block cases on Nim; no success when compiler absent."""
import hashlib, importlib.util, json, pathlib, shutil, struct, subprocess, sys, tempfile
ROOT=pathlib.Path(__file__).resolve().parent
def run():
 nim=shutil.which("nim")
 if not nim:return {"status":"BLOCKED","reason":"nim executable not found","scope":"No compile or test was performed"}
 spec=importlib.util.spec_from_file_location("ref",ROOT.parent/"b2_2"/"portable_rng.py")
 ref=importlib.util.module_from_spec(spec);spec.loader.exec_module(ref)
 cases=[struct.unpack(">6I",hashlib.sha256(f"p03-b2.2:{i}".encode()).digest()[:24]) for i in range(10000)]
 cases += [(0,)*6,(0xffffffff,)*6,(0x243f6a88,0x85a308d3,0x13198a2e,0x03707344,0xa4093822,0x299f31d0),
 (0,)*6,(0xffffffff,0xffffffff,0,0,0xffffffff,0xffffffff),(0x243f6a88,0x85a308d3,0,0,0x13198a2e,0x03707344)]
 inp="".join(" ".join(f"{x:08x}" for x in a)+"\n" for a in cases).encode()
 expected="".join(" ".join(f"{x:08x}" for x in (*ref.philox(a[:4],a[4:]),*ref.threefry(a[:2],a[4:])))+"\n" for a in cases).encode()
 runs=[]
 with tempfile.TemporaryDirectory() as td:
  for cc in ("gcc","clang"):
   if not shutil.which(cc):runs.append({"cc":cc,"status":"BLOCKED"});continue
   for mode,flags in (("debug",[]),("release",["-d:release","--opt:speed"])):
    exe=pathlib.Path(td)/f"rng-{cc}-{mode}"
    cmd=[nim,"c",f"--cc:{cc}",f"--nimcache:{td}/cache-{cc}-{mode}",f"--out:{exe}",*flags,str(ROOT/"portable_rng.nim")]
    p=subprocess.run(cmd,capture_output=True,text=True)
    if p.returncode:runs.append({"cc":cc,"mode":mode,"status":"FAIL_BUILD","cmd":cmd,"stderr":p.stderr});continue
    q=subprocess.run([str(exe)],input=inp,capture_output=True)
    runs.append({"cc":cc,"mode":mode,"status":"PASS" if q.returncode==0 and q.stdout==expected else "FAIL","returncode":q.returncode,"cases":len(cases),"sha256":hashlib.sha256(q.stdout).hexdigest(),"stderr":q.stderr.decode(errors="replace")})
 return {"status":"PASS_RAW_WORDS" if len(runs)==4 and all(r["status"]=="PASS" for r in runs) else "PARTIAL_OR_FAIL","nim_version":subprocess.check_output([nim,"--version"],text=True),"expected_sha256":hashlib.sha256(expected).hexdigest(),"runs":runs,"scope":"Raw blocks on tested host only; not general D3"}
if __name__=="__main__":
 r=run();print(json.dumps(r,indent=2));sys.exit(0 if r["status"]=="PASS_RAW_WORDS" else 1)
