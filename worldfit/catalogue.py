"""Catalogue execution and verification of the delivered offline bundle.

This verifies concrete software contracts, not causal truth or a connected world.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path
import importlib.util

from .pipeline import ROOT,read_json,write_json,digest,exact_domain_checks,object_digest
from .runtime import number,ModelError


def compile_inputs(data_root=None):
    """Compile versioned semantic choices with the delivered trusted compiler."""
    root=Path(data_root or ROOT/'data');folder=root/'catalogue'
    code=ROOT/'data/catalogue/compile_catalogue.py'
    spec=importlib.util.spec_from_file_location('worldfit_catalogue_compiler',code)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    result=module.compile_catalogue(folder/'registre_individu_arbitre.json',
        folder/'semantic_choices.json',folder/'fixtures_spec.json',
        folder/'external_schema_index.json',folder/'kernel_contracts.json',folder)
    if result['overall_contract_gate']!='PASS':
        raise ValueError('Catalogue compilation failed its contract gate')
    return result


def item_by_id(item_id,data_root=None):
    root=Path(data_root or ROOT/'data')
    matches=[i for i in read_json(root/'catalogue/individual_compilation.json')['items'] if i['id']==item_id]
    if len(matches)!=1:raise ValueError('Unknown or duplicate catalogue item: '+item_id)
    return matches[0]


def execute_catalogue_item(item_id,inputs,params=None,data_root=None):
    from .kernels import execute_item
    return execute_item(item_by_id(item_id,data_root),inputs,params)


def pending_work(compiled):
    """Prioritize unresolved contracts by their named downstream reach, not game value."""
    reverse=defaultdict(set)
    for item in compiled['items']:
        for parent in item.get('source_parent_ids',[]):reverse[parent].add(item['id'])
    pending=[]
    for item in compiled['items']:
        if item.get('item_executable_from_supplied_ports'):continue
        seen=set();frontier=list(reverse[item['id']])
        while frontier:
            descendant=frontier.pop()
            if descendant==item['id'] or descendant in seen:continue
            seen.add(descendant);frontier.extend(reverse[descendant])
        pending.append({'id':item['id'],'family':item['family'],'status':item['compile_status'],
                        'blockers':item.get('blockers',[]),'parents':item.get('source_parent_ids',[]),
                        'downstream_item_count':len(seen),'kernel_candidate':item.get('kernel_id'),
                        'unknown_values_replaced_by_zero':False})
    pending.sort(key=lambda i:(-i['downstream_item_count'],i['id']))
    return {'ordering':'decreasing downstream named-item reach; stable ID breaks ties; not an empirical importance score',
            'scope':'unresolved full item contracts; a candidate subkernel does not complete the item',
            'count':len(pending),'items':pending}


def audit_bundle(data_root=None,output=None):
    from . import kernels
    root=Path(data_root or ROOT/'data');output=Path(output or ROOT/'results')
    compiled=read_json(root/'catalogue/individual_compilation.json')
    compilation_receipt=read_json(root/'catalogue/compile_summary.json')
    source=read_json(root/'catalogue/registre_individu_arbitre.json')
    checks=[]
    def check(name,condition,detail=None):
        checks.append({'name':name,'passed':bool(condition),'detail':detail})
    source_ids=[i['id'] for i in source['individual_items']]
    compiled_ids=[i['id'] for i in compiled['items']]
    check('catalogue_item_set_preserved',set(source_ids)==set(compiled_ids))
    check('catalogue_ids_unique',len(compiled_ids)==len(set(compiled_ids)))
    check('catalogue_source_hash',compiled['source_sha256']==digest(root/'catalogue/registre_individu_arbitre.json'))
    counts=dict(sorted(Counter(i['compile_status'] for i in compiled['items']).items()))
    check('catalogue_counts_recomputed',counts==compiled['counts'],counts)
    for item in compiled['items']:
        if item.get('item_executable_from_supplied_ports'):
            check('registered_kernel:'+item['id'],item.get('kernel_id') in kernels.KERNELS)
    fixture_doc=read_json(root/'catalogue/fixtures_synthetiques.json')
    fixtures=kernels.run_fixtures(fixture_doc['fixtures'],{i['id']:i for i in compiled['items']})
    check('kernel_contract_fixtures',fixtures['status']=='PASS',{'count':len(fixtures['results'])})
    check('kernel_source_matches_catalogue',digest(root/'catalogue/kernels_reference.py')==digest(Path(kernels.__file__)))
    manifest_path=output/'manifest.json'
    manifest=read_json(manifest_path) if manifest_path.exists() else None
    check('manifest_present',manifest is not None)
    models={}
    if manifest:
        for relative,expected in manifest.get('source_files',{}).items():
            path=root/relative
            check('input_artifact_hash:'+relative,path.exists() and digest(path)==expected)
        for id_,entry in manifest['models'].items():
            path=output/entry['file']
            check('model_file_present:'+id_,path.exists())
            if not path.exists():continue
            check('model_hash:'+id_,digest(path)==entry['sha256'])
            try:models[id_]=read_json(path)
            except Exception as exc:check('model_json:'+id_,False,str(exc))
        stale=manifest.get('stale_models',{})
        check('no_stale_dependencies',not stale,stale)
        for id_,model in models.items():
            try:
                for dep,expected in model.get('dependencies',{}).items():
                    check('dependency_hash:'+id_+'<-'+dep,dep in models and object_digest(models[dep])==expected)
                if model['kind']=='rational_regression':
                    finite=all(s.get('minimum') is not None and s.get('maximum') is not None or 'categories' in s for s in model['inputs'].values())
                    if finite:
                        previous=next((models[d] for d in model.get('dependencies',{}) if d in models),None)
                        exact_domain_checks(model,previous)
                        check('finite_domain_contract:'+id_,True)
                elif model['kind']=='categorical_table':
                    order=model['category_order']
                    if len(order)!=len(set(order)):raise ModelError('Duplicated category in order')
                    for context,entry in model['contexts'].items():
                        probabilities={k:number(v) for k,v in entry['probabilities'].items()}
                        if set(probabilities)!=set(order):raise ModelError('Category-order support mismatch')
                        if any(p<0 or p>1 for p in probabilities.values()) or sum(probabilities.values())!=1:
                            raise ModelError('Invalid probability simplex: '+context)
                    check('table_simplex:'+id_,True)
            except Exception as exc:check('frozen_model_contract:'+id_,False,str(exc))
        for path in (output/'fits').glob('*.json'):
            fit=read_json(path)
            if fit['id'] not in models:continue
            data_file=root/fit['source_file']
            check('fitted_source_hash:'+fit['id'],data_file.exists() and digest(data_file)==fit['source_sha256'])
    work=pending_work(compiled)
    game_adapter={'status':'ABSENT','scope':'individual game adapter'}
    if (ROOT/'worldfit/game_core.py').exists():
        game_adapter['status']='IMPLEMENTED_NOT_VERIFIED_IN_THIS_OUTPUT'
        game_receipt=output/'game/verification.json'
        if game_receipt.exists():
            receipt=read_json(game_receipt)
            current=bool(receipt.get('source_files')) and all((ROOT/path).exists() and digest(ROOT/path)==expected for path,expected in receipt.get('source_files',{}).items())
            game_adapter.update(status='CONNECTED_AND_EXECUTED' if current and receipt.get('status')=='PASS' else 'RECHECK_REQUIRED',
                                receipt=str(game_receipt.relative_to(output)),source_hashes_current=current,
                                receipt_sha256=digest(game_receipt))
    report={'software_contract_status':'PASS' if all(c['passed'] for c in checks) else 'FAIL',
            'world_engine_status':'INCOMPLETE_OTHER_LAYERS' if game_adapter['status']!='ABSENT' else 'INCOMPLETE_ADAPTER_ABSENT',
            'individual_game_adapter':game_adapter,
            'empirical_causal_validation':'NOT_CLAIMED',
            'catalogue_item_count':len(compiled_ids),'catalogue_counts':counts,
            'executable_kernel_count':len(kernels.KERNELS),'kernel_fixture_count':len(fixtures['results']),
            'item_binding_fixture_count':compilation_receipt['item_binding_fixture_count'],
            'executable_items_without_individual_fixture':compilation_receipt['executable_items_without_individual_fixture'],
            'unresolved_full_item_contracts':work['count'],'checks':checks,
            'scope':'offline artifact integrity, declared domains, exact tables, kernel fixtures and dependency hashes; connected game validation has a separate receipt; no whole-world proof'}
    write_json(output/'checks/catalogue_fixtures.json',fixtures)
    write_json(output/'checks/bundle_audit.json',report)
    write_json(output/'work_queue.json',work)
    return report
