"""Verify previous local archive, rerun its harness, compare non-timing fields."""
import hashlib,json,subprocess,sys,tempfile,zipfile
from pathlib import Path
IGNORE={'cpu_ms','wall_ms','cpu_median_ms','wall_median_ms','cpu_ms_per_year','rss_baseline_kib','rss_peak_kib','environment'}
def strip(v):
 if isinstance(v,dict):return {k:strip(a) for k,a in v.items() if k not in IGNORE}
 if isinstance(v,list):return [strip(a) for a in v]
 return v
def run(archive):
 with zipfile.ZipFile(archive) as z, tempfile.TemporaryDirectory() as td:
  root=Path(td);m=json.loads(z.read('manifest_local.json'));checks=[]
  for f in m['files']:
   p=Path(f['path']);assert not p.is_absolute() and '..' not in p.parts
   b=z.read(f['path']);ok=len(b)==f['size'] and hashlib.sha256(b).hexdigest()==f['sha256'];checks.append(ok)
   if not ok:raise ValueError(f['path'])
   target=root/p;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
  old=json.loads((root/'results/python_supplement_b2.json').read_text());new=json.loads(subprocess.check_output([sys.executable,'-B',str(root/'src/python_supplement_b2.py'),'--root',str(root/'baseline')]))
  return {'archive_sha256':hashlib.sha256(Path(archive).read_bytes()).hexdigest(),'manifest_checks':sum(checks),'manifest_count':len(checks),'deterministic_fields_equal':strip(old)==strip(new),'deterministic_sections':{k:strip(old[k])==strip(new[k]) for k in old if k!='environment'},'excluded_fields':sorted(IGNORE),'original_b1_harness_present':any(x.endswith('p03b_harness.py') for x in z.namelist())}
if __name__=='__main__':print(json.dumps(run(sys.argv[1]),indent=2))
