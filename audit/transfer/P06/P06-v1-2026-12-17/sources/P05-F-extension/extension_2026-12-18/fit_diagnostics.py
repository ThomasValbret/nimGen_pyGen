"""Preserve actual fitter refusals; independent NNLS comparison on the same train split."""
import argparse,itertools,json,sys
from pathlib import Path
import numpy as np
from scipy.optimize import nnls
from fit_flexible import oracle,features

def run(base,out):
    sys.path.insert(0,str(base));from worldfit.fitter import fit_constrained
    train=list(itertools.product(range(0,7,2),range(0,7,2),range(0,7,2),range(0,5,2))); ts=set(train)
    hold=[x for x in itertools.product(range(9),range(10),range(9),range(7)) if x not in ts]
    y=np.array([oracle(*x) for x in train],float); yh=np.array([oracle(*x) for x in hold],float)
    ans={}; lam=1e-4
    for name,h in [('affine',False),('hinges',True)]:
        x=features(train,h); z=features(hold,h); eye=np.eye(x.shape[1]);
        raw=fit_constrained(x,y,regularization=lam,constraints=[{'coefficients':v.tolist(),'lower':0} for v in eye]);
        theta,_=nnls(np.vstack([x,np.sqrt(lam)*eye]),np.r_[y,np.zeros(x.shape[1])]); g=2*(x.T@(x@theta-y)+lam*theta)
        pred=z@theta
        ans[name]={'worldfit_receipt':raw,'nnls':{'coefficients':theta.tolist(),'objective':float(np.sum((x@theta-y)**2)+lam*np.sum(theta**2)), 'projected_gradient_inf':float(np.max(np.abs(np.where(theta>1e-10,g,np.minimum(g,0))))),'complementarity_inf':float(np.max(np.abs(theta*g))),'nonnegative':bool(np.all(theta>=0)),'holdout_rmse':float(np.sqrt(np.mean((pred-yh)**2))),'holdout_exceeds_feasible':int(np.sum(pred>yh+1e-7)),'holdout_nonintegral':int(np.sum(np.abs(pred-np.round(pred/2)*2)>1e-7)),'qualification':'diagnostic numerical candidate; not worldfit-certified, not feasible production law'}}
    return ans
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.write_text(json.dumps(run(a.base.resolve(),a.out),sort_keys=True,indent=2)+'\n')
