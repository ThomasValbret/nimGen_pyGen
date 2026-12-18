"""Predeclared synthetic fitting. Calibration selects; final test never selects."""
import itertools,json,math
from pathlib import Path
import numpy as np
from operators import features,predict

TASKS={
 'access_ratio':dict(uid='p02:0e1cfafe8d528b10',inputs=['reserved_seat_ratio','reachable_fraction','affordability_fraction'],unit='normalized forecast fixture score, not exact admissions'),
 'team_exploration':dict(uid='p02:755e4b22d961191f',inputs=['team_size_ratio','specialty_complementarity','stability_ratio'],unit='synthetic exploration observable, not a canonical scalar team quality'),
 'team_development':dict(uid='p02:755e4b22d961191f',inputs=['team_size_ratio','specialty_complementarity','stability_ratio'],unit='synthetic development observable, not a canonical scalar team quality'),
 'discovery_rate':dict(uid='p02:d37e4745ef29b23e',inputs=['reserved_effort','staff_available','instruments_available','domain_difficulty'],unit='per active synthetic tick, no real-world timescale')}

def target(name,x):
    # These are scenario design conventions, expressly not observations.
    if name=='access_ratio':return min(x[0],x[1])*x[2]
    if name=='team_exploration':return (.2+.6*x[1])*x[2]*(1-.65*x[0])
    if name=='team_development':return (.2+.6*x[0])*x[2]*(.6+.4*x[1])
    if name=='discovery_rate':return .2*min(x[:3])*(1-.8*x[3])
    raise ValueError(name)

def write(path,o):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(o,ensure_ascii=False,indent=2,sort_keys=True,allow_nan=False)+'\n')
def jl(path,rows):path.write_text(''.join(json.dumps(r,ensure_ascii=False,sort_keys=True,allow_nan=False)+'\n' for r in rows))

def run(root,fit_constrained,only=None):
    all_receipts=[];raw=[];parameters=[];fixtures=[];models={};sensitivity=[];anchor=[]
    for name,spec in TASKS.items():
        if only is not None and name!=only:continue
        n=len(spec['inputs']);development=list(itertools.product((0.,.25,.75,1.),repeat=n))
        test=list(itertools.product((.1,.5,.9),repeat=n))
        assert not set(development)&set(test)
        train=[x for i,x in enumerate(development) if i%4!=0];cal=[x for i,x in enumerate(development) if i%4==0]
        # A fixed input coordinate on a split would confound calibration with design.
        # Reassign deterministic groups to make every training coordinate vary.
        train=[x for i,x in enumerate(development) if sum(int(v*4) for v in x)%4!=0]
        cal=[x for i,x in enumerate(development) if sum(int(v*4) for v in x)%4==0]
        grid=list(itertools.product((0.,.5,1.),repeat=n));audit_grid=list(itertools.product(np.linspace(0,1,7).tolist(),repeat=n))
        y=np.array([target(name,x) for x in train]);yc=np.array([target(name,x) for x in cal]);yt=np.array([target(name,x) for x in test])
        candidates=[]
        for form in ('scalar','affine','structured'):
            A=np.array([features(name,form,x) for x in train]);C=np.array([features(name,form,x) for x in cal]);G=np.array([features(name,form,x) for x in grid])
            k=A.shape[1];rank=int(np.linalg.matrix_rank(A));sv=np.linalg.svd(A,compute_uv=False)
            constraints=[dict(coefficients=g.tolist(),lower=0,upper=1,label='bounded_fixture_observable') for g in G]
            fit=fit_constrained(A,y,regularization=1e-10,constraints=constraints)
            r=dict(output=name,uid=spec['uid'],form=form,parameters=k,rank=rank,condition_number=float(sv[0]/sv[-1]) if sv[-1]>0 else None,
                   train_count=len(train),selection_count=len(cal),final_test_count=len(test),fit=fit,proof='SYNTHETIC_DESIGN_ONLY',
                   scientific_transferability='OPEN',production_binding='OPEN',selected=False)
            if fit['success'] and rank==k:
                theta=np.array(fit['coefficients']);pred=A@theta;cp=C@theta
                model=dict(output=name,uid=spec['uid'],form=form,coefficients=theta.tolist(),inputs=spec['inputs'],unit=spec['unit'],
                           domain=f'[0,1]^{n} fixture inputs',proof='SYNTHETIC_DESIGN_ONLY',runtime_authority='OPEN',
                           read_write='fixture observable only; no canonical write; does not replace old frozen models',version='complement-1')
                gp=np.array([predict(model,x) for x in audit_grid])
                r.update(train_rmse=float(np.sqrt(np.mean((pred-y)**2))),selection_rmse=float(np.sqrt(np.mean((cp-yc)**2))),
                         bounds_pass=bool(gp.min()>=-1e-7 and gp.max()<=1+1e-7),audit_grid=len(gp),coefficients=theta.tolist())
                r['admissible']=r['bounds_pass']
                if r['admissible']:candidates.append((r,model))
            else:r['admissible']=False
            all_receipts.append(r)
        if not candidates:raise RuntimeError('No identified admissible model '+name)
        minerr=min(r['selection_rmse'] for r,m in candidates)
        best,model=min(((r,m) for r,m in candidates if r['selection_rmse']<=minerr+1e-7),key=lambda rm:(rm[0]['parameters'],rm[0]['selection_rmse'],rm[0]['form']))
        best['selected']=True;models[name]=model
        # Test metrics are computed only after the selected form and coefficients are frozen.
        for r,m in candidates:
            tp=np.array([predict(m,x) for x in test]);r['final_test_rmse']=float(np.sqrt(np.mean((tp-yt)**2)))
            for split,xs in [('train',train),('selection',cal),('final_test',test)]:
                for i,x in enumerate(xs):raw.append(dict(output=name,form=m['form'],split=split,profile=i,inputs=list(x),target=target(name,x),predicted=predict(m,x)))
        write(root/'models'/f'{name}.json',model)
        recipe=dict(output=name,uid=spec['uid'],inputs=spec['inputs'],domain=f'[0,1]^{n}',target_origin='explicit conventional target function in scripts/calibrate_complement.py',
                    alternatives=['scalar','affine','structured'],train=train,selection_profiles=cal,final_test=test,
                    selection='minimum selection RMSE among full-rank bounded models, tolerance 1e-7 then fewest parameters; final test excluded from selection',
                    constraints='0<=prediction<=1 at fixed domain grid; post-fit 7^n audit; discovery zero reserved resource gate, no assumed empirical monotonicity of team size',regularization=1e-10,
                    empirical_calibration=False,refit_scope='only this output; previous model artifacts untouched')
        write(root/'recipes'/f'{name}.json',recipe)
        for split,xs in [('train',train),('selection',cal),('final_test',test)]:
            for i,x in enumerate(xs):fixtures.append(dict(output=name,split=split,profile=i,inputs=list(x),target=target(name,x),origin='SYNTHETIC_CONVENTION'))
        for i,v in enumerate(model['coefficients']):parameters.append(dict(uid=spec['uid'],output=name,index=i,value=v,form=model['form'],unit=spec['unit'],status='FITTED_SYNTHETIC_NOT_EMPIRICAL'))
        # An anchor alone cannot identify the chosen feature coefficients if p>1.
        ax=np.array([features(name,'affine',(.5,)*n)]*8)
        anchor.append(dict(output=name,samples=len(ax),parameters=ax.shape[1],rank=int(np.linalg.matrix_rank(ax)),export_allowed=False,
                           reason='rank deficient identical anchor; lower loss cannot justify an identified relation'))
        # Deterministic target perturbations measure fixture sensitivity, not confidence intervals.
        A=np.array([features(name,model['form'],x) for x in train]);G=np.array([features(name,model['form'],x) for x in grid])
        for sign in (-1,1):
            yp=np.clip(y+sign*.005*np.cos(np.arange(len(y))),0,1)
            fit=fit_constrained(A,yp,regularization=1e-10,constraints=[dict(coefficients=g.tolist(),lower=0,upper=1) for g in G])
            sensitivity.append(dict(output=name,target_perturbation=sign*.005,fit=fit,
                coefficient_max_delta=float(np.max(np.abs(np.array(fit['coefficients'])-model['coefficients']))) if fit['success'] else None,
                interpretation='synthetic perturbation sensitivity, not an empirical uncertainty interval'))
    jl(root/'model_receipts.jsonl',all_receipts);jl(root/'parameter_registry.jsonl',parameters)
    jl(root/'results/calibration_raw.jsonl',raw);jl(root/'fixtures/calibration_profiles.jsonl',fixtures)
    write(root/'results/sensitivity.json',sensitivity);write(root/'results/nonidentifiable_anchor.json',anchor)
    return models,all_receipts
