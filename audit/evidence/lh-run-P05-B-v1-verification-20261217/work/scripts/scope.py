"""Read exact G2 snapshot, produce provisional per-UID scope and scoped interfaces.
Never writes the source tree. Historical candidates remain immutable."""
import argparse, csv, json, hashlib, collections
from pathlib import Path

def loadl(p): return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
def dump(p,x): p.write_text(json.dumps(x,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
def jsonl(p, rows): p.write_text(''.join(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n' for x in rows))
def csvout(p,rows):
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def main(root,out):
    g=root/'audit/P02/v2'; a=loadl(g/'candidate_items.jsonl'); items={x['uid']:x for x in a}; assert len(a)==len(items)==3632
    cs={x['uid']:x for p in (g/'item_contracts').glob('*.jsonl') for x in loadl(p)}; assert set(cs)==set(items)
    corefamilies={'monnaies_de_decision','monnaies_de_decision_derivees','information_et_planification'}
    sharednames={'secrets_connus[proposition]','temps_disponible','preference_activite[acte]','preference_sensorielle[modalite]','confiance[personne,domaine]','seuil_confiance_action[acte]','seuil_refus[acte]','croyance[proposition]','provenance_croyance[proposition]','observations_disponibles','preuves_disponibles','derniere_information[objet]','part_temps_apprentissage','normes_interiorisees[norme]','consentement[partenaire,acte]','accessibilite_signal[modalite]','engagements_calendaires','satisfaction_activite[acte]'}
    explicit={'attention_disponible','vitesse_apprentissage[competence]','vitesse_oubli[competence]','competence_effective[competence]','repertoire_gestes[competence]','actions_ratees[contexte,action]','actions_reussies[contexte,action]','temps_deliberation','horizon_projection','inertie_revision','aversion_incertitude','compteur_evaluations_decision'}
    focusM={'M10','M12','M13','M38'}; adjacentM={'M02','M11','M31','M33'}
    ports=json.loads((g/'M40_port_spec.json').read_text())['contracts']; selected_ports=[p for p in ports if p['id'] in focusM|adjacentM]
    names=set(n for p in selected_ports for k in ('read_schema_ids','write_schema_ids','projection_schema_ids','review_write_ids','review_projection_ids') for n in p.get(k,[])); rows=[]; core=set(); shared=set()
    for uid,x in items.items():
        c=cs[uid]; label=x['label']; name=label.split('.',1)[-1]; fam=c.get('source_family'); m=set(c.get('mechanism_families') or [])
        if x['layer']=='individu' and fam and (name in sharednames): st,why='SHARED_PORT','Interface reçue/partagée; pas de nouveau producteur.';shared.add(uid)
        elif x['layer']=='individu' and fam and (fam in corefamilies or name in explicit): st,why='OWNED','Sortie cognitive historique ou instrument, rôles M et domaine inspectés.';core.add(uid)
        elif label in names: st,why='SHARED_PORT','Occurrence exacte dans les contrats M sélectionnés; autorité à lier.';shared.add(uid)
        elif m & focusM: st,why='CONTEXT','Participation documentaire ou rôle dans M10/M12/M13/M38, non preuve de causalité.'
        else: st,why='OPEN','Hors noyau vérifié; non-classé définitivement; aucune suppression.'
        rows.append(dict(uid=uid,label=label,layer=x['layer'],kind=x['kind'],family=fam or '',authority=c.get('authority_candidate'),domain=c.get('domain'),mechanisms=';'.join(sorted(m)),role=st,reason=why,source_id=x['source_id']))
    # Add immediate structural parents for explicit core, but never declare authority from edges.
    parent_ids={p for u in core for p in cs[u].get('parents',[]) if p in items};
    for r in rows:
        if r['uid'] in parent_ids and r['role']=='OPEN':r.update(role='CONTEXT',reason='Parent documentaire déclaré d’une sortie OWNED; qualification causale ouverte.')
    hist=json.loads((root/'data/catalogue/registre_individu_arbitre.json').read_text())['individual_items']; assert len(hist)==158
    comp=json.loads((root/'data/catalogue/individual_compilation.json').read_text())['items']; print('compilation',type(comp),len(comp))
    if isinstance(comp,list): bycomp={v.get('id',v.get('item_id')):v for v in comp}
    else: bycomp=comp
    scc=json.loads((g/'scc_plan.json').read_text()); sc=[]
    for name in ('structural_candidate','instantaneous_projection_candidate','initialization'):
        section=scc[name]; components=section['components'];
        for i,comp0 in enumerate(components):
            members=comp0.get('members',comp0.get('nodes',[])) if isinstance(comp0,dict) else comp0
            if len(members)>1 and set(members)&core:sc.append({'graph':name,'id':i,'size':len(members),'core_members':sorted(set(members)&core),'all_members':members,'qualification':'candidate graph only; not a physical instantaneous SCC'})
    edgefile=g/'dependency_edges.csv'; edges=[r for r in csv.DictReader(edgefile.open()) if r['from_uid'] in core or r['to_uid'] in core]
    csvout(out/'scope_items.csv',rows); csvout(out/'evidence/core_edges.csv',edges); dump(out/'evidence/core_scc.json',sc); jsonl(out/'evidence/owned_item_contracts.jsonl',[cs[u] for u in sorted(core)]); dump(out/'evidence/M_ports.json',selected_ports)
    bylabel={r['label']:r for r in rows if r['role']=='OWNED'}
    csvout(out/'keep_or_delta.csv',[{'historical_id':h['id'],'g2_uid':bylabel.get(h['id'],{}).get('uid',''),'status':'KEEP_SOURCE_NO_CHANGE','scope':'OWNED' if h['id'] in bylabel else 'not owned by verified slice','reason':'historical item retained; no refit or semantic mutation'} for h in hist]);
    # Scope only binds exact schema names, not runtime instances.
    byname={}; ambiguous=set()
    for v in items.values():
        if v['kind'] not in ('schema_variable','extension_schema','interface_schema','view_schema'):continue
        if v['label'] in byname: ambiguous.add(v['label'])
        byname[v['label']]=v['uid']
    for name in ambiguous: byname.pop(name,None)
    portrows=[]
    for p in selected_ports:
        for k in ('read_schema_ids','write_schema_ids','projection_schema_ids','review_write_ids','review_projection_ids'):
            for n in p.get(k,[]):portrows.append({'mechanism':p['id'],'role':k,'schema_id':n,'uid':byname.get(n),'candidate_owner':p.get('owner'),'status':'STRUCTURAL_ONLY' if n in byname else 'OPEN_UNRESOLVED_SCHEMA_UID','runtime_binding':'OPEN'})
    jsonl(out/'port_bindings.jsonl',portrows)
    counts=collections.Counter(r['role'] for r in rows); dump(out/'scope.json',{'lot':'P05-B','version':'v1','status':'PARTIAL_STRUCTURAL_SLICE','g2_count':len(items),'historical_keep':len(hist),'role_counts':counts,'core_mechanisms':sorted(focusM),'adjacent_mechanisms':sorted(adjacentM),'owned_uid':sorted(core),'shared_uid':sorted(shared),'candidate_scc':[{k:v for k,v in x.items() if k!='all_members'} for x in sc],'port_occurrences':len(portrows),'unresolved_port_uid':sum(p['uid'] is None for p in portrows),'limits':'Explicit historical schema core + exact M boundary; variant classification OPEN rather than final exclusion; no runtime binding; no item deletion.'})
    print(dict(counts), 'core edges',len(edges),'SCC',[(x['graph'],x['size'],len(x['core_members'])) for x in sc], 'ports',len(portrows))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.source,a.out)
