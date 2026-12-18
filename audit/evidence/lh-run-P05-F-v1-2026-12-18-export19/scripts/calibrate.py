"""Local calibrations; use exact G2 archive's worldfit fitter if provided."""
import csv,json,sys,math
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares,lsq_linear
from economy import production_limit
root=Path(__file__).resolve().parents[1]
# Synthetic output in batches; all inputs are available budgets, not realized quantities.
train=np.array([(s,w,e,c) for s in (2,4,8) for w in (2,4,8) for e in (2,4,8) for c in (2,4,8)],float)
test=np.array([(s,w,e,c) for s in (0,1,3,6,12,16) for w in (0,1,3,6,12,16) for e in (1,6,16) for c in (1,6,16)],float)
truth=lambda x:np.min(x,axis=1)
y=truth(train);z=truth(test)
X=lambda a:np.c_[np.ones(len(a)),a]
fit=lsq_linear(X(train),y,bounds=(0,np.inf)); pred_a=X(test)@fit.x
# Cobb-Douglas on positive inputs, zero if any essential input is zero.
cd=least_squares(lambda p:np.exp(p[0]+np.log(train)@p[1:])-y,[0,.25,.25,.25,.25],bounds=([-10,0,0,0,0],[10,2,2,2,2]))
cp=np.where(np.min(test,axis=1)>0,np.exp(cd.x[0]+np.log(np.maximum(test,1e-12))@cd.x[1:]),0)
# Estimate a separate local gain on a known constrained min relation (analytic LS).
m=truth(train); gain=float(m@y/(m@m)); mp=gain*truth(test)
def score(pred,real,cap=None):
    err=pred-real; d={'n':len(real),'rmse':float(np.sqrt(np.mean(err**2))),'mae':float(np.mean(abs(err)))}
    if cap is not None:d['bound_violations']=int(np.sum((pred>cap+1e-9)|(pred<0)))
    return d
result={'production':{'qualification':'synthetic only','train_n':len(train),'test_n':len(test),'affine':{'parameters':fit.x.tolist(),**score(pred_a,z,z)},'cobb_douglas':{'parameters':cd.x.tolist(),**score(cp,z,z)},'min':{'gain':gain,**score(mp,z,z)},'ablation':{str(i):score(np.min(np.delete(test,i,axis=1),axis=1),z,z) for i in range(4)}}}
if len(sys.argv)>1:
    sys.path.insert(0,sys.argv[1]); from worldfit.fitter import fit_constrained
    import inspect
    result['worldfit_signature']=str(inspect.signature(fit_constrained))
    # Fit the same unconstrained-by-domain affine baseline with parameter nonnegativity.
    try:
        wf=fit_constrained(X(train),y,regularization=1e-6, constraints=[{'coefficients':np.eye(5)[i].tolist(),'lower':0,'label':f'nonnegative_{i}'} for i in range(5)])
        result['worldfit_raw']=wf
        if wf.get('coefficients') is not None: result['worldfit_holdout']=score(X(test)@np.array(wf['coefficients']),z,z)
    except (TypeError,ValueError) as ex:result['worldfit_error']=str(ex)
rows=list(csv.DictReader((root/'data/insee_agriculture.csv').open())); t=np.array([int(x['year']) for x in rows]);v=np.array([float(x['real_vabcf_per_worker_index_1980_100']) for x in rows]); trainmask=(t[1:]<=2009); val=(t[1:]>=2010)&(t[1:]<=2017); hold=t[1:]>=2018
x=v[:-1]; target=v[1:]; ar=np.linalg.lstsq(np.c_[np.ones(trainmask.sum()),x[trainmask]],target[trainmask],rcond=None)[0]; trend=np.linalg.lstsq(np.c_[np.ones(trainmask.sum()),t[1:][trainmask]-1980],target[trainmask],rcond=None)[0]
pp={'persistence':x,'AR1':ar[0]+ar[1]*x,'trend':trend[0]+trend[1]*(t[1:]-1980)}
result['empirical_proxy']={'qualification':'descriptive one-step-ahead conditional on observed lag, not causal or free-run; no UID binding','train_n':int(trainmask.sum()),'validation_n':int(val.sum()),'test_n':int(hold.sum()),'parameters':{'AR1':ar.tolist(),'trend':trend.tolist()},'models':{k:{'validation':score(p[val],target[val]),'test':score(p[hold],target[hold])} for k,p in pp.items()},'test_years':t[1:][hold].tolist(),'test_actual':target[hold].tolist(),'test_predictions':{k:p[hold].tolist() for k,p in pp.items()}}
print(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2,default=lambda x:x.tolist() if hasattr(x,'tolist') else str(x)))
