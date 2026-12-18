import argparse, csv, hashlib, json, math, pathlib, sys, platform, time
import numpy as np
import scipy
from functions import *
P=pathlib.Path(__file__).resolve().parent
OUT=P/'results'
SEEDS=json.loads((P/'preregistration.json').read_text())['seeds']
AFFECTS=['charge_stress','colere','culpabilite','curiosite','ennui','honte','joie','peur','sentiment_autonomie','sentiment_securite']
rows=[]; predictions=[]; data=[]; checks=[]; fits=[]

def check(name,condition,detail=None):
    checks.append(dict(name=name,pass_=bool(condition),detail=detail))

def dump(name, x):
    (P/name).write_text(json.dumps(x,ensure_ascii=False,indent=2,sort_keys=True)+'\n')

def csvwrite(name, rs):
    keys=list(dict.fromkeys(k for r in rs for k in r))
    with (P/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rs)

def ols(X,y,tr):
    return np.linalg.lstsq(X[tr],y[tr],rcond=None)[0]

def fitcompare(family,output,seed,g,y,models,clip=True,meta=None):
    tr=g<24; va=(g>=24)&(g<32); te=g>=32
    scores=[]
    for name,X in models.items():
        start=time.process_time(); c=ols(X,y,tr); pred=X@c
        if clip: pred=np.clip(pred,0,1)
        loss=lambda idx:float(np.sqrt(np.mean((pred[idx]-y[idx])**2)))
        rank=int(np.linalg.matrix_rank(X[tr])); s=np.linalg.svd(X[tr],compute_uv=False)
        err=pred[te]-y[te]; groups=g[te]; mask=groups[:-1]==groups[1:];
        ac=float(np.corrcoef(err[:-1][mask],err[1:][mask])[0,1]) if mask.sum()>1 and np.std(err)>0 else None
        if ac is not None and not math.isfinite(ac):ac=None
        r=dict(family=family,output=output,seed=seed,model=name,train=loss(tr),validation=loss(va),test=loss(te),rank=rank,p=X.shape[1],condition=float(s[0]/s[-1]) if s[-1]>0 else None,residual_lag1=ac,cpu_seconds=time.process_time()-start)
        scores.append(r); fits.append(dict(**r,coef=c.tolist(),fit='OLS synthetic; clip output' if clip else 'OLS synthetic',metadata=meta))
        for k in np.flatnonzero(te): predictions.append(dict(family=family,output=output,seed=seed,model=name,row=int(k),group=int(g[k]),observed=float(y[k]),predicted=float(pred[k])))
    winner=min(scores,key=lambda r:r['validation'])['model']
    for r in scores:r['selected_validation']=r['model']==winner;rows.append(r)
    return scores

def affect(seed):
    rng=np.random.default_rng(seed);g=np.repeat(np.arange(40),36);one=np.ones(len(g))
    for j,out in enumerate(AFFECTS):
        x=[];u=[];y=[]
        for i in range(40):
            state=.25+.5*rng.random();k=.15+.035*j
            for t in range(36):
                stimulus=rng.uniform(-1,1); target=.5+.3*stimulus
                nxt=np.clip(state+k*(target-state)+(0.18*max(state-.6,0)*stimulus if j%2 else 0)+rng.normal(0,.025),0,1)
                x.append(state);u.append(stimulus);y.append(nxt);state=nxt
        x,u,y=map(np.array,(x,u,y)); target=.5+.3*u
        # constant target relaxation fit analytically on train (one coefficient)
        dx=target-x; alpha=float(np.clip(np.dot(dx[g<24],(y-x)[g<24])/np.dot(dx[g<24],dx[g<24]),0,1)); base=x+alpha*dx
        # compare by fitting the offset using a one-column identity representation, base frozen from train
        models={'relaxation':base[:,None],'ARX':np.column_stack([one,x,u]),'hinge_ARX':np.column_stack([one,x,u,np.maximum(x-.6,0)*u])}
        # relaxation must be true fixed prediction, not refit with scaling: handle via explicit model below
        fitcompare('AFFECT-C',out,seed,g,y,{k:v for k,v in models.items() if k!='relaxation'})
        # add same split fixed prediction and update selection using validation only
        score={k:float(np.sqrt(np.mean((base[idx]-y[idx])**2))) for k,idx in [('train',g<24),('validation',(g>=24)&(g<32)),('test',g>=32)]}
        err=base[g>=32]-y[g>=32]; gt=g[g>=32]; mask=gt[:-1]==gt[1:]
        rr=dict(family='AFFECT-C',output=out,seed=seed,model='relaxation',**score,rank=1,p=1,condition=1.,residual_lag1=float(np.corrcoef(err[:-1][mask],err[1:][mask])[0,1]),cpu_seconds=0.)
        peers=[r for r in rows if r['family']=='AFFECT-C' and r['output']==out and r['seed']==seed]+[rr]
        best=min(peers,key=lambda r:r['validation'])['model']
        for r in peers:r['selected_validation']=r['model']==best
        rows.append(rr);fits.append(dict(**rr,coef=[alpha],fit='bounded analytic least squares synthetic',metadata={'target':'0.5+0.3*stimulus'}))
        for n in range(len(g)):
            data.append(dict(family='AFFECT-C',output=out,seed=seed,row=n,group=int(g[n]),previous=float(x[n]),stimulus=float(u[n]),observed=float(y[n])))
            if g[n]>=32:predictions.append(dict(family='AFFECT-C',output=out,seed=seed,model='relaxation',row=n,group=int(g[n]),observed=float(y[n]),predicted=float(base[n])))

def attach(seed):
    rng=np.random.default_rng(seed+1); g=np.repeat(np.arange(40),30); prev=[]; ys=[]; ctx=[]
    for i in range(40):
        z=rng.uniform(.25,.75,3)
        for t in range(30):
            u=rng.uniform(-1,1); n=np.clip(.15+np.array([[.55,-.08,-.05],[-.12,.60,.02],[-.08,.04,.62]])@z+np.array([.15,-.10,-.12])*u+rng.normal(0,.03,3),0,1)
            prev.append(z);ys.append(n);ctx.append(u);z=n
    x=np.array(prev); y=np.array(ys); u=np.array(ctx); one=np.ones(len(g)); scalar=x[:,0]-(x[:,1]+x[:,2])/2
    for j,out in enumerate(['securite','anxiete','evitement']):
        fitcompare('ATTACH-C',out,seed,g,y[:,j],{'scalar_link':np.column_stack([one,scalar,u]),'separate_dimension':np.column_stack([one,x[:,j],u]),'crosslag':np.column_stack([one,x,u])})
    for n in range(len(g)):data.append(dict(family='ATTACH-C',seed=seed,row=n,group=int(g[n]),previous=json.dumps(x[n].tolist()),stimulus=float(u[n]),observed=json.dumps(y[n].tolist())))

def person(seed):
    rng=np.random.default_rng(seed+2); group=[]; obs=[]; features=[]
    for i in range(40):
        trait=rng.uniform(.3,.7); slope=rng.uniform(.05,.12); t=np.arange(36)/35; u=rng.uniform(-1,1,36)
        y=np.clip(trait+slope*t+.15*u+rng.normal(0,.025,36),0,1); anchor=float(y[:6].mean())
        for k in range(6,36):group.append(i);obs.append(y[k]);features.append([anchor,u[k],t[k]])
    g=np.array(group);y=np.array(obs);x=np.array(features);one=np.ones(len(g));
    fitcompare('PERSON-C','expression_disposition',seed,g,y,{'fixed':np.column_stack([one,x[:,0]]),'trait_context':np.column_stack([one,x[:,:2]]),'slow_context':np.column_stack([one,x])})
    for n in range(len(g)):data.append(dict(family='PERSON-C',seed=seed,row=n,group=int(g[n]),previous=json.dumps(x[n].tolist()),observed=float(y[n])))

def relation(seed):
    rng=np.random.default_rng(seed+3);g=np.repeat(np.arange(40),40); features=[];obs=[]
    for i in range(40):
        a,b,d=rng.uniform(-1,1,3)
        for t in range(20):
            u=rng.uniform(-1,1)
            for x,z in [(a,b),(b,a)]:
                features.append([x,z,d,u]);obs.append(np.clip(.5+.18*x-.11*z+.15*d+.09*u+rng.normal(0,.03),0,1))
    x=np.array(features);y=np.array(obs);one=np.ones(len(g));
    fitcompare('REL-C','response_directionnelle',seed,g,y,{'scalar':np.column_stack([one,(x[:,0]+x[:,1])/2,x[:,3]]),'actor_partner':np.column_stack([one,x[:,0],x[:,1],x[:,3]]),'actor_partner_dyad':np.column_stack([one,x])})
    for n in range(len(g)):data.append(dict(family='REL-C',seed=seed,row=n,group=int(g[n]),previous=json.dumps(x[n].tolist()),observed=float(y[n])))

def trust(seed):
    rng=np.random.default_rng(seed+4)
    for regime in ['stationary','volatile']:
        for fb in [1.,.7]:
            # calibration by validation groups, fresh independent trials in all groups
            g=np.repeat(np.arange(40),80); truth=[]; msg=[]; feedback=[]
            for i in range(40):
                p=.85 if i%2 else .65
                for t in range(80):
                    q=(.25 if t>=40 else p) if regime=='volatile' else p
                    z=int(rng.random()<.5);m=z if rng.random()<q else 1-z;f=z if rng.random()<fb else 1-z
                    truth.append(z);msg.append(m);feedback.append(f)
            truth,msg,feedback=map(np.array,(truth,msg,feedback)); scores=[]
            for model,rate in [('fixed',.08),('beta',0),('EWMA_05',.05),('EWMA_20',.2),('joint_grid',0)]:
                probs=[]; grid=np.linspace(.01,.99,99)
                for i in range(40):
                    a=b=2.;q=.5;w=np.ones(len(grid))/len(grid)
                    for n in range(i*80,(i+1)*80):
                        p=float(np.dot(w,grid)) if model=='joint_grid' else a/(a+b) if model=='beta' else q
                        probs.append(p if msg[n] else 1-p)
                        agree=msg[n]==feedback[n]
                        if model=='joint_grid':
                            # sum over unobserved truth; likelihood of agreement conditional on q and known feedback accuracy
                            like=grid*fb+(1-grid)*(1-fb);w*=like if agree else (1-like);w/=w.sum()
                        elif model=='beta':a,b=beta_update(a,b,bool(agree))
                        elif model=='fixed':q=float(np.clip(q+rate*(1 if agree else -1),.01,.99))
                        else:q=q+rate*(int(agree)-q)
                pr=np.array(probs); score=lambda idx:float(np.mean((pr[idx]-truth[idx])**2))
                out=f'{regime}_feedback_{fb}';r=dict(family='TRUST-C',output=out,seed=seed,model=model,train=score(g<24),validation=score((g>=24)&(g<32)),test=score(g>=32),metric='Brier',rate=rate)
                scores.append(r);fits.append(dict(**r,fit='predefined policy; sequential feedback, not empirical fit'))
                for n in np.flatnonzero(g>=32):predictions.append(dict(family='TRUST-C',output=out,seed=seed,model=model,row=int(n),group=int(g[n]),observed=int(truth[n]),predicted=float(pr[n])))
            best=min(scores,key=lambda r:r['validation'])['model']
            for r in scores:r['selected_validation']=r['model']==best;rows.append(r)
            for n in range(len(g)):data.append(dict(family='TRUST-C',output=out,seed=seed,row=n,group=int(g[n]),observed=int(truth[n]),stimulus=int(msg[n]),feedback=int(feedback[n])))

def exact():
    from dataclasses import replace
    r=Receipt('root1','A','p','care',True,10,12); prior=()
    def rejects(name,fn):
        try:fn();check(name,False)
        except ValueError as e:check(name,True,str(e))
    rejects('COMM premature',lambda:evidence_accept(prior,r,11))
    ledger,new=evidence_accept(prior,r,12);check('COMM first',new and len(ledger)==1)
    same,new=evidence_accept(ledger,replace(r,delivery_tick=15),15);check('COMM duplicate relay',not new and same==ledger)
    rejects('COMM conflict same origin',lambda:evidence_accept(ledger,replace(r,value=False),12))
    ledger2,new=evidence_accept(ledger,replace(r,origin='root2'),12);check('COMM distinct root retained without claiming independence',new and len(ledger2)==2)
    check('REL orientation',directed_key('A','B','care')!=directed_key('B','A','care'))
    check('TRUST domain',directed_key('A','B','care')!=directed_key('A','B','finance'))
    check('TRUST verified result distinct',beta_update(2,2,True)==(3,2) and beta_update(2,2,False)==(2,3))
    rejects('TRUST invalid outcome',lambda:beta_update(2,2,1))
    check('AFFECT exact zero elapsed',relax(.25,.8,1,0)==.25)
    check('AFFECT analytic composition',abs(relax(relax(.25,.8,.2,3),.8,.2,7)-relax(.25,.8,.2,10))<1e-14)
    rejects('AFFECT invalid domain',lambda:relax(-.1,.5,1,1));rejects('AFFECT negative duration',lambda:relax(.5,.8,1,-1))
    rejects('belief impossible evidence',lambda:belief(.5,0,0))
    check('belief neutral evidence',belief(.2,.7,.7)==.2 or abs(belief(.2,.7,.7)-.2)<1e-15)
    # two states equal marginals but unlike joint expectation
    joint1=[(0,0),(1,1)];joint2=[(0,1),(1,0)]
    f=lambda xs:sum(x*y for x,y in xs)/len(xs)
    check('P04 joint counterexample',f(joint1)==.5 and f(joint2)==0,{'means':[.5,.5],'effects':[f(joint1),f(joint2)]})
    # fixture explicitly receives externally provided appraisal and verified outcome
    s={'belief':.5,'affect':.2,'trust':(2,2),'ledger':[]};trace=[]
    import copy
    def snap(t,label):trace.append(dict(tick=t,phase=label,state=copy.deepcopy(s)))
    snap(0,'initial');snap(10,'emission');before=copy.deepcopy(s);snap(11,'passive_view');check('COMPOSE passive read',s==before)
    led,accept=evidence_accept((),r,12);s['ledger']=[x.origin for x in led];s['belief']=belief(.5,.8,.2);snap(12,'receipt_commit');check('COMPOSE no pre-delivery effect',trace[0]['state']==trace[2]['state'])
    before=copy.deepcopy(s); repeated,accepted=evidence_accept(led,replace(r,delivery_tick=13),13);
    if accepted:s['belief']=belief(s['belief'],.8,.2)
    check('COMPOSE duplicate has no second belief effect',not accepted and s==before and repeated==led)
    s['affect']=relax(s['affect'],.8,.3,1);snap(13,'appraisal_external_then_affect');check('COMPOSE trust not altered by unverified content',s['trust']==(2,2));snap(14,'social_action_external');s['trust']=beta_update(*s['trust'],True);snap(15,'verified_outcome');check('COMPOSE outcome before trust',trace[-2]['state']['trust']==(2,2) and s['trust']==(3,2))
    # snapshot preserves keys and commitments; not general project/lift
    restored=json.loads(json.dumps(trace[-1]));check('COMPOSE checkpoint fields',restored['state']['ledger']==['root1'] and restored['state']['trust']==[3,2]);dump('results/composition_trace.json',trace)

if __name__=='__main__':
    args=argparse.ArgumentParser();args.add_argument('--g2-root',type=pathlib.Path,required=True);a=args.parse_args()
    OUT.mkdir(exist_ok=True)
    start=time.process_time()
    for seed in SEEDS: affect(seed);attach(seed);person(seed);relation(seed);trust(seed)
    exact()
    # use existing fitter without modifying it: one synthetic bounded parameter, no empirical claim
    sys.path.insert(0,str(a.g2_root));from worldfit.fitter import fit_constrained
    X=np.array([[.2],[.4],[.6],[.8]]); y=.3*X[:,0]
    fit=fit_constrained(X,y,regularization=1e-8,constraints=[{'coefficients':[1.],'lower':0.,'upper':1.}]);dump('results/worldfit_fitter_receipt.json',fit)
    check('worldfit existing fitter',fit.get('status')=='optimal_within_tolerance',fit.get('status'))
    csvwrite('results/raw_synthetic_inputs.csv',data);csvwrite('results/predictions.csv',predictions);csvwrite('results/metrics.csv',rows)
    with (P/'model_receipts.jsonl').open('w') as f:
        for x in fits:f.write(json.dumps(x,ensure_ascii=False,allow_nan=False)+'\n')
    dump('results/checks.json',checks);dump('results/execution_receipt.json',dict(passed=sum(x['pass_'] for x in checks),total=len(checks),metric_rows=len(rows),synthetic_rows=len(data),prediction_rows=len(predictions),python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,cpu_seconds=time.process_time()-start,preregistration_sha256=hashlib.sha256((P/'preregistration.json').read_bytes()).hexdigest(),empirical_validation=False,causal_identification=False,production_binding=False))
    print((P/'results/execution_receipt.json').read_text())
    if not all(x['pass_'] for x in checks):sys.exit(1)
