"""Reproducible, one-output-at-a-time fitting and evidence compilation."""
from __future__ import annotations
from collections import Counter
import csv
from fractions import Fraction
import hashlib
import itertools
import json
import math
from pathlib import Path
import platform
import sys

from .runtime import number,ratio,decimal_text,term_value,evaluate,sample_table,sample_quantiles,witnesses_hold,validate_basis,validate_witness,ModelError

ROOT=Path(__file__).resolve().parents[1]


def read_json(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def canonical(obj):return (json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def object_digest(obj):return hashlib.sha256(canonical(obj)).hexdigest()
def write_json(path,obj):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    payload=canonical(obj)
    if path.exists() and path.read_bytes()==payload:return
    tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_bytes(payload);tmp.replace(path)
def rows(path):
    with Path(path).open(encoding='utf-8',newline='') as handle:
        return list(csv.DictReader(handle))


def partition(data, group_field, split_field=None):
    """All rows sharing an evidence group stay in a single partition."""
    result={'train':[],'validation':[],'test':[]}
    declared={}
    if split_field:
        for r in data:
            g=r[group_field];s=r[split_field]
            if s not in result:raise ValueError('Unknown split')
            if g in declared and declared[g]!=s:raise ValueError('LEAKAGE: one evidence group appears in different partitions')
            declared[g]=s;result[s].append(r)
    else:
        def group_key(x):
            try:return (0,number(x))
            except ModelError:return (1,str(x))
        groups=sorted(set(r[group_field] for r in data),key=group_key)
        for i,g in enumerate(groups):declared[g]='validation' if i%5==1 else 'test' if i%5==3 else 'train'
        for r in data:result[declared[r[group_field]]].append(r)
    if not all(result.values()):raise ValueError('Separate nonempty training, selection, and test partitions are required')
    # A renamed group must not conceal a copied measurement.
    if data and 'observation_uid' in data[0]:
        seen={}
        for s,rr in result.items():
            for r in rr:
                uid=r['observation_uid']
                if uid in seen and seen[uid]!=s:raise ValueError('LEAKAGE: copied observation across partitions')
                seen[uid]=s
    return result,declared


def basis_for(job, family):
    kind=family.get('kind') if isinstance(family,dict) else None
    if kind not in {'explicit','linear','hinges'}:
        raise ValueError(f'Unknown model family kind: {kind!r}')
    if kind=='explicit':
        basis=family['basis']
        validate_basis(input_specs(job),basis)
        return basis
    lo,hi=map(number,job['domain'])
    basis=[{'kind':'constant'},{'kind':'linear','feature':job['feature'],'offset':ratio(lo),'scale':ratio(hi-lo)}]
    if kind=='hinges':
        for k in family['knots']:
            basis.append({'kind':'hinge','feature':job['feature'],'knot':str(k),'scale':ratio(hi-lo)})
    return basis


def critical_points(model):
    key=next(iter(model['inputs']))
    spec=model['inputs'][key]
    pts={number(spec['minimum']),number(spec['maximum'])}
    pts.update(number(b['knot']) for b in model['basis'] if b['kind']=='hinge')
    return sorted(pts)


def input_specs(job):
    if 'inputs' in job:
        return {k:{kk:vv for kk,vv in v.items() if kk!='source_column'} for k,v in job['inputs'].items()}
    return {job['feature']:{'unit':job['input_unit'],'minimum':job['domain'][0],'maximum':job['domain'][1]}}


def row_inputs(job,row):
    if 'inputs' in job:
        return {k:row[v.get('source_column',k)] for k,v in job['inputs'].items()}
    return {job['feature']:row[job['source_feature']]}


def critical_contexts(model,other=None,limit=100000):
    specs=model['inputs'];values={}
    if other and specs!=other['inputs']:
        raise ValueError('Coupled outputs must declare identical domains and units')
    for candidate in [model,other] if other else [model]:
        validate_basis(candidate['inputs'],candidate['basis'])
    for key,spec in specs.items():
        if 'categories' in spec:
            values[key]=list(spec['categories']);continue
        if spec.get('minimum') is None or spec.get('maximum') is None:
            raise ValueError('Finite domain needed for a whole-domain fit certificate')
        points={number(spec['minimum']),number(spec['maximum'])}
        for m in [model,other] if other else [model]:
            for term in m['basis']:
                if term['kind']=='hinge' and term['feature']==key:points.add(number(term['knot']))
                if term['kind']=='product' and term['feature']==term['other_feature']:
                    raise ValueError('Basis not multi-affine on declared cells')
        if any(p<number(spec['minimum']) or p>number(spec['maximum']) for p in points):
            raise ValueError('Basis knot lies outside input domain')
        values[key]=sorted(points)
    size=math.prod(map(len,values.values()))
    if size>limit:raise ValueError(f'Whole-domain certificate needs {size} vertices; configured budget {limit} exceeded; no sampled proof substituted')
    keys=sorted(values)
    return [dict(zip(keys,v)) for v in itertools.product(*(values[k] for k in keys))]


def basis_row(basis,values):return [float(term_value(t,values)) for t in basis]


def check_witness_contract(job):
    if not job.get('emits_observable_event'):return
    required=job.get('required_effective_factors',[])
    semantic=job.get('semantic_factor_ids',{})
    if len(set(semantic.get(x,x) for x in required))<2:
        raise ValueError('Observable emission requires two nonredundant semantic factors')
    inputs=input_specs(job)
    if not set(required)<=set(inputs):
        raise ValueError('Required effective factors must be declared inputs')
    witnessed=set()
    for w in job.get('witnesses',[]):
        validate_witness(w,inputs)
        changed={k for k in w['before'] if w['before'][k]!=w['after'][k]}
        declared=set(w.get('intervention_closure',[w.get('factor')]))
        if changed!={w.get('factor')}:
            raise ValueError('Local arity certification requires changing exactly the declared factor; co-changes need explicit world-engine mediation')
        if not changed or not changed<=declared or w.get('factor') not in changed:
            raise ValueError('Witness does not isolate its declared intervention')
        witnessed.add(w['factor'])
    if not set(required)<=witnessed:raise ValueError('Missing effective-factor witness')
    if not job.get('player_entries'):raise ValueError('No player intervention port declared for emitting relation')


def numeric_row(basis,key,value):return [float(term_value(t,{key:value})) for t in basis]


def model_constraints(job,basis,previous=None):
    prototype={'inputs':input_specs(job),'basis':basis}
    points=critical_contexts(prototype,previous,job.get('certificate_vertex_budget',100000))
    constraints=[]
    for point in points:
        v=basis_row(basis,point)
        label=json.dumps({k:str(v) for k,v in point.items()},sort_keys=True)
        constraints.append({'coefficients':v,'lower':float(number(job['output_bounds'][0])),'upper':float(number(job['output_bounds'][1])),'label':'range@'+label})
        if previous:
            constraints.append({'coefficients':v,'lower':float(evaluate(previous,point)),'upper':None,'label':'frozen_lower_quantile@'+label})
    for w in job.get('witnesses',[]):
        validate_witness(w,prototype['inputs'])
        before=basis_row(basis,w['before']);after=basis_row(basis,w['after'])
        if w['kind']=='effect':
            direction=float(number(w.get('direction',1)))
            constraints.append({'coefficients':[direction*(b-a) for a,b in zip(before,after)],'lower':float(number(w['minimum_effect'])),'upper':None,'label':w['id']})
        elif w['kind']=='threshold':
            if not w.get('margin'):raise ValueError('Threshold fitting witness needs an explicit numerical/design margin')
            constraints.extend([
              {'coefficients':before,'lower':None,'upper':float(number(w['threshold'])-number(w['margin'])),'label':w['id']+'_before'},
              {'coefficients':after,'lower':float(number(w['threshold'])),'upper':None,'label':w['id']+'_after'}])
    return constraints


def export_model(job,basis,coefs,family,regularization):
    return {'schema_version':'1','id':job['id'],'kind':'rational_regression','target':job['target'],
      'inputs':input_specs(job),
      'output_unit':job['output_unit'],'output_bounds':job['output_bounds'],'basis':basis,
      'coefficients':[format(float(x),'.17g') for x in coefs],
      'family':family,'regularization':str(regularization),'coefficient_rounding':'17 significant decimal digits; exact rational evaluation afterwards',
      'evidence_kind':job['evidence_kind'],'source_url':job.get('source_url'),'source_sheet':job.get('source_sheet'),
      'usage':job['usage'],'forbidden_claims':job['forbidden_claims'],
      'prediction_is_event_emission':bool(job.get('emits_observable_event')),'causal_incidence_validated':False,
      'local_witness_contract':job.get('required_effective_factors',[])}


def metrics(model,data,job):
    errors=[float(evaluate(model,row_inputs(job,r)))-float(r[job['target']]) for r in data]
    return {'n_contexts':len(errors),'mae':sum(map(abs,errors))/len(errors),
       'rmse':math.sqrt(sum(e*e for e in errors)/len(errors)),'max_abs_error':max(map(abs,errors)),
       'unit':job['output_unit'],'sampling_uncertainty':'not supplied in source; not invented'}


def exact_domain_checks(model,previous=None,witnesses=()):
    points=critical_contexts(model,previous)
    for context in points:
        y=evaluate(model,context)
        if previous and y<evaluate(previous,context):
            raise ModelError('EXPORT_BREAKS_QUANTILE_ORDER')
    witnesses_result=witnesses_hold(model,witnesses)
    if not all(w['passed'] for w in witnesses_result):raise ModelError('EXPORT_BREAKS_INCIDENCE')
    return {'whole_domain_method':'vertices of bounded cells split at every fixed knot; declared basis multi-affine within each cell',
      'critical_contexts':[{k:str(v) for k,v in p.items()} for p in points],'quantile_order':previous is not None,
      'witnesses':witnesses_result,'synthetic_witnesses_are_empirical_evidence':False}


def check_dependency_partitions(previous,contract):
    """The current dependent-fit protocol requires one identical source/split.

    A frozen predictor can still leak held-out context information. Cross-source
    or differently grouped dependencies therefore need a bridge not implemented
    by this local protocol; they cannot silently inherit a validation claim.
    """
    parent=previous.get('partition_contract')
    required={'source_sha256','group_field','assignments'}
    if not isinstance(parent,dict) or not required<=set(parent):
        raise ValueError('Lower-quantile dependency needs an exported partition contract; refit/re-export it first')
    if (parent['source_sha256']!=contract['source_sha256'] or
            previous.get('source_sha256')!=parent['source_sha256']):
        raise ValueError('cross-source partition bridge required for this lower-quantile dependency')
    if parent['group_field']!=contract['group_field']:
        raise ValueError('Lower-quantile dependency must use the same group_field; an explicit partition bridge is required')
    if parent['assignments']!=contract['assignments']:
        raise ValueError('Lower-quantile dependency must use the same partition assignments; an explicit partition bridge is required')


def fit_job(job,data_root,output,previous=None):
    from .fitter import fit_constrained
    import numpy as np
    import scipy
    check_witness_contract(job)
    dependency=job.get('lower_quantile_model')
    if dependency and (previous is None or previous.get('id')!=dependency):
        raise ValueError('Declared lower-quantile dependency must be supplied with its exact model ID')
    if previous is not None and not dependency:
        raise ValueError('An undeclared lower-quantile dependency cannot be introduced silently')
    path=Path(data_root)/job['data_file']
    data=rows(path)
    if any(r.get('evidence_type')=='generated_from_candidate' for r in data):
        raise ValueError('Generated predictions cannot be used as empirical targets')
    splits,assignments=partition(data,job['group_field'],job.get('split_field'))
    source_hash=digest(path)
    partition_contract={'schema_version':'1','source_sha256':source_hash,
                        'group_field':job['group_field'],'split_field':job.get('split_field'),
                        'assignments':assignments,
                        'scope':'same-source evidence-group partition; not independent-population validation'}
    if previous is not None:check_dependency_partitions(previous,partition_contract)
    candidates=[];models=[]
    for family in job['families']:
        basis=basis_for(job,family)
        X=[basis_row(basis,row_inputs(job,r)) for r in splits['train']]
        y=[float(r[job['target']])/float(job['target_scale']) for r in splits['train']]
        # Scale the design too, leaving coefficients in the output's physical unit.
        X=(np.asarray(X)/float(job['target_scale'])).tolist()
        constraints=model_constraints(job,basis,previous)
        for reg in job['regularizations']:
            try:
                result=fit_constrained(X,y,regularization=float(reg),constraints=constraints)
                if result.get('success') is False or result.get('coefficients') is None:
                    raise ValueError('QP_REJECTED: '+str(result.get('status'))+' '+str(result.get('message','')))
                model=export_model(job,basis,result['coefficients'],family,reg)
                checks=exact_domain_checks(model,previous,job.get('witnesses',[]))
                val=metrics(model,splits['validation'],job)
                item={'family':family,'regularization':reg,'accepted':True,'validation':val,
                    'solver':{k:v for k,v in result.items() if k!='coefficients'},'export_checks':checks}
                candidates.append(item);models.append((val['rmse'],len(basis),float(reg),model,item))
            except Exception as exc:
                candidates.append({'family':family,'regularization':reg,'accepted':False,'error':str(exc)})
    if not models:raise RuntimeError('No candidate passed fit and frozen-export checks: '+json.dumps(candidates,ensure_ascii=False))
    models.sort(key=lambda t:(t[0],t[1],t[2]))
    _,_,_,model,selected=models[0]
    # The test partition is inspected only after selecting the family and lambda.
    report={'id':job['id'],'status':'FITTED_SYNTHETIC' if job['evidence_kind'].startswith('synthetic') else 'FITTED_OBSERVATIONAL','job_digest':object_digest(job),
      'source_sha256':source_hash,'source_file':job['data_file'],'partitions':assignments,
      'partition_contract':partition_contract,
      'counts':{k:len(v) for k,v in splits.items()},'selected':selected,'candidates':candidates,
      'test':metrics(model,splits['test'],job),'train':metrics(model,splits['train'],job),
      'other_outputs_retrained':False,'previous_model_sha256':object_digest(previous) if previous else None,
      'test_kind':job.get('test_kind','held-out evidence groups in the supplied dataset; not external population or causal validation'),
      'environment':{'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__}}
    model['source_sha256']=report['source_sha256'];model['job_digest']=report['job_digest']
    model['partition_contract']=partition_contract
    model['dependencies']={dependency:object_digest(previous)} if dependency else {}
    model['fitting_environment']=report['environment']
    model['fitting_code_sha256']={name:digest(Path(__file__).parent/name) for name in ['pipeline.py','fitter.py','runtime.py']}
    output=Path(output);write_json(output/'models'/f"{job['id']}.json",model)
    write_json(output/'fits'/f"{job['id']}.json",report)
    return model,report


def append_journal(output,event):
    """Append an idempotent adjacent event; never edit an earlier journal entry."""
    journal=Path(output)/'journal.jsonl'
    serialized=json.dumps(event,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
    prior=journal.read_text(encoding='utf-8').splitlines() if journal.exists() else []
    if not prior or prior[-1]!=serialized:
        with journal.open('a',encoding='utf-8') as handle:
            handle.write(serialized+'\n')


def refit_one(job,data_root,output,previous=None):
    """Commit one fitted output and mark affected dependents stale, without refitting them."""
    output=Path(output);model_path=output/'models'/f"{job['id']}.json"
    jobs_path=output/'jobs.json';known_jobs=read_json(jobs_path) if jobs_path.exists() else []
    by_id={j['id']:j for j in known_jobs};by_id[job['id']]=job
    # Validate that this edit does not introduce a fitting cycle before any mutation.
    dep=job.get('lower_quantile_model')
    external_dependencies={dep} if dep and dep not in by_id and (previous is not None or (output/'models'/f'{dep}.json').exists()) else set()
    job_order(list(by_id.values()),external_dependencies)
    stale_path=output/'stale_dependencies.json'
    stale=read_json(stale_path) if stale_path.exists() else {}
    if dep in stale:raise ValueError('Lower-quantile model is stale; resolve that dependency first')
    if dep and previous is None:
        previous=read_json(output/'models'/f'{dep}.json')
    old_model=read_json(model_path) if model_path.exists() else None
    if old_model:
        write_json(output/'history/models'/f'{object_digest(old_model)}.json',old_model)
    model,report=fit_job(job,data_root,output,previous)
    new_hash=object_digest(model);changed=old_model is None or object_digest(old_model)!=new_hash
    write_json(output/'history/models'/f'{new_hash}.json',model)
    write_json(output/'history/jobs'/f'{object_digest(job)}.json',job)
    write_json(jobs_path,list(by_id.values()))
    stale.pop(job['id'],None)
    affected=set()
    if changed:
        frontier=[job['id']]
        while frontier:
            parent=frontier.pop()
            for candidate in by_id.values():
                if candidate.get('lower_quantile_model')==parent and candidate['id'] not in affected:
                    affected.add(candidate['id']);frontier.append(candidate['id'])
        for id_ in sorted(affected):
            stale[id_]={'changed_ancestor':job['id'],'new_ancestor_sha256':new_hash,
                        'status':'RECHECK_REQUIRED','automatic_retraining':False}
    write_json(stale_path,stale)
    manifest_path=output/'manifest.json'
    manifest=read_json(manifest_path) if manifest_path.exists() else {'schema_version':'1','models':{},'scope':'single-output fitting session'}
    manifest['models'][model['id']]={'file':f"models/{model['id']}.json",'sha256':new_hash,
                                   'evidence_kind':model['evidence_kind']}
    manifest['model_count']=len(manifest['models'])
    manifest['source_code_sha256']={p.name:digest(p) for p in sorted(Path(__file__).parent.glob('*.py'))}
    manifest['stale_models']=stale
    manifest['aggregate_report_status']='STALE_AFTER_SINGLE_OUTPUT_REFIT'
    manifest['last_operation']={'kind':'single_output_refit','id':model['id'],'other_outputs_retrained':False}
    write_json(manifest_path,manifest)
    # Previously generated aggregate files must not continue to advertise current results.
    summary_path=output/'summary.json'
    if summary_path.exists():
        prior=read_json(summary_path)
        prior['report_status']='STALE_AFTER_SINGLE_OUTPUT_REFIT'
        prior['current_manifest']='manifest.json'
        write_json(summary_path,prior)
    report_path=output/'rapport_execution.md'
    marker='> Rapport agrégé périmé après un ajustement isolé. Lire manifest.json et le nouveau rapport fits/ avant utilisation.\n\n'
    if report_path.exists() and not report_path.read_text(encoding='utf-8').startswith(marker):
        report_path.write_text(marker+report_path.read_text(encoding='utf-8'),encoding='utf-8')
    append_journal(output,{'kind':'single_output_refit','id':model['id'],'job_sha256':object_digest(job),
                           'model_sha256':new_hash,'old_model_sha256':object_digest(old_model) if old_model else None,
                           'stale_dependents':sorted(affected),'other_outputs_retrained':False})
    report['stale_dependents']=sorted(affected)
    return model,report


def default_jobs():
    jobs=[]
    targets=['child_income_q10_rank','child_income_q20_rank','child_income_q25_rank',
             'child_income_median_rank','child_income_q75_rank','child_income_q80_rank',
             'child_income_q90_rank','child_income_mean_rank']
    for prefix,n,source_col,data_file,sheet,cohort in [
      ('insee1990',20,'parent_income_ventile','social/insee_ia73_complement1_rank_by_parent_ventile.csv','Tableau complémentaire 1','1990'),
      ('insee1989_1992',100,'parent_income_centile','social/insee_ia73_complement2_rank_by_parent_centile.csv','Tableau complémentaire 2','1989–1992')]:
        prior=None
        for target in targets:
            suffix=target.removeprefix('child_income_').removesuffix('_rank')
            id_=prefix+'_'+suffix
            job={'id':id_,'target':target,'feature':'parent_rank','source_feature':source_col,
              'input_unit':source_col,'domain':['1',str(n)],'output_unit':'percentile_rank',
              'output_bounds':['0','100'],'target_scale':'100','data_file':data_file,
              'group_field':source_col,'families':[{'kind':'linear'},{'kind':'hinges','knots':[str(1+(n-1)*p) for p in [0.25,0.5,0.75]]}],
              'regularizations':['0.00000001','0.000001','0.0001'],
              'hyperparameter_status':'numerical model-selection settings; not empirical world coefficients',
              'evidence_kind':'observational_conditional_summary','source_url':'https://www.insee.fr/fr/statistiques/fichier/6441712/ia73.xlsx',
              'source_sheet':sheet,'cohort':cohort,
              'usage':'initial_population_conditional_summary_or_calibration_target_only',
              'forbidden_claims':['causal_effect_of_parent_income','deterministic_individual_future_income','validated_transfer_to_other_cohort_or_century'],
              'lower_quantile_model':prior if suffix!='mean' else None}
            jobs.append(job)
            if suffix!='mean':prior=id_
    return jobs


def compile_bmr(data_root,output):
    source=Path(data_root)/'physiology/fao2004_bmr_adult_coefficients.csv'
    data=rows(source);models={}
    for r in data:
        id_='bmr_'+r['id']
        model={'schema_version':'1','id':id_,'kind':'rational_regression','target':'basal_energy_reference',
          'inputs':{'body_mass_kg':{'unit':'kg','minimum':'0','strictly_positive':True,'maximum':None}},
          'basis':[{'kind':'constant'},{'kind':'linear','feature':'body_mass_kg','scale':'1'}],
          'coefficients':[r['intercept_MJ_per_day'],r['slope_MJ_per_kg_day']],
          'output_unit':'MJ/day','source_url':r['source_url'],'source_table':'5.2',
          'source_sha256':digest(source),'evidence_kind':r['evidence_kind'],
          'source_stratum':{'sex_category':r['sex_category_as_source'],'age_min':r['age_years_min_inclusive'],'age_max_exclusive':r['age_years_max_exclusive'] or None},
          'age_boundaries':'half-open routing convention; not biological discontinuities',
          'source_SEE':r['see_MJ_per_day'],'source_n':int(r['n_source']),
          'use_of_SEE':'descriptive prediction error; not assumed Gaussian individual randomness',
          'prediction_is_event_emission':False,'causal_incidence_validated':False,
          'domain_warning':'positive mass is an algebraic domain, not an empirically validated mass range; source is adult basal conditions',
          'usage':'reference basal component; not full metabolism, illness, growth, pregnancy or lactation'}
        models[id_]=model;write_json(Path(output)/'models'/f'{id_}.json',model)
    measurements=rows(Path(data_root)/'physiology/fao2004_table5_10_grouped_measurements.csv')
    comparisons=[]
    for r in measurements:
        start=int(r['age_years_band_as_source'].split('-')[0].replace('>','').replace('+',''))
        band='18_30' if start<30 else '30_60' if start<60 else '60_plus'
        prefix='M' if r['sex_category_as_source']=='male' else 'F'
        model=models[f'bmr_{prefix}_{band}']
        predicted=evaluate(model,{'body_mass_kg':r['mean_body_mass_kg']})
        error=predicted-number(r['mean_BMR_MJ_per_day'])
        comparisons.append({'row_id':r['row_id'],'model':model['id'],'mass_kg':r['mean_body_mass_kg'],
           'observed_mean_BMR_MJ_day':r['mean_BMR_MJ_per_day'],'predicted_MJ_day':ratio(predicted),
           'error_MJ_day':ratio(error),'error_decimal':decimal_text(error)})
    errors=[float(number(x['error_MJ_day'])) for x in comparisons]
    report={'status':'PUBLISHED_FORMULAS_EXECUTED','models':len(models),'measurement_groups':len(comparisons),
      'mae_MJ_day':sum(abs(e) for e in errors)/len(errors),'rmse_MJ_day':math.sqrt(sum(e*e for e in errors)/len(errors)),
      'comparison':'separately published group means; subject overlap with original formula training is unknown',
      'not_claimed':'independent individual clinical validation','rows':comparisons}
    write_json(Path(output)/'checks/bmr_group_comparison.json',report)
    return models,report


def compile_income_table(data_root,output):
    source=Path(data_root)/'social/insee_ia73_fig2_income_mobility_quintiles.csv'
    data=rows(source);contexts={}
    for r in data:
        contexts.setdefault(r['parent_income_quintile'],{})[r['child_income_quintile']]=number(r['probability_as_published'])
    result={}
    for context,p in sorted(contexts.items()):
        total=sum(p.values(),Fraction(0))
        if total<=0 or any(x<0 for x in p.values()):raise ValueError('Invalid published table')
        normalized={k:v/total for k,v in p.items()}
        result[context]={'raw_probabilities':{k:ratio(v) for k,v in p.items()},'raw_sum':ratio(total),
          'probabilities':{k:ratio(v) for k,v in normalized.items()},'correction_required':total!=1,
          'max_absolute_change':ratio(max(abs(normalized[k]-p[k]) for k in p)),
          'policy':'explicit KL projection onto probability simplex; raw data preserved',
          'correction_is_empirical_observation':False}
    model={'schema_version':'1','id':'income_quintile_initialization','kind':'categorical_table','contexts':result,
      'category_order':['1','2','3','4','5'],'source_url':'https://www.insee.fr/fr/statistiques/6441712',
      'source_sha256':digest(source),'evidence_kind':'observational_conditional_table_with_explicit_coherence_projection',
      'usage':'initialization/calibration context only; not a causal mobility transition law during a lifetime',
      'cohort':'1990','child_income_year':2018,'parent_income_year':2010}
    write_json(Path(output)/'models/income_quintile_initialization.json',model)
    return model


def compile_regional_table(data_root,output):
    source=Path(data_root)/'social/insee_ia73_fig4_upward_mobility_by_region.csv'
    data=rows(source);contexts={};missing=[]
    for r in data:
        if not r['upward_mobility_probability']:
            missing.append({'context':r['region_2010_as_published'],'reason':r['missing_reason']});continue
        p=number(r['upward_mobility_probability'])
        contexts[r['region_2010_as_published']]={'probabilities':{'upward':ratio(p),'not_upward':ratio(1-p)}}
    model={'schema_version':'1','id':'income_upward_by_region','kind':'categorical_table','category_order':['upward','not_upward'],
      'contexts':contexts,'missing_contexts':missing,'source_url':'https://www.insee.fr/fr/statistiques/6441712',
      'source_sha256':digest(source),'evidence_kind':'observational_conditional_probability',
      'usage':'conditional initialization/calibration target; not a causal intervention effect',
      'outcome':'child Q5 given parent Q1','cohorts':'1989–1992'}
    write_json(Path(output)/'models/income_upward_by_region.json',model);return model


def joint_quantile_check(models,jobs):
    results=[]
    levels={'q10':Fraction(1,10),'q20':Fraction(1,5),'q25':Fraction(1,4),
            'median':Fraction(1,2),'q75':Fraction(3,4),'q80':Fraction(4,5),'q90':Fraction(9,10)}
    for prefix in ['insee1990','insee1989_1992']:
        pairs=[]
        for job in jobs:
            if not job['id'].startswith(prefix+'_') or job['id'].endswith('_mean'):continue
            suffix=job['id'][len(prefix)+1:]
            if suffix not in levels:raise ValueError('Unknown quantile output in built-in closure check: '+job['id'])
            pairs.append((levels[suffix],models[job['id']]))
        if len(pairs)!=len(levels) or {p for p,_ in pairs}!=set(levels.values()):
            raise ValueError('Complete quantile grid required for built-in inverse-CDF closure check')
        pairs.sort(key=lambda pair:pair[0])
        ordered=[m for _,m in pairs]
        mean_model=models.get(prefix+'_mean')
        compared=ordered+([mean_model] if mean_model is not None else [])
        if any(set(m['inputs'])!={'parent_rank'} for m in compared):
            raise ValueError('Built-in quantile closure check requires the single parent_rank input')
        for m in compared[1:]:
            critical_contexts(ordered[0],m)
            if m.get('output_unit')!=ordered[0].get('output_unit'):
                raise ValueError('Quantile and mean outputs must have identical units')
        points=sorted(set().union(*(set(critical_points(m)) for m in compared)))
        min_gap=None
        maximum_mean_gap=None;mean_gap_context=None
        for x in points:
            ys=[evaluate(m,{'parent_rank':x}) for m in ordered]
            for a,b in zip(ys,ys[1:]):
                if a>b:raise ValueError('Crossed quantile functions after export')
                min_gap=(b-a) if min_gap is None else min(min_gap,b-a)
            if mean_model is not None:
                inverse_cdf=[(Fraction(0),Fraction(0))]+list(zip([p for p,_ in pairs],ys))+[(Fraction(1),Fraction(100))]
                closure_mean=sum(((p1-p0)*(y0+y1)/2 for (p0,y0),(p1,y1) in zip(inverse_cdf,inverse_cdf[1:])),Fraction(0))
                fitted_mean=evaluate(mean_model,{'parent_rank':x})
                gap=abs(closure_mean-fitted_mean)
                if maximum_mean_gap is None or gap>maximum_mean_gap:
                    maximum_mean_gap=gap
                    mean_gap_context={'parent_rank':ratio(x),'inverse_cdf_mean':ratio(closure_mean),
                                      'separately_fitted_mean':ratio(fitted_mean),
                                      'signed_difference':ratio(closure_mean-fitted_mean)}
        results.append({'group':prefix,'whole_domain_ordered':True,'minimum_gap':ratio(min_gap),
          'critical_points':[ratio(x) for x in points],
          'mean_consistency_certified':maximum_mean_gap==0 if maximum_mean_gap is not None else False,
          'mean_consistency_status':'MEAN_MODEL_MISSING' if maximum_mean_gap is None else 'EXACT_MATCH' if maximum_mean_gap==0 else 'DIFFERENT',
          'maximum_absolute_mean_gap':ratio(maximum_mean_gap) if maximum_mean_gap is not None else None,
          'maximum_absolute_mean_gap_decimal':decimal_text(maximum_mean_gap) if maximum_mean_gap is not None else None,
          'mean_gap_unit':ordered[0].get('output_unit'),
          'mean_gap_context':mean_gap_context,
          'mean_comparison_method':'exact inverse-CDF integral with endpoints (0,0),(1,100); extrema checked at the union of all predictor knots, including the separate mean',
          'mean_output_modified':False,
          'previous_outputs_frozen':True,'interpolated_distribution_status':'piecewise-linear quantile design closure; full empirical distribution not identified'})
    return results


def compile_tobacco(data_root,output):
    source=Path(data_root)/'tobacco/path_kasza2018_table2_transitions.csv'
    data=rows(source);contexts={}
    order=['cigarette_yes_ends_no','cigarette_yes_ends_yes','cigarette_no_ends_yes','cigarette_no_ends_no']
    # Preserve the source's actual category labels if they differ from the display convention.
    labels=list(dict.fromkeys(r['followup_state'] for r in data))
    if set(order)!=set(labels):order=labels
    for r in data:
        key=r['context_variable_as_published']+' | '+r['context_category_as_published']
        c=contexts.setdefault(key,{'raw_probabilities':{},'source_SE':{},'source_unstable':{},'unweighted_counts':{}})
        k=r['followup_state'];c['raw_probabilities'][k]=r['weighted_transition_probability']
        c['source_SE'][k]=r['standard_error_probability']
        c['source_unstable'][k]=r['source_flags_unstable_estimate']=='true'
        c['unweighted_counts'][k]=int(r['unweighted_event_n'])
        c['unweighted_context_n']=int(r['unweighted_context_n_derived'])
    for c in contexts.values():
        total=sum((number(v) for v in c['raw_probabilities'].values()),Fraction(0))
        c['raw_sum']=ratio(total);c['correction_required']=total!=1
        c['probabilities']={k:ratio(number(v)/total) for k,v in c['raw_probabilities'].items()}
        c['coherence_policy']='explicit KL normalization; original weighted estimates and SE preserved'
        c['uncertainty_after_projection']='not estimated; covariance between source estimates unavailable'
    first={'schema_version':'1','id':'path2018_cigarette_endpoint','kind':'categorical_table','category_order':order,'contexts':contexts,
      'source_url':data[0]['source_url'],'source_sha256':digest(source),'evidence_kind':'weighted_observational_endpoint_transition',
      'baseline':'exclusive current cigarette use','followup':'approximately one year; individual durations unavailable',
      'usage':'endpoint calibration target for the source population; any causal/game adaptation is separately declared',
      'forbidden_claims':['continuous_time_hazard','unweighted_binomial_likelihood_for_weighted_proportions','joint_age_sex_income_conditioning_from_separate_margins'],
      'raw_counts_are_likelihood_denominators':False}
    source2=Path(data_root)/'tobacco/path_edwards2020_table3_cigarette_relapse.csv'
    data2=rows(source2);contexts2={}
    for r in data2:
        p=number(r['weighted_transition_probability']);key=r['context_variable']+' | '+r['context_category_as_published']
        contexts2[key]={'probabilities':{'current_cigarette_use':ratio(p),'no_current_cigarette_use':ratio(1-p)},
          'source_CI95':[r['ci95_low_probability'],r['ci95_high_probability']],
          'cell_denominator':None,'denominator_missing_reason':r['denominator_missing_reason']}
    second={'schema_version':'1','id':'path2020_cigarette_relapse_endpoint','kind':'categorical_table',
      'category_order':['current_cigarette_use','no_current_cigarette_use'],'contexts':contexts2,
      'source_url':data2[0]['source_url'],'source_sha256':digest(source2),'evidence_kind':'weighted_observational_endpoint_transition',
      'baseline':data2[0]['baseline_state'],'followup':'two pooled approximately annual intervals, not a single two-year risk',
      'usage':'endpoint calibration target with cessation-history context; not a continuous-time relapse hazard',
      'forbidden_claims':['probability_of_any_transient_relapse','continuous_time_hazard','joint_covariate_model_from_separate_margins'],
      'combine_with_path2018_without_population_bridge':False}
    for m in [first,second]:write_json(Path(output)/'models'/f"{m['id']}.json",m)
    return {m['id']:m for m in [first,second]}


def catalogue_audit(data_root,output):
    compiled=read_json(Path(data_root)/'catalogue/individual_compilation.json')
    write_json(Path(output)/'catalogue_status.json',compiled)
    return compiled


def job_order(jobs,external_dependencies=()):
    by_id={j['id']:j for j in jobs}
    if len(by_id)!=len(jobs):raise ValueError('Duplicate job IDs')
    ordered=[];visiting=set();done=set()
    def visit(id_):
        if id_ in done:return
        if id_ in external_dependencies and id_ not in by_id:return
        if id_ in visiting:raise ValueError('Instantaneous fitting-dependency cycle; explicit block protocol needed')
        if id_ not in by_id:raise ValueError('Missing dependency job '+id_)
        visiting.add(id_)
        if by_id[id_].get('lower_quantile_model'):visit(by_id[id_]['lower_quantile_model'])
        visiting.remove(id_);done.add(id_);ordered.append(by_id[id_])
    for j in jobs:visit(j['id'])
    return ordered


def run(data_root=None,output=None,jobs_dir=None):
    data_root=Path(data_root or ROOT/'data');output=Path(output or ROOT/'results')
    from .catalogue import compile_inputs
    compile_inputs(data_root)
    output.mkdir(parents=True,exist_ok=True)
    jobs=default_jobs()
    if jobs_dir:
        for path in sorted(Path(jobs_dir).glob('*.json')):
            extra=read_json(path);jobs.extend(extra if isinstance(extra,list) else [extra])
    jobs=job_order(jobs);write_json(output/'jobs.json',jobs)
    all_models={};fits=[];job_failures=[]
    for job in jobs:
        previous=all_models.get(job.get('lower_quantile_model'))
        try:
            if job.get('lower_quantile_model') and previous is None:raise ValueError('Dependency not fitted in this batch')
            model,report=fit_job(job,data_root,output,previous)
            all_models[model['id']]=model;fits.append(report)
        except Exception as exc:
            failure={'id':job['id'],'status':'BLOCKED_OR_REJECTED','reason':str(exc)}
            job_failures.append(failure);write_json(output/'rejected'/f"{job['id']}.json",failure)
    write_json(output/'job_failures.json',job_failures)
    bmr,bmr_report=compile_bmr(data_root,output);all_models.update(bmr)
    table=compile_income_table(data_root,output);all_models[table['id']]=table
    regional=compile_regional_table(data_root,output);all_models[regional['id']]=regional
    tobacco=compile_tobacco(data_root,output);all_models.update(tobacco)
    original_jobs=[j for j in jobs if j['id'].startswith(('insee1990_','insee1989_1992_'))]
    if all(j['id'] in all_models for j in original_jobs):
        quantiles=joint_quantile_check(all_models,original_jobs)
    else:quantiles=[{'status':'NOT_CERTIFIED','reason':'Required quantile fit missing'}]
    write_json(output/'checks/quantile_order.json',quantiles)
    write_json(output/'stale_dependencies.json',{})
    compiled=catalogue_audit(data_root,output)
    manifest={'schema_version':'1','model_count':len(all_models),'fitted_output_count':len(fits),
      'published_equations_executed':len(bmr),'conditional_tables_compiled':4,
      'models':{id_:{'file':f'models/{id_}.json','sha256':digest(output/'models'/f'{id_}.json'),'evidence_kind':m['evidence_kind']} for id_,m in sorted(all_models.items())},
      'source_registry_sha256':digest(data_root/'catalogue/registre_individu_arbitre.json'),
      'source_files':{str(p.relative_to(data_root)):digest(p) for p in sorted(data_root.rglob('*')) if p.is_file() and '__pycache__' not in p.parts},
      'source_code_sha256':{p.name:digest(p) for p in sorted(Path(__file__).parent.glob('*.py'))},
      'rejected_or_blocked_jobs':job_failures,
      'stale_models':{},'aggregate_report_status':'CURRENT_FOR_THIS_BATCH',
      'scope':'offline empirical relation workshop; individual game adapter and its campaign are reported separately',
      'seeded_sampling':'SHA256 addressed by immutable entity/phenomenon IDs and occurrence; no global RNG counter',
      'frozen_evaluation':'exact rational arithmetic; display decimal uses fixed rounding',
      'fitting_reproducibility':'versioned numerical environment; cross-platform optimizer portability not certified'}
    write_json(output/'manifest.json',manifest)
    evidence_event={'kind':'completed_batch','manifest_sha256':object_digest(manifest),'jobs_sha256':object_digest(jobs)}
    append_journal(output,evidence_event)
    summary={'manifest':manifest,'fits':[{'id':f['id'],'selected_family':f['selected']['family'],'lambda':f['selected']['regularization'],'test':f['test']} for f in fits],
      'bmr_comparison':{k:v for k,v in bmr_report.items() if k!='rows'},'quantile_composition':quantiles,
      'coherence_corrections':{k:v for k,v in table['contexts'].items() if v['correction_required']},
      'tobacco_tables':{k:{'contexts':len(v['contexts']),'source_url':v['source_url'],'followup':v['followup'],'baseline':v['baseline']} for k,v in tobacco.items()},
      'missing_contexts':regional['missing_contexts'],'catalogue_status_file':'catalogue_status.json',
      'job_failures':job_failures,
      'no_false_completion':'Models and kernels do not mean the 158 full causal mechanisms have all been calibrated.'}
    write_json(output/'summary.json',summary)
    render_report(summary,compiled,output)
    return summary


def render_report(summary,compiled,output):
    m=summary['manifest']
    lines=['# Atelier de relations — exécution réelle','',
      f"{m['fitted_output_count']} sorties ajustées séparément ; {m['published_equations_executed']} équations publiées exécutées ; {m['conditional_tables_compiled']} tables conditionnelles compilées.",'',
      '## Ajustements sur valeurs publiées','',
      'Les contextes d’apprentissage, de sélection et de test sont séparés. Les métriques décrivent des contextes retenus hors ajustement dans une même source, sans validation externe ni identification causale.','',
      '| Sortie | Forme choisie | MAE de test | RMSE de test | Contextes test |','| --- | --- | ---: | ---: | ---: |']
    for f in summary['fits']:
        t=f['test'];lines.append(f"| {f['id']} | {f['selected_family']['kind']} | {t['mae']:.6g} | {t['rmse']:.6g} | {t['n_contexts']} |")
    b=summary['bmr_comparison']
    lines+=['','## Équations de métabolisme basal','',f"Six régressions sources sont évaluées sur {b['measurement_groups']} moyennes mesurées publiées séparément. MAE = {b['mae_MJ_day']:.6g} MJ/j ; RMSE = {b['rmse_MJ_day']:.6g} MJ/j.",
      'L’absence de recouvrement des sujets avec les données ayant servi aux équations n’est pas établie. Ces chiffres ne constituent pas une validation clinique individuelle indépendante.','',
      '## Cohérence et portée','',
      '- La colonne parentale Q4 de la matrice INSEE totalise 99,6 %. La projection proportionnelle/KL est explicite et les valeurs brutes sont conservées.',
      '- La Corse est manquante dans la table régionale : aucun zéro ni remplacement automatique.',
      '- Les quantiles sont ajustés sortie par sortie avec les sorties précédentes gelées. Leur ordre est contrôlé sur tout le domaine des fonctions par morceaux exportées.',
      '- L’interpolation entre quantiles est un choix de génération conditionnelle ; les quantiles publiés ne déterminent pas une distribution unique.',
      '- Les résultats INSEE servent à l’initialisation ou aux cibles de calibration, pas à une loi causale parent riche → futur adulte riche.',
      '- Le raccord de jeu individuel possède une campagne distincte dans results/game. Les équations et modèles de ce lot empirique ne constituent pas une calibration causale complète des 158 items.','',
      '## Transitions tabagiques compilées','',
      'PATH : 27 contextes à quatre issues au suivi et 18 probabilités de rechute avec IC sont compilés. Il s’agit d’états à l’entretien suivant, sur environ un an, pas de hazards continus ni d’effets causaux de prix. Les marges de contexte ne sont pas multipliées pour inventer une loi jointe.',
      'Les effectifs non pondérés sont conservés sans servir à une vraisemblance binomiale des estimations pondérées. Les populations initiales des deux études demeurent distinctes.','',
      '## Catalogue et prochaines relations','',
      'Consulter catalogue_status.json et la file de blocages : absence de données, ports d’exécution et fonctions non spécifiées sont distingués. Une fonction inconnue n’est jamais remplacée par zéro.','',
      '## Sources','',
      '- INSEE Analyses 73 : https://www.insee.fr/fr/statistiques/6441712',
      '- Classeur primaire : https://www.insee.fr/fr/statistiques/fichier/6441712/ia73.xlsx',
      '- FAO/WHO/UNU 2004, tables 5.2 et 5.10 : https://www.fao.org/4/y5686e/y5686e00.pdf','']
    lines+=['- Kasza et al., PATH : https://pmc.ncbi.nlm.nih.gov/articles/PMC6266124/',
      '- Edwards et al., PATH : https://pmc.ncbi.nlm.nih.gov/articles/PMC7517708/','']
    (Path(output)/'rapport_execution.md').write_text('\n'.join(lines),encoding='utf-8')

