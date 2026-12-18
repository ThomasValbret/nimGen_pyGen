"""Targeted G1R multi-key whole-representation handoff; not production code."""
import argparse, copy, hashlib, importlib.util, json, pathlib

def main():
 p=argparse.ArgumentParser(); p.add_argument('--historical',type=pathlib.Path,required=True); p.add_argument('--out',type=pathlib.Path,required=True); a=p.parse_args()
 if a.out.exists(): raise FileExistsError(a.out)
 raw=a.historical.read_bytes()
 if hashlib.sha256(raw).hexdigest()!='5ce2e9cccad45d222595db1972543bc37e51d9e9041763052c2c705bcf9fb87c': raise ValueError('historical script hash')
 spec=importlib.util.spec_from_file_location('old',a.historical); old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
 checks=[]
 def check(name,condition,detail=None): checks.append(dict(name=name,pass_=bool(condition),detail=detail))
 def active(s):
  now=old.tick(s['now']['tick']);return {b['authority_key']:b for b in s['authority_bindings'] if old.tick(b['valid_from_tick'])<=now<old.tick(b['valid_until_tick'])}
 def owners_valid(s):
  bindings=active(s)
  return all(e['authority_key'] in bindings and bindings[e['authority_key']]['owner_uid']==e['owner_uid'] for e in s['pending_events'] if e['state']=='planned')
 def whole_transfer(s, owner, at, expected):
  old.validate(s)
  if at!=s['now'] or at['phase']!='commit':raise ValueError('explicit commit stamp required')
  if not isinstance(owner,str) or not owner or owner==s['representation_uid']:raise ValueError('new owner')
  bindings=active(s); keys=s['authority_keys']
  if len(set(keys))!=len(keys) or set(expected)!=set(keys):raise ValueError('exact key set')
  if not owners_valid(s):raise ValueError('inconsistent pending event owner')
  if any(b['owner_uid']!=s['representation_uid'] for b in bindings.values()):raise ValueError('mixed-owner snapshot: instance partition required')
  if any(b['version']!=expected[k] or old.tick(b['valid_from_tick'])>=old.tick(at['tick']) for k,b in bindings.items()):raise ValueError('stale or empty interval')
  out=copy.deepcopy(s); moved=active(out); t=at['tick']
  for k in sorted(moved):
   b=moved[k]; end=b['valid_until_tick']; b['valid_until_tick']=t
   out['authority_bindings'].append(dict(b,owner_uid=owner,valid_from_tick=t,valid_until_tick=end,version=str(int(expected[k])+1)))
  for e in out['pending_events']:
   if e['state']=='planned' and e['authority_key'] in moved:e['owner_uid']=owner
  out['representation_uid']=owner
  old.validate(out)
  if not owners_valid(out):raise ValueError('postcondition')
  return out
 s=old.state(); second='fixture-other-ledger';s['authority_keys'].append(second)
 s['authority_bindings'].append(dict(s['authority_bindings'][0],authority_key=second,version='2'))
 s['state_ports'].append(dict(s['state_ports'][0],schema_uid='fixture-other-stock',authority_key=second,value='7'))
 s['pending_events'].append(dict(s['pending_events'][0],event_uid='fixture-other-due',occurrence_uid='fixture-other-occ',authority_key=second,read_versions=[{'key':second,'version':'2'}]))
 old.validate(s); expected={'fixture-ledger':'1',second:'2'};before=old.canon(s); target='fixture-micro'
 legacy=old.transfer(s,target,'10','1');check('legacy accepts invalid two-key owner mismatch',not owners_valid(legacy),{'bindings':active(legacy),'events':legacy['pending_events']})
 q=whole_transfer(s,target,s['now'],expected)
 check('input unchanged',old.canon(s)==before)
 check('two active owners transferred',set(active(q))==set(expected) and all(b['owner_uid']==target for b in active(q).values()))
 check('exact commitments and quantities',all(q[k]==s[k] for k in ['state_ports','residuals','anchored_uids','commit_ids','hazards','ledger_head']))
 check('events only change owner',all({k:v for k,v in x.items() if k!='owner_uid'}=={k:v for k,v in y.items() if k!='owner_uid'} for x,y in zip(s['pending_events'],q['pending_events'])) and owners_valid(q))
 check('original bounds retained',all(active(q)[k]['valid_until_tick']==active(s)[k]['valid_until_tick'] for k in expected))
 check('versions per key',all(active(q)[k]['version']==str(int(v)+1) for k,v in expected.items()))
 r=copy.deepcopy(s);r['authority_bindings'].reverse();r['authority_keys'].reverse();qr=whole_transfer(r,target,r['now'],expected)
 def normalized(x):
  x=copy.deepcopy(x);x['authority_keys'].sort();x['authority_bindings'].sort(key=lambda b:(b['authority_key'],int(b['valid_from_tick'])));return old.canon(x)
 check('permutation normalized state equality',normalized(q)==normalized(qr))
 def rejected(name,st,stamp,versions):
  b=old.canon(st)
  try:whole_transfer(st,target,stamp,versions)
  except (ValueError,TypeError,KeyError):check(name,old.canon(st)==b)
  else:check(name,False,'accepted')
 rejected('missing key',s,s['now'],{'fixture-ledger':'1'})
 rejected('stale second key',s,s['now'],dict(expected,**{second:'1'}))
 rejected('wrong microstep',s,dict(s['now'],microstep='3'),expected)
 rejected('wrong phase',s,dict(s['now'],phase='notify'),expected)
 r=copy.deepcopy(s);r['now']['phase']='propose';rejected('proposal is not commit barrier',r,r['now'],expected)
 r=copy.deepcopy(s);r['authority_bindings'][1]['owner_uid']='other';r['pending_events'][1]['owner_uid']='other';rejected('mixed ownership blocked',r,r['now'],expected)
 r=copy.deepcopy(s);r['pending_events'][1]['owner_uid']='other';rejected('pending owner mismatch',r,r['now'],expected)
 receipt={'scope':'synthetic two-key whole-representation transfer only; no production or R2 proof','checks':checks,'passed':sum(c['pass_'] for c in checks),'total':len(checks),'before':s,'after':q}
 a.out.write_text(json.dumps(receipt,indent=2)+'\n');print(receipt['passed'],receipt['total']);assert receipt['passed']==receipt['total']
if __name__=='__main__':main()
