"""Independent bounded recipe oracle vs local approximations, synthetic only."""
import argparse, csv, hashlib, itertools, json, math, sys
from pathlib import Path
import numpy as np


def oracle(o,s,w,e):
    return 2*max(r+t for r in range(o//2+1) for t in range(s//3+1) if r+2*t<=w and r+t<=e)

def exact(o,s,w,e):
    # R uses one work unit vs S two; equal energy and yield per batch.
    r=min(o//2,w,e); t=min(s//3,(w-r)//2,e-r)
    return 2*(r+t)

def features(x,hinge):
    a=np.asarray(x,float); o,s,w,e=a.T
    if not hinge:return a
    return np.column_stack([a, np.maximum(o-2,0),np.maximum(s-3,0),np.maximum(w-2,0),np.maximum(e-2,0),np.minimum(o/2+s/3,w),np.minimum(o/2+s/3,e)])

def main(base,out):
    sys.path.insert(0,str(base)); from worldfit.fitter import fit_constrained
    train=list(itertools.product(range(0,7,2),range(0,7,2),range(0,7,2),range(0,5,2)))
    grid=list(itertools.product(range(9),range(10),range(9),range(7)))
    hold=[x for x in grid if x not in set(train)]; y=np.array([oracle(*x) for x in train],float)
    models={}; fitted={}
    for name,hinge in [('affine_nonnegative',False),('hinges_nonnegative',True)]:
        X=features(train,hinge); constraints=[{'coefficients':v.tolist(),'lower':0} for v in np.eye(X.shape[1])]
        f=fit_constrained(X,y,regularization=1e-4,constraints=constraints)
        models[name]={'success':bool(f['success']),'status':f.get('status'),'rank':int(np.linalg.matrix_rank(X)),'parameters':X.shape[1]}
        if f['success']:
            theta=np.array(f['coefficients']);models[name]['coefficients']=theta.tolist();fitted[name]=lambda x,t=theta,h=hinge:float(features([x],h)[0]@t)
    # A continuous symbolic relaxation is an upper bound, not a feasible integral action.
    fitted['symbolic_continuous']=lambda x:2*min(x[0]/2+x[1]/3,x[2],x[3],(x[2]+x[0]/2)/2)
    fitted['exact_symbolic_integer']=lambda x:exact(*x)
    fitted['fixed_best']=lambda x:2*max(min(x[0]//2,x[2],x[3]),min(x[1]//3,x[2]//2,x[3]))
    assert all(oracle(*x)==exact(*x) for x in grid)
    rows=[]; metrics={}
    for name,fn in fitted.items():
        for part,subset in [('train',train),('holdout',hold)]:
            v=[]; illegal=nonint=0
            for x in subset:
                target=oracle(*x); prediction=fn(x); error=prediction-target;v.append(error*error)
                illegal+=int(prediction>target+1e-7 or prediction<0);nonint+=int(abs(prediction-round(prediction/2)*2)>1e-7)
                # Store complete outputs in a reproducible compact CSV, rounded to 9 digits.
                rows.append([name,part,*x,target,round(prediction,9)])
            metrics[name+'_'+part]={'n':len(v),'RMSE':round(math.sqrt(sum(v)/len(v)),6),'infeasible_upper_or_negative':illegal,'nonintegral_batch':nonint}
    with (out/'flexible_predictions.csv').open('w',newline='') as h:
        w=csv.writer(h,lineterminator='\n');w.writerow(['model','part','ore','scrap','work','energy','oracle','prediction']);w.writerows(rows)
    return {'train':len(train),'holdout':len(hold),'grid':len(grid),'oracle_equivalence':len(grid),'models':models,'metrics':metrics,'source_fitter_sha256':hashlib.sha256((base/'worldfit/fitter.py').read_bytes()).hexdigest(),'limits':'Synthetic target is enumeration of fixed fixture recipes; greedy exact only because equal yield and energy and ordered work costs. No empirical fit, no generic substitution or priority law.'}

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--base',type=Path,required=True);a.add_argument('--out',type=Path,required=True);v=a.parse_args();v.out.mkdir(parents=True,exist_ok=True)
    (v.out/'flexible_summary.json').write_text(json.dumps(main(v.base.resolve(),v.out),sort_keys=True,indent=2)+'\n')
