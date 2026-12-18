"""P04 pass2 bounded reference experiments. Standard library only."""
import argparse, csv, hashlib, json, pathlib, zipfile, re, copy, itertools, time, tracemalloc, platform, sys
from fractions import Fraction as F
ROOT=pathlib.Path(__file__).resolve().parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
blob=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def canon(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def write(n,x): (ROOT/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def rows(b):return [json.loads(s) for s in b.splitlines() if s.strip()]
checks=[]; trace=[]; measures=[]
def check(name,condition,detail=None):
 checks.append(dict(name=name,pass_=bool(condition),detail=detail))
def reject(name,fn):
 try:fn()
 except (ValueError,TypeError,KeyError):check(name,True)
 else:check(name,False,'mutation accepted')
def tick(v):
 if not isinstance(v,str) or not re.fullmatch(r'0|[1-9][0-9]*',v) or int(v)>2**63-1:raise ValueError('tick')
 return int(v)
def adapt(t,p,phase,scale=1):
 if type(p)!=int or p<0 or type(scale)!=int or scale<=0:raise ValueError('map')
 if phase not in ('snapshot','propose','resolve','commit','notify'):raise ValueError('phase')
 if type(t)!=int:raise ValueError('lossless legacy parser required')
 v=str(t*scale);tick(v)
 return dict(tick=v,microstep=str(p),phase=phase)
def validate(s):
 now=tick(s['now']['tick']); groups={}
 for b in s['authority_bindings']:
  start=tick(b['valid_from_tick']);end=tick(b['valid_until_tick'])
  if start>=end:raise ValueError('empty interval')
  groups.setdefault(b['authority_key'],[]).append((start,end,b['owner_uid']))
 for k,g in groups.items():
  g.sort()
  if any(a[1]>b[0] for a,b in zip(g,g[1:])):raise ValueError('overlap')
  if sum(a<=now<b for a,b,_ in g)!=1:raise ValueError('not exactly one active owner')
 if set(groups)!=set(s['authority_keys']):raise ValueError('unbound key')
 if len(set(s['anchored_uids']))!=len(s['anchored_uids']):raise ValueError('duplicate anchor')
 ids=[e['event_uid'] for e in s['pending_events']]
 if len(ids)!=len(set(ids)):raise ValueError('duplicate event')
 for e in s['pending_events']:
  if tick(e['due_tick'])<now:raise ValueError('past pending event')
 for h in s['hazards']:
  if F(h['threshold'])-F(h['integrated_hazard'])!=F(h['residual']) or F(h['residual'])<0:raise ValueError('hazard')
  if tick(h['last_tick'])>now:raise ValueError('future hazard')
  tick(h['active_age_ticks'])
 for r in s['residuals']:
  if F(r['amount'])<0:raise ValueError('negative residual')
 return s
def transfer(s,new_owner,at,expected_version):
 t=tick(at); out=copy.deepcopy(s)
 if t!=tick(s['now']['tick']):raise ValueError('must be at barrier')
 b=next((b for b in out['authority_bindings'] if tick(b['valid_from_tick'])<=t<tick(b['valid_until_tick'])),None)
 if b is None:raise ValueError('no active binding')
 if b['version']!=expected_version or t<=tick(b['valid_from_tick']):raise ValueError('stale or empty')
 old=b['owner_uid'];end=b['valid_until_tick'];b['valid_until_tick']=at
 out['authority_bindings'].append(dict(b,owner_uid=new_owner,valid_from_tick=at,valid_until_tick=end,version=str(int(expected_version)+1)))
 for e in out['pending_events']:
  if e['owner_uid']==old:e['owner_uid']=new_owner
 out['representation_uid']=new_owner
 return validate(out)
def advance(h,t,rate):
 q=copy.deepcopy(h);dt=tick(t)-tick(h['last_tick']);rate=F(rate)
 if dt<0 or rate<0:raise ValueError('time/rate')
 if not q['paused']:
  inc=rate*dt
  if inc>F(q['residual']):raise ValueError('crossing must be handled at root')
  q['integrated_hazard']=str(F(q['integrated_hazard'])+inc);q['residual']=str(F(q['residual'])-inc);q['active_age_ticks']=str(tick(q['active_age_ticks'])+dt)
 q['last_tick']=t
 return q
def state():
 a={'protocol_uid':'P03.v2.0-candidate','world_uid':'fixture-world','mechanism_uid':'fixture-risk','mechanism_revision':'1','subjects':[{'role_uid':'subject','entity_uid':'fixture-u'}],'occurrence_uid':'fixture-occ','usage_uid':'hazard','draw_index':'0','distribution_uid':'fixture-fixed-threshold','distribution_revision':'1','rejection_attempt':'0'}
 return {'world_uid':'fixture-world','protocol_uid':'P03R.v1','now':adapt(10,2,'commit'),'calendar_profile_uid':'fixture-physical-only','representation_uid':'fixture-cohort','resolution_policy_uid':'fixture-fixed','anchored_uids':['fixture-u'],'authority_keys':['fixture-ledger'],'state_ports':[{'schema_uid':'fixture-stock','instance_uid':'fixture-u','authority_key':'fixture-ledger','unit_uid':'units','version':'1','value':'12','status':'fact'}],'commit_ids':['fixture-fact'],'pending_events':[{'event_uid':'fixture-due','mechanism_uid':'fixture-risk','mechanism_revision':'1','occurrence_uid':'fixture-due-occ','due_tick':'40','created_at':adapt(0,0,'commit'),'parents':['fixture-fact'],'owner_uid':'fixture-cohort','authority_key':'fixture-ledger','read_versions':[{'key':'fixture-ledger','version':'1'}],'conflict_policy_uid':'fixture-one','kind':'settlement','payload':{'amount':'12'},'state':'planned'}],'hazards':[{'process_uid':'fixture-risk','occurrence_uid':'fixture-occ','threshold':'20','integrated_hazard':'10','residual':'10','numeric_profile_uid':'fixture-rational','last_tick':'10','rate_law_revision':'1','paused':False,'rng_address':a,'active_age_ticks':'10'}],'residuals':[{'key':'fixture-residual','unit_uid':'units','amount':'88'}],'ledger_head':'fixture-fact','authority_bindings':[{'authority_key':'fixture-ledger','owner_uid':'fixture-cohort','valid_from_tick':'0','valid_until_tick':str(2**63-1),'version':'1','source_uid':'fixture-source'}]}
def boundary():
 s=validate(state());before=canon(s);check('exact minute conversion',adapt(3,4,'commit',60000000)=={'tick':'180000000','microstep':'4','phase':'commit'});check('int64 >2^53 preserved',adapt(2**53+1,0,'snapshot')['tick']==str(2**53+1))
 for v in ['01','-1','1.0',str(2**63),1]:reject('invalid tick '+str(v),lambda:tick(v))
 reject('legacy float rejected',lambda:adapt(1.0,0,'commit'));reject('implicit phase rejected',lambda:adapt(1,0,'0'));reject('negative microstep rejected',lambda:adapt(1,-1,'commit'))
 q=transfer(s,'fixture-micro','10','1');check('input immutable',canon(s)==before);check('exact facts and amounts',all(q[k]==s[k] for k in ['state_ports','residuals','anchored_uids','commit_ids','hazards','ledger_head']));check('pending occurrence unchanged',all(q['pending_events'][0][k]==s['pending_events'][0][k] for k in s['pending_events'][0] if k!='owner_uid'))
 check('authority half-open',q['authority_bindings'][0]['valid_until_tick']==q['authority_bindings'][1]['valid_from_tick']=='10')
 reject('stale version rejected',lambda:transfer(s,'other','10','0'));reject('off barrier rejected',lambda:transfer(s,'other','11','1'))
 m=copy.deepcopy(q);m['authority_bindings'][0]['valid_until_tick']='11';reject('overlap mutant',lambda:validate(m))
 m=copy.deepcopy(q);m['authority_bindings'][-1]['valid_until_tick']=None;reject('null expiry violates G1R schema',lambda:validate(m))
 m=copy.deepcopy(q);m['now']['tick']=str(2**63-1);reject('expired binding fails closed',lambda:validate(m))
 check('finite interval end preserved',q['authority_bindings'][-1]['valid_until_tick']==s['authority_bindings'][0]['valid_until_tick'])
 m=copy.deepcopy(q);m['pending_events']*=2;reject('duplicate pending mutant',lambda:validate(m))
 m=copy.deepcopy(q);m['hazards'][0]['residual']='20';reject('hazard reset inconsistent mutant',lambda:validate(m))
 h=q['hazards'][0];h=advance(h,'12','2');h['paused']=True;h=advance(h,'17','7');check('pause preserves active age',h['active_age_ticks']=='12' and h['residual']=='6');h['paused']=False;h=advance(h,'20','2');check('hazard crossing exact',h['residual']=='0' and h['active_age_ticks']=='15' and h['rng_address']==s['hazards'][0]['rng_address'])
 q['now']=adapt(20,0,'commit');q['hazards'][0]=h;validate(q);q2=json.loads(canon(q));check('snapshot roundtrip',canon(q2)==canon(q));r=transfer(q2,'fixture-cohort','20','2');check('return transfer keeps hazard and pending',r['hazards']==q['hazards'] and r['pending_events'][0]['due_tick']=='40')
 def passive(st,view):return sha(canon([st['world_uid'],view,st['ledger_head']]))
 def future(st):return canon({'pending':st['pending_events'],'hazards':st['hazards'],'ledger':st['ledger_head']})
 for v in itertools.permutations(['map','character','account','second-client']):
  x=json.loads(canon(r)); responses=[passive(x,w) for w in v]; check('passive '+','.join(v),canon(x)==canon(r) and future(x)==future(r));trace.append({'queries':v,'future_sha256':sha(future(x)),'responses':responses})
 # active observation explicitly writes a new belief/event, not canonical fact.
 a=copy.deepcopy(r);a['state_ports'].append({'schema_uid':'fixture-belief','instance_uid':'fixture-u','authority_key':'fixture-ledger','unit_uid':'boolean','version':'2','value':True,'status':'belief'});a['commit_ids'].append('fixture-active-observation');check('active observation distinguishable',canon(a)!=canon(r) and a['state_ports'][0]==r['state_ports'][0]);write('evidence/boundary_trace.json',{'initial':s,'promoted':q,'returned':r,'active':a,'passive':trace})
def lump():
 # Discrete Markov chains: states A0,A1,B0,B1; exact partition by A/B under base law,
 # altered intervention hits A0 only. Fractions avoid tolerance. Test distinct initial microstates.
 P=[[F(6,10),F(2,10),F(1,10),F(1,10)],[F(1,10),F(7,10),F(1,10),F(1,10)],[F(1,10),F(2,10),F(5,10),F(2,10)],[F(2,10),F(1,10),F(1,10),F(6,10)]]
 Q=copy.deepcopy(P);Q[0][0]-=F(1,20);Q[0][2]+=F(1,20)
 block=lambda row:[sum(row[:2]),sum(row[2:])]
 check('base strong lumpability',block(P[0])==block(P[1]) and block(P[2])==block(P[3]));check('targeted action breaks lumpability',block(Q[0])!=block(Q[1]))
 def evo(v,M,n):
  for _ in range(n):v=[sum(v[i]*M[i][j] for i in range(len(v))) for j in range(len(v))]
  return v
 C=[block(P[0]),block(P[2])];results=[]
 for n in (1,5,20,100):
  for i in (0,1):
   v=[F(int(i==j)) for j in range(4)];ref=block(evo(v,P,n));co=evo([F(1),F(0)],C,n);inter=block(evo(v,Q,n));check(f'base commutation {i}/{n}',ref==co);results.append({'micro_initial':i,'steps':n,'base_B':str(ref[1]),'intervention_B':str(inter[1]),'delta_B':float(inter[1]-ref[1]),'base_exact':ref==co})
 write('evidence/lumpability.json',{'base':[[str(x) for x in r] for r in P],'intervention':[[str(x) for x in r] for r in Q],'results':results,'scope':'finite DTMC fixture only; no R2 budget'})
def lr(weights,total):
 x=[F(w)*total/sum(weights) for w in weights];a=[int(w) for w in x]
 for i in sorted(range(len(x)),key=lambda i:(-(x[i]-a[i]),i))[:total-sum(a)]:a[i]+=1
 return a
def integer_2col(x,rt,ct):
 a=[min(r,max(0,int(v[0]))) for r,v in zip(rt,x)];delta=ct[0]-sum(a)
 while delta:
  eligible=[i for i in range(len(a)) if (a[i]<rt[i] if delta>0 else a[i]>0)]
  if not eligible:raise ValueError('infeasible')
  i=max(eligible,key=lambda i:((x[i][0]-a[i])*(1 if delta>0 else -1),-i));a[i]+=1 if delta>0 else -1;delta+=-1 if delta>0 else 1
 return [[a[i],rt[i]-a[i]] for i in range(len(a))]
def fit(source,rt,ct,method):
 n=sum(rt)
 if sum(ct)!=n:raise ValueError('incompatible controls')
 if method=='source_joint_proxy':
  flat=lr([v for row in source for v in row],n);return [flat[i:i+2] for i in range(0,len(flat),2)]
 if method=='independent':return integer_2col([[F(r*c,n) for c in ct] for r in rt],rt,ct)
 x=[[float(v) for v in row] for row in source]
 for _ in range(1000):
  for i,r in enumerate(rt):
   sm=sum(x[i]);
   if sm==0 and r:raise ValueError('structural zero')
   x[i]=[v*r/sm if sm else 0 for v in x[i]]
  for j,c in enumerate(ct):
   sm=sum(row[j] for row in x)
   if sm==0 and c:raise ValueError('structural zero')
   for row in x:row[j]=row[j]*c/sm if sm else 0
  if max(abs(sum(row)-r) for row,r in zip(x,rt))<1e-8:break
 else:raise ValueError('nonconvergence')
 return integer_2col(x,rt,ct)
def initialization():
 d={}
 for r in csv.DictReader(open(ROOT/'data/insee_pop_t4.csv')):d.setdefault(r['geo'],[]).append([int(r['hommes']),int(r['femmes'])])
 out=[];raw=[]; totals={}
 for geo,t in d.items():totals[geo]=[sum(x[j] for x in t) for j in range(2)]
 reject('infeasible controls',lambda:fit(d['DEP-75'],[1]*7,[8,1],'independent'))
 for src,tgt in itertools.permutations(d,2):
  t=d[tgt];rt=list(map(sum,t));ct=totals[tgt];n=sum(rt)
  for method in ('source_joint_proxy','independent','IPF'):
   tracemalloc.start();st=time.process_time_ns();a=fit(d[src],rt,ct,method);cpu=time.process_time_ns()-st;peak=tracemalloc.get_traced_memory()[1];tracemalloc.stop()
   rl=sum(abs(sum(row)-r) for row,r in zip(a,rt));cl=sum(abs(sum(row[j] for row in a)-ct[j]) for j in range(2));tv=sum(abs(v-w) for row,ref in zip(a,t) for v,w in zip(row,ref))/(2*n)
   check(f'population exact {src}/{tgt}/{method}',sum(map(sum,a))==n and min(v for row in a for v in row)>=0)
   if method!='source_joint_proxy':check(f'margins exact {src}/{tgt}/{method}',rl==cl==0)
   # Fictional intervention: 1/10 of 80+ female cell, no empirical causal claim.
   out.append(dict(source=src,target=tgt,method=method,N=n,TV=tv,row_L1=rl,col_L1=cl,age80_f_error=a[-1][1]-t[-1][1],fictional_effect_error=(a[-1][1]-t[-1][1])/10,cpu_ns=cpu,peak_traced_bytes=peak));raw.append(dict(source=src,target=tgt,method=method,predicted=a,heldout=t,age_margins=rt,sex_margins=ct))
 with open(ROOT/'benchmark_P04.csv','w') as f:w=csv.DictWriter(f,fieldnames=out[0]);w.writeheader();w.writerows(out)
 write('evidence/initialization_raw.json',{'totals_from_cells':totals,'published_totals':{'COM-69381':[13801,14916],'COM-69383':[47843,52836],'DEP-75':[988338,1115440]},'cases':raw,'metrics':out})
def inputs(zip_path):
 z=zipfile.ZipFile(zip_path);p='LH_P04_inputs/';m=json.loads(z.read(p+'input_manifest.json'));bad=[]
 for f in m['files']:
  b=z.read(p+f['path']);
  if sha(b)!=f['sha256'] or len(b)!=f['bytes']:bad.append(f['path'])
 check('input_manifest',not bad,bad);check('archive CRC',z.testzip() is None)
 gp=p+'G2_snapshot/audit/P02/v2/';items=rows(z.read(gp+'candidate_items.jsonl'));mech=rows(z.read(gp+'mechanism_contracts_candidates.jsonl'));ids={x['uid']:x for x in items};mi={x['uid']:x for x in mech};check('G2 counts and unique IDs',len(ids)==len(items)==3632 and len(mi)==len(mech)==234);allids=set(ids)|set(mi)
 report=(ROOT/'analysis_pass1.md').read_bytes();check('pass1 preserved exact',sha(report)=='274411bd342c632522c170233896892fd66cbb73a3bf50016239ecc6fef7e043');rids=sorted(set(re.findall(rb'p02:[0-9a-f]{16}',report)));missing=[i.decode() for i in rids if i.decode() not in allids];check('pass1 UIDs resolve',not missing,missing)
 selected=[{'uid':i.decode(),'item':ids.get(i.decode()),'mechanism':mi.get(i.decode())} for i in rids];write('evidence/pass1_uid_crosswalk.json',selected)
 expected={'candidate_items.jsonl':'4ef6cdd07b46ee3219f7f72a5d8f391e43eb8b25','mechanism_contracts_candidates.jsonl':'79c75b6cc07291c76fc6b9d29b8335f6a80baf51','historical_schema_fields.json':'c05077e7df1adc4ba37cae35691f63f83305afde','producer_role_rules.json':'1ee9a213002235945ae2033adea859b855a74e5c','item_contracts/commun.jsonl':'b9ff8b5713c49e099af29b730c7bf54c0a7edf37','item_contracts/espece.jsonl':'e3d77b737f30f38da969ed7c0fb5c43947df860a','item_contracts/foyer_equipage.jsonl':'e8f272a9b85d41f51fc329fe4445a58cd9430046','item_contracts/individu.jsonl':'f7763652f2d6dba4f7841e5a0d40f8e7a239b077','item_contracts/polity_colonie.jsonl':'5f61f8199df278206aa1a21ffeae087a97632b1e','item_contracts/unscoped.jsonl':'fc9eb35a66ab5933c3f02986827b5a5882e6c4ef','item_contracts/village_ilot.jsonl':'feba8e36096da2e8a09df67c854cceb1676f6bba','item_contracts/ville.jsonl':'1ae635aaa393920bc01f14e8e48aa56fe2b5eb4c'}
 for f,h in expected.items():check('Git blob '+f,blob(z.read(gp+f))==h)
 write('evidence/input_receipt.json',{'manifest_entries':len(m['files']),'bad':bad,'input_zip_sha256':sha(pathlib.Path(zip_path).read_bytes()),'pass1_sha256':sha(report),'UIDs_in_report':len(rids),'missing_uids':missing,'expected_git_blobs':expected})
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--inputs',required=True);args=a.parse_args();inputs(args.inputs);boundary();lump();initialization();write('refine_tests.json',checks);write('evidence/environment.json',{'python':sys.version,'platform':platform.platform(),'processor':platform.processor(),'preregistration_sha256':sha((ROOT/'preregistration.json').read_bytes())});print(json.dumps({'passed':sum(c['pass_'] for c in checks),'total':len(checks),'failed':[c for c in checks if not c['pass_']]},ensure_ascii=False));sys.exit(0 if all(c['pass_'] for c in checks) else 1)
