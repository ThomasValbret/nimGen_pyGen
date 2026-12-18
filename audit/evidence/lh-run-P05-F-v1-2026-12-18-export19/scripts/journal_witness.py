import json
from journal import *
from economy import *
j=[]; results=[]
for stage,p,i in [('origin',20,0),('accrual',0,3),('repay',20,0),('remission',0,3)]:
 new=entries(stage,'bank','b','X',p,i);j+=new; results.append({'stage':stage,'postings':new,'projection':bank_projection(j,'bank','b','X')})
rights=[{'use':True,'transfer':True,'collateral':True,'receive_income':True},{'use':True,'transfer':False,'collateral':False,'receive_income':True},{'use':True,'receive_income':False}]
print(json.dumps({'qualification':'synthetic closed fixtures; no real authority','journal':results,'permissions_externally_supplied':rights,'action_results':[{a:economic_admissibility(x,a) for a in ('use','transfer','collateral','receive_income')} for x in rights],'two_stage_production':{'upstream_material':6,'intermediate_after_batch':4,'waste':2,'downstream_batches_before_delivery':0,'after_delivery':2}},sort_keys=True,indent=2))
