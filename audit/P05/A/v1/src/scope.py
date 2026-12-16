"""Structural scope, non-destructive, from G2 snapshot. No alias inference."""
import csv,json,hashlib,sys
from pathlib import Path
from collections import Counter,defaultdict
ROOT=Path(__file__).resolve().parents[1]
BASE=Path(sys.argv[1]); A=BASE/'audit/P02/v2'; C=BASE/'data/catalogue'
def load(p): return json.loads(p.read_text())
def jl(p): return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
def dump(p,v): (ROOT/p).write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
def lines(p,v): (ROOT/p).write_text(''.join(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n' for x in v))
def table(p,rows,keys=None):
    with (ROOT/p).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=keys or list(rows[0]));w.writeheader();w.writerows(rows)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(p):
    d=p.read_bytes();return hashlib.sha1(b'blob '+str(len(d)).encode()+b'\0'+d).hexdigest()
items=jl(A/'candidate_items.jsonl'); byuid={x['uid']:x for x in items}; bylabel={x['label']:x for x in items if x['kind'] in {'schema_variable','extension_schema','interface_schema'}}
contracts={x['uid']:x for p in (A/'item_contracts').glob('*.jsonl') for x in jl(p)}
reg=load(C/'registre_individu_arbitre.json'); historical={x['id']:x for x in reg['individual_items']}; comp={x['id']:x for x in load(C/'individual_compilation.json')['items']}; M=load(A/'M40_port_spec.json')['contracts']; reviews={x['uid']:x for x in jl(A/'variant_review_status.jsonl')}
# Explicit ID decisions after inspecting historical form, domain and M40 read/write roles.
owned_ind='''absorption_toxique[agent] besoin_actif[besoin] capacite_fonctionnelle[organe] charge_toxique[agent] douleur etat_conscience excretion[ressource] exposition_infectieuse_cumulee[agent] exposition_radiative_cumulee exposition_toxique_cumulee[agent] fatigue ingestion[ressource] integrite_organe[organe] masse_tissus[tissu] puissance_effort puissance_metabolique regime_besoin[besoin] reserve_eau_corporelle reserve_energie_metabolique reserve_micronutriments[nutriment] reserve_oxygene_disponible reserve_substrats[nutriment] seuil_besoin_entree[besoin] seuil_besoin_sortie[besoin] seuil_danger_entree[fonction] seuil_danger_sortie[fonction] sommeil_manquant temperature_centrale duree_dans_regime[besoin] instant_entree_regime[besoin] variantes_somatiques[tissu,marqueur]'''.split()
owned={f'individu.{x}' for x in owned_ind}|{'extension.composition_compartiment[compartiment,substance]','extension.energie_thermique[compartiment]','extension.phase_circadienne','extension.adaptation_pharmacologique[agent]','extension.flux_compartiment[source,destination,substance,processus]','interface.dose_usage[personne,produit,periode]','interface.manque[personne,agent]'}
shared_ind='''capacite_reproductive etat_gestation developpement_effectif[fonction] charge_pathogene[agent_variant] clairance_pathogene[agent_variant] production_pathogene[agent_variant] memoire_immunitaire[cible] genotype_initial[marqueur] milieu_respire temperature_locale pression_locale protections_effectives[exposition] illuminance_recue intensite_sonore_recue charge_stress attention_disponible mobilite_effective actions_physiquement_faisables part_temps_repos part_temps_soin_recu part_temps_soin_donne temps_disponible duree_confirmation[transition] refractarite_restante[transition]'''.split()
shared={f'individu.{x}' for x in shared_ind}|{'extension.champ_radiatif[cellule,spectre]','extension.activites_executees[personne]','extension.calendrier_operations','extension.temps_physique','extension.parametres_forme[forme,sortie,contexte]','interface.etat_usage[personne,produit]'}
assert not (owned-set(bylabel)),owned-set(bylabel)
owned_u={bylabel[x]['uid'] for x in owned}; shared_u={bylabel[x]['uid'] for x in shared if x in bylabel}
roles=defaultdict(list)
for m in M:
    for key in ['read_schema_ids','write_schema_ids','projection_schema_ids']:
        for name in m[key]:roles[name].append(m['id']+':'+key.removesuffix('_schema_ids'))
# Direct boundaries only, not all structural ancestors or a transitive SCC as OWNED.
for m in M:
    if m['id'] in {'M01','M07','M08','M09','M22','M24','M33'}:
        for key in ['read_schema_ids','write_schema_ids','projection_schema_ids']:
            if set(m[key])&owned or m['id'] in {'M07','M08','M09','M33'}:
                for name in m[key]:
                    if name in bylabel and name not in owned:shared_u.add(bylabel[name]['uid'])
for x in owned_u:
    for parent in contracts[x].get('parents',[]):
        if parent in byuid and parent not in owned_u:shared_u.add(parent)
shared_u-=owned_u
scc=load(A/'scc_plan.json'); comp_index={}
for section,value in scc.items():
    if isinstance(value,dict):
        for idx,grp in enumerate(value.get('components',[])):
            if len(grp)>1:
                for uid in grp:comp_index.setdefault(uid,[]).append(f'{section}:{idx}:{len(grp)}')
# Candidate variants with actual comparison to core or direct M07 typed family: retain OPEN, never auto-promote.
sc=[]; ports=[]; funcs=[]; gaps=[]; keep=[]
for x in items:
    u=x['uid']; name=x['label']; c=contracts[u]; h=historical.get(name,{}); cp=comp.get(name,{}); k=cp.get('kernel_id'); hist_status=cp.get('compile_status',''); family=c.get('source_family') or ''
    variant_links=set(reviews.get(u,{}).get('historical_candidates',[]))&owned_u
    mech=set(c.get('mechanism_families',[]));
    if u in owned_u:
        status='KEEP' if hist_status=='EXECUTABLE_CONTRACT' else 'OWNED'; why='Explicit historical output/form and role review; preserve existing executable operator if any'
    elif u in shared_u:status='SHARED_PORT';why='Direct declared boundary or parent; not owned by P05-A'
    elif x['kind']=='operator_contract':status='CONTEXT';why='Generic kernel KEEP unchanged; not a biological law'
    elif variant_links or ('M07' in mech and x['layer']=='individu' and x['kind']!='schema_variable'):
        status='OPEN';why='Comparison/typed mechanism candidate; no identity or owner promotion; semantic review incomplete'
    elif x['kind']=='schema_variable' and family in {'stocks_biologiques','environnement_et_expositions','sante','soin_et_reproduction_sociale'}:status='CONTEXT';why='Adjacent historical family; no law in this lot without explicit owner'
    else:status='OUT_OF_SCOPE';why='No selected output or direct supported boundary in this limited pass; retain candidate'
    sc.append(dict(uid=u,source_id=x['source_id'],label=name,kind=x['kind'],layer=x['layer'],status=status,reason=why,authority=c.get('authority_candidate'),family=family,form=h.get('form',''),kernel=k or '',compile_status=hist_status,dimension=c.get('dimension_candidate'),mechanisms=';'.join(sorted(mech)),roles=';'.join(roles[name]),owner=c.get('owner_candidate',''),scc=';'.join(comp_index.get(u,[])),comparison_uids=';'.join(sorted(variant_links))))
    if u in owned_u:
        model_status='KEEP_OPERATOR' if status=='KEEP' else 'BLOCKED_LAW_OR_BINDING'
        funcs.append(dict(item_uid=u,schema_id=name,authority=c.get('authority_candidate'),domain=c.get('domain'),unit_status=c.get('dimension_candidate'),historical_kernel=k,disposition=model_status,source='G2 v2 + individual_compilation.json',parents=c.get('parents',[]),role='projection or original contract; no new canonical write',calibration='not empirically validated',instance_port_status='OPEN',blockers=cp.get('blockers',[]),simulation='preserve domain and owner; no unbound coefficients',game='use as read-only observable or explicit action consequence, not new authority'))
        keep.append(dict(uid=u,label=name,disposition=model_status,proof=hist_status or 'G2 existing source',delta='none'))
        if status!='KEEP':gaps.append(dict(uid=u,label=name,gap='constitutive law, source parameters or exact instance binding',next='see family experimental recipes; do not promote synthetic fit'))
    if status in {'OWNED','KEEP','SHARED_PORT'}:
        ports.append(dict(item_uid=u,schema_id=name,authority=c.get('authority_candidate'),owner=c.get('owner_candidate'),domain=c.get('domain'),dimension=c.get('dimension_candidate'),mechanism_roles=roles[name],parents=c.get('parents',[]),temporal=c.get('horizon'),scope_status=status,instance_binding='OPEN',source='G2 v2 M40 and item_contracts; documentary roles not proof'))
for k in ['capacite_reproductive','etat_gestation','developpement_effectif[fonction]','charge_pathogene[agent_variant]','memoire_immunitaire[cible]']:
    assert bylabel['individu.'+k]['uid'] not in owned_u
assert len(items)==len(byuid)==len(contracts)==3632
assert len(reg['individual_items'])==158 and len(comp)==158
assert sum(1 for x in comp.values() if 'BLOCKED' in x['compile_status'])==95
assert len(load(C/'kernel_contracts.json')['kernels'])==26
assert all(not x['selection_final'] for x in items)
assert all(p['item_uid'] in byuid for p in ports)
counts=Counter(x['status'] for x in sc)
table('scope_items.csv',sc);lines('port_bindings.jsonl',ports);lines('function_registry.jsonl',funcs);table('keep_or_delta.csv',keep);table('empirical_gaps.csv',gaps)
# Full G2 entries preserved; this is scope qualification, not an item-selection delta.
(ROOT/'g2_delta.jsonl').write_text('')
dump('scope.json',dict(version='P05-A.v1',counts=counts,scope='physiology, needs, metabolism, organs, received exposure and physiological care effect',classification='direct historical scope qualified; OPEN variants are unresolved, OUT_OF_SCOPE is provisional for other variants, not rejection',protected=158,kernels=26,blocked_baseline=95,owned_uids=sorted(owned_u),shared_uids=sorted(shared_u),scc_note='structural SCC only; no algebraic cycle inferred',unresolved='instance bindings and variant family ownership; intra-host boundary shared with E',selection_final=False))
print('scope',dict(counts),'owned+KEEP',len(owned_u),'shared',len(shared_u),'function entries',len(funcs))
print('G2',len(items),'kernel',26,'individual',158,'blocked',95)
for name in ['candidate_items.jsonl','historical_schema_fields.json','mechanism_contracts_candidates.jsonl','producer_role_rules.json','item_contracts/individu.jsonl']:
 print('blob',name,blob(A/name))
