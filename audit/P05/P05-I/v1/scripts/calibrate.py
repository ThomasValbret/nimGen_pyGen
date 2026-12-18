"""Output-by-output synthetic calibration; no empirical or causal estimates."""
from pathlib import Path
import itertools, csv, json, zipfile, sys, tempfile
import numpy as np
from scipy.optimize import least_squares
ROOT=Path(__file__).resolve().parents[1]
# Import unchanged fitter from G2 snapshot, never edit it.
z=zipfile.ZipFile(ROOT/'inputs/G2_v2_nimGen_pyGen_94fd654.zip'); prefix=z.namelist()[0]
with tempfile.TemporaryDirectory() as td:
 p=Path(td)/'worldfit';p.mkdir()
 for n in ('__init__.py','fitter.py'):(p/n).write_bytes(z.read(prefix+'worldfit/'+n))
 sys.path.insert(0,td)
 from worldfit.fitter import fit_constrained

# Designed profiles, NOT observed; dimensions in normalized fixture units, input order fixed.
# Triples: resource ratios [0,1], access conditions [0,1], or coverage per required specialty.
profiles=[(.2,.8,.8),(.8,.2,.8),(.8,.8,.2),(.3,.3,.3),(.5,.5,.5),(.7,.7,.7),(1,1,1),(.2,.2,.8),(.8,.8,.8),(.9,.4,.6),(.6,.9,.4),(.4,.6,.9),(0,.7,.7),(.7,0,.7),(.7,.7,0),(.9,.9,.2),(.4,.4,.9),(.25,.55,.95)]
# Deliberately contrasted independent targets: no generator claimed; heldout profiles last five.
tasks={
 'team_quality':('p02:755e4b22d961191f',['coverage_A','coverage_B','coverage_C'],[.31,.29,.30,.32,.50,.70,.90,.24,.77,.48,.45,.46,.12,.10,.10,.33,.41,.35]),
 'local_access':('p02:0e1cfafe8d528b10',['affordability','reachability','time_compatibility'],[.38,.35,.37,.27,.53,.73,.96,.20,.82,.57,.53,.54,.18,.15,.16,.41,.45,.44]),
 'execution_fidelity':('p02:7fd4240335804bd5',['staff_capacity','material_capacity','administrative_capacity'],[.32,.29,.31,.26,.50,.74,.96,.20,.80,.52,.49,.50,.10,.09,.11,.31,.42,.36]),
 'active_discovery_rate':('p02:d37e4745ef29b23e',['reserved_effort','team_quality','operational_instruments'],[.16,.14,.15,.11,.26,.44,.78,.08,.54,.29,.27,.28,0,0,0,.17,.22,.19])}
X=np.array(profiles,float); train=np.arange(13); hold=np.arange(13,len(X)); grid=np.array(list(itertools.product(np.linspace(0,1,9),repeat=3)))
def features(x,form):
 if form=='affine':return x
 if form=='bottleneck_mix':return np.column_stack((x.min(axis=1),x.mean(axis=1)))
 if form=='complementarity':return np.column_stack((x.min(axis=1),np.prod(x,axis=1),x.mean(axis=1)))
 raise ValueError(form)

def design(x,form,hard_zero):
 a=features(x,form)
 if hard_zero:a=a*(x.min(axis=1)>0)[:,None]
 return a

def write(path,o):path.write_text(json.dumps(o,ensure_ascii=False,indent=2,sort_keys=True,allow_nan=False)+'\n')
receipts=[];params=[];raw=[];fixture=[]
for name,(uid,inputs,targets) in tasks.items():
 y=np.array(targets); hard_zero=name=='active_discovery_rate'; results=[]
 for form in ('affine','bottleneck_mix','complementarity'):
  A=design(X,form,hard_zero); k=A.shape[1]
  cons=[{'coefficients':v.tolist(),'lower':0,'upper':1,'label':'positive'} for v in np.eye(k)]+[{'coefficients':np.ones(k).tolist(),'upper':1,'label':'unit bound'}]
  fit=fit_constrained(A[train],y[train],regularization=1e-5,constraints=cons)
  if not fit.get('success'):
   results.append({'form':form,'fit_success':False,'receipt':fit});continue
  raw_theta=np.array(fit['coefficients'],float)
  # Numerical roundoff only: export nonnegative coefficients, preserve solver receipt.
  assert raw_theta.min()>=-1e-8 and raw_theta.sum()<=1+1e-8
  theta=np.maximum(raw_theta,0);theta=theta/max(1.,theta.sum());pred=A@theta
  q=design(grid,form,hard_zero)@theta
  ok=bool(np.all(q>=-1e-8) and np.all(q<=1+1e-8))
  # Coordinate monotonicity on the full grid.
  arr=q.reshape((9,9,9));mono=bool(all(np.diff(arr,axis=i).min()>=-1e-8 for i in range(3)))
  zero=bool(not hard_zero or np.max(np.abs(q[grid.min(axis=1)==0]))<=1e-8)
  r={'output':name,'uid':uid,'form':form,'fit_success':True,'theta':theta.tolist(),'raw_theta':raw_theta.tolist(),'train_rmse':float(np.sqrt(np.mean((pred[train]-y[train])**2))),'holdout_rmse':float(np.sqrt(np.mean((pred[hold]-y[hold])**2))),'rank':int(np.linalg.matrix_rank(A[train])),'parameters':k,'singular_values':np.linalg.svd(A[train],compute_uv=False).tolist(),'grid_points':len(q),'bounds':ok,'monotone':mono,'zero_gate':zero,'fit_receipt':fit,'status':'SYNTHETIC_ONLY'}
  results.append(r)
  for i,(x,t,p) in enumerate(zip(X,y,pred)):raw.append({'output':name,'form':form,'profile':i,'split':'train' if i in train else 'holdout','x':x.tolist(),'target':float(t),'predicted':float(p)})
  for i,(x,p) in enumerate(zip(grid,q)):raw.append({'output':name,'form':form,'profile':i,'split':'grid','x':x.tolist(),'predicted':float(p)})
 # choose by heldout error only among admissible/full rank, report all alternatives; no final independent test here.
 valid=[r for r in results if r.get('fit_success') and r['bounds'] and r['monotone'] and r['zero_gate'] and r['rank']==r['parameters']]
 minerr=min(r['holdout_rmse'] for r in valid)
 best=min((r for r in valid if r['holdout_rmse']<=minerr+1e-10),key=lambda r:(r['parameters'],r['holdout_rmse'],r['form']))
 model={k:best[k] for k in ('uid','output','form','theta','status')};model.update({'inputs':inputs,'domain':'[0,1]^3 fixture only','unit':'normalized synthetic score' if not hard_zero else 'per synthetic active interval','hard_zero_on_missing_reserved_resource':hard_zero,'production_binding':'OPEN','selection':'holdout used to compare; independent external test absent'})
 write(ROOT/'models'/f'{name}.json',model)
 write(ROOT/'recipes'/f'{name}.json',{'uid':uid,'inputs':inputs,'targets':targets,'profiles':profiles,'train':train.tolist(),'holdout':hold.tolist(),'alternatives':['affine','bottleneck_mix','complementarity'],'regularization':1e-5,'selection':'minimum holdout RMSE with full rank and monotone/bounded/zero gates; ties within 1e-10 select fewest parameters','provenance':'explicit synthetic design profiles, no empirical claims'})
 for i,v in enumerate(best['theta']):params.append({'uid':uid,'output':name,'parameter_index':i,'value':v,'status':'ADJUSTED_SYNTHETIC_NOT_EMPIRICAL','form':best['form'],'unit':'dimensionless coefficient' if not hard_zero else 'rate per synthetic interval'})
 receipts.extend(results)
 fixture.extend({'output':name,'inputs':inputs,'profile':i,'values':list(x),'target':targets[i],'split':'train' if i in train else 'holdout'} for i,x in enumerate(profiles))
 print(name,best['form'],round(best['train_rmse'],6),round(best['holdout_rmse'],6),[round(x,6) for x in best['theta']])
for path,rows in [('model_receipts.jsonl',receipts),('parameter_registry.jsonl',params),('evidence/calibration_raw.jsonl',raw),('fixtures/calibration_profiles.jsonl',fixture)]:
 (ROOT/path).write_text(''.join(json.dumps(r,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n' for r in rows))
print('models compared',len(receipts),'successful',sum(r.get('fit_success',False) for r in receipts),'raw rows',len(raw))
