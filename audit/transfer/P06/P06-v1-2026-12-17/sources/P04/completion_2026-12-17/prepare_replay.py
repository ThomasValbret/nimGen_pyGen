"""Build a reduced P04 v2 replay input, NOT the original 194-member archive."""
import argparse, hashlib, json, pathlib, subprocess, zipfile
G2='94fd654febe73f0c54c094fbd17e37aec80f8662'
G1R='6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa'
P04='9fb1c032d4410293086d6b88a503efb9ea2cad97'
PREFIX='LH_P04_inputs/'
BASE='audit/P02/v2/'
EXPECTED={
'candidate_items.jsonl':'4ef6cdd07b46ee3219f7f72a5d8f391e43eb8b25',
'mechanism_contracts_candidates.jsonl':'79c75b6cc07291c76fc6b9d29b8335f6a80baf51',
'historical_schema_fields.json':'c05077e7df1adc4ba37cae35691f63f83305afde',
'producer_role_rules.json':'1ee9a213002235945ae2033adea859b855a74e5c',
'item_contracts/commun.jsonl':'b9ff8b5713c49e099af29b730c7bf54c0a7edf37',
'item_contracts/espece.jsonl':'e3d77b737f30f38da969ed7c0fb5c43947df860a',
'item_contracts/foyer_equipage.jsonl':'e8f272a9b85d41f51fc329fe4445a58cd9430046',
'item_contracts/individu.jsonl':'f7763652f2d6dba4f7841e5a0d40f8e7a239b077',
'item_contracts/polity_colonie.jsonl':'5f61f8199df278206aa1a21ffeae087a97632b1e',
'item_contracts/unscoped.jsonl':'fc9eb35a66ab5933c3f02986827b5a5882e6c4ef',
'item_contracts/village_ilot.jsonl':'feba8e36096da2e8a09df67c854cceb1676f6bba',
'item_contracts/ville.jsonl':'1ae635aaa393920bc01f14e8e48aa56fe2b5eb4c'}
def sha(b): return hashlib.sha256(b).hexdigest()
def blob(b): return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__); s=p.add_mutually_exclusive_group(required=True); s.add_argument('--repo',type=pathlib.Path); s.add_argument('--g2-archive',type=pathlib.Path); p.add_argument('--out',type=pathlib.Path,required=True); a=p.parse_args()
 if a.out.exists(): raise FileExistsError(a.out)
 def git(*args): return subprocess.check_output(['git','-C',str(a.repo),*args])
 source=None
 if a.g2_archive:
  if sha(a.g2_archive.read_bytes())!='89a923a97fb6a51ef62c071b4a46555bb935918a4ad85628f069825953941f91': raise ValueError('unexpected G2 archive')
  source=zipfile.ZipFile(a.g2_archive)
  if source.testzip() is not None: raise ValueError('G2 archive CRC')
 payload={}; entries=[]
 try:
  for name,want in EXPECTED.items():
   path=BASE+name; b=source.read('nimGen_pyGen-'+G2+'/'+path) if source else git('show',G2+':'+path)
   if blob(b)!=want: raise ValueError('Git blob mismatch '+path)
   dest='G2_snapshot/'+path; payload[dest]=b; entries.append({'path':dest,'bytes':len(b),'sha256':sha(b),'source':{'commit':G2,'path':path,'git_blob_sha':want}})
 finally:
  if source: source.close()
 manifest={'stage':'P04.v2.reduced_replay_input','status':'PARTIAL_SOURCE_SUBSET','references':{'G2':G2,'G1R':G1R,'P04_delivery':P04},'files':entries,'limitations':['12 exact G2 blobs used by run_delta.py; original 194-member input archive not reproduced','No historical proof archives or full source inventory included','Do not substitute for original input receipt; replay is a separately labelled run']}
 with zipfile.ZipFile(a.out,'x',zipfile.ZIP_DEFLATED) as z:
  for path,b in payload.items(): z.writestr(PREFIX+path,b)
  z.writestr(PREFIX+'input_manifest.json',json.dumps(manifest,indent=2)+'\n')
 with zipfile.ZipFile(a.out) as z:
  if z.testzip() is not None or any(sha(z.read(PREFIX+x['path']))!=x['sha256'] for x in entries): raise ValueError('output integrity')
 print(json.dumps({'scope':manifest['stage'],'verified':len(entries),'sha256':sha(a.out.read_bytes()),'source':str(a.repo or a.g2_archive)},indent=2))
if __name__=='__main__': main()
