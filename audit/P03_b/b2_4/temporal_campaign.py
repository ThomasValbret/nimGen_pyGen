"""P03-b2.4: inspect pinned G2 source ports; execute historical kernels on supplied synthetic inputs."""
import collections, csv, hashlib, importlib.util, json, math, pathlib, sys
from fractions import Fraction as F

root=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True)
def J(p):return json.loads((root/p).read_text())
def JL(p):return [json.loads(x) for x in (root/p).read_text().splitlines() if x]
def write(p,obj): (out/p).write_text(json.dumps(obj,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
g2='audit/P02/v2/'
paths=[g2+'candidate_items.jsonl',g2+'dependency_edges.csv',g2+'scc_plan.json','data/catalogue/individual_compilation.json','data/catalogue/registre_individu_arbitre.json','data/catalogue/kernels_reference.py']
blobs={p:hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest() for p in paths for b in [(root/p).read_bytes()]}
items={x['uid']:x for x in JL(paths[0])}; edges=list(csv.DictReader((root/paths[1]).open())); C={x['id']:x for x in J(paths[3])['items']};R={x['id']:x for x in J(paths[4])['individual_items']}
proj=[e for e in edges if e['type']=='projection' and e['temporal']=='same_instant_candidate']; pair=lambda e:(e['from_uid'],e['to_uid']); pset=set(map(pair,proj)); prior=set(map(pair,[e for e in edges if e['type'] in ('transition_read','previous_state')]))
compiled=[e for e in edges if e['type']=='compiled_port_read' and e['temporal']=='projection']; rows=[]
for e in compiled:
 a,b=(items[e[k]]['label'] for k in ('from_uid','to_uid')); c=C[b]; r=R[b]; key=e['source']; p=c['input_ports'][key]; explicit=pair(e) in pset
 assert a in p['source_ids'] and c['authority']==r['selected_authority'] and p['stage']=='projection'
 if c['authority']=='vue' and explicit and a in r['view_parents']:role='SAME_INSTANT_VIEW_INPUT'; binding='DECLARED_VIEW_NOT_CAUSALLY_VALIDATED'
 elif c['authority']=='canonique' and not explicit:
  if key=='previous' and a==b and r['previous_self']: role='PRIOR_STATE';binding='DOCUMENTED_TEMPORAL_ROLE'
  elif key=='dt' and a=='extension.temps_physique':role='INTERVAL_DURATION';binding='DOCUMENTED_TEMPORAL_ROLE'
  elif key=='rate' and a=='extension.parametres_forme[forme,sortie,contexte]':role='VERSIONED_PARAMETER_RATE';binding='PARAMETER_VALUE_UNBOUND'
  elif key=='rate' and c['kernel_id']=='flow_integral' and a=='individu.absorption_toxique[agent]':role='INTERVAL_PHYSICAL_RATE';binding='CONSTANT_SEGMENT_CONTRACT'
  elif key in ('target','semantic_source_bundle') and a in r['transition_parents'] and 'UNRESOLVED' in p['binding']:role='TRANSITION_ADAPTER_INPUT';binding='ADAPTER_LAW_AND_SAMPLING_OPEN'
  else:role='OPEN';binding='OPEN'
 else:role='OPEN';binding='OPEN'
 rows.append({'from_uid':e['from_uid'],'to_uid':e['to_uid'],'port':key,'source_id':a,'target_id':b,'original_edge_type':e['type'],'original_temporal':e['temporal'],'declared_prior_pair':pair(e) in prior,'explicit_projection_pair':explicit,'authority':c['authority'],'source_form':c['source_form'],'kernel_id':c.get('kernel_id'),'compiled_status':c['compile_status'],'port_binding':p['binding'],'temporal_role':role,'binding_status':binding,'runtime_validated':False,'causal_validated':False,'recommendation_status':'R_OR_A_NOT_RATIFIED'})
rows.sort(key=lambda x:(x['from_uid'],x['to_uid'],x['port']))
(out/'temporal_overlay.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n' for x in rows))
queue=[x for x in rows if not x['explicit_projection_pair']]; assert len(rows)==335 and len(queue)==271 and len({(x['from_uid'],x['to_uid'],x['port']) for x in rows})==335
# Tarjan on the documentary graph; the overlay does not delete dependencies.
import networkx as nx
def graph_receipt(es):
 g=nx.DiGraph();g.add_nodes_from(items);g.add_edges_from(es)
 return {'nodes':g.number_of_nodes(),'unique_edges':g.number_of_edges(),'nontrivial_scc_sizes':sorted(len(x) for x in nx.strongly_connected_components(g) if len(x)>1),'self_loops':nx.number_of_selfloops(g),'dag':nx.is_directed_acyclic_graph(g)}
qualified=[(x['from_uid'],x['to_uid']) for x in rows if x['temporal_role']=='SAME_INSTANT_VIEW_INPUT']
audit={'source_blobs':blobs,'rows':len(rows),'queue_rows':len(queue),'queue_target_count':len({x['to_uid'] for x in queue}),'all_compiled_roles':dict(collections.Counter(x['temporal_role'] for x in rows)),'queue_roles':dict(collections.Counter(x['temporal_role'] for x in queue)),'queue_compile_status':dict(collections.Counter(x['compiled_status'] for x in queue)),'queue_binding_status':dict(collections.Counter(x['binding_status'] for x in queue)),'prior_pair_count':sum(x['declared_prior_pair'] for x in queue),'qualified_graph':graph_receipt(list(map(pair,proj))+qualified),'original_union_graph':graph_receipt(list(map(pair,proj))+list(map(pair,compiled))),'scope':'Documentary overlay only. No causal law, sampling instant, authority instance or runtime port binding inferred for unresolved adapters. All original rows retained.'}
write('temporal_audit_receipt.json',audit)
# Use the actual historical kernel file, not a surrogate model.
spec=importlib.util.spec_from_file_location('reference_kernels',root/paths[5]);K=importlib.util.module_from_spec(spec);spec.loader.exec_module(K)
checks=[]; data={}
def ck(name,ok,detail=None):checks.append({'name':name,'pass':bool(ok),'detail':detail})
def reject(name,fn,code):
 try:fn();ck(name,False,'unexpected success')
 except K.KernelError as e:ck(name,e.code==code,e.code)
blocked=sorted({x['target_id'] for x in queue if x['compiled_status']!='EXECUTABLE_CONTRACT'})
for b in blocked:reject('C08_blocked:'+b,lambda b=b:K.execute_item(C[b],{}),'ITEM_BLOCKED')
# Projection exact typed records; all fixture entities synthetic.
absorb=C['individu.absorption_toxique[agent]']; integ=C['individu.exposition_toxique_cumulee[agent]']
ctx={'person':'fixture:p1','substance':'fixture:s','unit':'fixture:mg/h'}
def rec(i,person,qty,unit='fixture:mg/h',substance='fixture:s',role='absorption_in'):return {'id':i,'person':person,'substance':substance,'flow_role':role,'unit':unit,'quantity':qty}
records=[rec('r1','fixture:p1','1/3'),rec('r2','fixture:p1','1/6'),rec('r3','fixture:p2','99'),rec('r4','fixture:p1','99',substance='fixture:other'),rec('r5','fixture:p1','99',role='other')]
rate=F(K.execute_item(absorb,{'records':records,'context':ctx}));ck('C09_projection',rate==F(1,2),str(rate));ck('C09_permute',F(K.execute_item(absorb,{'records':list(reversed(records)),'context':ctx}))==rate)
reject('C09_duplicate',lambda:K.execute_item(absorb,{'records':records+[records[0]],'context':ctx}),'DUPLICATE_ID');reject('C09_wrong_unit',lambda:K.execute_item(absorb,{'records':[rec('r','fixture:p1','1','fixture:g/h')],'context':ctx}),'UNIT_MISMATCH')
def step(previous,rate,dt):return F(K.execute_item(integ,{'previous':str(previous),'rate':str(rate),'dt':str(dt)}))
vals=[]
for n in (1,2,7,24):
 x=F(3,2)
 for _ in range(n):x=step(x,rate,F(12,n))
 vals.append({'partitions':n,'result':str(x)});ck('C09_constant_'+str(n),x==F(15,2),str(x))
segments=[(F(2),F(1,3)),(F(3),F(5,2)),(F(7),F(0))];expected=F(3,2)+sum(dt*r for dt,r in segments);y=F(3,2)
for dt,r in segments:y=step(y,r,dt)
ck('C09_piecewise',y==expected,str(y));z=F(3,2)
for dt,r in segments:
 for _ in range(7):z=step(z,r,dt/7)
ck('C09_piecewise_split',z==expected,str(z));ck('C09_zero_dt',step(y,rate,0)==y)
reject('C09_missing_rate',lambda:K.execute_item(integ,{'previous':'1','dt':'2'}),'MISSING_INPUT');reject('C09_negative_dt',lambda:K.execute_item(integ,{'previous':'1','dt':'-2','rate':'1'}),'DOMAIN');reject('C09_float',lambda:K.execute_item(integ,{'previous':1.0,'dt':'2','rate':'1'}),'INEXACT_NUMBER');reject('C09_sampling_override',lambda:K.execute_item(integ,{'previous':'1','dt':'2','rate':'1'},{'sampling_contract':'unknown'}),'INTRINSIC_OVERRIDE');reject('C09_sampling_invalid_kernel',lambda:K.run_kernel('flow_integral',{'previous':'1','dt':'2','rate':'1'},{'sampling_contract':'unknown'}),'UNDEFINED_INTEGRATION')
data['C09']={'item':integ['id'],'projection_item':absorb['id'],'rate':str(rate),'constant_partitions':vals,'piecewise_expected':str(expected),'piecewise_result':str(y),'piecewise_split_result':str(z),'units':'synthetic mg, h, mg/h supplied by fixture; kernel integration itself only validates numeric values, not dimensional compatibility'}
# These are kernel experiments ONLY, never blocked item execution.
relax=[]
for kernel,params in [('bounded_relaxation',{'low':'0','high':'1'}),('positive_relaxation',{})]:
 for n in (1,2,4,8,16,32):
  x=F(1,5);target=F(4,5);k=F(3,2);dt=F(2,n)
  for _ in range(n):x=F(K.run_kernel(kernel,{'previous':str(x),'target':str(target),'rate':str(k),'dt':str(dt)},params))
  exact=target+(F(1,5)-target)/(1+k*dt)**n;continuous=float(target)+(float(F(1,5)-target))*math.exp(-3)
  ck('C10_recurrence:'+kernel+':'+str(n),x==exact,str(x));relax.append({'kernel':kernel,'partitions':n,'result':str(x),'continuous_reference':continuous,'absolute_error':abs(float(x)-continuous)})
 ck('C10_zero_dt:'+kernel,F(K.run_kernel(kernel,{'previous':'1/5','target':'4/5','rate':'3/2','dt':'0'},params))==F(1,5))
 reject('C10_missing_target:'+kernel,lambda:K.run_kernel(kernel,{'previous':'1/5','rate':'3/2','dt':'1'},params),'MISSING_INPUT')
 reject('C10_domain:'+kernel,lambda:K.run_kernel(kernel,{'previous':'-1','target':'4/5','rate':'3/2','dt':'1'},params),'DOMAIN')
for kernel in ('bounded_relaxation','positive_relaxation'):
 a=[x for x in relax if x['kernel']==kernel];ck('C10_noninvariance:'+kernel,a[0]['result']!=a[-1]['result'] and a[-1]['absolute_error']<a[0]['absolute_error'])
data['C10']=relax
receipt={'version':'P03-b2.4','python':sys.version,'blocked_targets':blocked,'checks':checks,'passed':sum(x['pass'] for x in checks),'count':len(checks),'results':data,'scope':'Local actual reference kernel execution with synthetic supplied ports. No blocked target/parameter adapter synthesized; no empirical validation. No new production tolerances.'};write('kernel_receipt.json',receipt)
print(json.dumps({'audit':audit,'kernel_checks':receipt['count'],'passed':receipt['passed'],'failures':[x for x in checks if not x['pass']],'C09':data['C09'],'C10':[(x['kernel'],x['partitions'],x['absolute_error']) for x in relax]},ensure_ascii=False,indent=2));sys.exit(0 if receipt['passed']==receipt['count'] else 1)
