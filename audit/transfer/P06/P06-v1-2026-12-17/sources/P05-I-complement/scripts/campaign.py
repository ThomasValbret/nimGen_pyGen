"""P05-I scoped complement. All output writes stay under a new delivery directory."""
import argparse,collections,copy,csv,hashlib,importlib.util,json,os,platform,shutil,subprocess,sys,tempfile
from pathlib import Path
for thread_option in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
 os.environ[thread_option]='1'
CODE=Path(__file__).resolve().parent
if not (CODE/'sources').is_dir():CODE=CODE.parent
sys.path.insert(0,str(CODE/'scripts'))
from calibrate_complement import run as fit_complement,write,jl,TASKS

def sha(b):return hashlib.sha256(b).hexdigest()
def load(p):return json.loads(p.read_bytes())
def rows(p):return [json.loads(s) for s in p.read_text().splitlines() if s.strip()]
def inventory(root):
 return [dict(path=str(p.relative_to(root)),bytes=p.stat().st_size,sha256=sha(p.read_bytes())) for p in sorted(root.rglob('*')) if p.is_file()]
def module(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def run_script(argv,cwd,log,timeout=240):
 with log.open('wb') as f:r=subprocess.run(argv,cwd=cwd,stdout=f,stderr=subprocess.STDOUT,timeout=timeout)
 if r.returncode:raise RuntimeError('command failed; preserve log '+str(log))
 return dict(argv=argv,exit_code=r.returncode,log=str(log.name))

def verify_inputs(I,root):
 required={'G2':['candidate_items.jsonl','crosswalk.csv','M40_port_spec.json','mechanism_contracts_candidates.jsonl','functional_hierarchy.json','historical_schema_fields.json','producer_role_rules.json','historical_producer_routes.jsonl','specialized_mechanism_review.jsonl','dependency_edges.csv','scc_plan.json','gaps.csv','gate_receipt.json','source_manifest.json','review_receipt.json'],
  'G1R':['G1R/KEEP.json','decision_register.jsonl','contracts/execution_contract.json','contracts/time_contract.json','contracts/rng_contract.json','contracts/coupling_contract.json','mechanism_scheduler_matrix.jsonl','temporal_overlay.jsonl','adapter_worklist.jsonl','P04_port_diff.jsonl','handoff/P05.json','manifest.json','gate_receipt.json'],
  'P04v1':['representation_profiles.json','representation_routes.jsonl','historical_family_routes.jsonl','boundary_routes.jsonl','routing_receipt.json','reported_results_receipt.json'],
  'P04v2':['analysis_pass1.md','research_P04.md','representation_contracts.jsonl','boundary_ports.json','initial_world_schema.json','refine_tests.json','benchmark_P04.csv','decision_P04.md','handoff.json','manifest.json'],
  'P04x':['analysis_pass1.md','validation_2026-12-18/gate_receipt.json','reconstruction_G1R_2026-12-15/representation_contracts.jsonl','reconstruction_G1R_2026-12-15/boundary_ports.json','reconstruction_G1R_2026-12-15/run_manifest.json'],
  'BASE':['worldfit/fitter.py','worldfit/pipeline.py','worldfit/runtime.py','data/SOURCES.md','data/evidence_bindings.json','docs/causalite_sociale.md','pyproject.toml'],
  'Previous':['function_registry.jsonl','decision_register.jsonl','scope.json','analysis_pass1.md','scripts/reference.py','tests/run_reference.py','models/team_quality.json','models/active_discovery_rate.json']}
 opened=[]
 for key,names in required.items():
  for name in names:
   b=(I/key/name).read_bytes();assert b and not b.startswith(b'version https://git-lfs.github.com/spec/')
   opened.append(dict(source=key,path=name,bytes=len(b),sha256=sha(b),opened_in='P05-I production complement, not the earlier research session'))
 for key,prefix in [('G1R','contracts'),('G1R','G1R'),('G2','item_contracts')]:
  for p in sorted((I/key/prefix).glob('*')):
   if p.is_file():opened.append(dict(source=key,path=str(p.relative_to(I/key)),bytes=p.stat().st_size,sha256=sha(p.read_bytes())))
 ann='LH_P05-I_annexe04_g1r_et_p04_v2_part01.md';b=(I/'Packet'/ann).read_bytes()
 assert sha(b)=='c419948abc2eb2298d9ab0fbeb381476a1405fdb9a847a7e0d2d427cc265736e'
 packet_manifest=(I/'Packet/LH_P05-I_input_manifest_v2.md').read_bytes()
 assert sha(packet_manifest)=='914a06eecde75762e12e8e2a20cfb01f3353894f78b4987611a54ee901e714de'
 locktext=(I/'Packet/LH_P05-I_input_lock_v2.md').read_text();lock=json.loads(locktext.split('```json\n',1)[1].rsplit('\n```',1)[0])
 data={p.name:p.read_bytes() for p in (I/'Packet').glob('*.md')};assert len(data)==17
 for r in lock['locations']:
  raw=data[r['file']][r['offset_start']:r['offset_end']];assert sha(raw)==r['sha256'] and len(raw)==r['bytes']
 # Preserve the report's statement about its own missing attachment. Only this production
 # session's access gap is closed; no retrospective claim about a different session.
 documentary=dict(status='OPENED_AND_HASHED_IN_PRODUCTION',annexe04_sha256=sha(b),packet_markdown_files=len(data),
  embedded_sources_rehashed=len(lock['locations']),original_pass1_access_statement='UNCHANGED_INPUTS_PARTIALLY_VERIFIED',
  P04_P04x_extra_documents_expected=[],source_documents_opened=opened)
 p4x=load(I/'P04x/validation_2026-12-18/gate_receipt.json')
 assert p4x['recovery_status']=='CLOSED' and not p4x['required_artifacts_pending']
 assert p4x['original_archive_reference']['status']=='NEVER_EXISTED_AUTHOR_CONFIRMED'
 documentary['P04x_recovery']='CLOSED; never-existing original ZIP not requested'
 write(root/'evidence/input_opening_receipt.json',documentary)
 return documentary

def old_regressions(I,root):
 # Necessary because new operators compose with this frozen reference; no old fit is rerun.
 previous=I/'Previous';frozen={p.name:sha(p.read_bytes()) for p in (previous/'models').glob('*.json')}
 tmp=root/'evidence/previous_reference_run';shutil.copytree(previous,tmp)
 for p in tmp.rglob('*.zip'):p.unlink() # reference/discrimination do not consume archives
 commands=[]
 for script in ('tests/run_reference.py','scripts/discriminate.py'):
  commands.append(run_script([sys.executable,'-B',script],tmp,root/'logs'/('previous_'+Path(script).stem+'.log')))
 comparison=[]
 for p in ('evidence/reference_raw.json','evidence/reference_receipt.json','evidence/discrimination_raw.json'):
  expected=(previous/p).read_bytes();actual=(tmp/p).read_bytes()
  comparison.append(dict(path=p,sha256_expected=sha(expected),sha256_replayed=sha(actual),byte_identical=expected==actual))
 # A changed scientific result is never waived by a runtime-version explanation.
 assert all(c['byte_identical'] for c in comparison),comparison
 assert load(tmp/'evidence/reference_receipt.json')['failed']==[]
 assert load(tmp/'evidence/discrimination_raw.json')['passed']==load(tmp/'evidence/discrimination_raw.json')['total']
 assert frozen=={p.name:sha(p.read_bytes()) for p in (previous/'models').glob('*.json')}
 r=dict(status='PASS_BYTEWISE_SCOPED_REFERENCE',files=comparison,models_unchanged=frozen,commands=commands,
        reference_checks=load(tmp/'evidence/reference_receipt.json')['total'],discrimination_checks=load(tmp/'evidence/discrimination_raw.json')['total'],
        previous_fits='KEEP, not rerun or replaced')
 write(root/'evidence/previous_nonregression.json',r)
 # Publish just the code and raw outputs needed for this replay, not all duplicated archives.
 for p in list(tmp.rglob('*')):
  if p.is_file() and ('recovery' in p.parts or p.suffix=='.zip'):p.unlink()
 return r

def scope_and_registers(I,root,models,receipts,contracts):
 candidates=rows(I/'G2/candidate_items.jsonl');assert len(candidates)==3632
 byuid={r['uid']:r for r in candidates};assert len(byuid)==3632
 previous=rows(I/'Previous/function_registry.jsonl');assert len(previous)==125 and all(r['uid'] in byuid for r in previous)
 original={r['uid']:r for r in previous};protected=rows(I/'Previous/inputs/protected_individual_baseline.jsonl');assert len(protected)==158
 protected_uids={r['uid'] for r in protected};assert len(protected_uids)==158 and protected_uids<=byuid.keys()
 protected_blob=(I/'Previous/inputs/protected_individual_baseline.jsonl').read_bytes()
 (root/'sources/protected_individual_baseline.jsonl').write_bytes(protected_blob)
 annotations=collections.defaultdict(list)
 for name,spec in TASKS.items():annotations[spec['uid']].append(name)
 for uid,names in {'p02:d65ee2d1b2c49098':['A04_validation_ledger'],'p02:872761c9ca9eade7':['A04_refutation_policy'],
                   'p02:4c8cb36990711893':['A05_practical_capability_read'],'p02:7161359208138948':['A05_local_gap'],
                   'p02:9825a402461d1733':['A06_conditional_access'],'p02:6b3c23f7f1238ea3':['A01_exact_capacity'],
                   'p02:f2f1b9a5267379a2':['A01_exclusive_admission']}.items():annotations[uid].extend(names)
 for r in previous:
  if r.get('validation'):
   r['previous_validation_literal']=r['validation']
   r['validation']='evidence/previous_reference_run/model_receipts.jsonl; evidence/previous_reference_run/evidence/reference_raw.json; evidence/previous_reference_run/evidence/discrimination_raw.json; results/contracts_raw.json'
  r['complement']=dict(status='KEEP_PREVIOUS_CONTRACT_AND_MODEL',original_commit='f8e35048ab669a07f3f57cdffb6613042b5b7d1b',
    protocols=annotations[r['uid']],new_models=[f'models/{name}.json' for name in annotations[r['uid']] if name in models],
    semantics='conditional fixture observable only; no canonical write or instance authority supplied',
    empirical_status='OPEN',evidence='results/contracts_raw.json; model_receipts.jsonl')
 jl(root/'function_registry.jsonl',previous)
 # Existing G2 uids are the only model identities. Rows not in the inherited 125-item
 # scope are inventoried as outside this delta; no deletion or semantic rejection.
 fieldnames=['uid','label','scope','historical_reuse','declared_candidate_parents','mechanisms','time_contract','representation','authority_binding']
 with (root/'scope_items.csv').open('w',newline='') as f:
  out=csv.DictWriter(f,fieldnames=fieldnames);out.writeheader()
  for uid,c in sorted(byuid.items()):
   old=original.get(uid);out.writerow(dict(uid=uid,label=old['label'] if old else c.get('label',''),scope=old['scope'] if old else 'OUT_OF_THIS_COMPLEMENT',
    historical_reuse='KEEP_158_PROTECTED_GLOBAL' if uid in protected_uids else ('KEEP_PREVIOUS' if old else 'PRESERVED_G2'),
    declared_candidate_parents=json.dumps(old.get('parents_declared',[]) if old else []),mechanisms=json.dumps(old.get('mechanisms',[]) if old else []),
    time_contract='G1R contracts/time_contract.json; actual instance binding OPEN',representation='P04 contract and joint residual required; R2/D3 OPEN',authority_binding='OPEN'))
 oldscope=load(I/'Previous/scope.json');write(root/'sources/previous_scope.json',oldscope)
 scopedict=dict(job='P05-I',version='v1 scoped complement',candidate_inventory=3632,inherited_work_scope=125,
  inherited_counts=dict(collections.Counter(r['scope'] for r in previous)),owned_uids=[r['uid'] for r in previous if r['scope']=='OWNED'],
  experimental_uids=sorted(u for u,n in annotations.items() if n),protected_items=158,protected_payload_sha256=sha(protected_blob),g2_delta=[],
  scc_intersections=oldscope['scc_intersections'],SCC_policy='no cross-lot algebraic solver selected; explicit supplied snapshots, delays and proposals only',
  previous_scope_items_csv='absent in published historical packet; current UID-joined inventory generated here, no claim of bytewise historical recovery',
  OUT_OF_THIS_COMPLEMENT='scope marker only, not rejection or deletion from G2',status='PARTIAL_SCOPED_NO_RUNTIME_AUTHORITY')
 write(root/'scope.json',scopedict)
 # Existing occurrence ids, port roles and parent references are kept exactly.
 bindings=rows(I/'Previous/port_bindings.jsonl')
 for r in bindings:r['complement_status']='KEEP_DECLARED_OCCURRENCE; production authority remains OPEN'
 jl(root/'port_bindings.jsonl',bindings)
 decisions=rows(I/'Previous/decision_register.jsonl')
 for r in decisions:
  if r.get('status')=='D':r['complement_disposition']='KEEP with unchanged statement, scoped evidence supplemented'
 decisions.append(dict(id='P05-I-C1-D01',status='D',decision_mode='LOGICAL_DELEGATION_SCOPED',
  statement='Access to a codified document does not supply a legal authorization or a practical competence. P05-I must consume the effective rights/competence snapshots from their external owners; unknown permissions stay OPEN.',
  uid_reference='p02:9825a402461d1733',scope='conditional read/instance boundary, not a patent policy or empirical diffusion law',
  necessity='Otherwise an informational observation becomes a right grant or competence write, contradicting external ownership and typed state separation.',
  evidence={'path':'results/contracts_raw.json','groups':['A05','rights']},
  limits='No legal regime, probability, royalty rate, competency law or canonical port instance is ratified.',
  revision_condition='explicit scoped contrary contract and reproducing counterexample',
  simulation_justification='preserve separate information, ability and authority facts',game_justification='reading, recruiting and licensing remain distinct possible actions'))
 for name in ('A01','A02','A03','A04','A05','A06'):
  d=next(x for x in decisions if x.get('id')=='P05-I-'+name);d['complement_disposition']='A remains OPEN; conditional tests do not identify an empirical law'
 jl(root/'decision_register.jsonl',decisions)
 with (root/'keep_or_delta.csv').open('w',newline='') as f:
  writer=csv.writer(f);writer.writerow(['uid','disposition','scope','evidence'])
  for r in previous:writer.writerow([r['uid'],'KEEP_PREVIOUS_PLUS_SCOPED_FIXTURE' if annotations[r['uid']] else 'KEEP',r['scope'],'source_manifest.json; evidence/previous_nonregression.json'])
  for uid in sorted(protected_uids-original.keys()):writer.writerow([uid,'KEEP_PROTECTED_GLOBAL','OUT_OF_COMPLEMENT','sources/protected_individual_baseline.jsonl'])
 (root/'g2_delta.jsonl').write_bytes(b'')
 (root/'g2_delta_explanation.md').write_text('# G2 delta\n\nEmpty intentionally: no new model UID, deletion, alias, port or source-register mutation. Fixture DTOs, protocol names and evidence identifiers are local labels, not G2 identities.\n')
 shutil.copyfile(I/'Previous/empirical_gaps.csv',root/'empirical_gaps.csv')
 write(root/'evidence/empirical_status.json',dict(A01_A06='OPEN',new_empirical_fit=False,new_empirical_dataset=False,
   bibliography='sources/bibliography_from_supplied_report.md',primary_reference_revalidation='not performed; references retained as supplied, not asserted newly retrieved',
   numeric_literature_rates_imported=False,validation_probability='not calibrated; explicit fixture policy only',human_playtest=False))
 dependencies=load(I/'Previous/dependencies_and_handoffs.json');dependencies.update(
  complement_status='conditional read-only F/G/H/B snapshots; integration OPEN',current_inputs=load(CODE/'sources/pins.json'),
  P04_P04x_external_documents_expected=[],P04x_recovery='CLOSED',
  scientific_boundaries='B learning, F reservations, G mandates/permissions, H resources and P06 adoption are not implemented or overwritten by this complement',
  reviewed_new_deliveries={k:load(I/k/'gate_receipt.json') for k in ('B','F','G','H')},
  invalidation='only descendants of a new fixture relation require rerun; old fitted models are frozen')
 write(root/'dependencies_and_handoffs.json',dependencies)
 return scopedict,decisions

def main():
 p=argparse.ArgumentParser();p.add_argument('--inputs',type=Path,required=True);p.add_argument('--out',type=Path,default=Path('delivery'));args=p.parse_args()
 I=args.inputs.resolve();root=args.out.resolve();root.mkdir()
 for d in ('scripts','tests','sources','fixtures','models','recipes','results','evidence','logs','data'): (root/d).mkdir()
 for d in ('scripts','tests','sources'):
  for src in (CODE/d).glob('*'):
   if src.is_file():shutil.copyfile(src,root/d/src.name)
 shutil.copyfile(__file__,root/'scripts/campaign.py')
 imported=load(CODE/'sources/import_receipt.json');original=(CODE/'sources/report_original.md').read_bytes()
 assert sha(original)==imported['sha256']=='bbed331230d332c8b76ada7973b6587011d1849225c86113e074d18399e97983'
 for name in ('analysis_pass1.md',imported['canonical'],'LH_P05-I_education-recherche-et-innovation_analysis_pass1_complement_v2_2026-12-18.md'):(root/name).write_bytes(original)
 (root/'sources/previous_analysis_pass1.md').write_bytes((I/'Previous/analysis_pass1.md').read_bytes())
 shutil.copyfile(I/'Previous/function_registry.jsonl',root/'sources/previous_function_registry.jsonl')
 assert sha((root/'sources/previous_analysis_pass1.md').read_bytes())=='54f7198ec128075a7758896bf6faff2469ee2547d775ec4a56cd91a21b1df7f2'
 (root/'analysis_pass1.provenance.json').write_text(json.dumps(imported,ensure_ascii=False,indent=2)+'\n')
 bib=original.decode().split('## Bibliographie',1)[1]
 (root/'sources/bibliography_from_supplied_report.md').write_text('# Bibliographie du rapport joint\n\nTranscription documentaire des références fournies. Les marqueurs de citation natifs sont conservés dans le rapport original ; ils ne sont pas un accès intersession. Aucune nouvelle récupération primaire ni donnée numérique empirique importée ici.\n'+bib)
 opened=verify_inputs(I,root)
 # Record hashes before any command that might accidentally alter an inherited model.
 source_hashes={k:inventory(I/k) for k in ('BASE','G2','G1R','P04v1','P04v2','P04x','Previous','Concurrent','B','F','G','H','Packet')}
 write(root/'source_manifest.json',dict(instructions_version='0.0.6',pins=load(CODE/'sources/pins.json'),files=source_hashes,
  attached_report=dict(sha256=sha(original),bytes=len(original),source='sediment://file_00000000bd748210bc3f881d9374fde9',role='new complement, never overwrites 54f7198e original'),
  source_rights='Authorized private Git/document copies; no secrets, no public sharing; no full-text publication redistributed from an external service'))
 write(root/'input_lock.json',dict(instructions_version='0.0.6',pins=load(CODE/'sources/pins.json'),report_sha256=sha(original),
  source_manifest_sha256=sha((root/'source_manifest.json').read_bytes()),preregistration_sha256=sha((root/'sources/preregistration.json').read_bytes()),
  external_resources='immutable supplied snapshots; no key, parameter or original register mutated',opening_receipt='evidence/input_opening_receipt.json'))
 sys.path.insert(0,str(I/'BASE'));from worldfit.fitter import fit_constrained
 import numpy,scipy
 write(root/'evidence/environment.json',dict(python=sys.version,numpy=numpy.__version__,scipy=scipy.__version__,platform=platform.platform(),
   nim_available=bool(shutil.which('nim')),native_execution='No new Nim/native profile selected; no Nim or production determinism claim'))
 # BASE and original scoped reference are regression checks, not new empirical proofs.
 baseline=run_script([sys.executable,'-B','-m','unittest','discover','-s','tests','-v'],I/'BASE',root/'logs/baseline_suite.log')
 previous=old_regressions(I,root)
 for src in (I/'Previous/models').glob('*.json'):shutil.copyfile(src,root/'models'/src.name)
 for src in (I/'Previous/recipes').glob('*.json'):shutil.copyfile(src,root/'recipes'/src.name)
 shutil.copyfile(CODE/'sources/preregistration.json',root/'recipes/preregistration.json')
 models,receipts=fit_complement(root,fit_constrained)
 current_model_rows=rows(root/'model_receipts.jsonl');current_parameter_rows=rows(root/'parameter_registry.jsonl')
 for name,newrows in [('model_receipts.jsonl',current_model_rows),('parameter_registry.jsonl',current_parameter_rows)]:
  reused=rows(I/'Previous'/name)
  for r in reused:r.update(reuse_status='KEEP_NOT_REFIT_IN_COMPLEMENT',source_commit='f8e35048ab669a07f3f57cdffb6613042b5b7d1b')
  jl(root/name,reused+newrows)
 with (root/'data/calibration_profiles.csv').open('w',newline='') as f:
  writer=csv.writer(f);writer.writerow(['output','split','profile','normalized_inputs','target','provenance'])
  for r in rows(root/'fixtures/calibration_profiles.jsonl'):writer.writerow([r['output'],r['split'],r['profile'],json.dumps(r['inputs']),r['target'],r['origin']])
 (root/'data/README.md').write_text('# Données de cette livraison\n\nLes profils et cibles sont des conventions synthétiques préenregistrées dans le code, jamais des observations. Les données numériques du rapport ne sont pas importées comme paramètres. Les données amont autorisées restent aux commits de source_manifest.json ; aucun autre fichier P04/P04x n’est attendu.\n')
 legacy=module('previous_p05i_reference',I/'Previous/scripts/reference.py')
 tests=module('complement_contract_tests',CODE/'tests/run_contracts.py')
 contracts=tests.run(root,legacy,models)
 assert source_hashes=={k:inventory(I/k) for k in source_hashes},'source input mutated'
 # Freeze every other output while a single-output fit is evaluated independently.
 frozen={p.name:sha(p.read_bytes()) for p in (root/'models').glob('*.json')}
 replay=root/'evidence/single_output_replay'
 run_script([sys.executable,'-B',str(CODE/'scripts/isolate.py'),'--base',str(I/'BASE'),'--out',str(replay),'--output','access_ratio'],CODE,root/'logs/single_output_replay.log')
 assert (replay/'models/access_ratio.json').read_bytes()==(root/'models/access_ratio.json').read_bytes()
 assert frozen=={p.name:sha(p.read_bytes()) for p in (root/'models').glob('*.json')}
 assert sorted(p.name for p in (replay/'models').iterdir())==['access_ratio.json']
 write(root/'evidence/model_freeze_receipt.json',dict(files=frozen,other_previous_models=previous['models_unchanged'],
  isolated_output='access_ratio',new_process=True,isolated_output_bytewise_identical=True,all_other_output_artifacts_unchanged=True,
  scope='output-specific fits; no global optimizer or source rewrite'))
 scope,decisions=scope_and_registers(I,root,models,receipts,contracts)
 result=dict(instructions_version='0.0.6',lot='P05-I',version='v1 complement-1',status='PARTIAL',
  report='PASS_EXACT_IMPORTED_COMPLEMENT_bbed3312; original 54f7198e retained separately',
  documentary=dict(G1R_P04_access='verified here; does not rewrite earlier research access',P04x_recovery='CLOSED',external_P04_P04x_files_required=[]),
  software=dict(BASE=baseline,previous_reference=previous['reference_checks'],previous_discrimination=previous['discrimination_checks'],
                previous_raw_bytewise=all(r['byte_identical'] for r in previous['files'])),
  new_experiments=dict(protocols=['A01','A02','A03','A04','A05','A06','rights','hazard','representation','composition','domain'],
                       checks_passed=contracts['passed'],checks_total=contracts['total'],composition_scenarios=contracts['composition_scenarios'],
                       fit_candidates=len(receipts),fit_success=sum(r['fit']['success'] for r in receipts),selected_outputs=len(models)),
  decisions=dict(KEEP_previous_D=4,new_D_scoped=1,A01_A06='OPEN',A07='OPEN_RUNTIME_AUTHORITY_R2_D3'),
  proof=dict(synthetic='PASS_SCOPED_FIXTURES_ONLY',empirical='NO_NEW_ESTIMATE',causal='NO_NEW_REAL_WORLD_EFFECT_IDENTIFIED',human_playability='NOT_TESTED'),
  runtime_binding='OPEN',full_engine_integration='NOT_CLAIMED',G2_delta='EMPTY_INTENTIONALLY_158_PROTECTED_KEEP',no_global_P05_pass=True)
 write(root/'gate_receipt.json',result)
 write(root/'handoff.json',dict(job='P05-I',status='PARTIAL',requested_path='audit/P05/P05-I/v1/',
   effective_path='set by final orchestrator publication receipt',delivery_kind='scoped complement, not merged campaigns or overwritten previous v1',
   analysis='analysis_pass1.md exact bbed3312; sources/previous_analysis_pass1.md exact 54f7198e',
   consumers=['P05-J','P06','P07'],open=['A01-A06 empirical laws','actual authority/typed port instances','R2/D3','human playability'],
   no_pending_P04_P04x_documents=True,decisions='decision_register.jsonl',models='synthetic local fixtures; no universal coefficients',
   next='Review evidence before integration; no automatic new study, global refit or main merge'))
 names={n:next(r for r in receipts if r['output']==n and r['selected']) for n in models}
 table='\n'.join(f"| {n} | {r['form']} | {r['train_rmse']:.8g} | {r['selection_rmse']:.8g} | {r['final_test_rmse']:.8g} |" for n,r in names.items())
 (root/'research_P05.md').write_text('# Lost Humanity — P05-I — Production du complément\n\nRapport exact importé : `analysis_pass1.md`, SHA-256 bbed331230d332c8b76ada7973b6587011d1849225c86113e074d18399e97983. Ce document est la note d’exécution, pas une réécriture de la passe 1.\n\n'
  'Les 125 fiches du périmètre antérieur, ses quatre décisions D et ses quatre modèles sont conservés. Les 3 632 UID restent inventoriés ; aucune nouvelle identité ou écriture autoritative. L’ancienne table scope_items absente du dépôt est remplacée uniquement dans ce nouveau dossier par une jointure UID déclarée, sans fausse récupération bytewise.\n\n'
  'Les protocoles A01-A06 du complément sont exécutés comme scénarios de conception : accès distinct du contact pédagogique ; exploration/développement non interchangeables ; ressources et difficulté distinctes ; publication distincte de corroboration ; archive, pratique et droit séparés ; effets conditionnels sectoriels. Aucun paramètre empirique du rapport n’est importé. Les références bibliographiques restent celles fournies, sans prétention de nouvelle collecte primaire.\n\n'
  '| Sortie synthétique | Forme choisie | RMSE train | RMSE sélection | RMSE test final |\n| --- | --- | ---: | ---: | ---: |\n'+table+'\n\n'
  'Ces erreurs mesurent uniquement l’accord avec des cibles conventionnelles déclarées avant exécution. Le jeu test a des entrées distinctes et ne sélectionne ni forme ni coefficients. Un ancrage unique est explicitement rejeté comme non identifiable. Les perturbations de cibles sont des sensibilités synthétiques, pas des intervalles de confiance empiriques. Les poids des modèles sont versionnés localement et ne deviennent ni les paramètres de P05-B ni des lois de 2026–2226.\n\n'
  'G1R/P04 et l’annexe 04 ont été ouverts dans cette production ; la constatation d’absence dans la session de recherche reste intacte. Aucune autre pièce P04/P04x n’est attendue. A01-A06 restent ouverts ; R2/D3, autorités d’instance et adoption P06 ne sont pas certifiés.\n')
 (root/'composition_report.md').write_text(f'# Composition — P05-I complément\n\n{contracts["passed"]}/{contracts["total"]} contrôles de fixture réussis ; {contracts["composition_scenarios"]} combinaisons conditionnelles. Les traces exactes sont dans results/contracts_raw.json et results/composition_raw.json.\n\n'
  'La référence antérieure et sa discrimination sont rejouées en copie neuve, sans réajuster ses modèles ; leurs trois fichiers de preuve sont identiques aux octets publiés. Le noyau BASE est testé séparément. Les entrées copiées et les modèles antérieurs sont hachés avant/après. Aucune intégration du moteur ou de la politique temporelle du monde n’est déduite de ces fixtures.\n\n'
  'Les snapshots F/G/H/B sont fournis, datés/versionnés dans la fixture et consommés sans mutation. Une autorité ou permission indéfinie demeure OPEN. Les marges agrégées seules ont un contre-exemple de dépendance jointe ; aucun solveur inter-lots ni état micro fictif n’est introduit. Les événements de compétence et d’adoption restent externes.\n')
 (root/'README.md').write_text('# P05-I v1 — complément exécuté depuis le rapport original joint\n\nStatut scientifique PARTIAL ; les contrôles de logiciel/fixture et la qualification empirique sont séparés dans gate_receipt.json. Ne pas mélanger cette livraison aux deux campagnes historiques.\n\n'
  'Python 3.11+ avec numpy 2.3.5 et scipy 1.17.0. Reproduction dans un dossier **neuf** : récupérer les commits et sous-dossiers de sources/pins.json, puis `python -B scripts/campaign.py --inputs /chemin/inputs --out /chemin/nouveau-dossier`. Les chemins sont des arguments littéraux. Ne jamais exécuter dans un paquet de preuve scellé. Les recettes locales et cibles synthétiques sont dans recipes/ et fixtures/. Le reçu externe de lh.py run fournit le commit exact de ce code et son empreinte approuvée.\n\n'
  'Les deux rapports originaux sont distincts et conservés. Ne pas demander d’autres P04/P04x : le corpus Git et sa validation sont les seules pièces attendues. Aucune donnée humaine nouvelle n’est redistribuée ; aucun secret ou paramètre de service dans les scripts. Les UID appartiennent à G2 ; les noms de DTOs, modèles et scénarios sont seulement des identifiants locaux de fixtures.\n')
 (root/'notion_update.md').write_text('# P05-I — complément de production\n\nRapport joint importé à l’octet près ; analyse historique préservée. Publication et SHA à lire dans publication_receipt.json externe.\n\n'
  f'PARTIAL : {contracts["passed"]}/{contracts["total"]} contrôles de fixture, {contracts["composition_scenarios"]} combinaisons, 12 formes comparées pour quatre sorties synthétiques. Quatre D antérieurs KEEP ; un D de frontière information/pratique/droit ratifié dans son périmètre. A01-A06, intégration/autorité, R2/D3 et jouabilité restent ouverts. Aucune autre pièce P04/P04x attendue.\n')
 print(json.dumps(result,ensure_ascii=False,sort_keys=True))

if __name__=='__main__':main()
