"""Synthetic model-form discrimination; NOT empirical credit data or G2 binding."""
import numpy as np,json
from scipy.optimize import minimize
from scipy.special import expit
# Design intentionally separates liquidity, collateral and observed offer from authority.
train=np.array([(pay,cap,col,req,offer) for pay in (2,4,8) for cap in (2,4,8) for col in (2,4,8) for req in (2,4,8) for offer in (0,1)],float)
test=np.array([(pay,cap,col,req,offer) for pay in (1,3,6,12) for cap in (1,3,6,12) for col in (1,3,6,12) for req in (1,3,6,12) for offer in (0,1)],float)
truth=lambda x:((x[:,0]<=x[:,1])&(x[:,2]>=x[:,3])&(x[:,4]==1)).astype(float)
budget=lambda x:((x[:,0]<=x[:,1])&(x[:,2]>=x[:,3])).astype(float)
X=lambda a:np.c_[np.ones(len(a)),a[:,1]-a[:,0],a[:,2]-a[:,3],a[:,4]]
y=truth(train);z=truth(test); x=X(train)
obj=lambda b:np.mean((expit(x@b)-y)**2)+1e-4*(b@b)
fit=minimize(obj,np.zeros(4),method='L-BFGS-B',bounds=[(None,None),(0,None),(0,None),(0,None)],options={'ftol':1e-13,'gtol':1e-9,'maxiter':500});
score=lambda p:{'brier':float(np.mean((p-z)**2)),'wrong_at_half':int(np.sum((p>=.5)!=z.astype(bool))),'unsafe_accepts_at_half':int(np.sum((p>=.5)&(z==0)))}
log=expit(X(test)@fit.x);gate=budget(test); full=gate*test[:,4]
result={'qualification':'synthetic rules used to generate targets; no causal or empirical inference; approval always external in runtime','train_n':len(train),'heldout_n':len(test),'objective':'Brier + L2 0.0001; nonnegative margins and offer coefficients; intercept free','logistic':{'parameters':fit.x.tolist(),'optimizer_success':bool(fit.success),**score(log)},'budget_only':score(gate),'budget_and_offer':score(full),'ablation_offer':score(gate),'open':'actual approval rates, available offers, collateral value and legal permission, loan costs and interest, hazard; multiple lenders and negotiation dynamics not validated'}
print(json.dumps(result,sort_keys=True,indent=2))
