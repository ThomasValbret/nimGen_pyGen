#!/usr/bin/env python3
"""P02 historical-source compilation, stdlib only. No semantic merge or final selection.
Run: python compile_historical.py --sources /mnt/data --out ./historical_outputs
The full P00 crosswalk/variant graph is compiled separately on the P02 branch.
"""
import argparse, csv, json, zipfile, hashlib, collections, pathlib, re, platform, sys
P=argparse.ArgumentParser(); P.add_argument('--sources',required=True,type=pathlib.Path); P.add_argument('--out',required=True,type=pathlib.Path); A=P.parse_args(); A.out.mkdir(parents=True,exist_ok=True)
EXPECTED={'catalogue_variables_communes.csv':'d9c1f50fb0fedb582ab9b7732ad5b77a18d13faf020afa7a4fe10f4490203127','catalogue_variables_micro.csv':'49db21fc15936393d64d53a58cec6b7a609031283957927b87500a6404260aa0','catalogue_variables_collectives.csv':'cc04611f388937acc474138d040a2912800c1767cafdc4d5a9c12084e487dd61','table_passage_693.csv':'21ccac532702fd2338b513ecb2a9a17a957839fc0e5117b28b148f28cc9106e9','inventaire_interactions_sources.csv':'e42a4654c6a7787539f516c2573256d3d901958e9531997cc8e631cf2515e165','registre_individu_partie_1.json':'7998375f8a19b76baf3014f52a2039cfe5f66ad5d951fa359315341570a160f7','registre_individu_partie_2.json':'136fdd5c7d95d85f37aa9564f5b689687d26ac58fb7ace9fac379d682f827359','atelier_relations_2026-12-13.zip':'bc016aadd43b804a16279e07d6e9eec05595233ee10a828c8826365f3caab4ad'}
def get(name):
 p=A.sources/name
 if not p.exists(): p=next(A.sources.glob('*&name='+name))
 b=p.read_bytes(); assert hashlib.sha256(b).hexdigest()==EXPECTED[name],name; return b
def rows(name):return list(csv.DictReader(get(name).decode('utf-8-sig').splitlines(keepends=True)))
def writej(name,o): (A.out/name).write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def writel(name,o): (A.out/name).write_text(''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in o),encoding='utf8')
def writec(name,o):
 with (A.out/name).open('w',encoding='utf8',newline='') as f:
  if o:
   w=csv.DictWriter(f,fieldnames=list(o[0]),lineterminator='\n');w.writeheader();w.writerows(o)
import io
z=zipfile.ZipFile(io.BytesIO(get('atelier_relations_2026-12-13.zip')));assert z.testzip() is None
blobhash={};blobexpected={'registre_individu_arbitre.json':'df623267fe45c1cee789dc5ea74a1651d71e5244','individual_compilation.json':'03ec762b88035b4754e19d5c556bdcdca3fec049','dependency_audit.json':'2f24f65ecd4ea604b417b522932a830a0686d245','kernel_contracts.json':'28a07b0622d99e7a77ecd09e55d2aca20c71287c','external_schema_index.json':'78abaf3aeb13037d67b552b01921216fe699fb0c'}
def zj(name):
 b=z.read('atelier_relations/data/catalogue/'+name);h=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();assert h==blobexpected[name],name;blobhash[name]={'git_blob_sha1':h,'sha256':hashlib.sha256(b).hexdigest()};return json.loads(b)
reg=zj('registre_individu_arbitre.json');comp=zj('individual_compilation.json');audit=zj('dependency_audit.json');kern=zj('kernel_contracts.json');idx=zj('external_schema_index.json')
p1,p2=(json.loads(get('registre_individu_partie_'+str(i)+'.json')) for i in (1,2));assert all(p1[k]==p2[k] for k in p1 if k not in ('individual_items','multipart_manifest'));assert [{**p1['individual_items_defaults'],**r} for r in p1['individual_items']+p2['individual_items']]==reg['individual_items'];assert len(reg['individual_items'])==158
source=rows('table_passage_693.csv');cat=sum([rows('catalogue_variables_'+s+'.csv') for s in ('communes','micro','collectives')],[]);inter=rows('inventaire_interactions_sources.csv');byid={r['id']:r for r in cat};assert len(byid)==len(cat)==len(source)==693;assert {r['source_variable_id'] for r in source}==set(byid)=={r['id'] for r in idx['schemas']};assert len(inter)==197 and len({r['source_item_id'] for r in inter})==197
for r in source:
 c=byid[r['source_variable_id']];assert all(c[a]==r[b] for a,b in [('layer','layer'),('authority','authority'),('interaction','mechanisms_declared'),('family','family')])
ind={r['id']:r for r in reg['individual_items']};comm={r['id']:r for r in reg['common_schema_interfaces']};compiled={r['id']:r for r in comp['items']};assert set(ind)==set(compiled)=={r['id'] for r in cat if r['layer']=='individu'}
L=['individu','foyer_equipage','village_ilot','ville','polity_colonie','espece'];items={};cross={};exact={};edges=[];edgeset=set();gaps=[]
def U(s):
 h=14695981039346656037
 for c in s.encode('utf-8'):h=((h^c)*1099511628211)&0xffffffffffffffff
 return 'p02:'+format(h,'016x')
def add(s,kind,label,layer,authority,domain,record,status,source,owner=None,tests=None,extra=None):
 u=U(s);assert u not in items;items[u]={'uid':u,'source_id':s,'kind':kind,'label':label,'layer':layer,'scope':'transversal, une seule autorité par instance' if layer=='commun' else layer,'authority_candidate':authority,'owner':owner,'domain':domain,'unit_status':'domaine source, unité opérationnelle à lier' if domain else 'A','status':status,'source':source,'baseline_detail':record,'selection_final':False,'tests':tests or ['type_unite_perimetre','autorite_unique','ablation_ou_intervention'],**(extra or {})};return u
def cw(s,u,kind,loc,status):
 assert s not in cross;cross[s]={'source_item_id':s,'candidate_uid':u,'kind':kind,'source_locator':loc,'mapping_status':status}
def e(a,b,t,tm,src,proof):
 key=(a,b,t,tm,src)
 if key not in edgeset:edgeset.add(key);edges.append(dict(from_uid=a,to_uid=b,type=t,temporal=tm,source=src,proof=proof,causal_validated=False))
for r in source:
 id=r['source_variable_id'];c=byid[id];b=ind.get(id);a=(b or {}).get('selected_authority',c['authority']);s=r['source_item_id'];u=add(s,'schema_variable',id,c['layer'],a,(b or {}).get('selected_domain',c['domain']),b or comm.get(id),'BASELINE_D02_PROTECTED_CANDIDATE' if b else ('R_DERIVED_NONSTOCK_PENDING_PRODUCER' if a=='vue' else 'A_RETAIN_PENDING_REVIEW'),'Notion 35a / split CSVs and table_passage_693.csv',tests=(b or {}).get('tests'),extra={'original_record':c,'original_authority':c['authority'],'historical_passage':r,'family':c['family'],'compile_contract':compiled.get(id),'player_entries':(b or {}).get('source_player_entry',c['player_entry']),'initialization':(b or {}).get('initialization',c['initialisation']),'justification':(b or {}).get('decision','Conserver la source; arbitrage de nécessité ouvert.'),'alternatives':['retain','specialize','compose','derive','alias_with_proof','defer_with_condition']});exact[id]=u;cw(s,u,'schema_variable','table_passage_693.csv','EXPLICIT_SOURCE_ID')
 if b:cw('git:registre_individu_arbitre:individual_items:'+id,u,'baseline_individual_record','registre_individu_arbitre.json','EXPLICIT_HISTORICAL_ID_JOIN');cw('git:compiled_record:'+id,u,'compiled_record','individual_compilation.json','EXPLICIT_REGISTRY_REFERENCE')
 if id in comm:cw('git:registre_individu_arbitre:common_schema_interfaces:'+id,u,'baseline_common_record','registre_individu_arbitre.json','EXPLICIT_HISTORICAL_ID_JOIN')
for key,kind in [('new_schema_interfaces','extension_schema'),('additional_interfaces','interface_schema'),('user_example_views','example_view'),('interface_interaction_contracts','interaction_contract')]:
 for b in reg[key]:
  id=b['id'];s='arbitrage:'+key+':'+id;u=add(s,kind,id,b.get('layer'),b.get('selected_authority',b.get('authority')),b.get('selected_domain',b.get('domain',b.get('code_domain'))),b,'BASELINE_DESIGN_SCOPE_RETAINED','registre_individu_arbitre.json#'+key,extra={'justification':b.get('decision',b.get('purpose','Contrat de conception; incidence non prouvée.'))});exact[id]=u;cw(s,u,kind,'registre_individu_arbitre.json#'+key,'EXPLICIT_SOURCE_ID')
mech={}
for r in inter:
 s=r['source_item_id'];u=add(s,'interaction_declaration',r['title'],None,None,None,r,'A_MECHANISM_CANDIDATE',r['source_url'],extra={'local_id':r['local_id'],'justification':'Déclaration documentaire; contrat R/W non établi.'});mech[(r['source'],r['local_id'])]=u;cw(s,u,'interaction_declaration','inventaire_interactions_sources.csv','SOURCE_SCOPED_ID_NO_MERGE')
for r in kern['kernels']:
 s='git:kernel_contracts:'+r['id'];u=add(s,'operator_contract',r['id'],'commun',None,None,r,'R_OPERATOR_RETAINED','kernel_contracts.json');cw(s,u,'operator_contract','kernel_contracts.json','SOURCE_RETAINED')
def resolve(id):
 if id not in exact:exact[id]=add('p02:unresolved_reference:'+id,'unresolved_port',id,None,None,None,None,'A_BLOCKED_REFERENCE','declared missing reference')
 return exact[id]
for r in source:
 u=exact[r['source_variable_id']]
 for t in r['mechanisms_declared'].split(';'):
  if re.fullmatch(r'M\d{2}',t):e(u,mech[('35a',t)],'participation','not_specified','table_passage_693.csv','documentary_only')
  elif t=='AUDIT':e(u,u,'audit_reference','noncausal','table_passage_693.csv','documentary_only')
for id in list(exact):
 o=items[exact[id]];b=o['baseline_detail'] or {}
 for k,t,tm in [('transition_parents','transition_read','prior_or_versioned_read_to_commit_candidate'),('view_parents','projection','same_instant_candidate'),('initialization_parents','initialization','initial_instance_binding'),('initialization_context_ids','initialization_context','initialization')]:
  for ref in b.get(k,[]):e(resolve(ref),o['uid'],t,tm,id,'declared_design_not_causal_proof')
 if b.get('previous_self'):e(o['uid'],o['uid'],'previous_state','previous_to_next',id,'declared_design')
for r in comp['items']:
 for name,p in r['input_ports'].items():
  for ref in p.get('source_ids',[]):e(resolve(ref),resolve(r['id']),'compiled_port_read',p.get('stage','unknown'),r['id']+':'+name,'compiled_from_supplied_ports')
for r in audit['compiled_input_dependency_edges']:e(resolve(r['dependency']),resolve(r['item']),'compiled_dependency','unspecified','dependency_audit.json','reference_only')
for r in reg['interface_interaction_contracts']:
 for id in r['inputs']:e(resolve(id),resolve(r['id']),'read','versioned_read_candidate',r['id'],'design_not_executed')
 for id in r['outputs']:e(resolve(r['id']),resolve(id),'write_proposal','commit_or_delayed_candidate',r['id'],'design_not_executed')
for r in reg['external_social_paths']:
 for a,b in zip(r['path'],r['path'][1:]):e(resolve(a),resolve(b),'design_path','unresolved',r['theme'],'design_chain_not_runtime_proof')
for r in comp['items']:
 if r['kernel_id'] and U('git:kernel_contracts:'+r['kernel_id']) in items:e(U('git:kernel_contracts:'+r['kernel_id']),resolve(r['id']),'operator_binding','noncausal','individual_compilation.json','compiled_operator')
assert all(x['from_uid'] in items and x['to_uid'] in items for x in edges);assert all(x['candidate_uid'] in items for x in cross.values());assert sum(x['type']=='participation' for x in edges)==5153;assert len({x['from_uid'] for x in edges if x['type']=='participation'})==689
# Verify complete baseline records, not just identifiers.
assert all(items[exact[id]]['baseline_detail']==r for id,r in ind.items());assert collections.Counter(r['selected_authority'] for r in ind.values())=={'canonique':60,'vue':93,'parametre':3,'instrument':2}
mechitems=[o for o in items.values() if o['kind'] in ('interaction_declaration','interaction_contract')];contracts=[];matrix=[]
for m in mechitems:
 u=m['uid'];p=[x['from_uid'] for x in edges if x['to_uid']==u and x['type']=='participation'];r=[x['from_uid'] for x in edges if x['to_uid']==u and x['type']=='read'];w=[x['to_uid'] for x in edges if x['from_uid']==u and x['type']=='write_proposal'];b=m['baseline_detail'];contracts.append({'uid':u,'label':m['label'],'source':m['source'],'owner':None,'reads':r,'writes':w,'participants':p,'trigger':None,'preconditions':None,'delay':b.get('propagation_delay'),'player_entries':b.get('player_entries',[]),'observable_events':b.get('observable_events',[]),'source_detail':b,'status':'R_W_DECLARED_NOT_EXECUTED' if m['kind']=='interaction_contract' else 'DOCUMENTARY_ONLY','selection_final':False})
 for l in L:
  sr=[id for id in r if items[id]['layer']==l];sw=[id for id in w if items[id]['layer']==l];sp=[id for id in p if items[id]['layer']==l];co=[id for id in p+r+w if items[id]['layer']=='commun'];un=[id for id in p+r+w if items[id]['layer'] not in L+['commun']];matrix.append({'mechanism_uid':u,'layer':l,'role':'R_W_DECLARED' if sr or sw else 'DOCUMENTARY_PARTICIPATION' if sp else 'POSSIBLE_COMMON_INTERFACE' if co else 'A_SCOPE_UNKNOWN','reads':';'.join(sr),'writes':';'.join(sw),'participations':len(sp),'common_ports':len(co),'unresolved_scope':len(un),'owner':'A','delay':b.get('propagation_delay','A'),'resource':'A','representation':'A','summary':'A','return':'A','player_entry':';'.join(b.get('player_entries',[])),'test':'bind_scope_authority_and_intervention','causal_validated':False})
# Kosaraju on separate temporal profiles; no documentary edges in SCC.
def scc(types,projection=False):
 E=[x for x in edges if x['type'] in types and (not projection or x['type']!='compiled_port_read' or x['temporal']=='projection')];adj={u:[] for u in items};rev={u:[] for u in items}
 for x in E:a,b=x['from_uid'],x['to_uid'];adj[a].append(b);rev[b].append(a)
 seen=set();order=[]
 for a in adj:
  if a in seen:continue
  seen.add(a);stack=[(a,0)]
  while stack:
   u,i=stack[-1]
   if i<len(adj[u]):
    v=adj[u][i];stack[-1]=(u,i+1)
    if v not in seen:seen.add(v);stack.append((v,0))
   else:order.append(u);stack.pop()
 cmap={};components=[]
 for a in reversed(order):
  if a in cmap:continue
  n=len(components);cmap[a]=n;stack=[a];c=[]
  while stack:
   u=stack.pop();c.append(u)
   for v in rev[u]:
    if v not in cmap:cmap[v]=n;stack.append(v)
  components.append(sorted(c))
 dag=sorted({(cmap[x['from_uid']],cmap[x['to_uid']]) for x in E if cmap[x['from_uid']]!=cmap[x['to_uid']]});deg=[0]*len(components);nxt=[[] for _ in components]
 for a,b in dag:deg[b]+=1;nxt[a].append(b)
 q=collections.deque(i for i,d in enumerate(deg) if d==0);top=[]
 while q:
  a=q.popleft();top.append(a)
  for b in nxt[a]:
   deg[b]-=1
   if not deg[b]:q.append(b)
 assert len(top)==len(components)
 return {'nodes':len(items),'edges':len(E),'components':components,'nontrivial_sizes':[len(c) for c in components if len(c)>1],'self_loop_components':sorted({cmap[x['from_uid']] for x in E if x['from_uid']==x['to_uid']}),'dag':dag,'topological_order':top,'meaning':'Declared schema graph, not causal proof. Time-expanded instance binding required.'}
S={'structural':scc({'transition_read','projection','previous_state','compiled_port_read','compiled_dependency','read','write_proposal'}),'instantaneous_projection':scc({'projection','compiled_port_read'},True),'initialization':scc({'initialization','initialization_context'})}
for o in items.values():
 issue=[]
 if o['kind'] in ('schema_variable','extension_schema','interface_schema','example_view','interaction_contract','interaction_declaration'):issue.append('instance_owner_scope_binding')
 if o['kind']=='interaction_declaration':issue.append('typed_R_W_trigger_delay_boundary')
 if o['authority_candidate']=='vue' and not (o['baseline_detail'] or {}).get('view_parents'):issue.append('projection_producer_or_scope')
 if o['kind']=='unresolved_port':issue.append('missing_reference')
 if issue:gaps.append({'uid':o['uid'],'issues':';'.join(issue),'status':'A_OPEN','discriminating_test':'Bind exact owner, unit, scope, time and producer; compare admissible intervention/ablation without changing other laws.'})
C={'base_schemas':len(source),'interaction_declarations':len(inter),'protected_individual':len(ind),'individual_authority':dict(collections.Counter(r['selected_authority'] for r in ind.values())),'candidates':len(items),'crosswalk':len(cross),'mechanism_contracts':len(contracts),'matrix_rows':len(matrix),'edges':len(edges),'edge_types':dict(collections.Counter(x['type'] for x in edges)),'documentary_M_participations':5153,'M_variables':689,'unresolved_ports':sum(o['kind']=='unresolved_port' for o in items.values()),'scc':{k:{'nontrivial_sizes':v['nontrivial_sizes'],'self_loop_count':len(v['self_loop_components']),'component_count':len(v['components'])} for k,v in S.items()}}
D={'new_D':[],'final_selected':[],'final_rejected':[],'new_aliases':[],'deleted':[],'historical_authority_changes':[{'id':i,'original':r['original_authority'],'retained':r['selected_authority'],'reason':r['reclassification_reason']} for i,r in ind.items() if r['original_authority']!=r['selected_authority']],'p02_authority_changes':[]}
writel('candidate_items.jsonl',list(items.values()));writec('crosswalk.csv',list(cross.values()));writel('mechanism_contracts_candidates.jsonl',contracts);writec('layer_mechanism_matrix.csv',matrix);writec('dependency_edges.csv',edges);writej('scc_plan.json',S);writec('gaps.csv',gaps);writej('selection_diff.json',D);writej('source_manifest.json',{'notion_files_sha256':EXPECTED,'git_blobs':blobhash,'parent':'0588e041a21edd2d6e39085c030ea6800ec1dd18'});writej('gate_receipt.json',{'status':'PARTIAL','scope':'Historical base only; complementary P00 variants must be taken from GitHub compilation.','counts':C,'checks':{'hashes_originals':True,'registry_parts_full_158_equal':True,'git_blob_hash_match':True,'all_source_ids_693_and_197':True,'all_edges_and_crosswalk_references_resolved':True,'all_condensation_dags_acyclic':True,'no_final_selection':True,'no_causal_claims':True},'python':sys.version,'platform':platform.platform()})
report='# P02 — sous-compilation historique vérifiée\n\nG2 PARTIAL. Les données originales du catalogue, les 197 déclarations et le registre individuel complet sont préservés. Le graphe documentaire de 5153 participations n\'entre pas dans les SCC. Les 158 fiches sont identiques aux deux parties Notion et au blob Git. Les quatre AUDIT ne sont pas des mécanismes. Aucun nouveau D, aucune fusion ni sélection finale.\n\n## Comptes\n\n```json\n'+json.dumps(C,ensure_ascii=False,indent=2)+'\n```\n\nLes dépendances structurelles (lectures, projections, écritures proposées, mémoire) sont distinctes des projections instantanées et des initialisations. Un SCC ne prouve ni convergence ni causalité. Les sources complémentaires P00 (1945 occurrences), les recettes et les liens de jeu Git ne figurent pas dans cette sous-compilation locale; elles ne doivent pas être considérées comme rejetées. Les contrats d\'autorité/portée, preuves de médiation, tests d\'ablation et fermeture des producteurs restent ouverts.\n';(A.out/'coverage_report.md').write_text(report,encoding='utf8');print(json.dumps(C,ensure_ascii=False,indent=2))
