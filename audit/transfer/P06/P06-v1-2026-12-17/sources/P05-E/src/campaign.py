"""Execute preregistered synthetic checks; no empirical parameter export."""
import csv, json, math, sys, pathlib, hashlib, platform
import numpy as np
import scipy
from scipy.optimize import minimize
from scipy.special import expit, logsumexp
from reference_initial import *
D=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D/'inputs'))
from fitter import fit_constrained
pre=json.loads((D/'preregistration.json').read_text()); seeds=pre['seeds']
checks=[]; failures=[]; data={}; models=[]; raw=[]
def check(id,condition,detail=None):
    checks.append(dict(id=id,passed=bool(condition),detail=detail))
def negative(id,fn):
    try: fn()
    except (ValueError,TypeError) as e: check(id,True,str(e));failures.append(dict(id=id,expected_rejection=True,message=str(e)))
    else: check(id,False,'invalid case accepted')
def dump(p,x): (D/p).write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
def csv_out(p,rr):
    with (D/p).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
def u01(seed,*address):
    # Explicit fixture address framing only, not production P03R codec.
    fields=[str(seed),*map(str,address)]; payload=b''.join(len(x.encode()).to_bytes(4,'big')+x.encode() for x in fields)
    k=int.from_bytes(hashlib.sha256(payload).digest()[:8],'big')>>11
    return k/2**53
# E01: one person in transit gives birth, second dies in transit, third settles, explicit arrival before residence.
s=init_state(); traces=[]
def ev(id,kind,uid,day,**kwargs): return dict(id=id,kind=kind,uid=uid,tick=day*DAY_US,**kwargs)
for e in [ev('e1','entry','a',0,residence='A'),ev('e2','entry','b',0,residence='A'),ev('e3','entry','c',0,residence='A'),ev('e4','conception','a',1,other_parent='b',due=5*DAY_US,consent=True,eligible=True),ev('e5','depart','a',2,destination='B',arrival=6*DAY_US,authorized=True),ev('e6','depart','c',2,destination='B',arrival=6*DAY_US,authorized=True),ev('e7','birth','d',5,parent='a',other_parent='b',gestation_id='e4'),ev('e8','death','c',5),ev('e9','arrive','a',6,journey_id='e5'),ev('e10','settle','a',6,destination='B',authorized=True)]:
    prev=deepcopy(s);s=transition(s,e);check('E01.atomic.'+e['id'],prev['events']==s['events'][:-1]);check('E01.balance.'+e['id'],all(resident_ledger(s,r)['residual']==0 for r in ['A','B']));traces.append({'event':e,'world':count_world(s),'A':resident_ledger(s,'A'),'B':resident_ledger(s,'B'),'physical':{r:count_physical(s,r) for r in ['A','B','TRANSIT:e5','TRANSIT:e6']}})
check('E01.filiation',s['filiation']=={'d':['a','b']});check('E01.views_pure',s==deepcopy(s) and count_world(s)==3 and s['people']['c']['alive'] is False)
check('E01.no_double_residence',sum(count_residents(s,r) for r in ['A','B'])==count_world(s));check('E01.half_open',event_count(s,'birth',lo=5*DAY_US,hi=6*DAY_US)==1 and event_count(s,'birth',lo=0,hi=5*DAY_US)==0)
# The newborn is physically still in transit in the fixture; explicit independent accompanying arrival is an unresolved production port.
for key,bad in [('duplicate',ev('e10','death','b',7)),('uid_reuse',ev('xx','entry','c',7,residence='A')),('no_gestation',ev('xy','birth','f',7,parent='a',other_parent='b',gestation_id='e4')),('no_journey',ev('xz','arrive','b',7,journey_id='none')),('no_consent',ev('zz','conception','a',7,other_parent='b',due=9*DAY_US,consent=False,eligible=True)),('no_settlement',ev('zx','settle','b',7,destination='B',authorized=True)),('back_time',ev('zy','death','b',1))]:
    snapshot=deepcopy(s);negative('E01.reject.'+key,lambda bad=bad:transition(s,bad));check('E01.rollback.'+key,s==snapshot)
dump('evidence/ledger_trace.json',traces)
# Newborn accompanying arrival: fixture intentionally leaves unbound; report open rather than fake automatic transfer.
# E02 analytic competing causes; independent end-of-interval Bernoulli is a negative witness.
for rates in [(0.,0.),(.1,.2),(.01,.9),(.2,0.)]:
 for dt in [0.,.1,1.,10.]:
    p=competing(rates,dt); h=competing(rates,dt/2); twice=[h[i]+h[-1]*h[i] for i in range(len(rates))]+[h[-1]**2]
    check('E02.normalized',abs(sum(p)-1)<1e-12 and min(p)>=0);check('E02.semigroup',max(abs(a-b) for a,b in zip(p,twice))<1e-12)
    raw.append(dict(experiment='E02',rates=list(rates),dt=dt,exact=p,subdivision=twice,independent_cause_probabilities=[prob(x,dt) for x in rates]))
check('E02.independent_wrong',sum(prob(x,10) for x in [.2,.3])>1)
check('E02.residual',abs(residual(residual(1.,.2,2),.2,3)-residual(1.,.2,5))<1e-12)
negative('E02.bad_rate',lambda:competing([-.1],1));negative('E02.bad_duration',lambda:prob(.1,-1));negative('E02.nan',lambda:prob(float('nan'),1))
# E03 synthetic event history at one decision horizon. Train context held out before fitting; known synthetic process.
# Rates are dimensionless fixture weights, not human fertility values. Group labels fictional.
repro=[]
for seed in seeds:
 for ctx in range(4):
  for i in range(700):
    age=(i%5)/4;parity=(i//5)%3;eligible=int(u01(seed,'eligible',ctx,i)>(.2+.1*ctx)); exposure=int(u01(seed,'exposure',ctx,i)>(.25+.05*ctx));
    # Synthetic gate is hard; nonzero likelihood only for eligible exposed agents.
    p=eligible*exposure*float(expit(-1.5+1.6*age-.7*parity));y=int(u01(seed,'y',ctx,i)<p)
    repro.append(dict(seed=seed,context=ctx,age=age,parity=parity,eligible=eligible,exposure=exposure,event=y))
csv_out('fixtures/reproduction.csv',repro)
a=np.array([[r[k] for k in ['context','age','parity','eligible','exposure','event']] for r in repro],float);train=a[:,0]!=3;test=~train;y=a[:,-1];g=a[:,3]*a[:,4]
# Historical fitter is used on separate rate target only with bounded training cell means; logistic alternative optimized directly.
for name,cols,gate in [('age_only',[1],False),('age_parity',[1,2],False),('state_conditional',[1,2],True)]:
 X=np.column_stack([np.ones(len(a)),a[:,cols]]); fitmask=train & (g==1) if gate else train
 def obj(theta):
    z=X[fitmask]@theta;return float(np.mean(np.logaddexp(0,z)-y[fitmask]*z)+1e-5*np.sum(theta**2))
 sol=minimize(obj,np.zeros(X.shape[1]),method='BFGS',options={'gtol':1e-7});p=expit(X@sol.x)*(g if gate else 1);pclip=np.clip(p,1e-12,1-1e-12)
 loss=float(-np.mean((y*np.log(pclip)+(1-y)*np.log(1-pclip))[test]));brier=float(np.mean((p-y)[test]**2))
 check('E03.finite.'+name,np.isfinite(sol.x).all() and np.all((p>=0)&(p<=1)))
 models.append(dict(id='E03-'+name,domain='synthetic only',coefficients=sol.x.tolist(),fit_success=bool(sol.success),solver_message=str(sol.message),train=int(fitmask.sum()),test=int(test.sum()),logloss=loss,brier=brier,noneligible_mean=float(p[test&(g==0)].mean())))
# Historical constrained least-squares fitting on independent aggregated eligible/exposed training cells, no refit of existing laws.
X=[];ys=[];weights=[]
for age in np.unique(a[:,1]):
 for parity in np.unique(a[:,2]):
    mask=train&(g==1)&(a[:,1]==age)&(a[:,2]==parity);X.append([1,age,parity]);ys.append(float(y[mask].mean()));weights.append(int(mask.sum()))
fit=fit_constrained(X,ys,weights,regularization=.1,constraints=[dict(coefficients=x,lower=0,upper=1,label=f'cell{i}') for i,x in enumerate(X)])
dump('evidence/historical_fitter_receipt.json',fit);check('E03.historical_fitter_KKT',fit['success'] and fit['certificate']['passed'])
if fit['success']:
 p=(np.column_stack([np.ones(len(a)),a[:,1:3]])@np.array(fit['coefficients']))*g;pclip=np.clip(p,1e-12,1-1e-12)
 models.append(dict(id='E03-constrained_linear',domain='synthetic only',coefficients=fit['coefficients'],fit_success=True,train=int((train&(g==1)).sum()),test=int(test.sum()),logloss=float(-np.mean((y*np.log(pclip)+(1-y)*np.log(1-pclip))[test])),brier=float(np.mean((p-y)[test]**2)),noneligible_mean=float(p[test&(g==0)].mean())))
check('E03.exposure_guard',all(r['event']==0 for r in repro if not r['eligible'] or not r['exposure']))
check('E03.choice_gate',models[2]['noneligible_mean']==0.)
# E04 synthetic OD choice across fictional 5 zones; fixed source totals; calibrate gravity and choice on origins 0,1,2 only.
pop=np.array([100,160,80,240,120.]);coords=np.array([0.,1.,3.,5.,8.]); jobs=np.array([.3,.7,.2,.9,.4]); diaspora=np.array([[0,.8,.2,.1,.4],[.2,0,.7,.1,.4],[.8,.1,0,.4,.2],[.1,.9,.4,0,.2],[.8,.2,.5,.1,0]])
flows=[]; feats=[]; actual=[]
for seed in seeds:
 for i in range(5):
    dest=[j for j in range(5) if j!=i]; dist=np.abs(coords[dest]-coords[i]); logpop=np.log(pop[dest]); d=diaspora[i,dest]; jv=jobs[dest]
    x=np.column_stack([logpop,-np.log(dist),d,jv]); true=np.asarray(choose_probs((x@np.array([.7,1.,1.4,.8])).tolist(),[True]*4))
    counts=np.zeros(4,dtype=int)
    for person_id in range(400): counts[np.searchsorted(np.cumsum(true),u01(seed,'od',i,person_id),side='right')]+=1
    rad=[]
    for j in dest:
        distance=abs(coords[j]-coords[i]); intervening=sum(pop[k] for k in dest if k!=j and abs(coords[k]-coords[i])<distance)
        rad.append(pop[i]*pop[j]/((pop[i]+intervening)*(pop[i]+intervening+pop[j])))
    rad=np.array(rad)/sum(rad);feats.append((i,x,rad,counts));actual.append((i,counts))
    for k,j in enumerate(dest):flows.append(dict(seed=seed,origin=i,destination=j,population=pop[j],distance=dist[k],diaspora=d[k],jobs=jv[k],count=int(counts[k])))
csv_out('fixtures/migration.csv',flows)
for name,cols in [('gravity',[0,1]),('radiation',None),('choice',[0,1,2,3]),('choice_no_diaspora',[0,1,3])]:
 def predict(x,r,theta):
    if cols is None:return r
    z=x[:,cols]@theta;return np.exp(z-logsumexp(z))
 def objective(theta):return sum(-float(np.dot(c,np.log(np.clip(predict(x,r,theta),1e-15,1)))) for i,x,r,c in feats if i<3)/6000+1e-5*np.sum(theta**2)
 sol=None if cols is None else minimize(objective,np.zeros(len(cols)),method='BFGS',options={'gtol':1e-7}); theta=[] if sol is None else sol.x
 results=[]
 for i,x,r,c in feats:
    if i<3:continue
    p=predict(x,r,theta);obs=c/sum(c);results.append((float(-np.dot(obs,np.log(np.clip(p,1e-15,1)))),float(.5*np.abs(obs-p).sum())))
    check('E04.normalized.'+name,abs(p.sum()-1)<1e-12 and np.min(p)>=0)
 models.append(dict(id='E04-'+name,domain='synthetic only',coefficients=list(theta),fit_success=sol is None or bool(sol.success),logloss=float(np.mean([x[0] for x in results])),TV=float(np.mean([x[1] for x in results]))))
negative('E04.no_destination',lambda:choose_probs([1,2],[False,False]));check('E04.closed_destination',choose_probs([100,0],[False,True])==[0,1])
# E05 abstract contact-state model: equal starting prevalence, two mixing structures, no pathogen-specific data.
# Synthetic suppression policies reduce contacts; not calibrated or optimized. Independent random numbers addressed by agent/day.
N=120;T=30
# No disease-specific timing: abstract two-step state machine with fictional parameters; relative interventions only.
def abstract(seed,structure,policy,move_day=None,homogeneous=False):
    group=[i//6 for i in range(N)]; state=[0]*N; age=[0]*N;state[0]=state[60]=1; age[0]=age[60]=0; total=2; contact_counts=0;daily=[]
    for day in range(T):
        if move_day==day:
            # Equal fixed number of moves; chronology only. No optimal placement or attack objective.
            for i in range(6):group[i]=10
        prior=state[:];ages=age[:];new=[]; contacts=0
        for i in range(N):
            if prior[i]!=0:continue
            # fixed contact opportunity pair set, two strata; groups can change through dated events.
            cand=[j for j in range(N) if j!=i and ((group[i]==group[j]) if structure=='clustered' else (i%20==j%20))]
            # local cohort reduction loses group correlation: mean active fraction, fixed opportunity count.
            contact_fraction=sum(prior[j]==1 for j in cand)/len(cand) if cand else 0.
            if homogeneous:contact_fraction=sum(x==1 for x in prior)/N
            suppression=.5 if policy=='uniform' else (.15 if policy=='targeted' and any(prior[j]==1 for j in cand) else 1.)
            if policy=='none':suppression=1.
            contacts+=len(cand); p=prob(.35*contact_fraction*suppression,1.)
            if u01(seed,'abstract',day,i)<p:new.append(i)
        for i in range(N):
            if prior[i]==1:
                age[i]=ages[i]+1
                if age[i]>=4:state[i]=2
        for i in new:state[i]=1;age[i]=0
        total+=len(new);contact_counts+=contacts;daily.append(dict(day=day,new=len(new),active=state.count(1),inactive=state.count(2),susceptible=state.count(0),contact_opportunities=contacts))
        check('E05.state_count',sum(state.count(k) for k in [0,1,2])==N)
    return dict(total=total,peak=max(d['active'] for d in daily),extinct=state.count(1)==0,contacts=contact_counts,daily=daily)
for seed in seeds:
 for structure in ['clustered','reassigned']:
  for policy in ['none','uniform','targeted']:
   for homogeneous in [False,True]:
    # Uniform and targeted have unequal realized resource costs; not an efficacy ranking.
    r=abstract(seed,structure,policy,homogeneous=homogeneous);raw.append(dict(experiment='E05',seed=seed,structure=structure,policy=policy,homogeneous=homogeneous,**r))
 for day in [2,12]:
    r=abstract(seed,'clustered','none',move_day=day);raw.append(dict(experiment='E06',seed=seed,move_day=day,moves=6,**r))
# Structural safety checks for all outcomes and comparison records.
for r in raw:
 if r['experiment'] in ('E05','E06'):check('E05.bounds',2<=r['total']<=N and r['total']==2+sum(d['new'] for d in r['daily']))
# Replay one independent scenario; not rerunning P04/P04x.
check('E05.replay',abstract(17,'clustered','uniform')==abstract(17,'clustered','uniform'))
# E07 structural scope outputs.
sc=json.loads((D/'scope.json').read_text());check('E07.scope_3632',sum(sc['counts'].values())==3632);check('E07.protected',sc['protected_total']==158);check('E07.M21',sc['core']['M21']=='p02:d42b867a55d69083')
dump('evidence/raw_results.json',raw);dump('evidence/checks.json',checks);dump('evidence/negative_witnesses.json',failures);dump('models/synthetic_models.json',models)
summary={'status':'PARTIAL','checks_passed':sum(c['passed'] for c in checks),'checks_total':len(checks),'negative_witnesses':len(failures),'models':models,'fixture_only':True,'environment':{'python':sys.version,'platform':platform.platform(),'numpy':np.__version__,'scipy':scipy.__version__},'pre_registration_sha256':hashlib.sha256((D/'preregistration.json').read_bytes()).hexdigest(),'limitations':['No real-world calibration; toy epidemiological quantities are not pathogen parameters','Unresolved newborn accompanying transit port; fixture residence convention not ratified','No production G1R codec/scheduler or runtime binding; no D3 or R2 thresholds','Targeted/uniform synthetic policies have unequal realized contact budgets; no causal ranking']}
# Summarize actual E05/E06 trajectories (no ranking across unmatched cost).
summary['abstract_means']={f'{st}/{po}/{hom}':float(np.mean([r['total'] for r in raw if r['experiment']=='E05' and r['structure']==st and r['policy']==po and r['homogeneous']==hom])) for st in ['clustered','reassigned'] for po in ['none','uniform','targeted'] for hom in [False,True]}
summary['movement_means']={str(day):float(np.mean([r['total'] for r in raw if r['experiment']=='E06' and r['move_day']==day])) for day in [2,12]}
dump('evidence/campaign_receipt.json',summary);print(json.dumps(summary,ensure_ascii=False,indent=2));sys.exit(0 if all(c['passed'] for c in checks) else 1)
