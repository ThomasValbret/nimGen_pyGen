import json,csv,pathlib,sys,collections,hashlib
P=pathlib.Path(__file__).resolve().parent
R=pathlib.Path(sys.argv[1]); G=R/'audit/P02/v2'
J=lambda p:json.loads(p.read_text())
JL=lambda p:[json.loads(s) for s in p.read_text().splitlines() if s.strip()]
items=JL(G/'candidate_items.jsonl'); byuid={x['uid']:x for x in items}; bysource={x['source_id']:x for x in items}
assert len(items)==len(byuid)==3632
contracts={x['uid']:x for f in (G/'item_contracts').glob('*.jsonl') for x in JL(f)}
routes={x['uid']:x for x in JL(G/'historical_producer_routes.jsonl')}
compile={x['id']:x for x in J(R/'data/catalogue/individual_compilation.json')['items']};assert len(compile)==158
m40={m['id']:m for m in J(G/'M40_port_spec.json')['contracts']}
mc={x['uid']:x for x in JL(G/'mechanism_contracts_candidates.jsonl')};assert len(mc)==234
edges=list(csv.DictReader((G/'dependency_edges.csv').open()));assert len(edges)==12587
scc=J(G/'scc_plan.json'); cc={}
for typ in ('structural_candidate','instantaneous_projection_candidate','initialization'):
 for i,group in enumerate(scc[typ]['components']):
  if len(group)>1:
   for uid in group:cc.setdefault(uid,[]).append(f'{typ}:{i}:{len(group)}')
# explicit reviewed historical IDs from the pass1; other declared parents remain ports, not new ownership
AFFECTS='charge_stress colere culpabilite curiosite ennui honte joie peur sentiment_autonomie sentiment_securite'.split()
OWNED={f'individu.{n}':'AFFECT-C' for n in AFFECTS}
OWNED.update({f'individu.{k}':v for k,v in {'attachement[objet]':'ATTACH-C','plasticite_attachement[objet]':'ATTACH-C','deuil_en_cours[objet]':'ATTACH-C','confiance[personne,domaine]':'TRUST-C','plasticite_confiance[relation]':'TRUST-C','promesses_tenues[relation,contexte]':'COMM-C','promesses_rompues[relation,contexte]':'COMM-C','reactivite_stress':'PERSON-C','sensibilite_iniquite':'PERSON-C','seuil_confiance_action[acte]':'TRUST-C','seuil_rupture_relation[relation]':'REL-C'}.items()})
KEEP={'contacts_informationnels','contacts_physiques','debit_messages[canal]','latence_message[canal]','part_temps_contact[relation]','liens_dependance','observations_disponibles','preuves_disponibles','provenance_croyance[proposition]','reputation[observateur,domaine]','derniere_information[objet]','croyance[proposition]','secrets_connus[proposition]'}
KEEP={'individu.'+x for x in KEEP}
MS={'M10','M11','M14','M33','M38'};near={'M13','M15','M22','M26','M30','M34'}
portroles=collections.defaultdict(list);missing=[]
for m in MS|near:
 for role in ['read_schema_ids','write_schema_ids','projection_schema_ids','review_write_ids','review_projection_ids']:
  for name in m40[m][role]:
   # never conflate duplicate variant labels: exact source key or unique authoritative historical/extension/interface candidate only
   matches=[x for x in items if x['label']==name and x['kind'] in {'schema_variable','extension_schema','interface_schema','example_view'}]
   if len(matches)==1:portroles[matches[0]['uid']].append(f'{m}:{role}')
   else:missing.append({'schema':name,'m':m,'role':role,'candidates':[x['uid'] for x in matches]})
owned_uids={bysource['35a:variables:'+x]['uid'] for x in OWNED};keep_uids={bysource['35a:variables:'+x]['uid'] for x in KEEP};mech_uids={bysource['35a:interactions:'+m]['uid'] for m in MS}
related=collections.defaultdict(list)
for e in edges:
 if e['from_uid'] in (owned_uids|keep_uids|mech_uids) or e['to_uid'] in (owned_uids|keep_uids|mech_uids):
  for u in [e['from_uid'],e['to_uid']]:
   related[u].append(e)
rows=[];reg=[];gaps=[]
for x in items:
 u=x['uid']; c=contracts.get(u,{}); h=routes.get(u,{}); item=compile.get(x['label'],{}) if x['source_id'].startswith('35a:variables:') else {}; roles=portroles[u]; mrefs=h.get('declared_mechanisms',[])
 if u in owned_uids: scope='OWNED';reason='exact protected historical schema selected in pass1'; status='OPEN'; family=OWNED[x['label']]
 elif u in keep_uids:scope='KEEP';reason='pass1 preserves projection/identity contract only; empirical status unchanged';status='KEEP_CONTRACT';family='COMM-C' if x['label']!='individu.reputation[observateur,domaine]' else 'TRUST-C'
 elif u in mech_uids:scope='CONTEXT';reason='exact M40 contract mixed ownership; no whole mechanism replacement';status='OPEN_BINDING';family='CROSS'
 elif roles:scope='SHARED_PORT';reason='exact M40 port, owner not reassigned';status='OPEN_BINDING';family='CROSS'
 elif related[u] or (set(mrefs)&MS):scope='OPEN';reason='direct graph/source participation to selected UID; needs semantic review, not causal proof';status='REVIEW_NOT_SELECTED';family='CROSS'
 else:scope='OUT_OF_SCOPE';reason='no direct exact route found by bounded scan; not an elimination; residual variant review open';status='UNCHANGED';family=''
 row=dict(uid=u,source_id=x['source_id'],label=x['label'],layer=x['layer'],type=x['type'],scope=scope,validation=status,reason=reason,family=family,authority=x['authority'],owner_candidate=c.get('owner_candidate'),domain=c.get('domain'),dimension=c.get('dimension_candidate'),g2_status=x['status'],historical_compile=item.get('compile_status'),kernel=item.get('kernel_id'),m40_roles=';'.join(roles),historical_mechanisms=';'.join(mrefs),scc=';'.join(cc.get(u,[])),direct_edge_count=len(related[u]),representation_candidate={'view_observable':'view','relation_or_record':'graph','state_or_semantic_candidate':'joint','event':'event','initial_disposition':'initial'}.get(x['type'],'open'))
 rows.append(row)
 if scope in {'OWNED','KEEP'}:
  form='KEEP supplied historical operator and port' if scope=='KEEP' else {'AFFECT-C':'relaxation vs ARX vs hinge ARX; missing appraisal law','ATTACH-C':'indexed force and three state outputs; learning law open','TRUST-C':'Beta conditional vs volatile vs symmetric source grid; feedback/likelihood open','PERSON-C':'slow trait plus situational expression; constitutive law open','REL-C':'directed actor/partner/dyad; universal threshold not justified','COMM-C':'unique verified evidence; count scope/commit rules open'}[family]
  reg.append(dict(**row,revision='P05-C.v1',form=form,parameters=None,parameter_provenance='no human fit; synthetic recipe coefficients in model_receipts.jsonl only',ports=item.get('input_ports',{}),prior_state=item.get('previous_self'),blockers=item.get('blockers',[]),parent_ids=item.get('source_parent_ids',[]),producer='historical owning instance not assigned by this audit',world_value='preserve state/provenance and local causal path',game_value={'AFFECT-C':'contextual consequence and recovery','ATTACH-C':'long-lived bond and loss distinct from trust','TRUST-C':'domain-specific trust from evidence','PERSON-C':'situational diversity without deterministic trait oracle','REL-C':'asymmetric ties and contextual response','COMM-C':'messages, social information and delayed consequences'}[family],temporal='event for verified receipt; explicit elapsed duration for state law; no runtime binding',numeric='synthetic binary64; production G1R profile open',cost='candidate O(1) relaxation / indexed lookup; grid O(K); measured offline fit times not runtime benchmark',alternatives=form,validation_level='KEEP contract only' if scope=='KEEP' else 'synthetic family fixture; output-specific empirical calibration blocked',refutation='exact invariant failure or held-out empirical failure in declared context'))
  if scope=='OWNED':gaps.append(dict(uid=u,label=x['label'],family=family,blockers=json.dumps(item.get('blockers',[]),ensure_ascii=False),need='measurement model, context, empirical repeated observations or verified evidence, actual authority/ports',status='BLOCKED_EMPIRICAL_AND_INSTANCE_BINDING'))
with (P/'scope_items.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
with (P/'function_registry.jsonl').open('w') as f:
 for row in reg:f.write(json.dumps(row,ensure_ascii=False)+'\n')
with (P/'empirical_gaps.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(gaps[0]));w.writeheader();w.writerows(gaps)
with (P/'scope_edges.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(edges[0]));w.writeheader();w.writerows(e for e in edges if e['from_uid'] in (owned_uids|keep_uids|mech_uids) or e['to_uid'] in (owned_uids|keep_uids|mech_uids))
# retain exact input contracts and routes for review, not edits to G2
with (P/'scope.json').open('w') as f:json.dump({'version':'P05-C.v1','G2':'94fd654febe73f0c54c094fbd17e37aec80f8662','counts':dict(collections.Counter(r['scope'] for r in rows)),'historical_owned':sorted(owned_uids),'historical_keep':sorted(keep_uids),'core_mechanisms':{m:m40[m] for m in sorted(MS)},'adjacent_mechanisms':sorted(near),'unresolved_exact_port_matches':missing,'limitations':['bounded exact historical mapping and direct edge scan; no exhaustive variant semantic closure','M10/M11/M14/M33/M38 span B/C/D/G/I; only C outputs candidates, other owners unchanged','SCC annotations are structural candidates, not solved causal loops']},f,ensure_ascii=False,indent=2)
print(J(P/'scope.json')['counts'],'register',len(reg),'gaps',len(gaps),'port ambiguity',len(missing))
# immutable input file hashes for provenance; not claims of complete remote verification
files=[G/f for f in ['candidate_items.jsonl','historical_schema_fields.json','M40_port_spec.json','historical_producer_routes.jsonl','functional_hierarchy.json','producer_role_rules.json','mechanism_contracts_candidates.jsonl','specialized_mechanism_review.jsonl','crosswalk.csv','dependency_edges.csv','scc_plan.json','gaps.csv','gate_receipt.json']]+list((G/'item_contracts').glob('*.jsonl'))+[R/f for f in ['data/catalogue/individual_compilation.json','data/catalogue/registre_individu_arbitre.json','data/catalogue/kernel_contracts.json','data/catalogue/fixtures_spec.json','data/game/individual_links.json','data/game/default_parameters.json','data/game/social_parameters.json','data/SOURCES.md','data/evidence_bindings.json','docs/causalite_sociale.md','worldfit/game_links.py','worldfit/fitter.py','worldfit/pipeline.py','worldfit/kernels.py']]
with (P/'input_manifest.json').open('w') as f:json.dump({'archive_sha256':'89a923a97fb6a51ef62c071b4a46555bb935918a4ad85628f069825953941f91','files':[{'path':str(x.relative_to(R)),'sha256':hashlib.sha256(x.read_bytes()).hexdigest(),'size':x.stat().st_size} for x in files],'notes':'hashing is not semantic review of every file; source archive verified against documented SHA; direct remote checks on parent handoff, KEEP, execution/time, gate and P04 profiles/routing, P04x receipt only'},f,ensure_ascii=False,indent=2)
