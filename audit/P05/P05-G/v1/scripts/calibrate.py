"""Synthetic, single-output fitting demonstration. No empirical data or runtime coefficients."""
from pathlib import Path
import sys,json,csv,itertools
import numpy as np
import scipy
from scipy.special import expit,ndtr
from scipy.optimize import minimize
from worldfit.fitter import fit_constrained
D=Path(__file__).resolve().parents[1]
EPS=1e-8

def dump(p,v): (D/p).write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True,allow_nan=False)+'\n')
def fit_one(name,seed,features,beta):
 rng=np.random.default_rng(seed);group=np.repeat(np.arange(16),8*40);period=np.tile(np.repeat(np.arange(8),40),16);n=len(group);x=rng.integers(0,2,(n,len(features))).astype(float)
 def matrix(x,interaction):
  z=np.column_stack([np.ones(len(x)),x]);return np.column_stack([z,x[:,0]*x[:,1]]) if interaction else z
 X=matrix(x,True);p=expit(X@beta);y=(rng.random(n)<p).astype(int);train=(group<12)&(period<6);test=(group>=12)&(period>=6);excluded=~(train|test)
 assert not set(group[train])&set(group[test]) and not set(period[train])&set(period[test])
 # Save complete synthetic inputs, including exclusions and known oracle probabilities.
 with (D/f'fixtures/{name}.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['group','period',*features,'target','oracle_probability','partition']);w.writerows([int(g),int(t),*map(int,row),int(a),float(b),'train' if tr else 'test' if te else 'excluded'] for g,t,row,a,b,tr,te in zip(group,period,x,y,p,train,test))
 def metrics(q):
  q=np.clip(q,EPS,1-EPS);return {'logloss':float(-np.mean(y[test]*np.log(q)+(1-y[test])*np.log1p(-q))),'brier':float(np.mean((q-y[test])**2))}
 records=[]; coeffs=[]; raw={}; full=None
 for form,inter in [('linear_constrained',True),('logit',False),('logit',True),('probit',True)]:
  A=matrix(x,inter);a=A[train];b=y[train];label=form+('_interaction' if inter else '_additive');vertices=matrix(np.array(list(itertools.product([0,1],repeat=len(features)))),inter)
  if form=='linear_constrained':
   cert=fit_constrained(a,b,regularization=.01,constraints=[{'coefficients':v.tolist(),'lower':0,'upper':1,'label':f'vertex_{i}'} for i,v in enumerate(vertices)])
   ok=bool(cert['success']);theta=np.array(cert['coefficients']) if ok else None;link=lambda z:z; diagnostic={'certificate':cert['certificate'],'feasibility':cert['feasibility'],'status':cert['status']}
  else:
   link=expit if form=='logit' else ndtr
   def objective(theta):
    z=np.clip(link(a@theta),EPS,1-EPS);return float(-np.sum(b*np.log(z)+(1-b)*np.log1p(-z))+.01*np.sum(theta**2))
   fit=minimize(objective,np.zeros(a.shape[1]),method='L-BFGS-B',options={'maxiter':2000,'ftol':1e-13,'gtol':1e-6});ok=bool(fit.success and np.isfinite(fit.x).all());theta=fit.x if ok else None;diagnostic={'status':str(fit.message),'iterations':int(fit.nit),'objective':float(fit.fun),'jac_inf_norm':float(np.max(np.abs(fit.jac)))}
  rec={'output':name,'form':label,'status':'SYNTHETIC_FIT_ONLY' if ok else 'FIT_REJECTED','train':int(train.sum()),'test':int(test.sum()),'excluded':int(excluded.sum()),'rank':int(np.linalg.matrix_rank(a)),'condition_number':float(np.linalg.cond(a)),'parameters':a.shape[1],'diagnostics':diagnostic,'empirical_validation':False,'causal_validation':False,'production_export':False}
  if ok:
   preds=link(A[test]@theta);rec.update(metrics(preds),range_on_vertices=[float(min(link(vertices@theta))),float(max(link(vertices@theta)))]);raw[label]={'test_predictions':preds.tolist(),'test_targets':y[test].tolist()}; coeffs.append({'output':name,'form':label,'coefficients':theta.tolist(),'feature_order':['intercept',*features]+(['interaction_0_1'] if inter else []),'status':'SYNTHETIC_FIXTURE_ONLY_NOT_GAME_DEFAULT','input_domain':'binary synthetic features only','output_unit':'dimensionless conditional probability','seed':seed});
   if label=='logit_interaction':
    full=theta;rec['synthetic_oracle_parameter_max_abs_error']=float(np.max(abs(theta-beta)));rec['contrast_first_feature_on_second_0_1']=[float(link(matrix(np.array([[1,k]+[0]*(len(features)-2)]),True)@theta)[0]-link(matrix(np.array([[0,k]+[0]*(len(features)-2)]),True)@theta)[0]) for k in (0,1)]
  records.append(rec)
 duplicate=np.column_stack([X[train],X[train][:,1]]); rank=int(np.linalg.matrix_rank(duplicate));assert rank<duplicate.shape[1]
 dump(f'evidence/{name}_fit_raw.json',{'generator':'synthetic logistic with interaction; favors logit by construction','seed':seed,'oracle_beta':beta,'group_overlap':0,'period_overlap':0,'collinearity_negative_control':{'rank':rank,'columns':duplicate.shape[1]},'models':raw})
 return records,coeffs

if __name__=='__main__':
 allr=[];allp=[]
 for n,s,f,b in [('legitimacy_model',1705,['procedural_observation','prior_judgment','outcome_observation'],[-1.3,1.1,.8,.5,.9]),('compliance_risk',1706,['perceived_sanction','perceived_legitimacy','private_cost','norm'],[-.7,.9,1.2,-1,.7,-.6])]:
  r,p=fit_one(n,s,f,b);allr+=r;allp+=p
  dump('models/'+n+'.json',{'output':n,'models':[x for x in p],'scope':'binary synthetic observation probability; not full ordinal legitimacy state or hazard; no production export'})
 for f,rows in [('model_receipts.jsonl',allr),('parameter_registry.jsonl',allp)]: (D/f).write_text(''.join(json.dumps(x,ensure_ascii=False,sort_keys=True,allow_nan=False)+'\n' for x in rows))
 print(json.dumps({'models':[{'output':x['output'],'form':x['form'],'status':x['status'],'logloss':x.get('logloss'),'brier':x.get('brier')} for x in allr],'numpy':np.__version__,'scipy':scipy.__version__},indent=2))
