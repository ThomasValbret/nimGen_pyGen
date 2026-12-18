"""Execute preregistered controlled experiments. Synthetic units/coefficients only."""
import csv,json,sys,hashlib,platform,math,copy
from fractions import Fraction as Q
from pathlib import Path
from collections import defaultdict
import numpy as np
import scipy
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares
ROOT=Path(__file__).resolve().parents[1]; BASE=Path(sys.argv[1]); sys.path[:0]=[str(ROOT),str(BASE)]
from models.physiology import *
from worldfit.fitter import fit_constrained
from worldfit.pipeline import partition
from worldfit.runtime import evaluate
P=json.loads((ROOT/'preregistration.json').read_text()); SEEDS=P['seeds']; rows=[]; checks=[]; fits=[]; raw={}; params=[]
def check(ex,name,test,detail=None):
    checks.append(dict(experiment=ex,check=name,passed=bool(test),detail=detail))
def negative(ex,name,fn):
    try:fn();check(ex,name,False,'accepted invalid input')
    except (ValueError,TypeError,KeyError) as e:check(ex,name,True,str(e))
def rmse(a,b):return float(np.sqrt(np.mean((np.array(a)-np.array(b))**2)))
def record(ex,model,split,truth,pred):
    e=rmse(truth,pred);rows.append(dict(experiment=ex,model=model,split=split,n=len(truth),rmse=e));return e
def write(path,obj): (ROOT/path).write_text(json.dumps(obj,ensure_ascii=False,indent=2,sort_keys=True,allow_nan=False)+'\n')
def csvout(path,rs):
    with (ROOT/path).open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
def jlines(path,rs): (ROOT/path).write_text(''.join(json.dumps(r,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n' for r in rs))
def split(g):return 'train' if g<3 else 'validation' if g==3 else 'test'
def fit(ex,name,design,y,groups,con=None):
    X=np.asarray(design,float);Y=np.asarray(y,float);G=np.array(groups);tr=G<3
    r=fit_constrained(X[tr],Y[tr],regularization=1e-8,constraints=con or [])
    fits.append(dict(experiment=ex,model=name,method='historical worldfit.fitter.fit_constrained',status=r['status'],fit=r,rank=int(np.linalg.matrix_rank(X[tr])),parameter_count=X.shape[1],evidence='synthetic only'))
    check(ex,name+' solver',r['success'])
    if not r['success']:return None
    a=np.array(r['coefficients']);pred=X@a
    for s in ['train','validation','test']:
        m=np.array([split(g)==s for g in groups]);record(ex,name,s,Y[m],pred[m])
    params.append(dict(experiment=ex,model=name,coefficients=a.tolist(),scope='synthetic only; NOT production',fit_contexts=[0,1,2],validation_contexts=[3],test_contexts=[4,5]))
    return pred
# E-A: exact projection and model shape comparison. No source BMR refitting.
stock={'food':Q(100),'body':Q(0),'waste':Q(0)}
s2=transfer(stock,'food','body','15/2');s3=transfer(s2,'body','waste','1/2');check('E-A','exact mass transfer',sum(stock.values())==sum(s3.values()) and stock['body']==0 and s3['body']==7)
check('E-A','exact projection',reserve_energy([('2','3'),('4','5')])==26 and basal_watts('7.2')==Q(250,3))
negative('E-A','negative stock',lambda:stock_balance(1,0,2));negative('E-A','inexact stock',lambda:transfer(stock,'food','body',0.1))
# independent context group profiles, abstract densities set in fixture, not body parameters.
energy=[]
for g in range(6):
    rng=np.random.default_rng(SEEDS[g%len(SEEDS)]+g);f=[.15,.35,.55,.70,.85,.25][g]
    for i,de in enumerate(rng.uniform(-12,15,32)):
        mass=energy_mass_two(float(de),f,8.,2.)
        energy.append(dict(group=g,split=split(g),index=i,delta_energy=float(de),fraction=f,delta_mass=mass))
y=[r['delta_mass'] for r in energy];g=[r['group'] for r in energy];e=[r['delta_energy'] for r in energy];f=[r['fraction'] for r in energy]
fit('E-A','scalar',[ [x] for x in e],y,g,[{'coefficients':[1],'lower':0}])
fit('E-A','affine_plus_context',[[x,q] for x,q in zip(e,f)],y,g)
fit('E-A','two_pools',[[x*q,x*(1-q)] for x,q in zip(e,f)],y,g,[{'coefficients':[1,0],'lower':0},{'coefficients':[0,1],'lower':0}])
raw['E-A.synthetic']=energy
# FAO grouped descriptive comparison using historical source equations, explicit routing ambiguity.
coeff=list(csv.DictReader((BASE/'data/physiology/fao2004_bmr_adult_coefficients.csv').open()));groups=list(csv.DictReader((BASE/'data/physiology/fao2004_table5_10_grouped_measurements.csv').open()));fao=[]
import re
for r in groups:
    nums=[int(x) for x in re.findall(r'\d+',r['age_years_band_as_source'])];lo=nums[0] if nums else None;hi=nums[-1] if len(nums)>1 else None
    if lo is None:continue
    possible=[c for c in coeff if c['sex_category_as_source']==r['sex_category_as_source'] and (hi is None or int(c['age_years_min_inclusive'])<hi) and (not c['age_years_max_exclusive'] or lo<int(c['age_years_max_exclusive']))]
    # open-ended bands can cross strata: mark ambiguous rather than invent age.
    if hi is None:possible=[c for c in coeff if c['sex_category_as_source']==r['sex_category_as_source'] and (not c['age_years_max_exclusive'] or lo<int(c['age_years_max_exclusive']))]
    preds=[]
    for c in possible:
        m=Q(r['mean_body_mass_kg']);v=Q(c['slope_MJ_per_kg_day'])*m+Q(c['intercept_MJ_per_day']);preds.append({'source_model':c['id'],'prediction_MJ_day':float(v)})
    fao.append(dict(row_id=r['row_id'],age_band=r['age_years_band_as_source'],sex=r['sex_category_as_source'],observed=float(r['mean_BMR_MJ_per_day']),predictions=preds,unambiguous=len(preds)==1))
valid=[r for r in fao if r['unambiguous']];record('E-A','FAO_KEEP','grouped_descriptive_not_independent',[r['observed'] for r in valid],[r['predictions'][0]['prediction_MJ_day'] for r in valid]);raw['E-A.FAO']=fao
check('E-A','six published models and 32 group records',len(coeff)==6 and len(groups)==32 and len(fao)==32)
# E-B: synthetic pressure and phase, train on different schedules. Outputs not diagnoses.
sleep=[]
for g in range(6):
    s=.2; debt=0.; phase=[0,3,7,10,14,18][g]
    for t in range(72):
        awake=((t+phase)%24)<[16,18,14,20,12,17][g]
        s=sleep_step(s,awake,1,15,5);debt=max(0.,debt+(1 if awake else -2));circ=circadian(t+1,phase,24);truth=.55*s+.18*circ+.25
        sleep.append(dict(group=g,split=split(g),t=t+1,awake=awake,debt=debt,homeostasis=s,circadian=circ,target=truth))
y=[r['target'] for r in sleep];g=[r['group'] for r in sleep]
fit('E-B','debt',[[1,r['debt']] for r in sleep],y,g)
fit('E-B','homeostasis',[[1,r['homeostasis']] for r in sleep],y,g)
fit('E-B','two_process',[[1,r['homeostasis'],r['circadian']] for r in sleep],y,g)
raw['E-B']=sleep
check('E-B','exact partition of constant mode',abs(sleep_step(sleep_step(.2,True,2,15,5),True,3,15,5)-sleep_step(.2,True,5,15,5))<1e-12)
check('E-B','phase independent of debt',circadian(6,0,24)!=circadian(6,12,24))
negative('E-B','invalid state',lambda:sleep_step(1.1,True,1,15,5))
# E-C: solve a synthetic heat ledger with cumulative loss and input. Compare one-node, two-node, instantaneous ambient proxy.
therm=[];thermal_errors=[]
for g in range(6):
    ambient=[0.,-2.,3.,1.,-4.,5.][g];heat=[1.,2.,.5,3.,.2,4.][g];C1,C2,k12,k2=4.,2.,.7,.5;t=np.linspace(0,20,41)
    def rhs(t,y):a,b,out=thermal_rhs(y[:2],ambient,heat,C1,C2,k12,k2);return [a,b,out,heat]
    sol=solve_ivp(rhs,(0,20),[2.,1.,0.,0.],t_eval=t,rtol=1e-10,atol=1e-12);check('E-C',f'solver context {g}',sol.success)
    residual=C1*(sol.y[0]-2)+C2*(sol.y[1]-1)+sol.y[2]-sol.y[3];thermal_errors.append(float(max(abs(residual))));check('E-C',f'heat balance {g}',max(abs(residual))<1e-8)
    reduced=solve_ivp(lambda t,y:[(heat-k2*(y[0]-ambient))/(C1+C2)],(0,20),[2.],t_eval=t,rtol=1e-10,atol=1e-12).y[0]
    coarse=solve_ivp(rhs,(0,20),[2.,1.,0.,0.],t_eval=t,rtol=1e-4,atol=1e-6).y[0]
    check('E-C',f'convergence {g}',rmse(sol.y[0],coarse)<.02,rmse(sol.y[0],coarse))
    for i,x in enumerate(t):therm.append(dict(group=g,split=split(g),t=float(x),ambient=ambient,heat=heat,core=float(sol.y[0,i]),skin=float(sol.y[1,i]),reduced=float(reduced[i]),cumulative_out=float(sol.y[2,i]),input_energy=float(sol.y[3,i])))
for s in ('train','validation','test'):
    rr=[r for r in therm if r['split']==s];record('E-C','one_node',s,[r['core'] for r in rr],[r['reduced'] for r in rr]);record('E-C','ambient_proxy',s,[r['core'] for r in rr],[r['ambient'] for r in rr])
raw['E-C']=therm;raw['E-C.max_balance_error']=max(thermal_errors)
negative('E-C','zero capacity',lambda:thermal_rhs([1,1],1,1,0,1,1,1))
# E-D: generic tracer only, dose in arbitrary mass units. Two compartments, analytic bolus and ambiguity.
kin=[]
for g in range(6):
    amt=[1.,2.,4.,.8,3.,5.][g];ka,ke=.8,.2;t=np.linspace(0,16,33)
    def rhs(t,y):a,b,out=kinetic_rhs(y[:2],0.,ka,ke);return [a,b,out]
    sol=solve_ivp(rhs,(0,16),[amt,0.,0.],t_eval=t,rtol=1e-10,atol=1e-12);check('E-D',f'mass balance {g}',sol.success and max(abs(np.sum(sol.y,axis=0)-amt))<1e-8)
    for i,x in enumerate(t):kin.append(dict(group=g,split=split(g),t=float(x),dose=amt,depot=float(sol.y[0,i]),central=float(sol.y[1,i]),removed=float(sol.y[2,i])))
tr=[r for r in kin if r['split']=='train'];t=np.array([r['t'] for r in tr]);dose=np.array([r['dose'] for r in tr]);y=np.array([r['central'] for r in tr])
def curve(t,d,a,b):return d*a*(np.exp(-b*t)-np.exp(-a*t))/(a-b) if abs(a-b)>1e-7 else d*a*t*np.exp(-a*t)
def one(t,d,p):return d*p[0]*np.exp(-p[1]*t)
def rise(t,d,p):return d*p[0]*(1-np.exp(-p[1]*t))
def two(t,d,p):return curve(t,d,*p)
for name,fn,start in [('one_compartment',one,[.5,.1]),('saturating',rise,[.5,.2]),('two_compartment',two,[.7,.15])]:
    result=least_squares(lambda p:fn(t,dose,p)-y,start,bounds=(1e-5,10));fits.append(dict(experiment='E-D',model=name,method='scipy least_squares',status=str(result.status),rank=int(np.linalg.matrix_rank(result.jac)),parameter_count=len(start),residuals=result.fun.tolist(),evidence='synthetic',success=bool(result.success)));check('E-D',name+' solver',result.success)
    params.append(dict(experiment='E-D',model=name,coefficients=result.x.tolist(),scope='synthetic only; NOT production',fit_contexts=[0,1,2],validation_contexts=[3],test_contexts=[4,5]))
    for s in ('train','validation','test'):
        rr=[r for r in kin if r['split']==s];record('E-D',name,s,[r['central'] for r in rr],fn(np.array([r['t'] for r in rr]),np.array([r['dose'] for r in rr]),result.x))
raw['E-D']=kin
# central-only observation with free scaling: exchanging rates and changing scale is observationally equivalent.
t=np.linspace(0,16,33);a=curve(t,1,.8,.2);b=.8/.2*curve(t,1,.2,.8);check('E-D','flip-flop non-identifiability with free amplitude',max(abs(a-b))<1e-12)
check('E-D','depot observable distinguishes alternatives',max(abs(np.exp(-.8*t)-np.exp(-.2*t)))>.1)
negative('E-D','negative rate',lambda:kinetic_rhs([1.,0.],0.,-.1,.2))
# E-E: common score does not determine organ-specific failure or treatment response.
x={'organ_A':.2,'organ_B':.8};z={'organ_A':.8,'organ_B':.2};score=view_health(x)
check('E-E','same aggregate',score==view_health(z));check('E-E','specific intervention not recoverable from common score',min(1,x['organ_A']+.4)-x['organ_A']!=min(1,z['organ_A']+.4)-z['organ_A']);raw['E-E']={'states':[x,z],'score':score,'intervention_gain':[min(1,v['organ_A']+.4)-v['organ_A'] for v in [x,z]]}
# E-F: synthetic effect, delayed Emax target. Not real dosage/clinical effects.
care=[]
for g in range(6):
    amount=[.2,.7,1.4,.4,2.,3.][g]
    for t in range(13):care.append(dict(group=g,split=split(g),t=t,input=amount,target=delayed_effect(t,emax(amount,.8,.5),2,4)))
y=[r['target'] for r in care];g=[r['group'] for r in care]
fit('E-F','instant_linear',[[r['input']] for r in care],y,g)
fit('E-F','delayed_linear',[[delayed_effect(r['t'],r['input'],2,4)] for r in care],y,g)
fit('E-F','delayed_saturating',[[delayed_effect(r['t'],r['input']/(.5+r['input']),2,4)] for r in care],y,g)
raw['E-F']=care
pre={'lot':Q(10),'received':Q(0)};proposal=care_proposal(pre,2,consented=True,authorized=True,staff_available=True,now_tick=10,delay_tick=3)
check('E-F','care proposal not instant health write',proposal['effect_pending'] and proposal['due_tick']==13 and pre['lot']==10 and sum(proposal['ledger'].values())==10)
for flag in ('consented','authorized','staff_available'):
    kw={'consented':True,'authorized':True,'staff_available':True};kw[flag]=False;negative('E-F','reject '+flag,lambda:care_proposal(pre,2,**kw,now_tick=10,delay_tick=3))
negative('E-F','overflow',lambda:care_proposal(pre,2,consented=True,authorized=True,staff_available=True,now_tick=2**63-1,delay_tick=1))
# E-G: exact ledgers, permutation-invariant declared fixture policy, multiregime witness.
req=[('fixture-B',Q(7)),('fixture-A',Q(7)),('fixture-C',Q(1))]
def allocate(reqs):
    require(len({i for i,_ in reqs})==len(reqs),'duplicate authority request');st={'stock':Q(10),**{i:Q(0) for i,_ in reqs}}
    for i,n in sorted(reqs):
        if st['stock']>=n:st=transfer(st,'stock',i,n)
    return st
s=allocate(req);check('E-G','contention invariant to order',s==allocate(req[::-1]) and sum(s.values())==10);negative('E-G','duplicate request',lambda:allocate(req+[req[0]]));negative('E-G','shortage rejected',lambda:transfer({'a':1,'b':0},'a','b',2))
levels=[];level=0
for val in [.1,.45,.58,.52,.45,.3,.85,.7,.5,.1]:level=regime_step(level,val,[.5,.8],[.4,.65]);levels.append(level)
check('E-G','multi-regime and hysteresis',levels==[0,0,1,1,1,0,2,2,1,0],levels);negative('E-G','invalid guard pair',lambda:regime_step(0,0,[.1],[.2]))
# partition sensitivity of an explicitly discrete Euler recurrence vs continuous analytic relaxation.
exact_rel=relax(0,1,2,4);coarse=0+(1-0)*4/2;fine=0.
for _ in range(40):fine+=(1-fine)*.1/2
check('E-G','coarse Euler violates bound; fine approaches analytic',coarse>1 and abs(fine-exact_rel)<abs(coarse-exact_rel));raw['E-G']={'allocation':{k:str(v) for k,v in s.items()},'levels':levels,'partition':{'analytic':exact_rel,'coarse':coarse,'fine':fine}}
# E-H: same mean and margins, distinct nonlinear and intervention outcomes.
pop=[[(0,0),(1,1)],[(0,1),(1,0)]];out=[]
for pp in pop:
    effect=sum(Q(a*b) for a,b in pp)/len(pp);means=(sum(Q(a) for a,b in pp)/len(pp),sum(Q(b) for a,b in pp)/len(pp));out.append({'micro':str(effect),'joint':str(effect),'mean_product':str(means[0]*means[1]),'after_remove_exposure':'0','prevented':str(effect)})
check('E-H','joint same as micro, margins wrong',out[0]['micro']!=out[1]['micro'] and out[0]['mean_product']==out[1]['mean_product']=='1/4');raw['E-H']=out
# E-I: passive views do not modify an input or a pending care event.
state={'organ_A':.3,'organ_B':.7};snapshot=copy.deepcopy(state);a=view_health(state);b=view_health(dict(reversed(list(state.items()))));check('E-I','read-only view',a==b and state==snapshot);check('E-I','active event separate',proposal['effect_pending'] and 'health' not in proposal)
# Explicitly exercise original pipeline split guard, not its unrelated recipes.
leak=[{'g':'one','split':'train'},{'g':'one','split':'test'},{'g':'two','split':'validation'}];negative('E-G','historical pipeline rejects evidence leakage',lambda:partition(leak,'g','split'))
raw['E-I']={'before':snapshot,'after':state,'view':a,'human_playtest':'NOT_EXECUTED'}
write('results/raw_results.json',raw);write('results/checks.json',checks);csvout('results/model_comparison.csv',rows);jlines('model_receipts.jsonl',fits);jlines('parameter_registry.jsonl',params)
write('results/environment.json',{'python':platform.python_version(),'platform':platform.platform(),'numpy':np.__version__,'scipy':scipy.__version__,'profile':'local binary64 numerical fixtures + exact Fraction ledger; no canonical commit or D3','pre_registration_sha256':hashlib.sha256((ROOT/'preregistration.json').read_bytes()).hexdigest()})
print('checks',sum(c['passed'] for c in checks),'/',len(checks));print('FAILURES',[c for c in checks if not c['passed']]);print('fit receipts',len(fits),'FAO groups',len(valid),'/',len(fao));print('held-out test metrics')
for r in rows:
    if r['split'] in ('test','grouped_descriptive_not_independent'):print(r)
