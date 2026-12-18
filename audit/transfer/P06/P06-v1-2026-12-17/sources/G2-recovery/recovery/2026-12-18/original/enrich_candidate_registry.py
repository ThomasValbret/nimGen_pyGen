#!/usr/bin/env python3
"""Join the published P02 compact candidates to verified historical originals by stable source ID and UID.
No fuzzy/lexical identity matching; no modifications to the Git repo.
"""
import argparse,json,pathlib,hashlib,collections

def load(p):return [json.loads(s) for s in p.open(encoding='utf8') if s.strip()]
def enrich(remote,local,defaults):
 h={x['uid']:x for x in local};assert len(h)==len(local)
 assert len({x['uid'] for x in remote})==len(remote)
 assert set(h)<={r['uid'] for r in remote},'historical candidates missing in remote'
 result=[];matched=0
 for row in remote:
  out={**defaults,**row}; b=h.get(row['uid'])
  if b:
   assert b['source_id']==row['source_id'],('source identity mismatch',row['uid']);matched+=1
   if b.get('original_record'):
    out['historical_original']=b['original_record'];out['historical_passage']=b['historical_passage'];out['historical_domain']=b['original_record']['domain']
    if out.get('domain') is None:out['domain']=b['domain']
    out['historical_family']=b.get('family');out['historical_initialization']=b.get('initialization');out['historical_player_entries']=b.get('player_entries')
   if b.get('baseline_detail') is not None:out['historical_baseline_detail']=b['baseline_detail']
   if b.get('compile_contract') is not None:out['historical_compilation_contract']=b['compile_contract']
  result.append(out)
 assert matched==len(h);assert len(result)==len(remote);assert [r['uid'] for r in result]==[r['uid'] for r in remote];assert all(r.get('selection_final') is False for r in result)
 return result,{'remote_count':len(remote),'historical_matches':matched,'original_schema_records':sum('historical_original' in r for r in result),'protected_individual_records':sum(r.get('status')=='D02_PROTECTED' and 'historical_baseline_detail' in r for r in result),'no_uid_changes':True,'no_selection_final':True}

def main():
 p=argparse.ArgumentParser();p.add_argument('--repo',required=True,type=pathlib.Path);p.add_argument('--historical',type=pathlib.Path,default=pathlib.Path(__file__).parent/'historical_outputs');p.add_argument('--out',required=True,type=pathlib.Path);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
 rp=a.repo/'audit/P02';remote=load(rp/'candidate_items.jsonl');local=load(a.historical/'candidate_items.jsonl');schema=json.load((rp/'candidate_schema.json').open(encoding='utf8'))
 out,receipt=enrich(remote,local,schema['defaults']);assert receipt['original_schema_records']==693;assert receipt['protected_individual_records']==158
 target=a.out/'candidate_items_enriched.jsonl';target.write_text(''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in out),encoding='utf8');receipt['sha256']=hashlib.sha256(target.read_bytes()).hexdigest();(a.out/'enrichment_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
if __name__=='__main__':main()
